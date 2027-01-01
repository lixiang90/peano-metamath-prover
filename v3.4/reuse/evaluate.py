"""Score paired outcomes and withdraw every successful terminal rule.

This stage alone may compare test answers with the private construction paths.
A separate process rebuilds certificates. No decisions leave this stage.
"""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from pathlib import Path
from time import perf_counter, process_time

from evolution.known import Inventory
from evolution.ledger import checksum, key, read, stop, write
from evolution.proof import Derivation, rules
from evolution.search import Budget
from evolution.slates import holm
from evolution.stats import paired
from evolution.terms import alpha_shape

from .common import (
    HERE,
    bases,
    cli,
    declare,
    finish,
    load_base,
    origins,
    parallel,
    pending,
    questions,
    require,
    seal,
)
from .diagnostics import classify, inspect
from .evidence import layout
from .generate import validate
from .lock import load_lock
from .panel import load_shelves, masked_results
from .scan import decode
from .tail import audit_path, bitset


def labels(g, training, targets, library, book):
    """Blind outcomes already committed. Apply precisely the same exclusions to all arms."""
    present = Inventory(g, [d.q for d in library] + [Derivation.read(r["derivation"]).q for r in book])
    prior = Inventory(g, training)
    shapes = {alpha_shape(q, g.outputs) for q in training}
    return [[present.prior(q), prior.prior(q), alpha_shape(q, g.outputs) not in shapes] for q in targets]


def score(g, qs, witnesses, schedule, stored, cfg, old, extras, picks, indices, book, flags):
    arms = ["base", *cfg["arms"]]
    budget = Budget(**cfg["budget"])
    batches = defaultdict(lambda: defaultdict(Counter))
    per_mode = defaultdict(lambda: defaultdict(Counter))
    totals = defaultdict(Counter)
    prooflib = old + extras
    db = rules(g, prooflib)
    arities = [len(r.statement.premises) for r in g.blueprints]
    events = defaultdict(dict)
    ref = defaultdict(lambda: defaultdict(list))
    masks = {a: bitset(ids) for a, ids in picks.items()}
    extra_idx = len(g.blueprints) + len(old)
    sheet = []
    for i, (q, w, source, record, exclude) in enumerate(
        zip(qs, witnesses, schedule, stored, flags, strict=True)
    ):
        if i % 128 == 0:
            stop()
        batch, mode = source
        direct, prior, new_shape = exclude
        proper = direct is None
        base, complete, _, trials, full = decode(record)
        if base.expanded > budget.expansions or base.tested > budget.tests:
            raise ValueError("excess budget")
        if any(j >= extra_idx for j in base.path):
            raise ValueError("base used optional rule")
        if complete != audit_path(g, db, prooflib, q, base.path):
            raise ValueError("wrong baseline score")
        verified = {}
        for j, t in enumerate(trials):
            if not (0 <= t.idx < len(extras) and 0 < t.cost <= cfg["cap"] and t.depth > 0):
                raise ValueError("invalid intervention cost")
            if t.path:
                if sorted(v for v in t.path if v >= extra_idx) != [extra_idx + t.idx]:
                    raise ValueError("wrong intervention path")
                ok = audit_path(g, db, prooflib, q, t.path)
                if ok != (j in full):
                    raise ValueError("inconsistent expanded usage")
                verified[t.path] = ok
            elif j in full:
                raise ValueError("ghost win")
        output = [0, 0, 0, 0]
        states = [("base", base, None, None, None), *masked_results(base, trials, masks, budget)]
        for j, (name, ans, idx, alone, removed) in enumerate(states):
            if name != arms[j]:
                raise ValueError("different condition order")
            won = bool(ans.path)
            ok = verified[ans.path] if idx is not None else complete
            strict = proper and ok
            helped = idx is not None
            critical = helped and not removed.path
            cited = critical and strict
            if cited:
                if idx not in events[i]:
                    detail = inspect(
                        g,
                        db,
                        old,
                        extras,
                        arities,
                        q,
                        w,
                        source,
                        idx,
                        ans.path,
                        i,
                        prior is not None,
                        new_shape,
                    )
                    events[i][idx] = detail
                use = events[i][idx]
                if use is not None:
                    ref[name][idx].append(use)
                else:
                    cited = False
            counts = dict(
                n=1,
                won=int(won),
                eligible=int(proper),
                clean=int(won and proper),
                strict=int(strict),
                gain=int(helped),
                net_strict=int(helped and strict),
                critical=int(critical),
                evidence=int(cited),
                expanded=ans.expanded,
                tested=ans.tested,
                closed=int(not q.premises),
                closed_strict=int(strict and not q.premises),
                closed_evidence=int(cited and not q.premises),
                novel_eligible=int(proper and prior is None),
                novel_strict=int(strict and prior is None),
                newshape=int(proper and new_shape),
                newshape_strict=int(strict and new_shape),
                withdrawn_tests=removed.tested if removed is not None else 0,
                single_tests=alone.tested if alone is not None else 0,
            )
            totals[name].update(counts)
            batches[batch][name].update(counts)
            per_mode[mode][name].update(counts)
            for m, v in enumerate((won, strict, critical, cited)):
                output[m] |= int(v) << j
        sheet.append(output)
    pairs = {}
    for a in cfg["arms"]:
        groups = {}
        totals[a].update(exposed_rules=len(ref[a]))
        for idx, uses in sorted(ref[a].items()):
            tag = indices[idx]
            grades = classify(g, qs, uses, cfg["split"])
            totals[a].update(grades.keys())
            item = book[tag]
            if "independent" in grades:
                totals[a].update(
                    new_rules=int(item["fresh"]),
                    cut_only=int(not item["requests"]),
                    obstacle_only=int(not item["roots"]),
                    closed_rules=int(not extras[idx].q.premises),
                    overlap_rules=int(bool(item["requests"] and item["roots"])),
                    nontrivial_rules=int(sum(x >= 0 for x in extras[idx].path) >= 3),
                )
            groups[str(tag)] = dict(cases=[x.target for x in uses], pairs=grades)
        pairs[a] = groups
    serial = {
        str(i): {str(indices[j]): v.public() for j, v in kinds.items() if v is not None}
        for i, kinds in events.items()
    }
    result = dict(arms=arms, totals=totals, modes=per_mode, batches=batches)
    details = dict(arms=arms, flags=flags, sheet=sheet, uses=serial, by_rule=pairs)
    return result, details


def provenance(g, qs, hidden, generation):
    if generation.get("unwitnessed"):
        from .scrub import validate_parent

        pairs = read(hidden / "parents.json.gz")
        if len({row[0] for row in pairs}) != len(pairs):
            raise ValueError("a parent was reused")
        return [
            validate_parent(g, q, row, generation["replay_cap"])
            for q, row in zip(qs, pairs, strict=True)
        ]
    return read(hidden / "witnesses.json.gz")


def job(args):
    a, n, plan = args
    tic, cpu = perf_counter(), process_time()
    folder = a.out / n
    cfg = plan["experiment"]
    g = load_base(a.root, n)
    check = require(a.observed, n)
    if (
        check["base"] != g.info["sha"]
        or checksum(a.observed / "complete.json") != plan["run"]
        or validate(a.source, n)["base"] != g.info["sha"]
        or validate(a.training, n, False)["base"] != g.info["sha"]
    ):
        raise ValueError("mismatched inputs")
    qs = questions(a.source / "public", n)
    if (
        checksum(a.source / "public" / n / "questions.json.gz")
        != read(a.observed / "plan.json")["questions"][n]
    ):
        raise ValueError("changed evaluation questions")
    schedule = layout(read(a.source / "hidden" / n / "sampling.json.gz"))
    ws = provenance(g, qs, a.source / "hidden" / n, read(a.source / "plan.json")["config"])
    records = read(a.observed / n / "table.json.gz")
    old, extras, picks, ids = load_shelves(a.lock, n, cfg["arms"])
    book = read(a.lock / "banks" / (n + ".json.gz"))["bank"]
    train = questions(a.training / "public", n)
    flags = labels(g, train, qs, old, book)
    data, details = score(g, qs, ws, schedule, records, cfg, old, extras, picks, ids, book, flags)
    for name, counts in check["scores"].items():
        arm = data["totals"][name]
        if (arm["won"], arm["gain"], arm["tested"], arm["critical"]) != (
            counts["won"],
            counts["gained"],
            counts["tests"],
            counts["withdrawal"],
        ):
            raise ValueError("different counterfactual")
    write(folder / "summary.json.gz", data)
    write(folder / "evidence.json.gz", details)
    result = dict(
        system=n,
        plan=key(plan),
        base=g.info["sha"],
        seconds=perf_counter() - tic,
        cpu=process_time() - cpu,
    )
    seal(folder, result, ["summary.json.gz", "evidence.json.gz"])
    top = data["totals"][cfg["arms"][0]]
    return n, len(qs), top["eligible"], len(details["uses"]), round(result["seconds"], 1)


def summarize(cfg, parts):
    total = defaultdict(Counter)
    modes = defaultdict(lambda: defaultdict(Counter))
    batches = defaultdict(lambda: defaultdict(Counter))
    systems = {}
    for n, p in parts.items():
        systems[n] = p["totals"]
        for name, c in p["totals"].items():
            total[name].update(c)
        for dest, src in [(modes, p["modes"]), (batches, p["batches"])]:
            for k, record in src.items():
                for a, c in record.items():
                    dest[k][a].update(c)
    statistics = {}
    vectors = [batches[k] for k in sorted(batches, key=int)]

    def col(arm, name):
        return [v[arm][name] for v in vectors]

    for compare in cfg["comparisons"]:
        a, b = compare.split("/")
        statistics[compare] = paired(
            col(cfg.get("denominator", "base"), "eligible"),
            col(a, "strict"),
            col(b, "strict"),
            seed=cfg["seed"],
        )
    holm(statistics)
    return dict(overall=total, systems=systems, modes=modes, batches=len(vectors), effects=statistics)


def main():
    p = cli(ArgumentParser(description=__doc__), config=False)
    for k in ("observed", "source", "training"):
        p.add_argument(k, type=Path)
    p.add_argument("--lock", type=Path, default=HERE / "evidence/frozen")
    a = p.parse_args()
    load_lock(a.lock)
    run = read(a.observed / "plan.json")
    if (
        checksum(a.lock / "lock.json") != run["lock"]
        or read(a.source / "plan.json")["config"] != run["generation"]
    ):
        raise ValueError("different protocol")
    plan = dict(
        experiment=run["experiment"],
        run=checksum(a.observed / "complete.json"),
        source=checksum(a.source / "complete.json"),
        training=checksum(a.training / "complete.json"),
        origins=origins(a),
        lock=run["lock"],
    )
    declare(a.out, plan)
    parallel(
        job,
        [(a, n, plan) for n in a.systems if pending(a.out, n, a.resume)],
        [
            *bases(a),
            a.lock,
            a.source,
            a.observed,
            a.training / "plan.json",
            a.training / "public",
            a.out,
        ],
        a.workers,
    )
    finish(a.out, a.systems)
    tab = summarize(plan["experiment"], {n: read(a.out / n / "summary.json.gz") for n in a.systems})
    write(a.out / "totals.json", tab)
    for k, r in tab["overall"].items():
        print(
            k,
            *[
                r[i]
                for i in ("won", "net_strict", "evidence", "independent", "diverse", "strong", "detour")
            ],
        )
