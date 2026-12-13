"""Fixed ladders with independently permuted variable names and premise order."""

from dataclasses import dataclass
from itertools import chain, count
from random import Random

from metamath_generator.model import Theorem
from pa_prover_v21.kernel import N, eq, imp
from .divisibility import div, theorem


@dataclass(frozen=True)
class Case:
    family: str
    level: int
    variant: str
    target: Theorem
    seed: int

    def record(self):
        return {"id": self.target.name, "family": self.family, "level": self.level, "variant": self.variant, "seed": self.seed,
                "premises": [str(h.expr.args[0]) for h in self.target.hypotheses],
                "goal": str(self.target.conclusion.args[0])}


def add(x, y):
    return N("+", x, y)


def mul(x, y):
    return N("*", x, y)


class Names:
    def __init__(self, rng):
        names = list(range(256))
        rng.shuffle(names)
        self.names = chain(names, count(256))
        self.types = {}

    def new(self):
        name = f"dpt{next(self.names)}"
        self.types[name] = "var"
        return N(name)


def generate(family, level, variant, seed=20261212, *, recipe=None):
    if level < 1:
        raise ValueError("the ladder needs at least one stage")
    # Distractors cannot rename the existing core; the two Horn rows differ only in premise order.
    rng = Random(f"{seed}/{family}/{level}")
    names = Names(rng)
    new = names.new
    if family == "horn":
        atoms = [eq(new(), N("0")) for _ in range(level+1)]
        edges = [imp(left, right) for left, right in zip(atoms, atoms[1:])]
        premises = [atoms[0], *(edges if variant == "forward" else edges[::-1])]
        goal = atoms[-1]
    elif family == "relay":
        divisor, value = new(), new()
        premises = [div(divisor, value)]
        stages = []
        for _ in range(level):
            leaf, end = new(), new()
            premises += [div(divisor, leaf), div(add(value, leaf), end)]
            stages.append((value, end))
            value = end
        if variant == "branching":
            for start, end in stages:
                for _ in range(2):
                    reachable, dead = new(), new()
                    # An outgoing dead end and a tempting incoming edge with an unavailable summand.
                    premises += [div(divisor, reachable), div(add(start, reachable), new()),
                                 div(new(), dead), div(add(start, dead), end)]
        goal = div(divisor, value)
        rng.shuffle(premises)
    elif family in {"scaled", "regrouped", "hidden_bridge"}:
        d, a, b = new(), new(), new()
        premises = [div(d, add(a, b))]
        divisor, left, right = d, a, b
        factors = [new() for _ in range(level)]
        for k in factors:
            divisor, left, right = mul(k, divisor), mul(k, left), mul(k, right)
        value = add(left, right)
        if family != "scaled":
            tail = new()
            premises.append(div(divisor, tail))
            value = add(left, add(right, tail))
        if family == "hidden_bridge":
            end = new()
            premises.append(div(value, end))
            value = end
        goal = div(divisor, value)
        if variant in {"distractors", "matched"}:
            for _ in range(12):
                x, y, z = new(), new(), new()
                if variant == "matched":
                    # Both leaves occur in relevant premises, but their *pair* has no supporting fact.
                    other = new()
                    premises += [div(d, add(x, other)), div(d, add(other, y)), div(d, add(x, add(y, y)))]
                dl, dr = x, y
                for f in (factors if variant == "matched" else [new()]):
                    dl, dr = mul(f, dl), mul(f, dr)
                shape = add(dl, add(dr, z))
                # Share the goal's divisor or destination, but no proof of the missing other premise.
                premises.extend((div(divisor, z), div(shape, value)))
        rng.shuffle(premises)
    elif family == "composed":
        # The output of one bridge provides the previously unavailable source pair of the next.
        d, a, b = new(), new(), new()
        premises = [div(d, add(a, b))]
        for stage in range(level):
            factors = [new() for _ in range(rng.randint(1, 3))]
            def scaled(t):
                for k in factors:
                    t = mul(k, t)
                return t
            g, tail = scaled(d), new()
            a_next, b_next = new(), new()
            end = new() if stage+1 == level else add(a_next, b_next)
            true_bridge = add(scaled(a), add(scaled(b), tail))
            premises.extend((div(g, tail), div(true_bridge, end)))
            if recipe is not None:
                recipe.append((d, a, b, tuple(factors), tail, end))
            for j in range(6):
                x, y, z = new(), new(), new()
                bridge = add(scaled(x), add(scaled(y), z))
                if j % 2:
                    # A valid upstream construction that ends on a side branch.
                    premises.extend((div(d, add(x, y)), div(g, z), div(bridge, add(new(), new()))))
                else:
                    # A route into the right destination whose source equation has the wrong shape.
                    premises.extend((div(d, add(x, add(y, y))), div(g, z), div(bridge, end)))
            d, a, b = g, a_next, b_next
        goal = div(d, end)
        rng.shuffle(premises)
    else:
        raise ValueError(family)
    name = f"{family}_{level}_{variant}"
    if seed != 20261212:
        name += f"_s{seed}"
    return Case(family, level, variant, theorem(name, premises, goal, names.types), seed)


def panel():
    specs = [("horn", (2, 4, 8, 16), ("forward", "reverse")),
             ("relay", (1, 2, 4, 8), ("plain", "branching")),
             ("scaled", (1, 2, 4, 8), ("plain",)),
             ("regrouped", (1, 2, 4, 8), ("plain",)),
             ("hidden_bridge", (1, 2, 4, 8), ("plain", "distractors"))]
    initial = [generate(f, n, v) for f, levels, variants in specs for n in levels for v in variants]
    matched = [generate("hidden_bridge", n, "matched", seed) for n in (1, 2, 4, 8)
               for seed in (20261212, 31, 73)]
    composed = [generate("composed", n, "mixed", seed) for n in (2, 3, 4, 6, 8) for seed in (107, 211, 307)]
    return initial + matched + composed
