"""One state encoder, one scorer shared by all theorem and premise slots."""

from dataclasses import dataclass

import torch
from torch import nn
from torch.nn import functional as F
from .features import BAG, FIELDS, WIDTH, ROLES


@dataclass
class Config:
    vocab: int
    width: int = 128
    layers: int = 3
    heads: int = 4
    dropout: float = 0.06


class Layer(nn.Module):
    def __init__(self, c):
        super().__init__()
        d = c.width
        self.h = c.heads
        self.attention = nn.Sequential(nn.LayerNorm(d), nn.Linear(d, 3 * d))
        self.out = nn.Sequential(nn.Linear(d, d), nn.Dropout(c.dropout))
        self.ff = nn.Sequential(
            nn.LayerNorm(d),
            nn.Linear(d, d * 3),
            nn.GELU(),
            nn.Linear(d * 3, d),
            nn.Dropout(c.dropout),
        )

    def forward(self, x, mask):
        b, length, d = x.shape
        z = self.attention(x).view(b, length, 3, self.h, -1).permute(2, 0, 3, 1, 4)
        y = F.scaled_dot_product_attention(*z.unbind(0), attn_mask=mask)
        x = x + self.out(y.transpose(1, 2).reshape(b, length, d))
        return x + self.ff(x)


class Policy(nn.Module):
    def __init__(self, c):
        super().__init__()
        self.config = c
        d = c.width
        self.token = nn.Embedding(c.vocab, d, padding_idx=0)
        self.role = nn.Embedding(ROLES, d, padding_idx=0)
        self.position = nn.Parameter(torch.randn(WIDTH, d) * 0.15)
        self.encoder = nn.ModuleList(Layer(c) for _ in range(c.layers))
        self.final = nn.LayerNorm(d)
        self.rule = nn.Sequential(nn.Linear(BAG, d), nn.LayerNorm(d), nn.GELU(), nn.Linear(d, d))
        self.after = nn.Sequential(nn.Linear(FIELDS, d), nn.GELU(), nn.Linear(d, d))
        self.query = nn.Linear(d, d, bias=False)
        self.action = nn.LayerNorm(d)
        self.joint = nn.Sequential(
            nn.Linear(3 * d, d),
            nn.GELU(),
            nn.Dropout(c.dropout),
            nn.Linear(d, d // 2),
            nn.GELU(),
            nn.Linear(d // 2, 3),
        )

    def forward(self, x, a, f, valid, bank, encoded=None):
        live = x[:, :, 0] != 0
        z = self.token(x[:, :, 0]) + self.role(x[:, :, 1]) + self.position[None, : x.shape[1]]
        for block in self.encoder:
            z = block(z, live[:, None, None, :])
        q = self.query(self.final(z[:, 0])).unsqueeze(1)
        rules = self.rule(bank) if encoded is None else encoded
        cand = self.action(rules[a] + self.after(f))
        joined = torch.cat((q.expand_as(cand), cand, q * cand), dim=-1)
        result = self.joint(joined).float()
        prior = (cand.float() * q.float()).sum(-1) * (self.config.width**-0.5)
        scores = (result[:, :, 0] + prior).masked_fill(~valid, -1e4)
        return scores, result[:, :, 1], result[:, :, 2]


def criterion(output, pi, v, cost, amount=0.35):
    logits, done, pred = output
    main = F.cross_entropy(logits, pi)
    mask = v >= 0
    hit = F.binary_cross_entropy_with_logits(done, v.clamp_min(0), reduction="none")
    work = (pred.sigmoid() - cost).square()
    aux = ((hit + work) * mask).sum() / mask.sum().clamp_min(1)
    correct = pi.gather(1, logits.argmax(1, keepdim=True)) == pi.amax(1, keepdim=True)
    return main + amount * aux, torch.stack((main.detach(), aux.detach(), correct.float().mean()))


def prepare(tensors, device):
    batch = {}
    for k in ("x", "a", "valid", "f", "schema", "pi", "v", "cost"):
        if k not in tensors:
            continue
        a = torch.as_tensor(tensors[k], device=device)
        if k in ("x", "a"):
            a = a.long()
        if k == "f":
            a = a.float().log1p()
        batch[k] = a
    return batch


def restore(path, device, expected_codec):
    import json
    import numpy as np
    from pathlib import Path

    if Path(path).suffix == ".npz":
        with np.load(path, allow_pickle=False) as archive:
            packet = json.loads(archive["header"].tobytes().decode("ascii"))
            if set(packet) != {"step", "codec", "config"}:
                raise ValueError("unexpected array metadata")
            packet["weights"] = {
                k: torch.from_numpy(archive[k]) for k in archive.files if k != "header"
            }
    else:
        packet = torch.load(path, map_location=device, weights_only=True)
    if packet["codec"] != expected_codec:
        raise ValueError("lexicon changed")
    model = Policy(Config(**packet["config"]))
    model.load_state_dict(packet["weights"])
    return model.to(device).eval()
