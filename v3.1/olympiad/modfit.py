"""Learn to rank moduli for exact finite obstruction checks."""

import numpy as np
import torch
from torch import nn
from torch.nn import functional as F

from .coach import fit, options
from .network import Attention
from .residues import MODS, datasets


class ModNet(nn.Module):
    """Encode each equation, then aggregate using set attention across equations."""

    def __init__(self, c):
        super().__init__()
        self.config = c
        width = c.width
        if c.features == "raw":
            self.value = nn.Embedding(1024, 32)
            self.encode = nn.Linear(10 * 32, width)
        elif c.features == "small":
            self.value = nn.Embedding(1024, 16)
            self.encode = nn.Linear(10 * 16 + 10 * 12, width)
            self.register_buffer(
                "period", torch.tensor([2, 3, 4, 5, 7, 8, 9, 11, 13, 16, 25, 27])
            )
        else:
            raise ValueError("unknown features")
        self.blocks = nn.Sequential(*(Attention(c) for _ in range(c.layers)))
        self.out = nn.Sequential(
            nn.LayerNorm(width),
            nn.Linear(width, width),
            nn.GELU(),
            nn.Linear(width, 2 * len(MODS)),
        )

    def forward(self, x):
        x = x.long().flatten(2)
        z = self.value(x).flatten(2)
        if self.config.features == "small":
            small = x.unsqueeze(-1).remainder(self.period) / self.period
            z = torch.cat([z, small.flatten(2)], dim=-1)
        code = self.blocks(self.encode(z)).mean(1)
        return self.out(code).chunk(2, -1)


def metrics(order, y):
    hits = np.take_along_axis(y, order, axis=1)
    if not hits.any(1).all():
        raise ValueError("expected a successful finite modulus in the probe")
    pos = hits.argmax(1)
    used = np.arange(len(MODS))[None] <= pos[:, None]
    mods = np.asarray(MODS)
    found = mods[order[np.arange(len(y)), pos]]
    smallest = mods[y.argmax(1)]
    return dict(
        n=len(y),
        first=int(hits[:, 0].sum()),
        top3=int(hits[:, :3].any(1).sum()),
        cheapest=int((found == smallest).sum()),
        calls=int((1 + pos).sum()),
        scanned=int((mods[order] * used).sum()),
        selected=int(found.sum()),
    )


def order_model(model, x, device):
    scores = []
    for i in range(0, len(x), 512):
        logits, aux = model(torch.tensor(x[i : i + 512], device=device))
        scores.append(logits.float().cpu().numpy())
    return (-np.concatenate(scores)).argsort(axis=1, kind="stable")


class ModTask:
    model = ModNet

    @staticmethod
    def data(a):
        return datasets(a.data_seed, a.per_shape)

    @staticmethod
    def loss(model, x, y, a):
        primary, all_outputs = model(x)
        label = y.long().argmax(-1)
        loss = F.cross_entropy(
            primary, label
        ) + 0.6 * F.binary_cross_entropy_with_logits(all_outputs, y.float())
        correct = y.gather(1, primary.argmax(1, keepdim=True))
        return loss, correct.float().mean()

    @staticmethod
    def evaluate(model, dev, device):
        result = {}
        for k, group in dev.items():
            order = np.concatenate([order_model(model, x, device) for x, y in group])
            y = np.concatenate([y for x, y in group])
            result[k] = metrics(order, y)
        return result

    @staticmethod
    def criterion(result):
        return -result["scanned"], result["first"]


def predict(model, system):
    with torch.inference_mode():
        order = order_model(
            model, np.asarray(system)[None], next(model.parameters()).device
        )[0]
        return [MODS[i] for i in order]


if __name__ == "__main__":
    p = options(__doc__)
    p.add_argument("--per-shape", type=int, default=60000)
    p.add_argument("--features", choices=("raw", "small"), default="raw")
    a = p.parse_args()
    fit(a, ModTask)
