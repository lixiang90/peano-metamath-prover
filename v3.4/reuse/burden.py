"""Counterevidence for recurring uses. This is never a source for training.

For each multi-use entry and for every event belonging to it, revisit the
immediate parents. For those surviving both deep baselines, also check against
the earlier candidate banks, the installed library, and deletion of every
individual premise. All counts are conditional on prior selection.
"""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
from time import process_time, perf_counter

from evolution.known import Inventory
from evolution.ledger import checksum, key, read, write, stop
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
    raw,
    require,
    seal,
)
from .conjectures import restrict
from .cuts import tree
from .diagnostics import Event
from .evidence import unrelated
from .generate import validate
from .interior import Live
from .lock import load_lock
from .policy import load
from .tail import bitset, flatten
from .transfer import library, reference


def external_core(arities, program):
    """Erase unary actions. Keep branching actions, argument order and hole labels."""

    def visit(node):
        i, kids = node
        if i < 0:
            return i
        if len(kids) == 1:
            return visit(kids[0])
        return (i, tuple(visit(t) for t in kids))

    def hosts(x):
        if isinstance(x, int):
            return set()
        i, children = x
        out = {i} if -2 in children else set()
        for t in children:
            out.update(hosts(t))
        return out

    core = visit(tree(arities, program))
    return core, hosts(core)


def pairs(g, qs, rows, split, arities):
    """All simultaneous criteria use a single pair in the same selected library."""
    found = {}
    for left, right in combinations(rows, 2):
        a, b = left[0], right[0]
        if not unrelated(g, qs, a, b):
            continue
        ids = [a.target, b.target]
        if a.batch > b.batch:
            ids.reverse()
        recurrent = (a.batch < split) != (b.batch < split)
        for tier in (
            "original",
            "parents",
            "hard",
            "archive",
            "incumbent",
            "inherited",
            "essential",
            "detour",
        ):
            if left[1].get(tier) and right[1].get(tier):
                found.setdefault(tier, ids)
                if recurrent:
                    found.setdefault(tier + "_cross", ids)
        if (
            left[1].get("essential")
            and right[1].get("essential")
            and recurrent
            and a.instance != b.instance
        ):
            x, h = external_core(arities, a.context)
            y, k = external_core(arities, b.context)
            if x != y and h and k:
                found.setdefault("branch", ids)
                if not h & k:
                    found.setdefault("host", ids)
                if left[1]["detour"] and right[1]["detour"]:
                    found.setdefault("alternative", ids)
    return found


def archive(a, n, g):
    candidates = set(raw(g))
    for name in a.books:
        db = read(a.evidence / name / "banks" / (n + ".json.gz"))
        candidates.update(Derivation.read(d).q for d in db["prior"] + db.get("installed", []))
        candidates.update(Derivation.read(r["derivation"]).q for r in db["bank"])
    for folder in a.probes:
        candidates.update(questions(folder / "public", n))
    return Inventory(g, sorted(candidates, key=lambda q: q.exact()))


def selected(groups):
    return [
        (arm, int(idx), package)
        for arm, entries in groups.items()
        for idx, package in entries.items()
        if "independent" in package["sets"]["raw"]["grades"]
    ]


def countercheck(g, qs, active, bank, peers, masks, ids, cut, parents, archive_, cfg, groups):
    prior = active.offset
    arities = [len(q.premises) for q in raw(g)]
    items = selected(groups)
    parent_map = {i: j + len(peers) for j, i in enumerate(parents)}
    local = {i: j + cut for j, i in enumerate(ids)}
    fees = Counter()
    proofs = {}
    cache = {}
    predictions = []

    def query(q, mask, kind="once"):
        k = q, mask, kind
        if k in cache:
            return cache[k]
        use = (
            cfg
            if kind == "once"
            else {
                **cfg,
                "budget": cfg["stress"],
                "guide": "none" if kind == "symbolic" else cfg["guide"],
            }
        )
        active.settings(use)
        answer = active.solve(q, mask)
        id_ = None
        if answer.path:
            active.checked(q, answer.path)
            if any(v >= prior and not ((1 << (v - prior)) & mask) for v in answer.path):
                raise ValueError("unexpected active rule")
            flat = flatten(g, active.library, q, answer.path)
            id_ = proofs.setdefault(flat, len(proofs))
        fees.update(trials=1, success=int(id_ is not None), states=answer.expanded, tests=answer.tested)
        record = len(predictions)
        cache[k] = record
        predictions.append([q.tag(), mask, kind, id_, answer.public()])
        return record

    def failed(labels):
        return not any(predictions[x][3] is not None for x in labels)

    def tests(q, mask):
        return [query(q, mask, op) for op in ("once", "deep", "symbolic")]

    aggregate = defaultdict(Counter)
    overall = defaultdict(set)
    results = defaultdict(dict)
    novel = {}
    for seq, (arm, index, package) in enumerate(items):
        if seq % 16 == 0:
            stop()
        entry = bank[index]
        j = local[index]
        base = masks[reference(cfg, arm)]
        parents_here = [parent_map[v] for v in entry.get("parents", [])]
        original = base | bitset(parents_here)
        solo = base | (1 << j)
        full = masks[arm]
        records = []
        logs = {}
        for data, stable, cycle in package["events"]:
            ev = Event(*data)
            i = ev.target
            q = qs[i]
            check = bool(stable and not ev.prior and not ev.cycle)
            info = {}
            levels = dict(original=True, hard=check)
            if parents_here:
                info["immediate"] = query(q, original)
                levels["parents"] = failed([info["immediate"]])
            if check:
                if i not in novel:
                    novel[i] = archive_.prior(q)
                info["past"] = novel[i]
                levels["archive"] = not cycle and novel[i] is None
                info["incumbent"] = tests(q, masks["incumbent"])
                levels["incumbent"] = levels["archive"] and failed(info["incumbent"])
                if parents_here:
                    info["ancestors"] = tests(q, original)
                    info["together"] = tests(q, masks["incumbent"] | original)
                levels["inherited"] = levels["incumbent"] and failed(
                    info.get("ancestors", []) + info.get("together", [])
                )
                dropped = []
                for k in range(len(q.premises)):
                    y = restrict(q, [t for t in range(len(q.premises)) if t != k])
                    dropped.extend((query(y, 0), query(y, full), query(y, solo), query(y, solo, "deep")))
                info["removed"] = dropped
                levels["essential"] = levels["inherited"] and failed(dropped)
                levels["detour"] = levels["essential"] and not ev.overlap
            records.append((ev, levels))
            logs[str(i)] = dict(levels=levels, checks=info)
        grades = pairs(g, qs, records, cfg["split"], arities)
        if "original" not in grades or ("hard" in grades) != (
            "independent" in package["sets"].get("hard", {}).get("grades", {})
        ):
            raise ValueError("independent pair mismatch")
        aggregate[arm].update(grades.keys())
        for k in grades:
            overall[k].add(index)
        results[arm][str(index)] = dict(grades=grades, events=logs)
    return (
        dict(cost=fees, arms=aggregate, unique={k: len(v) for k, v in overall.items()}),
        dict(groups=results, checks=predictions),
        [x.public() for x in proofs],
    )


class Recorded:
    def __init__(self, qs, groups):
        self.data = {}
        for rows in groups.values():
            for row in rows.values():
                for i, item in row["events"].items():
                    if "past" not in item["checks"]:
                        continue
                    value = item["checks"]["past"]
                    if self.data.setdefault(qs[int(i)], value) != value:
                        raise ValueError("contradictory exposure")

    def prior(self, q):
        return self.data[q]


def worker(job):
    a, n, plan = job
    tic, cpu = perf_counter(), process_time()
    g = load_base(a.root, n)
    score = require(a.score, n)
    if (
        score["base"] != g.info["sha"]
        or checksum(a.source / n / "questions.json.gz") != plan["questions"][n]
    ):
        raise ValueError("different data")
    cfg = plan["config"]
    old, peers, masks, ids, cut = library(a.lock, n, cfg)
    bank = read(a.lock / "banks" / (n + ".json.gz"))["bank"]
    qs = questions(a.source, n)
    groups = read(a.score / n / "events.json.gz")["groups"]
    ancestors = sorted({j for arm, i, package in selected(groups) for j in bank[i].get("parents", [])})
    optional = list(peers)
    if ancestors:
        parents = read(a.evidence / "future" / "banks" / (n + ".json.gz"))["bank"]
        optional.extend(Derivation.read(parents[i]["derivation"]) for i in ancestors)
    if cfg.get("succession"):
        from .ladder import Levels

        active = Levels(g, load(a.lock / "core"), old, peers, cut, cfg, optional[len(peers) :])
    elif cfg.get("deferred"):
        from .reserve_physical import Loaded

        if ancestors:
            raise ValueError("ancestral intervention not available under late access")
        active = Loaded(g, load(a.lock / "core"), old, peers, cut, cfg)
    else:
        active = Live(g, load(a.lock / "core"), old, optional, cfg)
    if a.flags:
        require(a.flags, n)
        prior = Recorded(qs, read(a.flags / n / "details.json.gz")["groups"])
    else:
        if any(
            checksum(f / "public" / n / "questions.json.gz") != plan["probes"][j][n]
            for j, f in enumerate(a.probes)
        ):
            raise ValueError("different history")
        prior = archive(a, n, g)
    result, details, proofs = countercheck(
        g, qs, active, bank, peers, masks, ids, cut, ancestors, prior, cfg, groups
    )
    folder = a.out / n
    write(folder / "details.json.gz", details)
    write(folder / "proofs.json.gz", proofs)
    info = dict(
        system=n,
        plan=key(plan),
        base=g.info["sha"],
        summary=result,
        proofs=len(proofs),
        parents=ancestors,
        seconds=perf_counter() - tic,
        cpu=process_time() - cpu,
    )
    seal(folder, info, ["details.json.gz", "proofs.json.gz"])
    if a.flags:
        source = require(a.flags, n)
        if any(info[k] != source[k] for k in ("summary", "parents", "proofs")) or any(
            checksum(folder / k) != source[k] for k in ("details.json.gz", "proofs.json.gz")
        ):
            raise ValueError("non-reproducible restarts")
    return n, len(proofs), round(info["seconds"], 2), result["unique"]


def main():
    p = cli(ArgumentParser(description=__doc__), config=False)
    for k in ("score", "source", "lock"):
        p.add_argument(k, type=Path)
    p.add_argument("--evidence", type=Path, default=HERE / "evidence")
    p.add_argument("--probes", type=Path, nargs="+", default=[])
    p.add_argument("--flags", type=Path)
    a = p.parse_args()
    meta = load_lock(a.lock)
    plan = read(a.score / "plan.json")
    use = "ancestor" in meta["inputs"]
    a.books = ["frozen", "successor", "metered"] + (["future"] if use else [])
    if plan["lock"] != checksum(a.lock / "lock.json") or plan["limit"] is not None:
        raise ValueError("unmatched study")
    for name in a.books:
        load_lock(a.evidence / name)
    plan.update(
        banks={v: checksum(a.evidence / v / "lock.json") for v in a.books},
        score=checksum(a.score / "complete.json"),
    )
    if a.flags:
        plan.update(probes=read(a.flags / "plan.json")["probes"])
        if a.probes or plan != read(a.flags / "plan.json"):
            raise ValueError("broken history")
    else:
        names = [read(f / "plan.json")["config"]["stage"] for f in a.probes]
        if names != ["encounters"] + (["crucible"] if use else []):
            raise ValueError("wrong probes")
        plan.update(
            probes=[{n: validate(p, n, False)["questions.json.gz"] for n in a.systems} for p in a.probes]
        )
        prev = read(a.evidence / "future" / "lock.json")["training"]["questions"]
        if any(
            plan["probes"][0][n] != prev[n] or plan["probes"][-1][n] != meta["training"]["questions"][n]
            for n in a.systems
        ):
            raise ValueError("incidental data")
    a.source = a.source / "public"
    declare(a.out, plan)
    jobs = [(a, n, plan) for n in a.systems if pending(a.out, n, a.resume)]
    from .transfer import predecessor_paths

    paths = (
        [a.evidence / b / "banks" for b in a.books]
        + [f / "public" for f in a.probes]
        + predecessor_paths(a.lock, plan["config"])
    )
    parallel(
        worker,
        jobs,
        [*bases(a), a.out, *paths, a.score, a.source, a.lock, *([a.flags] if a.flags else [])],
        a.workers,
    )
    finish(a.out, a.systems)
    total = defaultdict(Counter)
    unique = Counter()
    cost = Counter()
    for n in a.systems:
        summary = require(a.out, n)["summary"]
        unique.update(summary["unique"])
        cost.update(summary["cost"])
        for arm, counts in summary["arms"].items():
            total[arm].update(counts)
    result = dict(arms=total, cost=cost, unique=unique)
    write(a.out / "totals.json", result)
    print(unique, cost)
    print("reuse", total.get("reuse", {}))
