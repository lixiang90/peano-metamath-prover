"""Learn a distribution over source-rule trees with references to public assumptions."""

from dataclasses import asdict, dataclass

import torch
from torch import nn
from torch.nn import functional as F

from v3.bridges.search import setup
from v3.tokenization.pa_symbols import PASymbolTokenizer

TYPES = ("var", "term", "wff", "BINOP", "QUANT", "BINPRED", "LOGBINOP")
PAD = 0
BOS = 1


class Codec:
    def __init__(self, root):
        self.arities = {}
        self.available = {}
        for family in ("pa", "k2"):
            _, _, index = setup(root / family, "expanded")
            local = {}
            for rules in index.rules.values():
                for r in rules:
                    n = len(r.hypotheses)
                    if self.arities.setdefault(r.name, n) != n:
                        raise ValueError("conflicting rule arities")
                    local[r.name] = n
            self.available[family] = local
        tok = PASymbolTokenizer(index.database)
        self.symbols = tok.ids
        self.size = len(tok)
        self.actions = (
            ["<pad>", "<begin>"] + [f"@{i}" for i in range(8)] + sorted(self.arities)
        )
        self.ids = {t: i for i, t in enumerate(self.actions)}
        self.spec = {
            "tokenizer": tok.fingerprint(),
            "actions": self.actions,
            "rules": self.available,
            "types": list(TYPES),
        }

    def state(self, q):
        obs = q["observation"]
        if obs["proved_intermediates"]:
            raise ValueError("root observations only")
        vs = {v: TYPES.index(t) + 1 for v, t in obs["variable_types"].items()}
        # Public library, followed by a delimited goal and numbered hypotheses.
        words = [(1 if q["family"] == "pa" else 2, 0, 0, 0)]
        for i, formula in enumerate([obs["goal"], *obs["premises"]], start=1):
            words.append((3, i, 0, 0))
            words.extend(
                (self.symbols[t], i, vs.get(t, 0), j)
                for j, t in enumerate(formula.split(), start=1)
            )
        if len(words) > 256 or len(obs["premises"]) > 8:
            raise ValueError("state exceeds model limits")
        return words

    def program(self, q):
        words = [self.ids[a] for a in q["steps"]]
        if len(words) > 64 or not words:
            raise ValueError("invalid program length")
        return words


@dataclass(frozen=True)
class Config:
    symbols: int
    actions: int
    width: int = 256
    heads: int = 4
    encoder: int = 4
    decoder: int = 3
    dropout: float = 0.1
    mlp: int = 3
    pointer: bool = False
    local_layers: int = 2
    major: bool = False
    horizon: bool = False


def attend(query, key, value, nheads, mask=None, causal=False):
    def split(x):
        return x.view(*x.shape[:2], nheads, -1).transpose(1, 2)

    heads = F.scaled_dot_product_attention(
        split(query), split(key), split(value), attn_mask=mask, is_causal=causal
    )
    return heads.transpose(1, 2).reshape(query.shape)


class Layer(nn.Module):
    def __init__(self, c, decode=False):
        super().__init__()
        d = c.width
        self.heads = c.heads
        self.norm = nn.LayerNorm(d)
        self.qkv = nn.Linear(d, 3 * d, bias=False)
        self.proj = nn.Linear(d, d, bias=False)
        self.mlp = nn.Sequential(
            nn.LayerNorm(d),
            nn.Linear(d, c.mlp * d),
            nn.GELU(approximate="tanh"),
            nn.Linear(c.mlp * d, d),
        )
        self.drop = nn.Dropout(c.dropout)
        if decode:
            self.cross = nn.Sequential(nn.LayerNorm(d), nn.Linear(d, d, bias=False))
            self.kv = nn.Linear(d, 2 * d, bias=False)
            self.out = nn.Linear(d, d, bias=False)

    def forward(self, x, mask, memory=None):
        q, k, v = self.qkv(self.norm(x)).chunk(3, -1)
        att = attend(
            q, k, v, self.heads, mask if memory is None else None, memory is not None
        )
        x = x + self.drop(self.proj(att))
        if memory is not None:
            q = self.cross(x)
            k, v = self.kv(memory).chunk(2, -1)
            x = x + self.drop(self.out(attend(q, k, v, self.heads, mask)))
        return x + self.drop(self.mlp(x))


class Policy(nn.Module):
    def __init__(self, config):
        super().__init__()
        self.config = c = config
        d = c.width
        self.symbol = nn.Embedding(c.symbols, d)
        self.role = nn.Embedding(10, d)
        self.types = nn.Embedding(len(TYPES) + 1, d)
        self.offset = nn.Embedding(256, d)
        self.pos = nn.Embedding(256, d)
        self.encoder = nn.ModuleList(Layer(c) for _ in range(c.encoder))
        self.norm = nn.LayerNorm(d)
        self.action = nn.Embedding(c.actions, d)
        self.step = nn.Embedding(65, d)
        self.decoder = nn.ModuleList(Layer(c, True) for _ in range(c.decoder))
        self.readout = nn.Sequential(nn.LayerNorm(d), nn.Linear(d, c.actions))
        if c.horizon:
            self.remaining = nn.Sequential(
                nn.LayerNorm(d), nn.Linear(d, d), nn.GELU(), nn.Linear(d, 1)
            )
        self.drop = nn.Dropout(c.dropout)
        if c.pointer:
            self.ref_input = nn.Linear(d, d, bias=False)
            self.ref_query = nn.Sequential(nn.LayerNorm(d), nn.Linear(d, d, bias=False))
            self.ref_key = nn.Linear(d, d, bias=False)
            self.register_buffer("indices", torch.arange(2, 10), persistent=False)
        self.apply(self._init)

    @staticmethod
    def _init(m):
        if isinstance(m, nn.Embedding):
            nn.init.normal_(m.weight, std=0.12)

    def encode(self, state):
        word, role, types, rel = state.unbind(-1)
        mask = (word != PAD)[:, None, None, :]
        if not self.config.pointer:
            x = (
                self.symbol(word)
                + self.role(role)
                + self.types(types)
                + self.offset(rel)
            )
            x = self.drop(x + self.pos.weight[: state.size(1)])
            for layer in self.encoder:
                x = layer(x, mask)
            return self.norm(x), mask
        # Every public premise shares the same role embedding. First encode each
        # formula in isolation, then let the goal and premises exchange information.
        x = (
            self.symbol(word)
            + self.role(role.clamp_max(2))
            + self.types(types)
            + self.offset(rel)
        )
        local = mask & (role[:, None, :, None] == role[:, None, None, :])
        x = self.drop(x)
        for i, layer in enumerate(self.encoder):
            x = layer(x, local if i < self.config.local_layers else mask)
        memory = self.norm(x)
        first = (role[:, :, None] == self.indices) & (rel[:, :, None] == 0)
        slot = first.int().argmax(1)
        facts = memory.gather(1, slot.unsqueeze(-1).expand(-1, -1, memory.size(-1)))
        return memory, mask, facts, first.any(1)

    def decode(self, encoded, prefix, *, with_remaining=False):
        memory, mask = encoded[:2]
        if self.config.pointer:
            facts, present = encoded[2:]
            is_ref = (prefix >= 2) & (prefix < 10)
            pointer = (prefix - 2).clamp(0, 7).long()
            selected = facts.gather(
                1, pointer.unsqueeze(-1).expand(-1, -1, facts.size(-1))
            )
            data = self.action(prefix.masked_fill(is_ref, 2))
            data = data + self.ref_input(selected) * is_ref.unsqueeze(-1)
        else:
            data = self.action(prefix)
        x = self.drop(data + self.step.weight[: prefix.size(1)])
        for layer in self.decoder:
            x = layer(x, mask, memory)
        logits = self.readout(x)
        if self.config.pointer:
            scores = self.ref_query(x) @ self.ref_key(facts).transpose(1, 2)
            pointers = logits[:, :, 2:3] + scores * (self.config.width**-0.5)
            pointers = pointers.masked_fill(~present[:, None, :], -10000.0)
            logits = torch.cat([logits[:, :, :2], pointers, logits[:, :, 10:]], dim=-1)
        if with_remaining:
            if not self.config.horizon:
                raise ValueError("checkpoint has no length estimate")
            return logits, self.remaining(x).squeeze(-1)
        return logits

    def forward(self, states, prefixes, *, with_remaining=False):
        return self.decode(self.encode(states), prefixes, with_remaining=with_remaining)

    def export(self, codec):
        return {
            "config": asdict(self.config),
            "codec": codec.spec,
            "weights": self.state_dict(),
        }


def load_policy(path, codec, device):
    entry = torch.load(path, map_location="cpu", weights_only=True)
    if entry["codec"] != codec.spec:
        raise ValueError("token or action inventory changed")
    net = Policy(Config(**entry["config"]))
    net.load_state_dict(entry["weights"])
    return net.to(device).eval()
