"""A legal, position-sensitive rewrite policy and a remaining-distance estimate."""

from dataclasses import asdict, dataclass

import torch
from torch import nn

from v3.scale.model import Layer
from .features import COLUMNS, TOKENS
from .terms import KINDS, LAWS

SPEC = {
    "tokens": TOKENS,
    "kinds": KINDS,
    "laws": LAWS,
    "columns": COLUMNS,
    "layout": "preorder-role-span-depth-path-repeat-legal-v1",
}


@dataclass(frozen=True)
class Config:
    width: int = 192
    heads: int = 3
    layers: int = 6
    dropout: float = 0.10
    mlp: int = 3
    positional: bool = False
    children: bool = False


def branches(x):
    """Locate both children using prefix subtree lengths, ignoring separators."""
    marker, spans = x[:, :, 0], x[:, :, 2]
    internal = (marker == TOKENS["+"]) | (marker == TOKENS["*"])
    positions = torch.arange(x.size(1), device=x.device)
    left = torch.where(internal, positions + 1, 0)
    right = torch.where(internal, left + spans.gather(1, left), 0)
    return left, right, internal.unsqueeze(-1)


class Children(nn.Module):
    """An ordered, local message from the two operands to the operator."""

    def __init__(self, width):
        super().__init__()
        self.norm = nn.LayerNorm(width)
        self.mix = nn.Sequential(
            nn.Linear(2 * width, width),
            nn.GELU(approximate="tanh"),
            nn.Linear(width, width, bias=False),
        )
        # Exact functional continuation of a pretrained, sequential policy.
        nn.init.zeros_(self.mix[-1].weight)

    def forward(self, x, links):
        left, right, internal = links
        z = self.norm(x)

        def operand(index):
            return z.gather(1, index.unsqueeze(-1).expand_as(z))

        delta = self.mix(torch.cat((operand(left), operand(right)), -1))
        return x + delta * internal


class Policy(nn.Module):
    def __init__(self, config):
        super().__init__()
        self.config = config
        d = config.width
        self.codes = nn.ModuleList(nn.Embedding(n, d) for n in COLUMNS)
        if config.positional:
            self.place = nn.Embedding(192, d)
        self.blocks = nn.ModuleList(Layer(config) for _ in range(config.layers))
        self.drop = nn.Dropout(config.dropout)
        self.norm = nn.LayerNorm(d)
        self.move = nn.Linear(d, len(LAWS))
        self.value = nn.Sequential(nn.Linear(d, d), nn.GELU(), nn.Linear(d, 1))
        self.register_buffer(
            "powers", 1 << torch.arange(len(LAWS), dtype=torch.int32), persistent=False
        )
        for layer in self.modules():
            if isinstance(layer, nn.Embedding):
                nn.init.normal_(layer.weight, std=0.10)
        if config.children:
            with torch.random.fork_rng(devices=[]):
                self.operands = nn.ModuleList(
                    Children(d) for _ in range((config.layers + 1) // 2)
                )

    def forward(self, x):
        x = x.int()
        mask = (x[:, :, 0] != 0)[:, None, None, :]
        z = self.codes[0](x[:, :, 0])
        for i in range(1, len(COLUMNS)):
            z = z + self.codes[i](x[:, :, i])
        if self.config.positional:
            z = z + self.place.weight[: x.size(1)]
        z = self.drop(z)
        links = branches(x) if self.config.children else None
        for i, block in enumerate(self.blocks):
            if links is not None and i % 2 == 0:
                z = self.operands[i // 2](z, links)
            z = block(z, mask)
        z = self.norm(z)
        logits = self.move(z[:, 1:])
        bitmap = x[:, 1:, 6] + (x[:, 1:, 7] << 8)
        allowed = (bitmap[..., None] & self.powers) != 0
        logits = logits.masked_fill(~allowed, -1e4).flatten(1)
        return logits, self.value(z[:, 0]).flatten()

    def export(self):
        return {
            "spec": SPEC,
            "config": asdict(self.config),
            "weights": self.state_dict(),
        }


def load_policy(path, device):
    raw = torch.load(path, weights_only=True, map_location="cpu")
    if raw["spec"] != SPEC:
        raise ValueError("incompatible rewrite representation")
    net = Policy(Config(**raw["config"]))
    net.load_state_dict(raw["weights"])
    return net.to(device).eval()
