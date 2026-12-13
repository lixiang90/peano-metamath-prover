"""One visible subformula, proposed without the generation proof or measured answers."""
import argparse
from pathlib import Path

from metamath_generator.model import Node
from v3.reuse.search import Indexed
from .measure import measure


def propose(index, target):
    """Try a consequent of an implication, then the first compound subformula."""
    env = Indexed(index, target)
    facts = [h.expr.args[0] for h in target.hypotheses]
    goal = target.conclusion.args[0]
    candidates = [f.args[1] for f in facts if f.op == "implies"]
    candidates.extend(n for f in [*facts, goal] for n in f.walk() if n.args)
    for n in candidates:
        if n != goal and n not in facts and env.accepts(n, "wff"):
            return Node("|-", (n,))
    return None


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for field in ("raw", "frozen", "dest"):
        p.add_argument(field, type=Path)
    p.add_argument("--metamath", type=Path, required=True)
    args = p.parse_args()
    measure(args.raw, args.frozen, args.dest, args.metamath, propose)
