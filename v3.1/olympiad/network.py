"""Policy blocks operating on a variable number of assumptions and terms."""

from dataclasses import dataclass
import torch
from torch import nn
from torch.nn import functional as F

from .combine import LIMIT


@dataclass(frozen=True)
class Config:
    width: int = 128
    layers: int = 6
    heads: int = 4
    dropout: float = 0.05
    features: str = "basic"


class Attention(nn.Module):
    def __init__(self, c):
        super().__init__()
        d = c.width
        self.heads = c.heads
        self.qkv = nn.Sequential(nn.LayerNorm(d), nn.Linear(d, d * 3, bias=False))
        self.out = nn.Sequential(nn.Linear(d, d, bias=False), nn.Dropout(c.dropout))
        self.ff = nn.Sequential(
            nn.LayerNorm(d),
            nn.Linear(d, 2 * d),
            nn.GELU(),
            nn.Linear(2 * d, d),
            nn.Dropout(c.dropout),
        )

    def forward(self, x, mask=None):
        b, n, d = x.shape
        q, k, v = (
            self.qkv(x).view(b, n, 3, self.heads, -1).permute(2, 0, 3, 1, 4).unbind()
        )
        y = F.scaled_dot_product_attention(q, k, v, attn_mask=mask)
        x = x + self.out(y.transpose(1, 2).reshape(b, n, d))
        return x + self.ff(x)


class Combine(nn.Module):
    """Alternating attention over premises and over monomials.

    No positional embeddings: column permutations leave the predicted
    weights unchanged. Permuting premises permutes the output positions.
    """

    def __init__(self, config):
        super().__init__()
        c = self.config = config
        d = c.width
        self.bits = nn.Embedding(1024, d)
        self.target = nn.Parameter(torch.randn(d) * 0.1)
        self.features = nn.Linear(8, d, bias=False)
        self.blocks = nn.ModuleList(Attention(c) for _ in range(c.layers))
        self.readout = nn.Sequential(nn.LayerNorm(d), nn.Linear(d, 2 * LIMIT + 1))
        nn.init.normal_(self.bits.weight, std=0.05)

    def forward(self, x):
        b, n, m = x.shape
        f = x.float()
        feat = torch.stack(
            [
                f.log1p() / 4,
                (f != 0).float(),
                (f == 1).float(),
                f / f.amax(1, keepdim=True).clamp(min=1),
                f / f.amax(2, keepdim=True).clamp(min=1),
                f.remainder(2),
                f.remainder(3) / 2,
                f.remainder(5) / 4,
            ],
            dim=-1,
        )
        y = self.features(feat)
        y = y + self.bits(x.long()).to(y.dtype)
        y = torch.cat([y[:, :-1], y[:, -1:] + self.target.to(y.dtype)], 1)
        for i, block in enumerate(self.blocks):
            if i % 2 == 0:
                z = y.transpose(1, 2).reshape(b * m, n, -1)
                y = block(z).view(b, m, n, -1).transpose(1, 2)
            else:
                y = block(y.reshape(b * n, m, -1)).view(b, n, m, -1)
        return self.readout(y[:, :-1].mean(2))
