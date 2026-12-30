"""Mine reusable subtrees in self-generated proofs, with a fresh MGU for each cut.

Read only a training cohort. A pattern includes rule IDs and the positions of
open leaves, without the displayed symbols, arguments or local variable names
from its original proof. A distinct statement counts at most once per pattern.
"""

from argparse import ArgumentParser
from collections import Counter
from dataclasses import asdict, dataclass
from pathlib import Path
from time import perf_counter

from .decks import restore
from .ledger import EXE, checksum, key, read, stop, write
from .lineage import LibraryCost
from .match import Table
from .proof import Derivation, Packet, replay
from .reconstruct import double
from .study import basis, grammar, manifest, parallel, validate_receipt
from .synthesis import action_count
from .terms import alpha_shape, distinct, normalize, size, subst, unify
from .validation import checked


@dataclass(frozen=True)
class Extraction:
    max_flat: int = 48
    max_actions: int = 6
    max_depth: int = 4
    max_open: int = 4
    scale: int = 80
    limit: int = 1536
    minimum: int = 2


def fragments(arities, path, cfg):
    """All adjacent rule pairs and balanced cuts, plus proper complete subtrees."""
    stack = []
    found = set()
    for step in reversed(path):
        if step < 0:
            stack.append(((-1,), [(-1,)] * cfg.max_depth))
            continue
        k = arities[step]
        children = [stack.pop() for _ in range(k)]
        atom = (step, *([-1] * k))
        parts = [atom]
        for j, (_, cuts) in enumerate(children):
            if cuts[0][0] >= 0:
                found.add((step, *([-1] * j), *cuts[0], *([-1] * (k - 1 - j))))
        for depth in range(1, cfg.max_depth):
            part = (step, *(v for _, cuts in children for v in cuts[depth - 1]))
            if 2 <= action_count(part) <= cfg.max_actions:
                found.add(part)
            parts.append(part)
        tree = (step, *(v for child, _ in children for v in child))
        if 2 <= action_count(tree) <= cfg.max_actions:
            found.add(tree)
        stack.append((tree, parts))
    if len(stack) != 1:
        raise ValueError("misaligned proof tree")
    return found


def generalize(g, clauses, path, cfg):
    """Solve just the internal edge equations. Every cut edge becomes a premise."""
    pending = []
    facts = []
    dv = []
    env = {}
    sorts = []
    proof = []
    for j, step in enumerate(path):
        if not j:
            if step < 0:
                raise ValueError("empty fragment")
        elif not pending:
            raise ValueError("long fragment")
        if step < 0:
            facts.append(pending.pop())
            proof.append(-len(facts))
            continue
        proof.append(step)
        rule = clauses[step].shifted(len(sorts))
        sorts.extend(rule.sorts)
        dv.extend(rule.dv)
        if j == 0:
            root = rule.goal
        elif not unify(pending.pop(), rule.goal, env, sorts, g.outputs):
            raise ValueError("recorded edge has no matching instance")
        pending.extend(reversed(rule.premises))
    if pending:
        raise ValueError("short fragment")
    goal = subst(root, env)
    premises = tuple(subst(t, env) for t in facts)
    unique = set(premises)
    if goal in unique or len(unique) > cfg.max_open or size(goal) + sum(map(size, unique)) > cfg.scale:
        return None
    needs = distinct(dv, env)
    if needs is None:
        raise ValueError("inconsistent original proof")
    q, index = normalize(goal, premises, sorts, needs)
    trace = tuple(i if i >= 0 else -1 - index[-1 - i] for i in proof)
    return Derivation(q, trace)


def attain(g, history, items, answers, arities, cfg, seen, count, support):
    cost = LibraryCost(g, history)
    for (population, item), answer in zip(items, answers, strict=True):
        tag = item.q.tag()
        count["records"] += 1
        if tag in seen:
            continue
        seen.add(tag)
        value = cost.compute(item)
        if value.calls > cfg.max_flat:
            count["long"] += 1
            continue
        # Extract from a valid construction. A heavily used future technique
        # should leave evidence even in problems search does not yet solve.
        flat = cost.unfold(item, cfg.max_flat)
        replay(g, g.blueprints, flat)
        groups = fragments(arities, flat.path, cfg)
        record = answer["responses"][0]
        lost = record[0] < 0
        for pattern in sorted(groups):
            info = support.setdefault(pattern, [0, 0, 0, 0, []])
            info[0] += 1
            info[1] += int(lost)
            info[2] += int(population == "background")
            info[3] += int(record[1])
            if lost:
                info[4].append(count["public"])
        count.update(public=1, calls=value.calls, unproved=int(lost), appearances=len(groups))


def mine(args):
    a, n, plan, tasks = args
    start = perf_counter()
    stop(a.out)
    folder = a.out / n
    cfg = Extraction(**plan["config"])
    base = basis(a.root, n)
    g = grammar(base)
    clauses = [r.statement for r in g.blueprints]
    arities = [len(q.premises) for q in clauses]
    seen = set()
    count = Counter()
    support = {}
    for task in tasks:
        stop(a.out)
        if task["name"] != n or task["base"] != g.info["sha"]:
            raise ValueError("wrong theory")
        validate_receipt(a.examples, task, True)
        data = read(a.examples / n / str(task["seed"]) / "episode.json.gz")
        for turn, rows in zip(restore(data["trace"]), data["outcomes"], strict=True):
            chosen = [turn["pool"][i] for i in turn["chosen"]]
            for w, batch in zip(turn["windows"], rows, strict=True):
                prior = turn["history"] + w["common"] + chosen
                attain(g, prior, w["batch"], batch, arities, cfg, seen, count, support)
    packet = Packet(base, g)
    original = Table(g)
    catalog = {}
    present = set(read(a.fit / n / "public.json.gz")["statements"])
    present.update(read(a.extra / n / "public.json.gz")["statements"])
    shapes = set(read(a.fit / n / "public.json.gz")["shapes"])
    shapes.update(read(a.extra / n / "public.json.gz")["shapes"])
    # A single most frequent cut witnesses each retained rule. Counts from
    # different cuts are never summed, which would count correlated hits twice.
    for pattern, columns in sorted(support.items(), key=lambda t: (-t[1][0], len(t[0]), t[0])):
        if columns[0] < cfg.minimum:
            break
        if len(catalog) >= cfg.limit:
            break
        count["considered"] += 1
        item = generalize(g, clauses, pattern, cfg)
        if item is None or original.direct(item.q) is not None:
            continue
        tag = item.q.tag()
        if tag in catalog:
            continue
        packet.append(item)
        shape = alpha_shape(item.q, g.outputs)
        catalog[tag] = dict(
            proof=item.public(),
            pattern=pattern,
            count=columns[0],
            fail=columns[1],
            background=columns[2],
            expanded=columns[3],
            cases=columns[4],
            fresh=tag not in present,
            newshape=shape not in shapes,
            shape=shape,
        )
        count.update(
            new=int(tag not in present),
            newshape=int(shape not in shapes),
            closed=int(not item.q.premises),
        )
    count.update(distinct_patterns=len(support), proposals=len(catalog), statements=len(seen))
    check = checked(packet, folder, "induced", True)
    double(packet, check)
    path = folder / "pool.json.gz"
    write(path, list(catalog.values()))
    write(
        folder / "public.json.gz",
        dict(statements=sorted(catalog), shapes=sorted({x["shape"] for x in catalog.values()})),
    )
    note = dict(
        check=check,
        stats=count,
        plan=key(plan),
        pool=checksum(path),
        public=checksum(folder / "public.json.gz"),
        seconds=perf_counter() - start,
    )
    write(folder / "evidence.json", note)
    return n, len(catalog), count["new"], count["newshape"], round(note["seconds"], 1)


def load(src, n):
    note = read(src / n / "evidence.json")
    if (
        note["plan"] != key(read(src / "plan.json")["systems"][n])
        or note["pool"] != checksum(src / n / "pool.json.gz")
        or note["public"] != checksum(src / n / "public.json.gz")
        or "verifier" not in note["check"]
    ):
        raise ValueError("stale fragments")
    values = read(src / n / "pool.json.gz")
    if len(values) != note["check"]["proofs"]:
        raise ValueError("incomplete fragment list")
    return values


def run(a):
    design = read(a.examples / "plan.json")
    inputs = read(a.examples / "complete.json")
    if not design["official"] or checksum(a.examples / "plan.json") != inputs["plan"]:
        raise ValueError("training data not certified")
    group = {}
    jobs = []
    for n in a.names:
        stamps = {}
        for label, path in (("initial", a.fit), ("rollouts", a.extra)):
            f = path / n
            meta = read(f / "summary.json")
            if checksum(f / "public.json.gz") != meta["public"]:
                raise ValueError("different exposures")
            if label == "rollouts" and meta["source"] != checksum(a.examples / "complete.json"):
                raise ValueError("different input history")
            stamps[label] = checksum(f / "summary.json")
        tasks = [t for t in design["jobs"] if t["name"] == n]
        for task in tasks:
            s = str(task["seed"])
            if checksum(a.examples / n / s / "receipt.json") != inputs["systems"][n]["receipts"][s]:
                raise ValueError("changed input batch")
        spec = dict(
            config=asdict(Extraction()),
            theory=n,
            training=stamps,
            episodes=len(tasks),
            format=2,
            examples=checksum(a.examples / "complete.json"),
            base=checksum(basis(a.root, n) / "axioms.mm"),
        )
        group[n] = spec
        if (a.out / n / "evidence.json").is_file():
            if not a.resume:
                raise ValueError("output exists")
        else:
            jobs.append((a, n, spec, tasks))
    manifest(a.out, dict(systems=group))
    parallel(
        mine,
        jobs,
        a.workers,
        [a.fit, a.extra, a.examples, a.out, EXE, *(basis(a.root, n) for n in a.names)],
    )
    for n in a.names:
        load(a.out, n)
    write(
        a.out / "complete.json",
        dict(
            plan=checksum(a.out / "plan.json"),
            systems={n: checksum(a.out / n / "evidence.json") for n in a.names},
        ),
    )


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    for k in ("root", "fit", "examples", "extra", "out"):
        p.add_argument(k, type=Path)
    p.add_argument("names", nargs="+")
    p.add_argument("--workers", type=int, default=3)
    p.add_argument("--resume", action="store_true")
    run(p.parse_args())
