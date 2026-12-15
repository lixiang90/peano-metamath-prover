"""Predict a sparse polynomial T as a full vector of monomial coefficients."""

import torch
from torch import nn
from torch.nn import functional as F

from .coach import options, fit
from .network import Attention
from .symmetry import BASIS, MAX, datasets


class SymNet(nn.Module):
    def __init__(self, c):
        super().__init__()
        self.config = c
        self.register_buffer("queries", torch.tensor([[0, 0, *a] for a in BASIS]))
        self.register_buffer("offset", torch.arange(4) * 14)
        self.power = nn.Embedding(4 * 14, 24)
        self.magnitude = nn.Embedding(258, 24)
        self.query_kind = nn.Parameter(0.05 * torch.randn(c.width))
        self.embed = nn.Linear(24 * 5 + 8, c.width)
        self.layers = nn.ModuleList(Attention(c) for _ in range(c.layers))
        self.out = nn.Sequential(nn.LayerNorm(c.width), nn.Linear(c.width, MAX + 1))

    def forward(self, x):
        q = self.queries[None].expand(len(x), -1, -1)
        data = torch.cat([q, x.long()], dim=1)
        valid = torch.cat(
            [
                torch.ones((len(x), len(BASIS)), dtype=torch.bool, device=x.device),
                x[:, :, 0] != 0,
            ],
            dim=1,
        )
        enc = data[:, :, 1:]
        if self.config.features in ("relative", "capped", "scaled"):
            # Locate the leading terms even at degrees never seen in training.
            gap = enc[:, :, 0].amax(1, keepdim=True) - enc[:, :, 0]
            if self.config.features in ("capped", "scaled"):
                # Query tokens have no power in x. Keep the discrete feature
                # vocabulary in range when extrapolating beyond d_train.
                gap = gap.clamp(max=2).masked_fill(data[:, :, 0] == 0, 0)
            enc = torch.cat([gap[:, :, None], enc[:, :, 1:]], dim=-1)
        powers = self.power(enc + self.offset).flatten(2)
        value = data[:, :, 0]
        m = value.float()
        scalar_degree = data[:, :, 1].float() / 4
        if self.config.features == "scaled":
            # Normalize next-to-leading magnitudes by half the degree,
            # while leaving the leading term and every other term alone.
            d = data[:, :, 1].amax(1, keepdim=True).float().clamp(min=1)
            m = torch.where(enc[:, :, 0] == 1, 2 * m / d, m)
            scalar_degree = enc[:, :, 0].float() / 2
        mag = self.magnitude(m.abs().round().long().clamp(max=257))
        f = torch.stack(
            [
                m.sign(),
                m.abs().log1p() / 4,
                m.remainder(2),
                m.remainder(3) / 2,
                m.remainder(5) / 4,
                scalar_degree,
                data[:, :, 2:].sum(-1) / 4,
                (m == 0).float(),
            ],
            dim=2,
        )
        tok = self.embed(torch.cat([powers, mag, f], dim=-1))
        tok = torch.cat(
            [
                tok[:, : len(BASIS)] + self.query_kind.to(tok.dtype),
                tok[:, len(BASIS) :],
            ],
            dim=1,
        )
        for layer in self.layers:
            tok = layer(tok, valid[:, None, None, :])
        return self.out(tok[:, : len(BASIS)])


class SymTask:
    model = SymNet

    @staticmethod
    def data(a):
        train, dev = datasets(a.data_seed, a.per_shape)
        if a.no_quadratics:
            train = [(x, y) for x, y in train if int(x[:, :, 1].max()) > 2]
            dev["base"] = [(x, y) for x, y in dev["base"] if int(x[:, :, 1].max()) > 2]
        return train, dev

    @staticmethod
    def loss(model, x, y, a):
        logits = model(x)
        selected = logits.argmax(-1)
        loss = F.cross_entropy(
            logits.flatten(0, 1), y.long().flatten(), reduction="none"
        ).view_as(y)
        loss = (loss * (1.0 + (y != 0).float())).mean()
        return loss, (selected == y).all(1).float().mean()

    @staticmethod
    def evaluate(model, dev, device):
        scores = {}
        for k, batches in dev.items():
            total = right = matching = 0
            loss = 0.0
            for x, y in batches:
                for i in range(0, len(x), 256):
                    out = (
                        model(torch.tensor(x[i : i + 256], device=device)).float().cpu()
                    )
                    label = torch.tensor(y[i : i + 256]).long()
                    ok = out.argmax(-1) == label
                    total += len(label)
                    right += int(ok.all(1).sum())
                    matching += int(ok.sum())
                    loss += F.cross_entropy(
                        out.flatten(0, 1), label.flatten(), reduction="sum"
                    ).item()
            scores[k] = dict(
                first=right,
                n=total,
                cell=round(matching / total / len(BASIS), 6),
                loss=round(loss / total / len(BASIS), 6),
            )
        return scores

    @staticmethod
    def criterion(res):
        return (res["first"], -res["loss"])


if __name__ == "__main__":
    parser = options(__doc__)
    parser.set_defaults(
        width=192,
        layers=6,
        batch=256,
        steps=20000,
        seed=318501,
        data_seed=318600,
        lr=0.00042,
        features="plain",
    )
    parser.add_argument("--features", choices=["plain", "relative", "capped", "scaled"])
    parser.add_argument("--no-quadratics", action="store_true")
    parser.add_argument("--per-shape", type=int, default=50000)
    fit(parser.parse_args(), SymTask)
