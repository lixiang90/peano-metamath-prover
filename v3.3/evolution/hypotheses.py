"""Generate unwitnessed generalizations from the training inventory only.

Uniformly sample an anchor claim. Try an assumption deletion, an abstraction
and a typed anti-unification with a second independently certified claim.
The three sources receive exactly the same anchors. Exclude specialization
of ANY earlier claim in either training corpus, not just the chosen parents.
"""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from pathlib import Path
from random import Random
from time import perf_counter

from .analogy import Questions, replay_question
from .decks import restore
from .experiment import cohort
from .known import Inventory
from .ledger import EXE, checksum, key, read, seed_of, stop, write
from .lineage import LibraryCost
from .match import Table
from .panel import validate
from .proof import Packet
from .reconstruct import double
from .study import basis, grammar, manifest, parallel
from .terms import Clause, alpha_shape
from .validation import checked


def additional(g, fragments, cycles, n):
    folder = fragments / n
    if checksum(folder / "pool.json.gz") != read(folder / "evidence.json")["pool"]:
        raise ValueError("changed cuts")
    records = [Clause.read(row["proof"][0]) for row in read(folder / "pool.json.gz")]
    report = read(cycles / n / "summary.json")
    for arm, digest in report["files"].items():
        file = cycles / n / (arm + ".json.gz")
        if checksum(file) != digest:
            raise ValueError("changed hierarchy")
        for stage in read(file)["stages"]:
            records.extend(Clause.read(row["proof"][0]) for row in stage["proposals"])
    return Table(g, records)


def prepare(g, records, prior, extra, s, plan, exclude, shapes):
    cfg = plan["config"]
    modes = cfg["modes"]
    rng = Random(seed_of(cfg["seed"], s, "same-source"))
    batch = {k: [] for k in modes}
    costs = {k: Counter() for k in modes}
    original = Table(g)
    for tick in range(cfg["draws"]):
        stop()
        i = rng.choice(records.anchors)
        for mode in rng.sample(modes, len(modes)):
            stats = costs[mode]
            stats["attempts"] += 1
            result = records.draw(i, mode, Random(seed_of(s, tick, mode)), cfg["neighbors"])
            if result is None:
                continue
            q, edit = result
            g.validate(q)
            stats["candidates"] += 1
            tag = q.tag()
            if tag in exclude:
                stats["seen"] += 1
                continue
            if original.direct(q) is not None:
                stats["axiom"] += 1
                continue
            if extra.direct(q) is not None:
                stats["extra"] += 1
                continue
            if prior.prior(q) is not None:
                stats["specialization"] += 1
                continue
            form = alpha_shape(q, g.outputs)
            meta = dict(
                mode=mode,
                height=0,
                premises=len(q.premises),
                tag=tag,
                shape=form,
                newshape=form not in shapes,
                direct=False,
                edit=edit,
                draw=tick,
            )
            if replay_question(g, records.rows, meta) != q:
                raise ValueError("unreproducible conjecture")
            batch[mode].append((q, meta))
            exclude.add(tag)
            stats["eligible"] += 1
    quota = min(cfg["max_per_mode"], min(map(len, batch.values())))
    chosen = []
    for mode in modes:
        chosen.extend(rng.sample(batch[mode], quota))
        costs[mode]["offered"] = quota
    rng.shuffle(chosen)
    return chosen, costs


def prove_sources(g, db, archives, source_ids, packet, n):
    """Fetch only after sealing the selected IDs. Reverify both sides of each analogy."""
    pending = defaultdict(list)
    for i in sorted(source_ids):
        label, s, *rest = db[i][1]
        pending[label, s].append((i, rest))
    recovered = {}
    for (index, s), members in pending.items():
        stop()
        folder = archives[index] / n / s
        entry = read(folder / "receipt.json")
        file = folder / "episode.json.gz"
        if not entry["verified"] or checksum(file) != entry["sha"]:
            raise ValueError("wrong parent source")
        turns = list(restore(read(file)["trace"]))
        for i, (j, role, *position) in members:
            turn = turns[j]
            before = turn["history"]
            if role == "pool":
                item = turn["pool"][position[0]]
            else:
                w, k = position
                window = turn["windows"][w]
                if role == "common":
                    item = window["common"][k]
                    before = before + window["common"][:k]
                elif role == "query":
                    _, item = window["batch"][k]
                    before = before + window["common"] + [turn["pool"][t] for t in turn["chosen"]]
                else:
                    raise ValueError("unknown item")
            if item.q != Clause.read(db[i][0]):
                raise ValueError("wrong statement in inventory")
            flat = LibraryCost(g, before).unfold(item, max_calls=100000)
            label = packet.append(flat)
            recovered[i] = dict(proof=flat.public(), label=label)
    return recovered


def generate(args):
    a, n, plan = args
    tick = perf_counter()
    folder = a.out / n
    seedlist = plan["seeds"]
    base = basis(a.root, n)
    g = grammar(base)
    packet = Packet(base, g)
    bank = a.bank / n
    note = read(bank / "claims.json")
    if (
        checksum(bank / "claims.json") != plan["training"]
        or note["origin"] != g.info["sha"]
        or checksum(bank / "claims.json.gz") != note["sha"]
    ):
        raise ValueError("altered training inventory")
    data = read(bank / "claims.json.gz")
    raw = [Clause.read(x) for x, t in data]
    claims = Questions(g, raw, plan["config"].get("partition"))
    known = Inventory(g, raw)
    other = additional(g, a.fragments, a.cycles, n)
    banned = set()
    shapes = set()
    for source, sha in zip(a.exclude, plan["exclude"], strict=True):
        f = source / n / "public.json.gz"
        if checksum(f) != sha:
            raise ValueError("changed exclusion")
        entries = read(f)
        banned.update(entries["statements"])
        shapes.update(entries.get("shapes", []))
    batches = {}
    stats = Counter()
    group_totals = defaultdict(Counter)
    selected = set()
    tags = set()
    structural = set()
    for s in seedlist:
        stop(a.out)
        choices, costs = prepare(g, claims, known, other, s, plan, banned, shapes)
        if not choices:
            raise ValueError("empty paired group")
        batches[s] = choices, costs
        for q, meta in choices:
            parts = meta["edit"]
            selected.add(parts["left"])
            if "right" in parts:
                selected.add(parts["right"])
            tags.add(q.tag())
            structural.add(meta["shape"])
            stats.update(total=1, fresh=int(meta["newshape"]), closed=int(not q.premises))
        for k, v in costs.items():
            group_totals[k].update(v)
    proofs = prove_sources(g, data, a.archives, selected, packet, n)
    write(folder / "parents.json.gz", proofs)
    files = {}
    for s, (rows, costs) in batches.items():
        dest = a.out / "public" / n / (str(s) + ".json.gz")
        private = a.out / "hidden" / n / (str(s) + ".json.gz")
        answers = []
        for q, meta in rows:
            edits = meta["edit"]
            left = proofs[edits["left"]]
            record = dict(parent=left["proof"], parent_label=left["label"], meta=meta)
            if "right" in edits:
                record["second_label"] = proofs[edits["right"]]["label"]
            answers.append(record)
        write(dest, [q.public() for q, _ in rows])
        write(private, dict(samples=answers, details=costs))
        files[str(s)] = dict(public=checksum(dest), hidden=checksum(private), count=len(rows))
    if len(tags) != stats["total"]:
        raise ValueError("duplicate statement")
    write(folder / "public.json.gz", dict(statements=sorted(tags), shapes=sorted(structural)))
    check = checked(packet, folder, "sources", True)
    double(packet, check)
    stats.update(shapes=len(structural), parents=len(proofs))
    write(
        folder / "panel.json",
        dict(
            identity=key(plan),
            files=files,
            check=check,
            stats=stats,
            channels=group_totals,
            public=checksum(folder / "public.json.gz"),
            source=checksum(folder / "parents.json.gz"),
            elapsed=perf_counter() - tick,
        ),
    )
    return (
        n,
        stats["total"],
        [m["eligible"] for m in group_totals.values()],
        round(perf_counter() - tick, 1),
    )


def run(a):
    config = read(a.config)
    scopes = read(a.bank / "complete.json")
    archive = read(a.bank / "plan.json")
    if scopes["plan"] != checksum(a.bank / "plan.json") or archive["sources"] != [
        checksum(r / "complete.json") for r in a.archives
    ]:
        raise ValueError("wrong evidence")
    systems = {}
    for task, info in cohort(a.growth, "growth"):
        n = task["name"]
        if task["plan"]["pilot"] or "verifier" not in info["check"]:
            raise ValueError("unverified library")
        if not set(task["plan"]["methods"]) == {"use"}:
            raise ValueError("wrong controls")
        if n not in systems:
            systems[n] = dict(
                base=task["plan"]["inputs"]["axioms"],
                seeds=[],
                config=config,
                training=scopes["systems"][n],
                exclude=[checksum(f / n / "public.json.gz") for f in a.exclude],
                growth=checksum(a.growth / "complete.json"),
                cuts=checksum(a.fragments / "complete.json"),
                cycles=checksum(a.cycles / "complete.json"),
                pilot=False,
            )
        systems[n]["seeds"].append(task["seed"])
    manifest(a.out, dict(stage="panel", systems=systems))
    jobs = []
    for n, plan in systems.items():
        if (a.out / n / "panel.json").is_file():
            if not a.resume:
                raise ValueError("existing output")
        else:
            jobs.append((a, n, plan))
    parallel(
        generate,
        jobs,
        a.workers,
        [
            a.bank,
            a.out,
            a.fragments,
            a.cycles,
            EXE,
            *a.exclude,
            *a.archives,
            *(basis(a.root, n) for n in systems),
        ],
    )
    for n, plan in systems.items():
        validate(a.out, n, plan)
    write(
        a.out / "complete.json",
        dict(
            stage="panel",
            plan=checksum(a.out / "plan.json"),
            systems={n: checksum(a.out / n / "panel.json") for n in systems},
        ),
    )


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    for k in ("root", "bank", "fragments", "cycles", "growth", "config", "out"):
        p.add_argument(k, type=Path)
    p.add_argument("--archives", nargs="+", type=Path, required=True)
    p.add_argument("--exclude", nargs="+", type=Path, required=True)
    p.add_argument("--workers", type=int, default=3)
    p.add_argument("--resume", action="store_true")
    run(p.parse_args())
