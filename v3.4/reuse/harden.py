"""Post hoc pressure tests for live combinations. Never feeds selection."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from pathlib import Path
from time import perf_counter, process_time
from evolution.known import Inventory
from evolution.ledger import checksum, key, read, stop, write
from evolution.proof import Derivation

from .common import (
    HERE,
    bases,
    cli,
    declare,
    finish,
    load_base,
    parallel,
    pending,
    questions,
    require,
    seal,
)
from .conjectures import restrict
from .diagnostics import Event, ancestor_repeat, classify
from .inside_dev import inventory
from .interior import Live
from .lock import load_lock
from .policy import load
from .stress import history
from .tail import flatten
from .topology import skeleton


def subsets(q):
    return [
        restrict(q, tuple(j for j in range(len(q.premises)) if j != i)) for i in range(len(q.premises))
    ]


def flags_after(ev, test, old_rule, prior_rule):
    stable = test["deep"]
    novel = not ev.prior and test["previous"] is None
    needed = not any(x[0] is not None for x in test["drop"])
    stricter = not any(x[0] is not None for x in test["subset"])
    combined = stable and novel and needed and not ev.cycle
    fresh = combined and old_rule
    return dict(
        no_match=old_rule,
        hard=stable,
        unknown_task=novel,
        needed=needed,
        acyclic=not ev.cycle,
        combined=combined,
        fresh=fresh,
        full=fresh and prior_rule and stricter and not test["cycle"],
        lean=fresh and prior_rule and stricter and not test["cycle"] and not test["lemma_cycle"],
    )


def worker(job):
    a, n, plan = job
    folder = a.out / n
    tic, cpu = perf_counter(), process_time()
    g = load_base(a.root, n)
    for root, field in ((a.observed, "observed"), (a.score, "score")):
        if checksum(root / "complete.json") != plan[field] or require(root, n)["base"] != g.info["sha"]:
            raise ValueError("wrong source")
    if (
        checksum(a.source / n / "questions.json.gz") != plan["questions"][n]
        or checksum(a.training / n / "questions.json.gz") != plan["memory"][n]
    ):
        raise ValueError("mismatched statements")
    known = history(g, a.archive / n, plan["history"][n])
    p = Inventory(g, questions(a.training, n))
    qs = questions(a.source, n)
    cfg = plan["config"]
    old, early, late, _ = inventory(g, a.lock, n, cfg["book"], plan["committed"])
    optional = early + late
    live = Live(g, load(a.lock / "core"), old, optional, {**cfg, **cfg["variants"]["both"]})
    ledger = read(a.observed / n / "ledger.json.gz")
    scores = read(a.score / n / "events.json.gz")
    arities = [len(r.statement.premises) for r in g.blueprints]
    claims = []
    for d in optional:
        code, c = skeleton(arities, d.path)
        claims.append(
            dict(
                historical=known.prior(d.q),
                memory=p.prior(d.q),
                skeleton=key(code),
                topology=c,
                cycle=ancestor_repeat(g, d),
            )
        )
    results = {}
    proofs = {}

    def run(q, mask):
        ans = live.solve(q, mask)
        idx = None
        if ans.path:
            live.checked(q, ans.path)
            flat = flatten(g, live.library, q, ans.path)
            idx = proofs.setdefault((q, flat.path), len(proofs))
        return [idx, ans.expanded, ans.tested, ans.reason]

    panels = {}
    tally = {}
    for part in ("singles", "pairs"):
        counts = Counter()
        by_rule = {}
        for j, (key_, data) in enumerate(scores[part].items()):
            if not j % 16:
                stop(a.out)
            ids = list(map(int, key_.split(",")))
            mask = sum(1 << k for k in ids)
            covered = all(claims[k]["historical"] is None for k in ids)
            unknown = all(claims[k]["memory"] is None for k in ids)
            cycle = any(claims[k]["cycle"] for k in ids)
            flags = defaultdict(list)
            evidence = {}
            for row, deep in data["events"]:
                e = Event(*row)
                i = e.target
                q = qs[i]
                if (p.prior(q) is not None) != e.prior:
                    raise ValueError("inconsistent novelty flag")
                if i not in results:
                    path = ledger["answers"]["both"][i][0]
                    full = flatten(g, live.library, q, path)
                    results[i] = dict(
                        previous=known.prior(q),
                        cycle=ancestor_repeat(g, full),
                        drop=[run(y, live.full) for y in subsets(q)],
                    )
                test = {
                    **results[i],
                    "deep": deep,
                    "subset": [run(y, mask) for y in subsets(q)],
                    "lemma_cycle": cycle,
                }
                vals = flags_after(e, test, covered, unknown)
                counts["cases"] += 1
                evidence[i] = dict(
                    subset=test["subset"], passed=[name for name, ok in vals.items() if ok]
                )
                for name, ok in vals.items():
                    if ok:
                        flags[name].append(e)
                        counts[name + "_cases"] += 1
            grades = {}
            for name, rows in flags.items():
                result = classify(g, qs, rows, cfg["split"])
                if result:
                    grades[name] = result
                    counts.update(name + "_" + m for m in result)
            by_rule[key_] = dict(grades=grades, applications=evidence)
        panels[part] = by_rule
        tally[part] = counts
    write(folder / "proofs.json.gz", [Derivation(q, path).public() for q, path in proofs])
    write(folder / "checks.json.gz", dict(claims=claims, applications=results, **panels))
    note = dict(
        system=n,
        plan=key(plan),
        base=g.info["sha"],
        counts=tally,
        history=len(known.rows),
        proofs=len(proofs),
        cpu=process_time() - cpu,
        seconds=perf_counter() - tic,
    )
    seal(folder, note, ["proofs.json.gz", "checks.json.gz"])
    return (
        n,
        len(proofs),
        tally["singles"]["combined_independent"],
        tally["singles"]["fresh_independent"],
    )


def main():
    p = cli(ArgumentParser(description=__doc__), config=False)
    for d in ("source", "observed", "score", "archive", "training"):
        p.add_argument(d, type=Path)
    p.add_argument("--lock", type=Path, default=HERE / "evidence/successor")
    a = p.parse_args()
    load_lock(a.lock)
    plan = read(a.score / "plan.json")
    if (
        plan["observed"] != checksum(a.observed / "complete.json")
        or plan["lock"] != checksum(a.lock / "lock.json")
        or plan["training"] != checksum(a.training / "complete.json")
    ):
        raise ValueError("wrong run")
    plan.update(
        score=checksum(a.score / "complete.json"),
        history={n: checksum(a.archive / n / "claims.json") for n in a.systems},
        memory={n: checksum(a.training / "public" / n / "questions.json.gz") for n in a.systems},
    )
    a.training = a.training / "public"
    declare(a.out, plan)
    parallel(
        worker,
        [(a, n, plan) for n in a.systems if pending(a.out, n, a.resume)],
        [*bases(a), a.observed, a.score, a.source, a.training, a.lock, a.out, a.archive],
        a.workers,
    )
    finish(a.out, a.systems)
    receipts = [require(a.out, n) for n in a.systems]
    summary = {
        name: sum((Counter(r["counts"][name]) for r in receipts), Counter())
        for name in ("singles", "pairs")
    }
    summary.update(
        history=sum(r["history"] for r in receipts), proofs=sum(r["proofs"] for r in receipts)
    )
    write(a.out / "summary.json", summary)
    for k in ("singles", "pairs"):
        print(k, {field: v for field, v in summary[k].items() if field.endswith("_independent")})
