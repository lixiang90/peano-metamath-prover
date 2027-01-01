"""Evidence criteria shared by development and prospective measurements."""

from collections import Counter
from dataclasses import dataclass

from evolution.match import subsumes


@dataclass(frozen=True)
class Use:
    target: int
    batch: int
    mode: str
    context: tuple
    instance: object = None


def unrelated(g, qs, a, b):
    if a.target == b.target or a.batch == b.batch or a.context == b.context:
        return False
    x, y = qs[a.target], qs[b.target]
    return subsumes(x, y, g.outputs) is None and subsumes(y, x, g.outputs) is None


def best_pair(g, qs, uses):
    """Prefer (but do not require) distinct generators and actual instances."""
    best = None
    for j, b in enumerate(uses):
        for a in uses[:j]:
            if not unrelated(g, qs, a, b):
                continue
            separate = a.mode != b.mode
            different = a.instance != b.instance
            preference = (int(separate) + int(different), int(separate))
            if best is None or preference > best[0]:
                best = (preference, a, b)
            if separate and different:
                return best[1:]
    return best[1:] if best else None


def layout(sampling):
    return [(v["batch"], v["mode"]) for v in sampling for _ in range(v["counts"].get("kept", 0))]


def external(path, index):
    """Coarse context. Erase the particular macro ID and premise numbers."""
    return tuple(-2 if i == index else (-1 if i < 0 else i) for i in path)


def aggregate(g, qs, groups):
    counts = Counter()
    for key, uses in groups.items():
        pair = best_pair(g, qs, uses)
        counts.update(
            involved=1,
            one_or_more=len(uses),
            repeat=int(len(uses) > 1),
            independent=int(pair is not None),
            cross=int(pair is not None and pair[0].mode != pair[1].mode),
            different=int(pair is not None and pair[0].instance != pair[1].instance),
        )
    return counts
