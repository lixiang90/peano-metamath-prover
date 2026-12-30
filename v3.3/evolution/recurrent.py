"""Four feedback cycles: extract new, certified compositions from successful searches.

The two learners see the same public prompts, with the same search budgets.
Flat extraction cuts a proof after primitive expansion. The other learner treats
prior discoveries as atomic nodes and fuses one or more into a new cut. The
old proof is always fully expanded before deploying a new rule.
"""

from argparse import ArgumentParser
from collections import Counter
from pathlib import Path
from random import Random
from time import perf_counter

from .decks import compact_order
from .examine import measure
from .experiment import input_info, network, record, validate_output
from .fragments import Extraction, fragments, generalize, load
from .harness import Decisions
from .league import Contest, utility
from .ledger import EXE, checksum, key, read, seed_of, stop, write
from .lineage import LibraryCost
from .match import Table
from .proof import Derivation, Packet, replay
from .reconstruct import double
from .search import Budget
from .shelves import select
from .study import basis, manifest, parallel
from .synthesis import action_count
from .terms import Clause, alpha_shape, leaves
from .validation import checked


def record_as_rule(flat, level=1, source=None):
    return dict(proof=flat.public(), level=level, source=source)


def admissible(q):
    # A variable absent from the conclusion of a rule cannot be instantiated
    # by matching it to a rigid target. The smaller gate rejects such moves.
    known = set(leaves(q.goal))
    return all(x in known for t in q.premises for x in leaves(t))


def induced(g, initial, queries, answers, mode, prior, shapes, limit=64):
    if mode not in ("recursive", "flat"):
        raise ValueError("unexpected condition")
    levels = [row["level"] for row in initial]
    library = [Derivation.read(row["proof"]) for row in initial]
    calc = LibraryCost(g, library)
    raw = [x.statement for x in g.blueprints]
    n = len(raw)
    clauses = raw + [x.q for x in library] if mode == "recursive" else raw
    arity = [len(x.premises) for x in clauses]
    cfg = Extraction()
    used = Counter()
    pool = Counter()
    totals = Counter()
    for q, ((path, expanded, tested, _), _) in zip(queries, answers, strict=True):
        if not path:
            continue
        used.update({i - n for i in path if i >= n})
        if mode == "flat":
            report = Derivation(q, tuple(path))
            if calc.compute(report).calls > 512:
                totals.update(oversize=1)
                continue
            path = calc.unfold(report).path
        for pattern in sorted(fragments(arity, path, cfg)):
            if mode == "recursive" and not any(i >= n for i in pattern):
                continue
            pool[pattern] += 1
    issued = set()
    slate = []
    table = Table(g, [*raw, *(x.q for x in library)])
    for pattern, frequency in sorted(pool.items(), key=lambda pair: (-pair[1], len(pair[0]), pair[0])):
        item = generalize(g, clauses, pattern, cfg)
        if item is None or not admissible(item.q):
            continue
        tag = item.q.tag()
        if tag in prior or tag in issued or table.direct(item.q) is not None:
            continue
        if calc.compute(item).calls > limit:
            continue
        flat = calc.unfold(item)
        replay(g, g.blueprints, flat)
        ancestry = sorted({i - n for i in item.path if i >= n})
        if bool(ancestry) != (mode == "recursive"):
            raise ValueError("provenance error")
        level = 1 + max((levels[k] for k in ancestry), default=0)
        shape = alpha_shape(item.q, g.outputs)
        row = record_as_rule(
            flat,
            level,
            dict(
                pattern=pattern,
                parents=ancestry,
                frequency=frequency,
                calls=action_count(item.path),
                fresh=shape not in shapes,
            ),
        )
        slate.append(row)
        issued.add(tag)
        totals.update(
            proposed=1,
            shape=int(shape not in shapes),
            hierarchy=int(level >= 2),
            compound=int(len(ancestry) > 1),
            flat_cost=action_count(flat.path),
        )
        if len(slate) >= 96:
            break
    totals["patterns"] = len(pool)
    return slate, used, totals


def mutations(g, previous, proposals, usage, seed, challengers):
    rng = Random(seed)
    size = len(previous)
    all_items = [*previous, *proposals]
    entries = [Derivation.read(x["proof"]) for x in all_items]
    result = [list(range(size))]
    rank = {j: t for t, j in enumerate(compact_order(entries))}
    for _ in range(challengers):
        if not proposals:
            result.append(result[0])
            continue
        reserve = min(len(proposals), size // 2)
        count = rng.randint(1, reserve)
        retained = sorted(range(size), key=lambda i: rng.expovariate(1 + usage[i]))[: size - count]
        next_items = sorted(
            range(size, len(all_items)),
            key=lambda i: rng.expovariate(all_items[i]["source"]["frequency"]),
        )
        # Keep fixed slots. Never offer something directly covered by retained
        # knowledge. If two new patterns collide, use a displaced old entry.
        selected = retained[:]
        present = Table(g, [entries[i].q for i in selected])
        for i in next_items:
            if present.direct(entries[i].q) is not None:
                continue
            present.add(entries[i].q)
            selected.append(i)
            if len(selected) == size:
                break
        if len(selected) < size:
            selected.extend([i for i in range(size) if i not in selected][: size - len(selected)])
        if len(selected) != len(set(selected)) or len(selected) != size:
            raise ValueError("admission size")
        result.append(sorted(selected, key=rank.__getitem__))
    return result


def evaluated(g, sp, net, library, queries, packet, c):
    entries = [Derivation.read(x["proof"]) for x in library]
    budget = Budget(9, 176, 9)
    cfg = Decisions(agenda=3.2, rank_cap=12, extension=0.0)
    spec = dict(engine="stable", guide=c.guide, access=c.access)
    answers, stats = measure(sp, net, entries, queries, spec, budget, cfg)
    packet.reset()
    for item in entries:
        packet.append(item, True)
    for q, ((path, _, _, _), _) in zip(queries, answers, strict=True):
        if path:
            packet.append(Derivation(q, tuple(path)))
    return dict(answers=answers, score=utility(answers, budget), stats=stats)


def trial(g, sp, net, c, seed_pool, questions, initial, shapes, packet, mode, name, out):
    memory = list(seed_pool)
    prior = initial.copy()
    stages = []
    exposures = set()
    totals = Counter()
    snapshots = {}
    for t in range(c.rounds):
        stop(out)
        sample = questions[t * c.questions : (t + 1) * c.questions]
        section = 3 * len(sample) // 4
        training, measurements = sample[:section], sample[section:]
        # Commit in memory before reading the next group's goals for scoring.
        harvest = evaluated(g, sp, net, memory, training, packet, c)
        proposals, usage, metrics = induced(g, memory, training, harvest["answers"], mode, prior, shapes)
        packet.reset()
        for row in proposals:
            item = Derivation.read(row["proof"])
            packet.append(item)
            exposures.add(item.q.tag())
        prior.update(exposures)
        choices = mutations(
            g, memory, proposals, usage, seed_of(c.seed, name, t, "offspring"), c.challengers
        )
        all_items = [*memory, *proposals]
        battles = []
        for ids in choices:
            candidate = [all_items[k] for k in ids]
            score = evaluated(g, sp, net, candidate, measurements, packet, c)
            battles.append(dict(score, ids=ids))
        chosen = max(range(len(battles)), key=lambda j: battles[j]["score"])
        index = battles[chosen]["ids"]
        memory = [all_items[i] for i in index]
        addition = [i for i in index if i >= c.size]
        metrics.update(
            accepted=len(addition),
            changed=int(chosen > 0),
            recovered=harvest["score"][0],
            new_shapes=sum(int(all_items[i]["source"]["fresh"]) for i in addition),
            retained=sum(v["source"] is not None for v in memory),
            improved=battles[chosen]["score"][0] - battles[0]["score"][0],
            level=max(row["level"] for row in memory),
            search=sum(b["stats"]["queries"] for b in battles) + harvest["stats"]["queries"],
        )
        totals.update({k: v for k, v in metrics.items() if k not in ("retained", "level")})
        stages.append(
            dict(tree=harvest, proposals=proposals, compared=battles, winner=chosen, metrics=metrics)
        )
        snapshots[str(t + 1)] = memory
    totals.update(retained=metrics["retained"], level=metrics["level"])
    return dict(stages=stages, snapshots=snapshots, stats=totals), exposures


def run_one(args):
    a, name, config = args
    tic = perf_counter()
    spec = config["conditions"][name]
    sp, net, rates, info = network(a.root, a.models, name, False)
    if input_info(a.root, a.models, name) != spec["inputs"]:
        raise ValueError("different model")
    if config["pool"] != checksum(a.pool / "complete.json") or config["tape"] != checksum(
        a.tape / "complete.json"
    ):
        raise ValueError("changed sources")
    tape = read(a.tape / "plan.json")
    if tape["training"] != read(a.fit / name / "summary.json")["source"]:
        raise ValueError("different training input")
    digest = read(a.tape / "complete.json")
    if digest["plan"] != checksum(a.tape / "plan.json") or digest["systems"][name] != checksum(
        a.tape / name / "rollout.json"
    ):
        raise ValueError("bad tape")
    src = a.tape / name / "public.json.gz"
    if read(a.tape / name / "rollout.json")["digest"] != checksum(src):
        raise ValueError("changed prompts")
    c = Contest(**tape["config"])
    rows = load(a.pool, name)
    history, ids, _ = select(sp, net, rates, rows, "use", c.size)
    seed_pool = [record_as_rule(x) for x in history]
    questions = [Clause.read(q) for q in read(src)]
    if len(questions) != c.rounds * c.questions:
        raise ValueError("wrong exposure")
    tags = set()
    shapes = set()
    for root, sha in ((a.fit, info["source"]), (a.extra, info["cycle"]["observations"])):
        if sha != checksum(root / name / "summary.json"):
            raise ValueError("different training")
        ref = root / name / "public.json.gz"
        if checksum(ref) != read(root / name / "summary.json")["public"]:
            raise ValueError("changed exposure")
        data = read(ref)
        tags.update(data["statements"])
        shapes.update(data["shapes"])
    # The additional training stream is a subset of the old public inputs.
    if not all(q.tag() in tags for q in questions):
        raise ValueError("new training prompts")
    visible = read(a.pool / name / "public.json.gz")
    tags.update(visible["statements"])
    shapes.update(visible["shapes"])
    folder = a.out / name
    g = sp.g
    packet = Packet(basis(a.root, name), g)
    public = {item.q.tag() for item in history}
    tables = {}
    stats = {}
    for mode in ("flat", "recursive"):
        result, pool = trial(
            g, sp, net, c, seed_pool, questions, tags, shapes, packet, mode, name, a.out
        )
        public.update(pool)
        path = folder / (mode + ".json.gz")
        write(path, result)
        tables[mode] = checksum(path)
        stats[mode] = result["stats"]
    if stats["flat"]["search"] != stats["recursive"]["search"]:
        raise ValueError("unmatched work")
    check = checked(packet, folder, "cycles", True)
    double(packet, check)
    write(folder / "public.json.gz", dict(statements=sorted(public)))
    write(
        folder / "summary.json",
        dict(
            config=key(config),
            initial=ids,
            start=seed_pool,
            files=tables,
            check=check,
            stats=stats,
            public=checksum(folder / "public.json.gz"),
            wall=perf_counter() - tic,
        ),
    )
    return (
        name,
        [(t["proposed"], t["retained"], t["level"]) for t in stats.values()],
        round(perf_counter() - tic, 2),
    )


def train(a):
    params = read(a.tape / "plan.json")
    names = params["systems"]
    plan = dict(
        pool=checksum(a.pool / "complete.json"),
        tape=checksum(a.tape / "complete.json"),
        conditions={n: dict(inputs=input_info(a.root, a.models, n)) for n in names},
    )
    if params["pool"] != plan["pool"]:
        raise ValueError("different pool")
    manifest(a.out, plan)
    pending = []
    for name in names:
        if (a.out / name / "summary.json").is_file():
            if not a.resume:
                raise ValueError("output present")
        else:
            pending.append((a, name, plan))
    paths = [a.out, EXE, a.models, a.pool, a.tape, *(basis(a.root, n) for n in names)]
    for n in names:
        for source in (a.fit, a.extra):
            paths.extend([source / n / "summary.json", source / n / "public.json.gz"])
    parallel(run_one, pending, a.workers, paths)
    results = {}
    for n in names:
        folder = a.out / n
        note = read(folder / "summary.json")
        if (
            note["config"] != key(plan)
            or note["public"] != checksum(folder / "public.json.gz")
            or "verifier" not in note["check"]
        ):
            raise ValueError("different sources")
        for method, digest in note["files"].items():
            if digest != checksum(folder / (method + ".json.gz")):
                raise ValueError("different results")
        results[n] = checksum(folder / "summary.json")
    write(a.out / "complete.json", dict(plan=checksum(a.out / "plan.json"), systems=results))


def extract(src, name):
    ledger = read(src / "complete.json")
    folder = src / name
    if ledger["systems"][name] != checksum(folder / "summary.json") or ledger["plan"] != checksum(
        src / "plan.json"
    ):
        raise ValueError("changed results")
    report = read(folder / "summary.json")
    memory = {"initial": report["start"]}
    for mode, digest in report["files"].items():
        f = folder / (mode + ".json.gz")
        if checksum(f) != digest:
            raise ValueError("corrupt recording")
        r = read(f)
        current = report["start"]
        for j, round in enumerate(r["stages"], 1):
            trials = round["compared"]
            winner = max(range(len(trials)), key=lambda i: trials[i]["score"])
            for trial in trials:
                if list(utility(trial["answers"], Budget(9, 176, 9))) != trial["score"]:
                    raise ValueError("wrong scores")
            if winner != round["winner"]:
                raise ValueError("selection mismatch")
            data = [*current, *round["proposals"]]
            current = [data[k] for k in trials[winner]["ids"]]
            if current != r["snapshots"][str(j)]:
                raise ValueError("bad admission")
            if j == 2:
                memory[mode + "_g2"] = current
        memory[mode] = current
    return {k: [row["proof"] for row in v] for k, v in memory.items()}


def publish(a):
    config = read(a.config)
    names = config["systems"]
    registry = read(a.source / "plan.json")["conditions"]
    commit = checksum(a.source / "complete.json")
    catalogs = {n: extract(a.source, n) for n in names}
    plans = {
        n: dict(
            inputs=registry[n]["inputs"],
            pilot=False,
            methods={k: dict(policy=k) for k in catalogs[n]},
            admission="recursive",
            source=commit,
        )
        for n in names
    }
    tasks = [
        dict(plan=plans[n], name=n, seed=s, job={})
        for s in range(config["start"], config["start"] + config["count"])
        for n in names
    ]
    manifest(a.out, dict(stage="growth", jobs=tasks))
    receipts = {}
    for t in tasks:
        n = t["name"]
        stop(a.out)
        s = str(t["seed"])
        f = a.out / n / s
        report = read(a.source / n / "summary.json")
        if (f / "receipt.json").is_file():
            if not a.resume:
                raise ValueError("existing file")
            validate_output(f, t)
        else:
            write(f / "public.json.gz", read(a.source / n / "public.json.gz"))
            write(f / "libraries.json.gz", catalogs[n])
            counters = {k: dict(accepted=len(v)) for k, v in catalogs[n].items()}
            record(
                f,
                t,
                ["public.json.gz", "libraries.json.gz"],
                check=report["check"],
                counts=counters,
                shared=True,
                selection=checksum(a.source / n / "summary.json"),
            )
        receipts.setdefault(n, {})[s] = checksum(f / "receipt.json")
    write(
        a.out / "complete.json",
        dict(stage="growth", plan=checksum(a.out / "plan.json"), receipts=receipts),
    )


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    modes = p.add_subparsers(dest="mode", required=True)
    for command, fields in (
        ("train", ("root", "fit", "extra", "models", "pool", "tape", "out")),
        ("publish", ("source", "config", "out")),
    ):
        cmd = modes.add_parser(command)
        for field in fields:
            cmd.add_argument(field, type=Path)
        cmd.add_argument("--resume", action="store_true")
        cmd.add_argument("--workers", type=int, default=3)
    a = p.parse_args()
    if a.mode == "train":
        train(a)
    else:
        publish(a)
