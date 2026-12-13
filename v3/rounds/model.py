"""Shared PA+ encoder, branch classifier, archive pointer and conditional formula decoder."""

import math

import torch
from torch import nn
from torch.nn import functional as F
from torch.nn.utils.rnn import pad_sequence

from metamath_generator.parser import parse
from v3.reuse.assets import SOURCE
from v3.tokenization.pa_symbols import PASymbolTokenizer


WIDTH = 96
SEED = 6137
EPOCHS = 28
ROLES = ("var", "term", "wff", "QUANT", "BINOP", "LOGBINOP", "BINPRED")


class Codec:
    def __init__(self):
        self.tok = PASymbolTokenizer(parse(SOURCE))
        self.ids = self.tok.ids

    def state(self, obs, proposal=""):
        words, roles, types, positions = [self.tok.bos_id], [0], [0], []

        def append(text, part):
            start = len(words)
            for t in text.split():
                words.append(self.ids[t])
                roles.append(part)
                typ = obs["variable_types"].get(t)
                types.append(1 + ROLES.index(typ) if typ else 0)
            positions.append((start, len(words)))
            words.append(self.tok.mem_id)
            roles.append(part)
            types.append(0)

        append(obs["goal"], 1)
        for premise in obs["premises"]:
            append(premise, 2)
        for fact in obs["proved_intermediates"]:
            append(fact, 3)
        if proposal:
            append(proposal, 4)
        for pair in obs["disjoints"]:
            append(" ".join(pair), 5)
        if len(words) > 512:
            raise ValueError("public input exceeds model capacity")
        return torch.tensor([words, roles, types]).T, positions

    def batch(self, entries, device):
        return pad_sequence(entries, batch_first=True, padding_value=0).to(device)

    def target(self, text):
        return torch.tensor([self.tok.bos_id, *(self.ids[t] for t in text.split()), self.tok.eos_id])


class Decisions(nn.Module):
    def __init__(self, size, decoding=False):
        super().__init__()
        self.symbol = nn.Embedding(size, WIDTH)
        self.section = nn.Embedding(6, WIDTH)
        self.types = nn.Embedding(len(ROLES) + 1, WIDTH)
        self.pos = nn.Embedding(512, WIDTH)
        self.encoder = nn.TransformerEncoder(
            nn.TransformerEncoderLayer(WIDTH, 4, 2 * WIDTH, 0.12, "gelu", batch_first=True),
            2,
            enable_nested_tensor=False,
        )
        self.gate = nn.Sequential(nn.Linear(WIDTH, WIDTH), nn.GELU(), nn.Dropout(0.1), nn.Linear(WIDTH, 2))
        self.query = nn.Linear(WIDTH, WIDTH)
        self.key = nn.Linear(WIDTH, WIDTH)
        self.none = nn.Linear(WIDTH, 1)
        if decoding:
            self.attach_decoder(size)

    def attach_decoder(self, size):
        self.span = nn.Linear(WIDTH, 2)
        self.copy = nn.Linear(WIDTH, 2)
        self.decoder = nn.TransformerDecoder(
            nn.TransformerDecoderLayer(WIDTH, 4, WIDTH * 3, 0.1, "gelu", batch_first=True), 2
        )
        self.out = nn.Linear(WIDTH, size)

    def encode(self, batch):
        x, part, typ = batch.unbind(-1)
        mask = batch.eq(0).all(-1)
        y = (
            self.symbol(x)
            + self.section(part)
            + self.types(typ)
            + self.pos(torch.arange(x.size(1), device=x.device))
        )
        return self.encoder(y, src_key_padding_mask=mask), mask

    def retrieve(self, states, candidates):
        q = self.query(states)
        k = self.key(candidates)
        return torch.cat([self.none(states), q @ k.T / math.sqrt(WIDTH)], -1)

    def generate(self, memory, pad, x):
        t = torch.arange(x.size(1), device=x.device)
        u = self.symbol(x) + self.pos(t)
        return self.out(
            self.decoder(u, memory, tgt_mask=t[None, :] > t[:, None], memory_key_padding_mask=pad)
        )


def preference_loss(scores, positive, negative):
    # Allocate probability to the positive set and avoid ignoring other proven successes.
    good = scores.masked_fill(~positive, -1e6).logsumexp(-1)
    denominator = scores.masked_fill(~(positive | negative), -1e6).logsumexp(-1)
    mean_good = (scores * positive).sum(-1) / positive.sum(-1).clamp_min(1)
    return denominator - good + 0.3 * (good - mean_good - positive.sum(-1).clamp_min(1).float().log())


def training_batch(rows, codec, catalog, device):
    by_task = {task: [r for r in rows if r["task"] == task] for task in ("gate", "retrieve")}
    data = {}
    for task, examples in by_task.items():
        states = [codec.state(r["observation"], r.get("proposal", ""))[0] for r in examples]
        weights = torch.tensor([r["metadata"]["weight"] for r in examples], device=device)
        if task == "gate":
            labels = torch.tensor([r["target"]["choose"] for r in examples], device=device)
        else:
            labels = torch.zeros(len(examples), 2, len(catalog) + 1, dtype=torch.bool)
            for i, r in enumerate(examples):
                for j, field in enumerate(("prefer", "over")):
                    labels[i, j, r["target"][field]] = True
            labels = labels.to(device)
        data[task] = (codec.batch(states, device), weights, labels)
    return data


def train(rows, catalog, codec, device, epochs=EPOCHS, *, seed=SEED):
    torch.manual_seed(seed)
    net = Decisions(len(codec.tok)).to(device)
    data = training_batch(rows, codec, catalog, device)
    bank = codec.batch([codec.state(r["statement"])[0] for r in catalog], device)
    opt = torch.optim.AdamW(net.parameters(), lr=0.00085, weight_decay=0.015)
    schedule = torch.optim.lr_scheduler.CosineAnnealingLR(opt, epochs, eta_min=0.0001)
    history = []
    for epoch in range(epochs):
        copies = {t: torch.randperm(len(xs), device=device).split(32) for t, (xs, _, _) in data.items()}
        stats = []
        for i in range(max(map(len, copies.values()))):
            opt.zero_grad(set_to_none=True)
            losses = []
            for task, (xs, w, labels) in data.items():
                idx = copies[task][i % len(copies[task])]
                state = net.encode(xs[idx])[0][:, 0]
                if task == "gate":
                    loss = F.cross_entropy(net.gate(state), labels[idx], reduction="none")
                else:
                    order = torch.randperm(len(bank), device=device)
                    keys = net.encode(bank[order])[0][:, 0]
                    scores = net.retrieve(state, keys)
                    slots = torch.cat([order.new_zeros(1), order + 1])
                    pos, neg = labels[idx][:, :, slots].unbind(1)
                    loss = preference_loss(scores, pos, neg)
                losses.append((loss * w[idx]).sum() / w[idx].sum())
            sum(losses).backward()
            nn.utils.clip_grad_norm_(net.parameters(), 1.0)
            opt.step()
            stats.append(torch.stack(losses).detach())
        schedule.step()
        history.append(torch.stack(stats).mean(0).cpu().tolist())
        if epoch % 7 == 6:
            print("gate and retrieval", epoch + 1, history[-1], flush=True)
    return net, history
