"""Evaluate prospective reuse with a fixed first-half register and second-half challenge.

Any one challenge can contribute at most one point per method. Interventions are
resolved before comparing cases. No pair can reuse a generation block, an outer
proof context, or a statement obtained from the other by direct substitution.
"""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from pathlib import Path
from time import perf_counter, process_time

from evolution.known import Inventory
from evolution.ledger import checksum, key, read, stop, write
from evolution.proof import Derivation, rules, replay
from evolution.search import Answer, Budget
from evolution.slates import holm
from evolution.stats import paired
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
    raw,
    require,
    seal,
)
from .diagnostics import ancestor_repeat, classify
from .evidence import layout, unrelated
from .generate import validate
from .joint import event, outside
from .lock import load_lock
from .stress import history
from .tail import flatten
from .transfer import library, reference, requests, predecessor_paths


def verified_controls(cfg, masks, main, i, offset, record):
    observed, stress = record
    expected = defaultdict(set)
    deep = set()
    lookup = {}
    for name, base, j, a, b in requests(cfg, masks, main, i, offset):
        expected[name].add(str(j))
        remove, solo = observed[name][str(j)]
        for mask, row in ((a, remove), (b, solo)):
            if row != lookup.setdefault((mask, "once"), row):
                raise ValueError("contradictory restarts")
        if not remove[0] and offset + j in solo[0]:
            deep.add(base)
    if expected != {k: set(rows) for k, rows in observed.items()} or set(stress) != deep:
        raise ValueError("different restarts or pressure tests")
    for name, answers in stress.items():
        for item, kind in zip(answers, ("deep", "symbolic"), strict=True):
            lookup[masks[name], kind] = item
    return lookup


def cross_half(g, qs, events, split):
    prior = [a for a in events if a.batch < split]
    match = {}
    for b in events:
        if b.batch < split:
            continue
        for a in prior:
            if unrelated(g, qs, a, b):
                match[b.target] = a.target
                break
    return match


def group(g, qs, entries, split):
    credits = defaultdict(set)
    results = {}
    counts = Counter()
    for tag, occurrences in sorted(entries.items()):
        scopes = defaultdict(list)
        for e, stable, cycle in occurrences:
            scopes["raw"].append(e)
            if not e.prior and not e.cycle:
                scopes["clean"].append(e)
                if stable:
                    scopes["hard"].append(e)
                    if not cycle and not e.overlap:
                        scopes["detour"].append(e)
            if stable:
                scopes["deep"].append(e)
        pattern = {}
        for name, examples in scopes.items():
            metrics = classify(g, qs, examples, split)
            matched = cross_half(g, qs, examples, split)
            if bool(matched) != ("replicated" in metrics):
                raise ValueError("inconsistent direction of replication")
            counts.update(
                {
                    name + "_rules": int("independent" in metrics),
                    name + "_recurrent": int(bool(matched)),
                    name + "_origins": 1,
                    name + "_cases": len(examples),
                }
            )
            if name == "raw":
                counts.update(strong=int("strong" in metrics), diverse=int("diverse" in metrics))
            credits[name].update(matched)
            pattern[name] = dict(grades=metrics, matched=matched)
        results[str(tag)] = dict(
            events=[[x.public(), stable, cycle] for x, stable, cycle in occurrences], sets=pattern
        )
    return credits, results, counts


def audit(g, qs, ws, schedule, flags, cfg, old, peers, masks, ids, cut, log):
    totals = defaultdict(Counter)
    modes = defaultdict(lambda: defaultdict(Counter))
    batches = defaultdict(lambda: defaultdict(Counter))
    registry = defaultdict(lambda: defaultdict(list))
    qualified = defaultdict(lambda: defaultdict(list))
    if cfg.get("revised"):
        from .rolemodel import admissible

        past = Inventory(g, raw(g) + [d.q for d in old + peers[:cut]])
    answers = log["answers"]
    arms = list(masks)
    extra = log["interventions"]
    if (
        set(answers) != set(masks)
        or any(len(v) != len(qs) for v in answers.values())
        or any(k != str(int(k)) or not 0 <= int(k) < len(qs) for k in extra)
    ):
        raise ValueError("wrong population")
    bank = old + peers
    db = rules(g, bank)
    offset = len(g.blueprints) + len(old)
    basic = Budget(**cfg["budget"])
    large = Budget(**cfg["stress"])
    proofset = {}
    labels = []
    for i, (q, w, loc, flag) in enumerate(zip(qs, ws, schedule, flags, strict=True)):
        if i % 64 == 0:
            stop()
        batch, mode = loc
        proper = flag[0] is None
        novel = flag[1] is None and flag[2] is None
        seen = {}

        def inspect(item, mask, depth):
            ans = Answer.read(item)
            cap = large if depth else basic
            if not 0 <= ans.expanded <= cap.expansions or not 0 <= ans.tested <= cap.tests:
                raise ValueError("unlicensed time")
            if any(j >= offset and not mask & (1 << (j - offset)) for j in ans.path):
                raise ValueError("use outside the mask")
            if not ans.path:
                return ans, False, False
            if ans.path not in seen:
                replay(g, db, Derivation(q, ans.path))
                d = flatten(g, bank, q, ans.path)
                rec = replay(g, g.blueprints, d)
                proofset[i, d.path] = d
                full = all(-1 - j in d.path for j in range(len(q.premises)))
                seen[ans.path] = proper and full, ancestor_repeat(g, d, rec)
            return ans, *seen[ans.path]

        outcomes = {k: inspect(answers[k][i], m, False) for k, m in masks.items()}
        labels.append(sum(1 << j for j, k in enumerate(arms) if outcomes[k][1]))
        control = extra.get(str(i), [{}, {}])
        asked = verified_controls(cfg, masks, answers, i, offset, control)
        examined = {(mask, m): inspect(v, mask, m != "once") for (mask, m), v in asked.items()}
        for name, mask in masks.items():
            base_name = "prior" if name in ("incumbent", "prior") else reference(cfg, name)
            parent, base, _ = outcomes[base_name]
            actual, strict, loop = outcomes[name]
            lift = strict and not parent.path
            used = False
            resistant = False
            clear = False
            if lift and name in control[0]:
                for s in control[0][name]:
                    j = int(s)
                    if j < cut:
                        raise ValueError("reusing background counted as new")
                    omit = examined[mask ^ (1 << j), "once"][0]
                    solo, ok, _ = examined[masks[base_name] | (1 << j), "once"]
                    v = offset + j
                    if (
                        omit.path
                        or not ok
                        or v not in solo.path
                        or outside(g, bank, actual.path, [v]) is None
                    ):
                        continue
                    ev = event(g, db, bank, q, solo, [v], loc, w, i, None if novel else 1, False)
                    if ev is None:
                        continue
                    stable = not any(
                        examined[masks[base_name], kind][0].path for kind in ("deep", "symbolic")
                    )
                    registry[name][ids[j - cut]].append((ev, stable, loop))
                    if (
                        cfg.get("revised")
                        and novel
                        and not ev.cycle
                        and not loop
                        and all(
                            admissible(g, db, past, q, peers[j], v, path)
                            for path in {solo.path, actual.path}
                        )
                    ):
                        qualified[name][ids[j - cut]].append((ev, stable, loop))
                    used = True
                    clear |= novel and not ev.cycle
                    resistant |= stable and novel and not ev.cycle
            counts = dict(
                n=1,
                eligible=int(proper),
                won=int(bool(actual.path)),
                strict=int(strict),
                up=int(strict and not base),
                down=int(base and not strict),
                net=int(strict) - int(base),
                novel=int(proper and novel),
                fresh_solved=int(novel and strict),
                noncyclic=int(strict and not loop),
                closed=int(strict and not q.premises),
                gain=int(lift),
                credited=int(used),
                clean_use=int(clear),
                hard_use=int(resistant),
                expanded=actual.expanded,
                tested=actual.tested,
            )
            for dest in (totals, batches[batch], modes[mode]):
                dest[name].update(counts)
    groups = {}
    for name in masks:
        credit, details, stats = group(g, qs, registry[name], cfg["split"])
        totals[name].update(stats)
        groups[name] = details
        categories = ["raw", "clean", "hard", "deep", "detour"]
        if cfg.get("revised"):
            valid, subset, counts = group(g, qs, qualified[name], cfg["split"])
            totals[name].update(
                valid_rules=counts["raw_rules"],
                valid_recurrent=counts["raw_recurrent"],
                valid_events=counts["raw_cases"],
                valid_deep=counts["hard_recurrent"],
            )
            for tag, entry in subset.items():
                details[tag]["sets"]["qualified"] = entry["sets"]["raw"]
                details[tag]["qualified"] = [row[0][0] for row in entry["events"]]
            credit["valid"] = valid["raw"]
            categories.append("valid")
        for category in categories:
            for i in credit[category]:
                b, m = schedule[i]
                for dest in (totals, batches[b], modes[m]):
                    dest[name]["echo_" + category] += 1
    timing = defaultdict(Counter)
    seen = set()
    for i, name, wall, cpu in log["timing"]:
        if min(wall, cpu) < 0 or (i, name) in seen:
            raise ValueError("invalid timing")
        timing[name].update(wall=wall, cpu=cpu)
        seen.add((i, name))
    if seen != {(i, name) for i in range(0, len(qs), cfg["block"]) for name in masks}:
        raise ValueError("missing timing")
    return (
        dict(totals=totals, modes=modes, batches=batches, timing=timing),
        dict(arms=arms, strict=labels, flags=flags, groups=groups),
        [d.public() for d in proofset.values()],
    )


def merge(cfg, parts):
    from .evaluate import summarize

    table = summarize({**cfg, "comparisons": []}, parts)
    batches = defaultdict(lambda: defaultdict(Counter))
    times = defaultdict(Counter)
    for n, data in parts.items():
        for k, info in data["batches"].items():
            for tag, m in info.items():
                batches[int(k)][tag].update(m)
        for tag, perf in data["timing"].items():
            times[tag].update(perf)
    tests = {}
    for unit, field in (
        ("comparisons", "strict"),
        ("replication", "echo_raw"),
        ("hardness", "echo_hard"),
        ("qualification", "echo_valid"),
    ):
        indices = sorted(k for k in batches if unit == "comparisons" or k >= cfg["split"])
        if not indices:
            continue

        def vec(tag, col):
            return [batches[k][tag][col] for k in indices]

        for cmp in cfg.get(unit, []):
            x, y = cmp.split("/")
            tests[field + "_" + cmp] = paired(
                vec("prior", "eligible"), vec(x, field), vec(y, field), seed=cfg["seed"]
            )
    holm(tests)
    table.update(effects=tests, timing=times)
    return table


def worker(job):
    a, n, plan = job
    folder = a.out / n
    tic, cpu = perf_counter(), process_time()
    g = load_base(a.root, n)
    cfg = plan["config"]
    note = require(a.observed, n)
    if (
        note["base"] != g.info["sha"]
        or validate(a.source, n)["base"] != g.info["sha"]
        or checksum(a.source / "public" / n / "questions.json.gz") != plan["questions"][n]
    ):
        raise ValueError("mixed evaluation data")
    old, peers, masks, ids, cut = library(a.lock, n, cfg)
    if key([masks, ids, cut]) != plan["mapping"][n] or note["offset"] != len(g.blueprints) + len(old):
        raise ValueError("unexpected mapping")
    qs = questions(a.source / "public", n)[: plan["limit"]]
    ws = read(a.source / "hidden" / n / "witnesses.json.gz")[: len(qs)]
    schedule = layout(read(a.source / "hidden" / n / "sampling.json.gz"))[: len(qs)]
    gen = plan["generation"]
    for batch, mode in schedule:
        if mode not in gen["modes" if batch < cfg["split"] else "transfer"]:
            raise ValueError("unlicensed mechanism")
    rows = read(a.lock / "banks" / (n + ".json.gz"))["bank"]
    allclaims = [d.q for d in old + peers[:cut]] + [Derivation.read(x["derivation"]).q for x in rows]
    inv = Inventory(g, allclaims)
    if a.flags:
        require(a.flags, n)
        flags = read(a.flags / n / "events.json.gz")["flags"]
        if [record[0] for record in flags] != [inv.prior(q) for q in qs]:
            raise ValueError("eligibility changed")
    else:
        if checksum(a.training / n / "questions.json.gz") != plan["memory"][n]:
            raise ValueError("changed training history")
        archive = history(g, a.archive / n, plan["archive"][n])
        memory = Inventory(g, questions(a.training, n))
        flags = []
        for i, q in enumerate(qs):
            if i % 128 == 0:
                stop()
            flags.append([inv.prior(q), archive.prior(q), memory.prior(q)])
    logs = read(a.observed / n / "ledger.json.gz")
    result, details, proofs = audit(g, qs, ws, schedule, flags, cfg, old, peers, masks, ids, cut, logs)
    names = ["summary.json.gz", "events.json.gz", "proofs.json.gz"]
    for name, obj in zip(names, (result, details, proofs), strict=True):
        write(folder / name, obj)
    receipt = dict(
        system=n,
        base=g.info["sha"],
        plan=key(plan),
        proofs=len(proofs),
        cpu=process_time() - cpu,
        seconds=perf_counter() - tic,
    )
    seal(folder, receipt, names)
    main = result["totals"]["reuse"]
    return (
        n,
        len(proofs),
        main["net"],
        main["echo_raw"],
        main["hard_recurrent"],
        round(receipt["seconds"], 1),
    )


def main():
    p = cli(ArgumentParser(description=__doc__), config=False)
    p.add_argument("observed", type=Path)
    p.add_argument("source", type=Path)
    p.add_argument("--training", type=Path, help="public questions used to train the action encoder")
    p.add_argument("--archive", type=Path)
    p.add_argument("--flags", type=Path, help="reuse released training-exposure labels")
    p.add_argument("--lock", type=Path, default=HERE / "evidence/future")
    p.add_argument("--reserve", type=Path, help="separate preregistered delayed-access study")
    a = p.parse_args()
    spec = load_lock(a.lock)
    plan = read(a.observed / "plan.json")
    expected = spec["experiment"]
    if "reserve" in plan:
        if not a.reserve or checksum(a.reserve) != plan["reserve"]:
            raise ValueError("missing delayed-access registration")
        expected = read(a.reserve)
        if (
            not expected.get("deferred")
            or expected["bank"] != plan["lock"]
            or expected["generation"] != plan["generation"]
        ):
            raise ValueError("mismatched protected shelf")
    elif a.reserve:
        raise ValueError("not a delayed-access study")
    if (
        plan["lock"] != checksum(a.lock / "lock.json")
        or plan["config"] != expected
        or plan["generation"] != read(a.source / "plan.json")["config"]
    ):
        raise ValueError("unexpected experiment")
    plan.update(
        memory=spec["inputs"]["memory"],
        archive=spec["inputs"]["history"],
        observed=checksum(a.observed / "complete.json"),
        source=checksum(a.source / "complete.json"),
    )
    if a.flags:
        if plan != read(a.flags / "plan.json") or a.training or a.archive:
            raise ValueError("non-matching flags")
        paths = [a.flags]
    else:
        if not a.training or not a.archive:
            raise ValueError("missing label data")
        paths = [a.training, a.archive]
    paths.extend(predecessor_paths(a.lock, expected))
    declare(a.out, plan)
    jobs = [(a, n, plan) for n in a.systems if pending(a.out, n, a.resume)]
    parallel(worker, jobs, [*bases(a), *paths, a.out, a.observed, a.source, a.lock], a.workers)
    finish(a.out, a.systems)
    table = merge(plan["config"], {n: read(a.out / n / "summary.json.gz") for n in a.systems})
    write(a.out / "totals.json", table)
    for tag, result in table["overall"].items():
        print(
            tag,
            *[
                result[k]
                for k in (
                    "eligible",
                    "strict",
                    "net",
                    "credited",
                    "raw_rules",
                    "raw_recurrent",
                    "echo_raw",
                    "clean_rules",
                    "hard_rules",
                    "echo_hard",
                )
            ],
        )
