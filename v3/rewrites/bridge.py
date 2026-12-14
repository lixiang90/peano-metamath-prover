"""Propose a smaller equality target by retaining a repeated expression.

Designed on the named illustrations. The route_cut setting is also evaluated
as an additional training-free control on independently generated goals.  A checkpoint
can guide either leg of the bridge.  The two legs share a single budget.
"""

import argparse
from collections import Counter
from pathlib import Path
from time import perf_counter

from v3.generic.study import save
from v3.reuse.assets import checksum, write
from .algebra import combine, expanded, factor, product, quotient, witness
from .cut import solve as construct
from .generate import load, question
from .normalize import flatten
from .terms import Question, SYMBOLS, ends


def repeated(t):
    options = Counter(t[i:j] for i, j in enumerate(ends(t)) if j - i > 1)
    return sorted(
        (s for s in options if options[s] > 1 and s[0] == "+"),
        key=lambda s: (-options[s] * len(s), s),
    )


def collect(t, atom, duplicates=False):
    """Factor a known expression out of an entire sum of products."""
    if len(t) == 1:
        return t
    if t[0] == "+":
        xs = flatten(t, "+")
        terms = [flatten(a, "*") for a in xs]
        if (not duplicates or len(set(xs)) == 1) and all(
            atom in u and len(u) > 1 for u in terms
        ):
            for u in terms:
                u.remove(atom)
            return "*" + atom + combine("+", [combine("*", u) for u in terms])
    i = ends(t)[1]
    return t[0] + collect(t[1:i], atom, duplicates) + collect(t[i:], atom, duplicates)


def substitute_power(poly, atom, symbol):
    """Cover a positive polynomial by large multiples of powers of atom."""
    base = Counter(expanded(atom))
    powers = [base]
    while sum(powers[-1].values()) * sum(base.values()) <= sum(poly.values()):
        powers.append(product(powers[-1], base))
    rest = poly.copy()
    compressed = []
    for k in range(len(powers), 0, -1):
        power = powers[k - 1]
        least = min(power)
        for word in sorted(rest):
            try:
                multiplier = quotient(word, least)
            except ValueError:
                continue
            part = product(power, {multiplier: 1})
            while part <= rest:
                compressed.append(multiplier + symbol * k)
                rest -= part
    if not compressed:
        return None
    compressed.extend(sorted(rest.elements()))
    result = factor(compressed).replace(symbol, atom)
    if Counter(expanded(result)) != poly:
        raise ValueError("wrong auxiliary polynomial")
    return result


def propose(q, duplicates=False):
    for atom in repeated(q.start):
        if q.kind == "equal":
            u = collect(q.target, atom, duplicates)
            if len(u) >= len(q.target):
                continue
        elif q.kind == "divides":
            aux = next(
                (s for s in reversed(SYMBOLS) if s not in q.start + q.target), None
            )
            base = Counter(expanded(atom))
            divisor = Counter(expanded(q.target))
            if not aux or not base <= divisor:
                continue
            w = substitute_power(Counter(witness(q)), atom, aux)
            if not w:
                continue
            rest = divisor - base
            d = "+" + atom + factor(sorted(rest.elements())) if rest else atom
            u = "*" + d + w
        else:
            continue
        if expanded(q.start) != expanded(u):
            raise ValueError("bridge changed polynomial")
        if len(u) <= 95 and u != q.start:
            return atom, u
    return None


def leg(q, method, budget, model):
    if q.done(q.start):
        return dict(path=[], expanded=0, edges=0)
    if not budget:
        return dict(path=None, expanded=0, edges=0)
    if method in {"cut", "stage", "peel", "factor", "left"}:
        return construct(q, budget, 95, method)
    from .predict import solve

    return solve([q], [method], budget, model)[0]["results"][method]


def attempt(q, method, budget, model):
    first, second = method.split("_")
    proposal = propose(q, duplicates=first == "route")
    direct = "peel" if q.kind == "divides" else "cut"
    if not proposal:
        if first == "route":
            direct = "stage" if q.start[0] == "*" else "peel"
        return dict(leg(q, direct, budget, model), bridge=None, choice=direct)
    atom, end = proposal
    if first in ("plan", "route"):
        first = direct
    start = leg(Question("equal", q.start, end), first, budget, model)
    used = start["expanded"]
    result = dict(
        bridge=end,
        atom=atom,
        choice=[first, second],
        expanded=used,
        edges=start["edges"],
        path=None,
        prefix=used,
    )
    if start["path"] is None:
        return result
    if Question("equal", q.start, end).replay(start["path"]) != end:
        raise ValueError("wrong bridge")
    finish = leg(Question(q.kind, end, q.target), second, budget - used, model)
    result.update(
        prefix_steps=len(start["path"]),
        expanded=used + finish["expanded"],
        edges=start["edges"] + finish["edges"],
    )
    if result["expanded"] > budget:
        raise ValueError("bridge overspent")
    if finish["path"] is not None:
        result["path"] = start["path"] + finish["path"]
        q.replay(result["path"])
    return result


def run(a):
    model = None
    if a.weights:
        import torch
        from .network import load_policy
        from .predict import Inference

        torch.set_num_threads(2)
        model = Inference(load_policy(a.weights, a.device), torch.device(a.device))
    data = a.root / "data"
    folder = a.root / "runs" / a.name
    folder.mkdir(parents=True, exist_ok=False)
    rows = load(data, "named", visible=True)
    answers = []
    start = perf_counter()
    for i, row in enumerate(rows):
        q = question(row)
        res = {k: attempt(q, k, a.budget, model) for k in a.methods}
        answers.append(dict(id=q.key(), results=res))
        if propose(q):
            print(
                i,
                propose(q),
                {
                    k: len(r["path"]) if r["path"] is not None else None
                    for k, r in res.items()
                },
                flush=True,
            )
    write(folder / "predictions.jsonl", answers)
    info = dict(
        split="named",
        methods=a.methods,
        limit=95,
        budget=a.budget,
        seconds=perf_counter() - start,
        weights=checksum(a.weights) if a.weights else None,
        public=checksum(data / "named.public.jsonl"),
        predictions=checksum(folder / "predictions.jsonl"),
    )
    save(folder / "plan.json", info)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("name")
    p.add_argument("--weights", type=Path)
    p.add_argument("--device", default="cuda")
    p.add_argument("--methods", nargs="+", default=["plan_cut"])
    p.add_argument("--budget", type=int, default=256)
    run(p.parse_args())
