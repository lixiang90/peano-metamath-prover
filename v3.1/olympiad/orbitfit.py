"""Learn integral affine symmetries from expanded coefficients alone."""

import numpy as np
import torch
from torch import nn
from torch.nn import functional as F
from .coach import fit, options
from .lattice import SLOTS, CATALOGUE, LIMIT, datasets


class Residual(nn.Module):
    def __init__(self, c):
        super().__init__()
        self.fn = nn.Sequential(
            nn.LayerNorm(c.width),
            nn.Linear(c.width, 2 * c.width),
            nn.GELU(),
            nn.Linear(2 * c.width, c.width),
            nn.Dropout(c.dropout),
        )

    def forward(self, x):
        return x + self.fn(x)


class OrbitNet(nn.Module):
    def __init__(self, c):
        super().__init__()
        self.config = c
        deg = torch.tensor([sum(w) for w in SLOTS])
        self.register_buffer("degree", deg)
        self.register_buffer("hist", F.one_hot(deg, num_classes=7).float())
        self.core = nn.Sequential(
            nn.Linear(len(SLOTS) * 8, c.width),
            *(Residual(c) for _ in range(c.layers)),
            nn.LayerNorm(c.width),
            nn.Linear(c.width, 6 * (2 * LIMIT + 1)),
        )

    def forward(self, values):
        x = values.float()
        mag = x.abs()
        with torch.autocast(device_type=x.device.type, enabled=False):
            norm = (x.square() @ self.hist).sqrt().clamp(min=1)
            local = norm[:, self.degree]
            scale = mag.amax(1, keepdim=True).clamp(min=1)
            inside = (norm.log1p())[:, self.degree]
            f = torch.stack(
                [
                    x.sign(),
                    mag.log1p() / 20,
                    x / local,
                    inside / 20,
                    x / scale,
                    (mag.log1p() - inside) / 5,
                    (x == 0).float(),
                    x.sign() * (mag / local).sqrt(),
                ],
                dim=2,
            )
        return self.core(f.flatten(1)).reshape(-1, 6, 2 * LIMIT + 1)


def order_matrices(logits):
    """Logit sums order matrices and centres, no test of invariance here."""
    supported = torch.tensor(CATALOGUE, device=logits.device) + LIMIT
    x = logits.transpose(0, 1)
    m = sum(p[:, i] for p, i in zip(x[:4], supported.T, strict=True))
    u, v = x[4], x[5]
    return m, u, v


def decode(logits, limit=128):
    m, u, v = (p[0].detach().cpu().numpy() for p in order_matrices(logits[None]))
    priority = m[:, None, None] + u[None, :, None] + v[None, None, :]
    indices = (-priority.ravel()).argsort(kind="stable")[:limit]
    for idx in indices:
        i, j, k = np.unravel_index(idx, priority.shape)
        yield CATALOGUE[i], int(j) - LIMIT, int(k) - LIMIT


class OrbitTask:
    model = OrbitNet

    @staticmethod
    def data(a):
        return datasets(a.data_seed, a.count)

    @staticmethod
    def loss(model, x, y, a):
        z = model(x)
        loss = F.cross_entropy(z.flatten(0, 1), y.long().flatten() + LIMIT)
        hit = (z.argmax(-1) == y + LIMIT).all(1)
        return loss, hit.float().mean()

    @staticmethod
    def evaluate(model, dev, device):
        report = {}
        matrices = torch.tensor(CATALOGUE, device=device)
        for k, batches in dev.items():
            acc = total = rot = centre = rank16 = 0
            loss = 0.0
            for x, y in batches:
                for i in range(0, len(x), 512):
                    inp = torch.tensor(x[i : i + 512], device=device)
                    answer = torch.tensor(y[i : i + 512], device=device).long()
                    s = model(inp).float()
                    mat, u, v = order_matrices(s)
                    m = mat.argmax(1)
                    right = (matrices[m] == answer[:, :4]).all(-1)
                    shifted = (s[:, 4:].argmax(-1) == answer[:, 4:] + LIMIT).all(-1)
                    target = (
                        (matrices[None] == answer[:, None, :4]).all(-1).int().argmax(1)
                    )
                    rot += int(right.sum())
                    centre += int(shifted.sum())
                    acc += int((right & shifted).sum())
                    total += len(answer)
                    loss += F.cross_entropy(
                        s.flatten(0, 1), answer.flatten() + LIMIT, reduction="sum"
                    ).item()
                    # Count the number of better-scoring triples exactly, including
                    # the same stable tie convention as decode.
                    joint = (
                        mat[:, :, None, None]
                        + u[:, None, :, None]
                        + v[:, None, None, :]
                    ).flatten(1)
                    idx = (
                        (target * 17 + answer[:, 4] + LIMIT) * 17 + answer[:, 5] + LIMIT
                    )
                    top = joint.gather(1, idx[:, None])
                    earlier = (
                        torch.arange(joint.shape[1], device=device)[None] < idx[:, None]
                    )
                    rank = ((joint > top) | ((joint == top) & earlier)).sum(1)
                    rank16 += int((rank < 16).sum())
            report[k] = dict(
                n=total,
                first=acc,
                matrix=rot,
                centre=centre,
                top16=rank16,
                loss=round(loss / (total * 6), 7),
            )
        return report

    @staticmethod
    def criterion(result):
        return result["first"], result["top16"], -result["loss"]


if __name__ == "__main__":
    p = options(__doc__)
    p.set_defaults(
        steps=20000,
        batch=512,
        width=256,
        layers=5,
        lr=0.0006,
        seed=410191,
        data_seed=410201,
        features="coeffs",
    )
    p.add_argument("--count", type=int, default=600000)
    a = p.parse_args()
    fit(a, OrbitTask)
