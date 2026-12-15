"""One shared learned score for a matrix in its own invariant frame."""

import torch
from torch import nn
from torch.nn import functional as F

from .coach import fit, options
from .frames import rays, D
from .lattice import KNOWN, CATALOGUE, SLOTS, datasets
from .orbitfit import Residual


class FrameNet(nn.Module):
    def __init__(self, c):
        super().__init__()
        self.config = c
        self.register_buffer("rays", torch.as_tensor(rays().reshape(len(SLOTS), -1)))
        self.register_buffer("degree", torch.as_tensor(D))
        self.register_buffer("catalogue", torch.tensor(CATALOGUE))
        self.register_buffer("known", torch.tensor([m in KNOWN for m in CATALOGUE]))
        self.scorer = nn.Sequential(
            nn.Linear(16, c.width),
            *(Residual(c) for _ in range(c.layers)),
            nn.LayerNorm(c.width),
            nn.Linear(c.width, 1),
        )

    def forward(self, x):
        highest = ((x != 0) * self.degree).amax(1, keepdim=True)
        f = (x * (self.degree == highest)).double()
        # Large shear matrices produce cancellation in these projections.
        # Accumulate in double before normalizing each set of measurements.
        data = (f @ self.rays).reshape(len(x), len(CATALOGUE), 16)
        data = F.normalize(data, dim=2).float()
        values = self.scorer(data.square()).squeeze(-1)
        return values.masked_fill(~self.known, -1.0e4) if self.training else values

    def target(self, label):
        return (self.catalogue[None] == label[:, None, :4]).all(-1).int().argmax(1)


class FrameTask:
    model = FrameNet

    @staticmethod
    def data(a):
        return datasets(a.data_seed, a.count)

    @staticmethod
    def loss(model, x, y, a):
        label = model.target(y)
        score = model(x)
        return F.cross_entropy(score, label), (score.argmax(1) == label).float().mean()

    @staticmethod
    def evaluate(model, dev, device):
        report = {}
        for name, groups in dev.items():
            loss = correct = top3 = total = 0
            for x, y in groups:
                for i in range(0, len(x), 512):
                    z = model(torch.tensor(x[i : i + 512], device=device)).float()
                    r = model.target(torch.tensor(y[i : i + 512], device=device))
                    total += len(z)
                    loss += F.cross_entropy(z, r, reduction="sum").item()
                    correct += int((z.argmax(1) == r).sum())
                    top3 += int((z.topk(3).indices == r[:, None]).any(1).sum())
            report[name] = dict(
                n=total, first=correct, top3=top3, loss=round(loss / total, 7)
            )
        return report

    @staticmethod
    def criterion(result):
        return result["first"], -result["loss"]


if __name__ == "__main__":
    p = options(__doc__)
    p.set_defaults(
        steps=20000,
        batch=512,
        width=64,
        layers=3,
        lr=0.00055,
        seed=410191,
        data_seed=410201,
        features="frame",
    )
    p.add_argument("--count", type=int, default=600000)
    fit(p.parse_args(), FrameTask)
