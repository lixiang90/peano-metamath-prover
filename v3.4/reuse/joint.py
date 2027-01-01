"""Count independent uses and interactions after committing all search logs."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from pathlib import Path
from time import perf_counter, process_time

from evolution.ledger import checksum, key, read, stop, write
from evolution.proof import Derivation, replay, rules
from evolution.search import Answer, Budget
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
from .cuts import tree
from .diagnostics import Event, ancestor_repeat, atom_instance, classify, embeds
from .evaluate import labels, provenance, summarize
from .evidence import layout
from .generate import validate
from .inside_dev import inventory
from .live import alternatives, members, options
from .lock import load_lock
from .tail import flatten


def outside(g, library, path, markers):
    """Expand all but the indicated leaf macros and erase premise and marker identity.

    Keep multiplicity for a repeated use. A dropped parameter of an enclosing
    derivation cannot count as a surviving citation.
    """
    first = len(g.blueprints)
    tags = {i: -2 - k for k, i in enumerate(markers)}
    if not tags or len(tags) != len(markers) or min(tags) < first:
        raise ValueError("empty, repeated or primitive intervention")
    stack = []
    for i in reversed(path):
        if i < 0:
            stack.append((-1,))
        elif i < first:
            kids = [stack.pop() for _ in g.blueprints[i].statement.premises]
            stack.append((i, *(x for t in kids for x in t)))
        else:
            d = library[i - first]
            kids = [stack.pop() for _ in d.q.premises]
            if i in tags:
                if any(t != (-1,) for t in kids):
                    raise ValueError("a supposed finishing action generated another goal")
                stack.append((tags[i],))
            else:
                stack.append(tuple(x for j in d.path for x in ((j,) if j >= 0 else kids[-1 - j])))
    if len(stack) != 1:
        raise ValueError("broken outer proof")
    if not set(tags.values()) <= set(stack[0]):
        return None
    return tuple(max(i, -2) for i in stack[0])


def event(g, db, library, q, answer, ids, source, witness, i, prior, shape):
    context = outside(g, library, answer.path, ids)
    if context is None:
        return None
    types, env, actions, dv = replay(g, db, Derivation(q, answer.path))
    instances = []
    arities = [len(r.statement.premises) for r in g.blueprints]
    overlap = False
    for v in ids:
        d = library[v - len(g.blueprints)]
        used = sorted(
            {atom_instance(q, d, v, (types, env, [(j, gap)], dv)) for j, gap in actions if j == v}
        )
        if not used:
            raise ValueError("missing rule")
        instances.append(used)
        if witness:
            overlap |= embeds(tree(arities, d.path), tree(arities, witness))
    full = flatten(g, library, q, answer.path)
    if any(-1 - k not in full.path for k in range(len(q.premises))):
        raise ValueError("not a strict hit")
    return Event(
        i, *source, context, key(instances), overlap, ancestor_repeat(g, full), prior is not None, shape
    )


def groups(g, qs, items, half):
    detailed = {}
    stats = Counter()
    for ids, rows in sorted(items.items()):
        sets = {}
        stats.update(involved=1, cases=len(rows))
        for name, events in (("all", [e for e, ok in rows]), ("deep", [e for e, ok in rows if ok])):
            grades = classify(g, qs, events, half)
            sets[name] = grades
            prefix = "deep_" if name == "deep" else ""
            stats.update(prefix + k for k in grades)
        detailed[",".join(map(str, ids))] = dict(events=[[e.public(), ok] for e, ok in rows], sets=sets)
    return detailed, stats


def audit(g, qs, ws, flags, schedule, cfg, old, early, later, ledger):
    optional = early + later
    library = old + optional
    db = rules(g, library)
    offset = len(g.blueprints) + len(old)
    masks = options(cfg, len(early), len(optional))
    ans = ledger["answers"]
    by_idx = ledger["alternatives"]
    if set(masks) != set(ans) or any(len(row) != len(qs) for row in ans.values()):
        raise ValueError("incomplete results")
    budgets = {
        name: Budget(**rule.get("budget", cfg["budget"])) for name, rule in cfg["variants"].items()
    }
    deep = Budget(**cfg["stress"])
    batches = defaultdict(lambda: defaultdict(Counter))
    modes = defaultdict(lambda: defaultdict(Counter))
    totals = defaultdict(Counter)
    proofset = {}
    singles, pairs = defaultdict(list), defaultdict(list)
    intervention = Counter()
    details = {}
    strict_masks = []
    arms = list(masks)
    for i, (q, source, witness, flag) in enumerate(zip(qs, schedule, ws, flags, strict=True)):
        if i % 128 == 0:
            stop()
        batch, mode = source
        direct, prior, shape = flag
        proper = direct is None
        verified = {}

        def validate_answer(row, mask, bound):
            a = Answer.read(row)
            if not (0 <= a.expanded <= bound.expansions and 0 <= a.tested <= bound.tests):
                raise ValueError("invalid search cost")
            if any(j >= offset and not mask & (1 << (j - offset)) for j in a.path):
                raise ValueError("withdrawn rule used")
            if not a.path:
                return a, False
            if a.path not in verified:
                replay(g, db, Derivation(q, a.path))
                flat = flatten(g, library, q, a.path)
                replay(g, g.blueprints, flat)
                proofset[i, flat.path] = flat
                verified[a.path] = all(-1 - x in flat.path for x in range(len(q.premises)))
            return a, proper and verified[a.path]

        rows = {k: validate_answer(ans[k][i], m, budgets[k]) for k, m in masks.items()}
        reference, base = rows["prior"]
        chosen, ok = rows["both"]
        strict_masks.append(sum(int(rows[k][1]) << j for j, k in enumerate(arms)))
        for name, (a, strict) in rows.items():
            ids = members(a.path, offset)
            extra = strict and not reference.path
            up = strict and not base
            down = base and not strict
            multi = len(ids) >= 2
            across = multi and min(ids) < len(early) <= max(ids)
            counts = dict(
                n=1,
                eligible=int(proper),
                won=int(bool(a.path)),
                strict=int(strict),
                up=int(up),
                down=int(down),
                net=int(up) - int(down),
                added=int(extra),
                citing=int(strict and bool(ids)),
                joint=int(strict and multi),
                among_gains=int(extra and multi),
                cross_gen=int(extra and across),
                new_strict=int(strict and prior is None),
                new_total=int(proper and prior is None),
                closed=int(proper and not q.premises),
                closed_strict=int(strict and not q.premises),
                tested=a.tested,
                expanded=a.expanded,
            )
            totals[name].update(counts)
            batches[batch][name].update(counts)
            modes[mode][name].update(counts)
        if bool(chosen.path and not reference.path) != (str(i) in by_idx):
            raise ValueError("incorrect restart population")
        if str(i) not in by_idx:
            continue
        raw = by_idx[str(i)]
        ids = members(chosen.path, offset)
        expected = {
            k: validate_answer(raw[k], m, budgets["both"]) for k, m in alternatives(ids, masks["both"])
        }
        if ids:
            expected.update({k: validate_answer(raw[k], 0, deep) for k in ("long", "symbolic")})
        if set(raw) != set(expected):
            raise ValueError("wrong intervention set")
        if not ok:
            continue
        intervention.update(added=1, multiple=int(len(ids) >= 2), no_citation=int(not ids))
        if not ids:
            continue
        resistant = not any(expected[k][0].path for k in ("long", "symbolic"))
        intervention.update(
            resistant=int(resistant),
            long=int(not expected["long"][0].path),
            over_two=int(len(ids) > 2),
            exact_two=int(len(ids) == 2),
        )

        def survived(indices, answer):
            return outside(g, library, answer.path, [offset + j for j in indices]) is not None

        def describe(indices, answer):
            return event(
                g,
                db,
                library,
                q,
                answer,
                [offset + j for j in indices],
                source,
                witness,
                i,
                prior,
                shape,
            )

        credited = []
        needed = [j for j in ids if not expected[f"d{j}"][0].path]
        alone = [j for j in ids if expected[f"s{j}"][0].path]
        for j in needed:
            solo, good = expected[f"s{j}"]
            if not good or not survived([j], chosen) or members(solo.path, offset) != [j]:
                continue
            record = describe([j], solo)
            if record is not None:
                singles[j,].append((record, resistant))
                credited.append(j)
        intervention.update(
            single_question=int(bool(credited)),
            necessary=int(bool(needed)),
            necessary_multiple=int(len(needed) >= 2),
        )
        pair = False
        if len(ids) == 2 and needed == ids and not alone:
            combo, success = expected["bundle"]
            if success and members(combo.path, offset) == ids and survived(ids, chosen):
                record = describe(ids, combo)
                if record is not None:
                    pairs[tuple(ids)].append((record, resistant))
                    pair = True
                    intervention.update(
                        paired=1,
                        paired_deep=int(resistant),
                        paired_closed=int(not q.premises),
                        paired_acyclic=int(not record.cycle),
                        paired_across=int(ids[0] < len(early) <= ids[1]),
                    )
        details[str(i)] = [ids, needed, alone, credited, pair, resistant]
    if len(by_idx) != sum(
        int(bool(y[0] and not x[0])) for x, y in zip(ans["prior"], ans["both"], strict=True)
    ):
        raise ValueError("unrecognized target")
    sg, sc = groups(g, qs, singles, cfg["split"])
    pg, pc = groups(g, qs, pairs, cfg["split"])
    for name, series in (("singles", sg), ("pairs", pg)):
        for label, row in series.items():
            if "independent" in row["sets"]["all"]:
                indices = list(map(int, label.split(",")))
                block = (
                    "first"
                    if max(indices) < len(early)
                    else "second"
                    if min(indices) >= len(early)
                    else "both"
                )
                (sc if name == "singles" else pc)[block] += 1
    timing = defaultdict(Counter)
    seen = set()
    for pos, code, wall, cpu in ledger["timing"]:
        if (pos, code) in seen or min(wall, cpu) < 0:
            raise ValueError("duplicate or impossible timing")
        seen.add((pos, code))
        timing[code].update(wall=wall, cpu=cpu)
    if seen != {(i, name) for i in range(0, len(qs), cfg["block"]) for name in masks}:
        raise ValueError("incomplete timing")
    summary = dict(
        totals=totals,
        batches=batches,
        modes=modes,
        timing=timing,
        intervention=intervention,
        singles=sc,
        pairs=pc,
    )
    evidence = dict(arms=arms, flags=flags, strict=strict_masks, decisions=details, singles=sg, pairs=pg)
    return summary, evidence, [d.public() for d in proofset.values()]


def worker(job):
    a, n, plan = job
    tic, cpu = perf_counter(), process_time()
    folder = a.out / n
    ctrl = require(a.observed, n)
    g = load_base(a.root, n)
    cfg = plan["config"]
    if (
        validate(a.source, n)["base"] != g.info["sha"]
        or ctrl["base"] != g.info["sha"]
        or checksum(a.source / "public" / n / "questions.json.gz") != plan["questions"][n]
    ):
        raise ValueError("wrong stream")
    old, early, later, indices = inventory(g, a.lock, n, cfg["book"], plan["committed"])
    if indices != ctrl["entries"] or len(g.blueprints) + len(old) != ctrl["offset"]:
        raise ValueError("shelf mismatch")
    qs = questions(a.source / "public", n)
    hidden = a.source / "hidden" / n
    ws = provenance(g, qs, hidden, plan["generation"])
    schedule = layout(read(hidden / "sampling.json.gz"))
    k = plan["limit"]
    if a.training:
        if validate(a.training, n, False)["base"] != g.info["sha"]:
            raise ValueError("wrong training data")
        book = read(a.lock / "banks" / (n + ".json.gz"))["bank"]
        flags = labels(g, questions(a.training / "public", n), qs[:k], old + early, book)
    else:
        from .inside_dev import exposure

        require(a.flags, n)
        flags = read(a.flags / n / "events.json.gz")["flags"]
        inv = exposure(g, a.lock, n, old + early)
        if [v[0] for v in flags] != [inv.prior(q) for q in qs[:k]]:
            raise ValueError("inconsistent inclusion labels")
    ledger = read(a.observed / n / "ledger.json.gz")
    data, details, proofs = audit(g, qs[:k], ws[:k], flags, schedule[:k], cfg, old, early, later, ledger)
    files = ["summary.json.gz", "events.json.gz", "proofs.json.gz"]
    for filename, content in zip(files, [data, details, proofs], strict=True):
        write(folder / filename, content)
    info = dict(
        system=n,
        plan=key(plan),
        base=g.info["sha"],
        seconds=perf_counter() - tic,
        cpu=process_time() - cpu,
        proofs=len(proofs),
    )
    seal(folder, info, files)
    return (
        n,
        len(proofs),
        data["totals"]["both"]["net"],
        data["intervention"]["paired"],
        round(info["seconds"], 2),
    )


def merge(cfg, parts):
    table = summarize({**cfg, "denominator": "prior"}, parts)
    for field in ("singles", "pairs", "intervention"):
        table[field] = sum((Counter(each[field]) for each in parts.values()), Counter())
        table["by_" + field] = {n: each[field] for n, each in parts.items()}
    table["time"] = {
        name: sum((Counter(x["timing"][name]) for x in parts.values()), Counter())
        for name in table["overall"]
    }
    return table


def main():
    p = cli(ArgumentParser(description=__doc__), config=False)
    p.add_argument("observed", type=Path)
    p.add_argument("source", type=Path)
    inputs = p.add_mutually_exclusive_group(required=True)
    inputs.add_argument("--training", type=Path)
    inputs.add_argument("--flags", type=Path, help="reuse released training novelty labels only")
    p.add_argument("--lock", type=Path, default=HERE / "evidence/successor")
    a = p.parse_args()
    load_lock(a.lock)
    plan = read(a.observed / "plan.json")
    if (
        plan["lock"] != checksum(a.lock / "lock.json")
        or plan["generation"] != read(a.source / "plan.json")["config"]
    ):
        raise ValueError("protocol changed")
    plan["observed"] = checksum(a.observed / "complete.json")
    plan["inputs"] = checksum(a.source / "complete.json")
    if a.training:
        plan["training"] = checksum(a.training / "complete.json")
    else:
        plan["training"] = read(a.flags / "plan.json")["training"]
        if read(a.flags / "plan.json") != plan:
            raise ValueError("wrong data for novelty flags")
    declare(a.out, plan)
    jobs = [(a, n, plan) for n in a.systems if pending(a.out, n, a.resume)]
    data = [a.training / "public", a.training / "plan.json"] if a.training else [a.flags]
    parallel(worker, jobs, [*bases(a), a.out, a.observed, a.source, a.lock, *data], a.workers)
    finish(a.out, a.systems)
    results = merge(plan["config"], {n: read(a.out / n / "summary.json.gz") for n in a.systems})
    write(a.out / "totals.json", results)
    print("interventions", results["intervention"])
    print("singles", results["singles"])
    print("pairs", results["pairs"])
    for name, counts in results["overall"].items():
        print(
            name,
            *[counts[k] for k in ("eligible", "strict", "up", "down", "added", "joint", "among_gains")],
        )
