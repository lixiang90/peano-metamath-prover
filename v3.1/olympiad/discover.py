"""Ask for an affine reflection of one variable in a polynomial relation.

This is a restricted proposal language. The orientation, the possibility
of jumping, and the induction plan are separate from the center proposal.
"""

import argparse
from pathlib import Path
import heapq
from time import perf_counter

import numpy as np
import torch

from .book import N, ZERO, add, mul
from .coach import restore
from .eliminate import coefficients
from .fit import sha, record
from .ring import numeral
from .symfit import SymNet
from .symmetry import BASIS, MAX, exact, symmetry


def read_relation(formula, variables):
    if formula.op != "=" or len(variables) != 4 or len(set(variables)) != 4:
        raise ValueError("polynomial equation and four symbol slots required")
    left, right = map(coefficients, formula.args)
    names = tuple(v.op for v in variables)
    rows = []
    for m in set(left) | set(right):
        if not set(m).issubset(names):
            raise ValueError("out-of-scope variable")
        c = left.get(m, 0) - right.get(m, 0)
        if c:
            rows.append((c, *(m.count(n) for n in names)))
    return sorted(rows)


def render(coeffs, y, v, w):
    """Reify a sparse nonnegative polynomial as a typed PA term."""
    if len(coeffs) != len(BASIS) or any(
        type(j) is not int or not 0 <= j <= MAX for j in coeffs
    ):
        raise ValueError("coefficient class outside the output grammar")
    terms = []
    for k, powers in zip(coeffs, BASIS):
        if not k:
            continue
        factors = [factor for factor, n in zip((y, v, w), powers) for _ in range(n)]
        if not factors:
            terms.append(numeral(k))
            continue
        t = factors[0]
        for f in factors[1:]:
            t = mul(f, t)
        terms.append(mul(numeral(k), t) if k != 1 else t)
    if not terms:
        return ZERO
    result = terms[0]
    for term in terms[1:]:
        result = add(term, result)
    return result


def ranked(scores, limit):
    values = (-scores).argsort(1, kind="stable")
    costs = -np.take_along_axis(scores, values, axis=1).astype(np.float64)
    start = (0,) * len(values)
    todo, seen = [(0.0, start)], {start}
    for _ in range(limit):
        if not todo:
            break
        cost, choice = heapq.heappop(todo)
        yield tuple(int(values[i, j]) for i, j in enumerate(choice))
        for i, j in enumerate(choice):
            if j == MAX:
                continue
            updated = choice[:i] + (j + 1,) + choice[i + 1 :]
            if updated not in seen:
                seen.add(updated)
                heapq.heappush(todo, (cost + costs[i, j + 1] - costs[i, j], updated))


def hand(limit):
    """Sort by sum(coefficients) then total exponent, independent of the input."""

    def combinations(size, n):
        if n == 0:
            if size == 0:
                yield ()
            return
        for i in range(min(MAX, size) + 1):
            for rest in combinations(size - i, n - 1):
                yield (i, *rest)

    emitted = 0
    for size in range(1, MAX * len(BASIS) + 1):
        for coeffs in sorted(
            combinations(size, len(BASIS)),
            key=lambda p: sum(c * sum(t) for c, t in zip(p, BASIS)),
        ):
            if emitted >= limit:
                return
            emitted += 1
            yield coeffs


def search(rows, mode, model=None, limit=64):
    if not 1 <= limit <= 10000:
        raise ValueError("invalid proposal cap")
    begin = perf_counter()
    if mode == "exact":
        solution = exact(rows)
        candidates = [] if solution is None else [solution]
    elif mode == "hand":
        candidates = hand(limit)
    elif mode == "model":
        with torch.no_grad():
            x = torch.tensor([rows], device=next(model.parameters()).device)
            logits = model(x)[0].float().cpu().numpy()
        candidates = ranked(logits, limit)
    else:
        raise ValueError("unknown method")
    first = None
    guess = None
    count = 0
    for v in candidates:
        count += 1
        if first is None:
            first = v
        if symmetry(rows, v):
            guess = v
            break
    return {
        "first": first,
        "center": guess,
        "tested": count,
        "seconds": round(perf_counter() - begin, 7),
    }


def for_quotient():
    from .descent import statement

    a, b = map(N, ("x0", "x1"))
    v = N("v")
    assumption = statement().args[1].args[1].args[1].args[0]
    if assumption.op != "divides":
        raise ValueError("expected a divisibility predicate")
    m, s = assumption.args
    return read_relation(N("=", s, mul(m, v)), [a, b, v, N("w")])


def propose(rows, checkpoint, limit):
    torch.set_num_threads(2)
    model = restore(SymNet, checkpoint)
    methods = {m: search(rows, m, model, limit) for m in ("model", "hand", "exact")}
    return dict(
        equation=rows,
        checkpoint=sha(checkpoint),
        basis=BASIS,
        limit=limit,
        methods=methods,
    )


def run(out, checkpoint, limit):
    from .descent import generate

    info = propose(for_quotient(), checkpoint, limit)
    chosen = info["methods"]["model"]["center"]
    if chosen is None:
        out.mkdir(parents=True, exist_ok=False)
    else:
        # Only the neural candidate can flow into this particular run.
        summary = generate(out, lambda y, q, r: render(chosen, y, q, r))
        info.update(proof=summary["sha256"], term=summary["center"])
    record(out / "search.json", info)
    print(info)
    return info


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("out", type=Path)
    p.add_argument("checkpoint", type=Path)
    p.add_argument("--limit", type=int, default=64)
    a = p.parse_args()
    run(a.out, a.checkpoint, a.limit)
