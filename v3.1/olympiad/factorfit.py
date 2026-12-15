"""Predict one monic factor from the observed part of a binary form."""

import torch
from torch import nn
from torch.nn import functional as F

from .coach import options, fit
from .orbitfit import Residual
from .completion import datasets, MAX_FACTOR, LIMIT, TOTAL


class FactorNet(nn.Module):
    def __init__(self, c):
        super().__init__()
        self.config = c
        n = TOTAL + 2
        self.magnitude = nn.Embedding(514, 16)
        self.register_buffer("moduli", torch.tensor([2, 3, 4, 5, 7, 8, 9, 11]))
        self.features = c.features
        self.network = nn.Sequential(
            nn.Linear(n * 28, c.width),
            *(Residual(c) for _ in range(c.layers)),
            nn.LayerNorm(c.width),
            nn.Linear(c.width, MAX_FACTOR * (2 * LIMIT + 1)),
        )

    def forward(self, x):
        x = x.long()
        mag = self.magnitude(x.abs().clamp(max=513))
        ratios = x[:, :, None].remainder(self.moduli) / self.moduli
        v = x.float()
        f = torch.stack(
            [v.sign(), v / 50, v.abs().log1p() / 4, (v == 0).float()], dim=2
        )
        data = torch.cat([mag, f, ratios], dim=2).flatten(1)
        return self.network(data).view(len(x), MAX_FACTOR, 2 * LIMIT + 1)


class FactorTask:
    model = FactorNet

    @staticmethod
    def data(a):
        return datasets(a.data_seed, a.count, augment=a.augment)

    @staticmethod
    def loss(model, x, y, a):
        z = model(x)
        loss = F.cross_entropy(z.flatten(0, 1), y.long().flatten() + LIMIT)
        exact = (z.argmax(-1) == y + LIMIT).all(1)
        return loss, exact.float().mean()

    @staticmethod
    def evaluate(model, dev, device):
        from .completion import complete

        scores = {}
        for k, batches in dev.items():
            total = right = exact = 0
            loss = 0
            for x, y in batches:
                z = model(torch.tensor(x, device=device)).float().cpu()
                label = torch.tensor(y).long() + LIMIT
                loss += F.cross_entropy(
                    z.flatten(0, 1), label.flatten(), reduction="sum"
                ).item()
                guess = (z.argmax(2) - LIMIT).tolist()
                for row, truth, p in zip(x.tolist(), y.tolist(), guess, strict=True):
                    d, e = row[:2]
                    answer = tuple([1] + p[:d])
                    exact += int(truth[:d] == p[:d])
                    right += int(complete(row[2 : 2 + d + e], answer) is not None)
                total += len(y)
            scores[k] = dict(
                first=right,
                label=exact,
                n=total,
                loss=round(loss / (MAX_FACTOR * total), 7),
            )
        return scores

    @staticmethod
    def criterion(res):
        return res["first"], -res["loss"]


if __name__ == "__main__":
    p = options(__doc__)
    p.set_defaults(
        width=320,
        layers=6,
        batch=512,
        lr=0.00055,
        seed=517301,
        data_seed=517902,
        features="factor",
    )
    p.add_argument("--count", type=int, default=60000)
    p.add_argument("--augment", action="store_true")
    fit(p.parse_args(), FactorTask)
