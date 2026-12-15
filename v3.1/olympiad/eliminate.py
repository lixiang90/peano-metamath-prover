"""Find and formally prove auxiliary polynomial linear combinations.

The solver never sees a year or a problem number. It gets a list of
nonnegative polynomial terms plus a target. All neural and symbolic
proposals cross the same integer check and the same PA proof constructor.
"""

import argparse
from fractions import Fraction
import itertools
from pathlib import Path
import time

import numpy as np

from .book import N, ZERO, ONE, mul, add, allof, nat
from .combine import check, ranked
from .theory import library, combine, Theory


def coefficients(term):
    """Read the coefficients without constructing any proof. Fully untrusted."""
    if not term.args:
        return {} if term == ZERO else {(term.op,): 1}
    if term.op == "S":
        data = coefficients(term.args[0])
        data[()] = data.get((), 0) + 1
        return data
    if term.op not in ("+", "*"):
        raise ValueError("unsupported operation")
    a, b = map(coefficients, term.args)
    if term.op == "+":
        for m, v in b.items():
            a[m] = a.get(m, 0) + v
        return a
    result = {}
    for m, v in a.items():
        for n, w in b.items():
            k = tuple(sorted(m + n))
            result[k] = result.get(k, 0) + v * w
    return result


def matrix(terms, goal):
    data = [coefficients(t) for t in (*terms, goal)]
    names = sorted(set().union(*data))
    return np.array([[d.get(k, 0) for k in names] for d in data], dtype=np.int64)


def gaussian(table):
    """An exact, strong hand competitor for this elimination problem.

    If there are free variables, try zeros; no claim of completeness in
    the rank-deficient integer case.
    """
    cols = len(table) - 1
    rows = [[Fraction(int(u)) for u in row] for row in table.T]
    pivots = []
    for c in range(cols):
        i = len(pivots)
        k = next((j for j in range(i, len(rows)) if rows[j][c]), None)
        if k is None:
            continue
        rows[i], rows[k] = rows[k], rows[i]
        coef = rows[i][c]
        rows[i] = [x / coef for x in rows[i]]
        for j, q in enumerate(rows):
            if j != i and q[c]:
                rows[j] = [x - y * q[c] for x, y in zip(q, rows[i])]
        pivots.append(c)
    out = [0] * cols
    for i, c in enumerate(pivots):
        w = rows[i][-1]
        if w.denominator != 1:
            return None
        out[c] = int(w)
    if all(abs(w) <= 10**7 for w in out) and check(table[None], np.array([out]))[0]:
        return tuple(out)
    return None


def by_size(n, max_l1):
    def choices(n, k):
        if n == 1:
            yield (k,)
            if k:
                yield (-k,)
        else:
            for u in range(k + 1):
                for v in [u, -u] if u else [0]:
                    for tail in choices(n - 1, k - u):
                        yield (v, *tail)

    for k in range(max_l1 + 1):
        yield from choices(n, k)


def propose(table, model, limit):
    import torch

    if np.any(table < 0) or np.any(table > 1023) or table.shape[1] == 0:
        return []
    x = torch.tensor(table[None], device=next(model.parameters()).device)
    with torch.no_grad():
        return ranked(model(x).float().cpu()[0].numpy(), limit)


def search(table, method, limit=128, model=None):
    if method == "exact":
        c = gaussian(table)
        return c, 1
    if method == "size":
        candidates = by_size(len(table) - 1, 20)
    elif method == "network":
        candidates = propose(table, model, limit)
    else:
        raise ValueError(method)
    k = 0
    for k, c in enumerate(itertools.islice(candidates, limit), 1):
        if check(table[None], np.array([c]))[0]:
            return c, k
    return None, k


def coprime_claim(n, a, c):
    return allof(n, N("coprime", a, c))


def prove_coprime(book, n, left, right, weights, label="coprime_result"):
    claim = coprime_claim(n, left, right)

    def certify(b, x):
        t = Theory(b)
        d = b.fresh()
        rule = b.ax("df-coprime", dict(a=left, b=right, x0=d))
        body = rule.formula.args[1].args[1]
        h = b.hyp(body.args[0])
        known = [b.and_elim(h, i) for i in (0, 1)]
        one = combine(t, known, weights, ONE)
        result = b.mp(one, b.law("divUnit", d))
        both = b.gen(b.deduct(h.formula, result), d)
        return b.gen(b.at(rule, 1, both), x)

    book.add(label, [n.op], certify, expected=claim)
    return claim


def public_example():
    x = N("x0")

    def affine(a, c):
        return add(mul(nat(a), x), nat(c))

    return x, affine(21, 4), affine(14, 3)


def run(out, checkpoint=None, verbose=False):
    from .fit import load_model, record, sha

    out = Path(out)
    out.mkdir(parents=True, exist_ok=False)
    start = time.perf_counter()
    model = load_model(checkpoint) if checkpoint else None
    n, left, right = public_example()
    book = library(verbose)
    info = dict(
        library_time=time.perf_counter() - start,
        methods={},
        checkpoint=sha(checkpoint) if checkpoint else None,
    )
    table = matrix([left, right], ONE)
    answers = {}
    for method in ("size", "exact", "network"):
        if method == "network" and model is None:
            continue
        s = time.perf_counter()
        w, k = search(table, method, model=model)
        info["methods"][method] = dict(
            weights=w, attempts=k, seconds=time.perf_counter() - s
        )
        if w is not None:
            answers.setdefault(w, []).append(method)
    for i, (w, methods) in enumerate(answers.items()):
        name = "coprime_result_" + str(i)
        claim = prove_coprime(book, n, left, right, w, name)
        info["goal"] = str(claim)
        for method in methods:
            info["methods"][method]["label"] = "o31_" + name
    dest = book.write(out / "proofs.mm")
    info.update(
        sha256=sha(dest), bytes=dest.stat().st_size, total_s=time.perf_counter() - start
    )
    record(out / "generated.json", info)
    print(info)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("out")
    p.add_argument("--checkpoint")
    p.add_argument("--verbose", action="store_true")
    args = p.parse_args()
    run(args.out, args.checkpoint, args.verbose)
