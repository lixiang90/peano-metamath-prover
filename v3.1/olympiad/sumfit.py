"""Variable selection from a set of separable contribution tables."""

import torch
from torch import nn
from torch.nn import functional as F
from .coach import options, fit
from .network import Attention
from .sumdata import WIDTH, datasets


class OrderNet(nn.Module):
    def __init__(self, c):
        super().__init__()
        self.config = c
        n = WIDTH * (5 if c.features == "support" else 2) + 2
        self.net = nn.Sequential(
            nn.Linear(n, c.width),
            nn.GELU(),
            nn.Linear(c.width, c.width),
            *(Attention(c) for _ in range(c.layers)),
            nn.LayerNorm(c.width),
            nn.Linear(c.width, c.width),
            nn.GELU(),
            nn.Linear(c.width, 1),
        )

    def forward(self, x):
        x = x.float()
        t = x[:, :, :1]
        values = x[:, :, 1:]
        ok = values >= 0
        span = values.amax(2, keepdim=True)
        total = span.sum(1, keepdim=True)
        scale = total.clamp_min(1)
        parts = [t / scale, span / scale, values / scale, ok.float()]
        if self.config.features == "support":
            lower = t - values
            upper = total - span - lower
            parts.extend(
                [
                    ((lower >= 0) & (upper >= 0) & ok).float(),
                    lower / scale,
                    upper / scale,
                ]
            )
        features = torch.cat(parts, dim=2)
        return self.net(features).squeeze(-1).float()


class Task:
    model = OrderNet

    @staticmethod
    def data(a):
        return datasets(a.data_seed, a.count)

    @staticmethod
    def loss(model, x, y, a):
        z = model(x)
        c = y.float()
        ratio = c / c.amin(1, keepdim=True)
        weights = F.softmax(-12 * (ratio - 1.0), dim=1)
        loss = (
            F.cross_entropy(z, weights)
            + 0.5 * ((ratio - 1.0) * F.softmax(z, dim=1)).sum(1).mean()
        )
        return loss, (ratio.gather(1, z.argmax(1, keepdim=True)) == 1).float().mean()

    @staticmethod
    def evaluate(model, dev, device):
        out = {}
        for name, groups in dev.items():
            ratios = []
            for x, y in groups:
                z = model(torch.tensor(x, device=device)).float().cpu()
                cost = torch.from_numpy(y).float()
                ratios.append(
                    cost.gather(1, z.argmax(1, keepdim=True)).squeeze(1) / cost.amin(1)
                )
            r = torch.cat(ratios)
            out[name] = dict(
                n=len(r),
                first=int((r == 1).sum()),
                overhead=round((r - 1).mean().item(), 7),
                worst=round(r.max().item(), 5),
            )
        return out

    @staticmethod
    def criterion(res):
        return -res["overhead"], res["first"]


if __name__ == "__main__":
    p = options(__doc__)
    p.set_defaults(width=160, layers=4, batch=512, data_seed=775713, seed=775715)
    p.add_argument("--features", choices=("raw", "support"), default="raw")
    p.add_argument("--count", type=int, default=150000)
    fit(p.parse_args(), Task)
