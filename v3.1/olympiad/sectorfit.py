"""Learn which branch to use in a proof of completeness over a box."""

from functools import lru_cache

import torch
from torch import nn
from torch.nn import functional as F

from .coach import options, fit
from .sectordata import data


class SectorNet(nn.Module):
    def __init__(self, c):
        super().__init__()
        self.config = c
        layers = []
        n = 24
        if c.features == "children":
            from .sectors import substitute

            # The change of coordinates is linear in the coefficients.
            rows = torch.eye(12, dtype=torch.int64).tolist()
            matrices = torch.tensor(
                [[substitute(row, k) for k in range(7)] for row in rows]
            )
            self.register_buffer("lifts", matrices.float().reshape(12, 84))
            n = 8 * 26
        for _ in range(c.layers):
            nonlinearity = nn.ReLU() if c.features == "compact" else nn.GELU()
            layers.extend([nn.Linear(n, c.width), nonlinearity, nn.Dropout(c.dropout)])
            n = c.width
        self.net = nn.Sequential(*layers, nn.Linear(n, 3))

    def forward(self, s):
        x = s.float()
        if self.config.features == "children":
            with torch.autocast(x.device.type, enabled=False):
                children = (x @ self.lifts).reshape(len(x), 7, 12)
                values = torch.cat([x[:, None], children], dim=1)
                # Estimate how many bits are needed for a coordinate,
                # including after a change of basis.
                s = values[:, :, 6:].reshape(len(x), 8, 2, 3)
                slopes = s[:, :, :, 1:]
                ratios = s[:, :, :, :1].clamp_min(0) / slopes.clamp_min(1)
                span = torch.where(slopes == 0, 1.0e20, ratios).amin(2)
                span = torch.where(span > 1.0e18, -1.0, torch.log1p(span) / 4)
                sig = values.sign()
                f = torch.cat(
                    [sig, sig * torch.log1p(values.abs()) / 4, span], dim=-1
                ).flatten(1)
        else:
            sig = x.sign()
            f = torch.cat([sig, sig * torch.log1p(x.abs()) / 4], dim=-1)
        return self.net(f).float()


class SectorTask:
    model = SectorNet

    @staticmethod
    def data(a):
        train, dev = data(a.data_seed, a.count, a.horizon, mix=a.mix)
        if a.roll:
            from .rollout import parallel
            import numpy as np

            updated = []
            for x, y in train:
                print("Measuring subtrees for", len(x), "decisions", flush=True)
                costs = parallel(x, a.roll).astype(np.float32)
                print(
                    "Unresolved for every choice:",
                    int((costs.min(1) >= 256).sum()),
                    flush=True,
                )
                updated.append((x, np.concatenate([y, costs], axis=1)))
            train = updated
        return train, dev

    @staticmethod
    def loss(model, x, y, a):
        z = model(x)
        teacher = y[:, :3]
        v, zmin = teacher.min(1)
        guess = y.gather(1, z.argmax(1, keepdim=True)).squeeze(1)
        if a.roll:
            costs = y[:, 3:]
            low = costs.amin(1, keepdim=True)
            # Penalize taking many extra nodes. Actions at a tie share
            # the target distribution. Ignore rows censored for all actions.
            soft = F.softmax(-6.0 * (costs / low - 1.0), dim=1)
            weight = (costs.amax(1) - low[:, 0]).clamp_min(0).log1p() / 3.0
            loss = (
                0.25 * F.cross_entropy(z, zmin)
                + (weight * F.cross_entropy(z, soft, reduction="none")).mean()
            )
        else:
            loss = F.cross_entropy(z, zmin)
        return loss, (guess <= v + 0.001).float().mean()

    @staticmethod
    def evaluate(model, dev, device):
        result = {}
        for k, batches in dev.items():
            x, y = batches[0]
            z = model(torch.tensor(x, device=device)).float().cpu()
            y = torch.from_numpy(y)
            cost = y.gather(1, z.argmax(1, keepdim=True)).squeeze(1)
            best = y.amin(1)
            result[k] = dict(
                n=len(x),
                first=int((cost <= best + 0.001).sum()),
                overhead=round(float((cost / best - 1).mean()), 6),
                choices=torch.bincount(z.argmax(1), minlength=3).tolist(),
            )
        return result

    @staticmethod
    def criterion(res):
        return -res["overhead"], res["first"]


def policy(model):
    @lru_cache(65536)
    @torch.inference_mode()
    def select(s):
        return int(model(torch.tensor([s])).argmax(1).item())

    return select


if __name__ == "__main__":
    p = options(__doc__)
    p.set_defaults(
        features="sign", batch=1024, width=256, layers=5, data_seed=618501, seed=618512
    )
    p.add_argument(
        "--features", choices=("sign", "children", "compact"), default="sign"
    )
    p.add_argument("--mix", action="store_true")
    p.add_argument("--roll", type=int, default=0, choices=range(7))
    p.add_argument("--count", type=int, default=600000)
    p.add_argument("--horizon", type=int, default=5, choices=range(1, 9))
    fit(p.parse_args(), SectorTask)
