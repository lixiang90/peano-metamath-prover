"""Compare proof diversity at exactly matched numbers of non-premise rule applications."""

from collections import Counter
from pa_prover_v21.kernel import N
from v3.boundary.equations import instantiate
from v3.depth.divisibility import theorem
from v3.depth.library import RULES
from v3.depth.panel import generate
from v3.depth.search import Step, ordered_proof
from v3.depth.wall import generating_proof
from .grow import Generator, Reject
from .metrics import describe, problem_key, profile


def strip_and_rename(name, root):
    """Prune all unreferenced distractors and map each remaining leaf to a public variable."""
    order = ordered_proof(root)
    premises = [p.goal for p in order if p.rule == "hyp"]
    names = sorted({t.op for p in order for t in p.goal.walk() if not t.args})
    mapping = {old: N(f"sv{i}") for i, old in enumerate(names)}
    symbols = dict.fromkeys((v.op for v in mapping.values()), "var")
    converted = {}
    for p in order:
        args = ((premises.index(p.goal),) if p.rule == "hyp"
                else tuple(instantiate(v, mapping) for v in p.args))
        converted[p] = Step(instantiate(p.goal, mapping), p.rule, args, tuple(converted[q] for q in p.parents))
    target = theorem(name, [instantiate(g, mapping) for g in premises], converted[root].goal, symbols)
    return target, converted[root]


def comparison(catalog, submit, per_length=96):
    results = {}
    for mode in ("template", "five_rules", "full"):
        generator = Generator({name: catalog[name] for name in RULES} if mode == "five_rules" else catalog)
        counts, rows = Counter(), []
        for i in range(50000):
            if mode == "template":
                recipe = []
                t = generate("composed", 1, "mixed", 600000+i, recipe=recipe).target
                root = generating_proof(t, recipe)
            else:
                size = min((5, 7, 9), key=lambda n: counts[n])
                try:
                    _, root = generator.draw(6703, i, steps=size)
                except Reject:
                    continue
            row = profile(root)
            size = row["uses"]
            if size not in (5, 7, 9) or counts[size] >= per_length:
                continue
            target, root = strip_and_rename(f"control_{mode}_{i}", root)
            submit(target, root)
            rows.append(dict(row, problem=problem_key(target, catalog)))
            counts[size] += 1
            if len(rows) == 3*per_length:
                break
        if len(rows) != 3*per_length:
            raise ValueError("not enough matched control proofs")
        results[mode] = dict(describe(rows), by_length=dict(counts))
    return results
