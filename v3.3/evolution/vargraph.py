"""Post-hoc structural audit of the relation between premises and conclusion.

Sharing a scoped variable is a syntactic edge, not a semantic dependence test.
No part of this diagnostic participates in the sampler or the learner.
"""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from pathlib import Path

from .ledger import checksum, read, write
from .terms import Clause, leaves


def graph(q):
    all_vars = [set(leaves(t)) for t in q.expressions]
    reached = {0}
    variables = all_vars[0].copy()
    for _ in all_vars:
        for i, vs in enumerate(all_vars):
            if vs & variables:
                variables.update(vs)
                reached.add(i)
    return dict(
        connected=len(reached) == len(all_vars),
        repeated=sum(1 for t in Counter(i for e in q.expressions for i in leaves(e)).values() if t > 1),
        linked=len(all_vars[0] & set().union(*all_vars[1:])),
        disconnected=len(all_vars) - len(reached),
    )


def run(a):
    report = read(a.summary)
    if checksum(a.panel / "complete.json") != report["panel"]:
        raise ValueError("different measures")
    hits = {(n, int(s), j) for n, s, j, m in report["wins"][a.solver]}
    plan = read(a.panel / "plan.json")
    by_mode = defaultdict(Counter)
    by_system = defaultdict(lambda: defaultdict(Counter))
    by_population = defaultdict(lambda: defaultdict(Counter))
    for n, config in plan["systems"].items():
        registry = read(a.panel / n / "panel.json")
        for seed in config["seeds"]:
            s = str(seed)
            files = [a.panel / m / n / (s + ".json.gz") for m in ("public", "hidden")]
            for field, path in zip(("public", "hidden"), files, strict=True):
                if checksum(path) != registry["files"][s][field]:
                    raise ValueError("different inputs")
            for j, (raw, entry) in enumerate(
                zip(read(files[0]), read(files[1])["samples"], strict=True)
            ):
                q = Clause.read(raw)
                if q.tag() != entry["meta"]["tag"]:
                    raise ValueError("bad statement")
                src = Clause.read(entry["parent"][0])
                x = graph(src)
                y = graph(q)
                mode = entry["meta"]["mode"]
                ok = (n, seed, j) in hits
                conditional = bool(q.premises)
                counters = dict(
                    n=1,
                    solved=int(ok),
                    closed=int(not conditional),
                    less_linked=int(x["linked"] > y["linked"]),
                    more_linked=int(x["linked"] < y["linked"]),
                    no_repeat=int(not y["repeated"]),
                    repeat_loss=int(x["repeated"] > y["repeated"]),
                    became_disconnected=int(x["connected"] and not y["connected"]),
                    disconnected=int(not y["connected"]),
                    lost_edges=x["linked"] - y["linked"],
                    parent_edges=x["linked"],
                    new_edges=y["linked"],
                    bare=int(isinstance(q.goal, int)),
                )
                label = (
                    "closed" if not conditional else ("connected" if y["connected"] else "disconnected")
                )
                for k in (by_mode[mode], by_system[n][mode], by_population[mode][label]):
                    k.update(counters)
    if sum(x["solved"] for x in by_mode.values()) != report["total"][a.solver]["complete"]:
        raise ValueError("counts disagree")
    return dict(
        by_mode=by_mode,
        by_system=by_system,
        by_population=by_population,
        method=a.solver,
        manifest=checksum(a.summary),
    )


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    for k in ("panel", "summary", "out"):
        p.add_argument(k, type=Path)
    p.add_argument("--solver", default="policywide")
    args = p.parse_args()
    info = run(args)
    write(args.out, info)
    for k, x in info["by_mode"].items():
        print(k, dict(x))
