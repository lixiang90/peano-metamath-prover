"""Stronger novelty audit: can some already-proved training statement imply
this claim just by a typed substitution and dropping unused assumptions?

A four-field rule digest or an anonymous shape cannot answer that question.
This score is computed after predictions and never guides training.
"""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from pathlib import Path
from time import perf_counter

from .board import RigidHeads
from .ledger import checksum, key, read, stop, write
from .match import bits, subsumes
from .proof import Derivation, extra, replay
from .study import basis, grammar, manifest, parallel, validate_receipt
from .terms import Clause


def public_claims(source, n, g):
    program = read(source / "plan.json")
    status = read(source / "complete.json")
    if status["plan"] != checksum(source / "plan.json"):
        raise ValueError("different training run")
    for task in program["jobs"]:
        if task["name"] != n:
            continue
        if task["base"] != g.info["sha"]:
            raise ValueError("different theory")
        stop()
        s = str(task["seed"])
        path = source / n / s
        if checksum(path / "receipt.json") != status["systems"][n]["receipts"][s]:
            raise ValueError("changed training")
        validate_receipt(source, task, True)
        for j, t in enumerate(read(path / "episode.json.gz")["trace"]):
            for k, (data, _) in enumerate(t["pool"]):
                yield data, (s, j, "pool", k)
            for w, window in enumerate(t["windows"]):
                for k, (data, _) in enumerate(window["common"]):
                    yield data, (s, j, "common", w, k)
                for k, (_, sample) in enumerate(window["batch"]):
                    yield sample[0], (s, j, "query", w, k)


def assemble(args):
    a, n, cfg = args
    tic = perf_counter()
    g = grammar(basis(a.root, n))
    unique = {}
    count = Counter()
    for label, folder in enumerate(a.archives):
        for data, entry in public_claims(folder, n, g):
            item = Clause.read(data)
            unique.setdefault(item, (label, *entry))
            count["observed"] += 1
    tags = {x.tag() for x in unique}
    expected = set()
    for path in a.data:
        file = path / n / "public.json.gz"
        if checksum(file) != read(path / n / "summary.json")["public"]:
            raise ValueError("exposures have changed")
        expected.update(read(file)["statements"])
    if tags != expected:
        raise ValueError("incomplete historical coverage")
    ordered = sorted(unique, key=lambda q: (q.words(), len(q.premises)))
    bank = a.out / n / "claims.json.gz"
    write(bank, [[q.public(), unique[q]] for q in ordered])
    write(
        a.out / n / "claims.json",
        dict(
            plan=key(cfg),
            origin=g.info["sha"],
            sha=checksum(bank),
            observations=count["observed"],
            exact=len(unique),
            public=len(tags),
        ),
    )
    return n, len(unique), round(perf_counter() - tic, 1)


class Inventory:
    def __init__(self, g, items):
        self.g = g
        self.rows = items
        # A necessary compatibility test on the conclusion and each of up
        # to four premises. A fact can legally discharge several premises.
        self.goals = RigidHeads(g.outputs, 4)
        count = max([len(x.premises) for x in items] + [0])
        self.slots = [RigidHeads(g.outputs, 3) for _ in range(count)]
        self.none = [0] * count
        for i, q in enumerate(items):
            self.goals.add(i, q.goal, q.sorts)
            for j in range(count):
                if len(q.premises) <= j:
                    self.none[j] |= 1 << i
                else:
                    self.slots[j].add(i, q.premises[j], q.sorts)

    def prior(self, q):
        target = q.as_goal()
        possible = self.goals.mask(target.goal, (), q.sorts)
        for missing, table in zip(self.none, self.slots, strict=True):
            compatible = missing
            for p in target.premises:
                compatible |= table.mask(p, (), q.sorts)
            possible &= compatible
            if not possible:
                return None
        for idx in bits(possible):
            r = self.rows[idx]
            binding = subsumes(r, q, self.g.outputs)
            if binding is not None:
                # Formally recheck the entire match with the normal unifier.
                replay(self.g, [extra(r)], Derivation(q, (0, *binding)))
                return idx
        return None


def measure(args):
    a, n, plan = args
    tic = perf_counter()
    g = grammar(basis(a.root, n))
    bank = a.bank / n
    note = read(bank / "claims.json")
    if (
        checksum(bank / "claims.json") != plan["bank"][n]
        or note["origin"] != g.info["sha"]
        or checksum(bank / "claims.json.gz") != note["sha"]
    ):
        raise ValueError("changed claims")
    data = read(bank / "claims.json.gz")
    rows = Inventory(g, [Clause.read(row) for row, _ in data])
    outcomes = {}
    counters = defaultdict(Counter)
    summary = read(a.search / "complete.json")
    config = read(a.search / "plan.json")
    catalog = read(a.panel / n / "panel.json")
    ranking = read(a.ranks / "ranking.json.gz")[n] if a.ranks else None
    for task in config["jobs"]:
        if task["name"] != n:
            continue
        stop(a.out)
        s = str(task["seed"])
        f = a.search / n / s
        public = a.panel / "public" / n / (s + ".json.gz")
        h = a.panel / "hidden" / n / (s + ".json.gz")
        if (
            checksum(public) != task["job"]["public"]
            or catalog["files"][s]["hidden"] != checksum(h)
            or checksum(f / "receipt.json") != summary["receipts"][n][s]
            or checksum(f / "answers.json.gz") != read(f / "receipt.json")["files"]["answers.json.gz"]
        ):
            raise ValueError("wrong input")
        goals = [Clause.read(x) for x in read(public)]
        details = read(h)["samples"]
        found = read(f / "answers.json.gz")["results"]
        if ranking:
            selected = ranking["problems"][s]
            if selected["public"] != checksum(public):
                raise ValueError("wrong ranking")
        for i, q in enumerate(goals):
            meta = details[i]["meta"]
            if not any(v[i][0][0] for v in found.values()):
                continue
            label = q.tag()
            if label in outcomes:
                raise ValueError("duplicate question")
            match = rows.prior(q)
            unseen = match is None
            witness = None if unseen else [match, data[match][1]]
            outcomes[label] = dict(seed=int(s), index=i, easier=witness)
            for arm, obs in found.items():
                path = obs[i][0][0]
                if not path:
                    continue
                complete = all(-j - 1 in path for j in range(len(q.premises)))
                fresh = unseen and not meta["direct"]
                cell = dict(
                    won=1,
                    unknown=int(unseen),
                    unknown_shape=int(unseen and meta["newshape"]),
                    unmatched=int(fresh),
                    complete=int(fresh and complete),
                    all_conditions=int(fresh and complete and meta["newshape"]),
                    conditional=int(fresh and complete and bool(q.premises)),
                    closed=int(fresh and not q.premises),
                )
                counters[arm].update(cell)
                if ranking and arm == "policy":
                    for k, order in selected["ranking"].items():
                        if i in order[: selected["quota"]]:
                            counters["quota_" + k].update(cell)
    write(a.out / n / "witnesses.json.gz", outcomes)
    write(
        a.out / n / "audit.json",
        dict(
            system=n,
            plan=key(plan),
            queries=len(outcomes),
            matched=sum(t["easier"] is not None for t in outcomes.values()),
            totals=counters,
            digest=checksum(a.out / n / "witnesses.json.gz"),
            seconds=perf_counter() - tic,
        ),
    )
    return n, len(outcomes), round(perf_counter() - tic, 1)


def run(a):
    if a.cmd == "index":
        names = a.names
        if len(a.data) != len(a.archives):
            raise ValueError("unpaired exposure index")
        cfg = dict(sources=[checksum(r / "complete.json") for r in a.archives], systems=names)
        for n in names:
            for db, h in zip(a.data, cfg["sources"], strict=True):
                if read(db / n / "summary.json")["source"] != h:
                    raise ValueError("different training data")
        paths = [*a.data, *a.archives]
        worker = assemble
        record = "claims.json"
    else:
        info = read(a.bank / "complete.json")
        names = list(read(a.panel / "complete.json")["systems"])
        if set(info["systems"]) != set(names):
            raise ValueError("different scope")
        cfg = dict(
            panel=checksum(a.panel / "complete.json"),
            search=checksum(a.search / "complete.json"),
            bank=info["systems"],
        )
        paths = [a.panel, a.search, a.bank]
        if a.ranks:
            cfg["selection"] = checksum(a.ranks / "commit.json")
            if read(a.ranks / "commit.json")["rows"] != checksum(a.ranks / "ranking.json.gz"):
                raise ValueError("changed selection")
            paths.append(a.ranks)
        worker = measure
        record = "audit.json"
    manifest(a.out, cfg)
    todo = []
    for n in names:
        if (a.out / n / record).is_file():
            if not a.resume:
                raise ValueError("existing result")
        else:
            todo.append((a, n, cfg))
    parallel(worker, todo, a.workers, [a.out, *paths, *(basis(a.root, n) for n in names)])
    totals = defaultdict(Counter)
    results = {}
    for n in names:
        data = read(a.out / n / record)
        if data["plan"] != key(cfg):
            raise ValueError("changed plan")
        results[n] = checksum(a.out / n / record)
        if a.cmd == "check":
            if checksum(a.out / n / "witnesses.json.gz") != data["digest"]:
                raise ValueError("wrong matches")
            for arm, v in data["totals"].items():
                totals[arm].update(v)
    write(
        a.out / "complete.json", dict(systems=results, plan=checksum(a.out / "plan.json"), totals=totals)
    )
    for k, v in totals.items():
        if k.startswith("quota_") or k in ("policy", "base", "frequency", "recursive", "evolve", "use"):
            print(k, dict(v))


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    modes = p.add_subparsers(dest="cmd", required=True)
    for command, fields in (
        ("index", ("root", "out")),
        ("check", ("root", "bank", "panel", "search", "out")),
    ):
        cmd = modes.add_parser(command)
        for field in fields:
            cmd.add_argument(field, type=Path)
        cmd.add_argument("--resume", action="store_true")
        cmd.add_argument("--workers", type=int, default=2)
        if command == "index":
            cmd.add_argument("names", nargs="+")
            for field in ("archives", "data"):
                cmd.add_argument("--" + field, type=Path, nargs="+", required=True)
        else:
            cmd.add_argument("--ranks", type=Path)
    run(p.parse_args())
