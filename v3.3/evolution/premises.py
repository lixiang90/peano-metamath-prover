"""Post-hoc check of whether actual proofs require their stated hypotheses.

For each successful deletion export a proof of the strengthened statement,
then replay the program against the original goal using only surviving facts.
These observations never change the original search or training set.
"""

from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from pathlib import Path

from .examine import measure
from .experiment import network
from .harness import Decisions
from .ledger import EXE, checksum, key, read, stop, write
from .narrow import verify
from .proof import Derivation, Packet
from .search import Budget
from .study import basis, grammar, parallel
from .terms import Clause, normalize
from .validation import checked


def deletions(q):
    n = len(q.premises)
    if not n:
        return
    for removed in [(j,) for j in range(n)] + ([tuple(range(n))] if n > 1 else []):
        retained = [i for i in range(n) if i not in removed]
        smaller, mapping = normalize(q.goal, tuple(q.premises[i] for i in retained), q.sorts, q.dv)
        inverse = [retained[mapping.index(i)] for i in range(len(smaller.premises))]
        yield removed, smaller, inverse


def lift(q, inverse, path):
    return Derivation(q, tuple(i if i >= 0 else -1 - inverse[-1 - i] for i in path))


def cases(entries):
    for row in entries:
        q = Clause.read(row["derivation"][0])
        for removed, smaller, inv in deletions(q):
            yield row["label"], q, removed, smaller, inv


def compile_results(base, g, entries, rows):
    packet = Packet(base, g)
    reduced = set()
    closed = set()
    solved = {}
    totals = Counter()
    for r, (label, q, removed, smaller, inv) in zip(rows, cases(entries), strict=True):
        stop()
        if label != r["source"] or list(removed) != r["removed"]:
            raise ValueError("different variant")
        totals["variants"] += 1
        for policy in ("freqwide", "policywide"):
            path, e, t, status = r[policy]
            if not (
                0 <= e <= 18 and 0 <= t <= 352 and bool(path) == (status in ("solved", "assumption"))
            ):
                raise ValueError("incorrect search receipt")
            totals["searches"] += 1
            totals["expanded"] += e
            totals["tested"] += t
            if not path:
                continue
            candidate = lift(q, inv, path)
            if any(-j - 1 in candidate.path for j in removed):
                raise ValueError("deleted premise reintroduced")
            packet.append(Derivation(smaller, tuple(path)))
            packet.append(candidate)
            totals[policy + "_successes"] += 1
            solved.setdefault(policy, set()).add(label)
            reduced.add(label)
            if not smaller.premises:
                closed.add(label)
    for policy, ids in solved.items():
        totals[policy + "_affected"] = len(ids)
    conditional = sum(bool(t["derivation"][0][1]) for t in entries)
    totals.update(
        original=len(entries),
        conditional=conditional,
        redundant=len(reduced),
        all_removed=len(closed),
        unresolved=conditional - len(reduced),
    )
    check = verify(b"".join(packet.parts).decode("utf8").split())
    if check["proofs"] != packet.n:
        raise ValueError("bad proof archive")
    return packet, totals


def work(job):
    a, n, plan = job
    base = basis(a.root, n)
    sp, net, _, _ = network(a.root, a.root / "core", n, False)
    source = a.root / "discoveries" / n / "theorems.json.gz"
    entries = read(source)
    pending = list(cases(entries))
    qs = [x[3] for x in pending]
    # The solver receives only the canonical statements, never original programs.
    trials = [dict(source=label, removed=list(removed)) for label, _, removed, _, _ in pending]
    for method in ("freqwide", "policywide"):
        spec = plan["arms"][method]
        results, _ = measure(
            sp, net, [], qs, spec, Budget(**plan["budget"]), Decisions(**plan["decisions"])
        )
        for entry, (answer, mask) in zip(trials, results, strict=True):
            if mask is not None:
                raise ValueError("unexpected library")
            entry[method] = answer
    folder = a.out / n
    packet, stats = compile_results(base, sp.g, entries, trials)
    receipt = checked(packet, folder, "removals", a.official, keep=True)
    write(
        folder / "receipt.json", dict(check=receipt, source=checksum(source), counts=stats, rows=trials)
    )
    return n, dict(stats)


def audit(root, table):
    total = Counter()
    for n, record in table["systems"].items():
        source = root / "discoveries" / n / "theorems.json.gz"
        if record["source"] != checksum(source):
            raise ValueError("changed source list")
        if table["official"] and "verifier" not in record["check"]:
            raise ValueError("missing official record")
        base = basis(root, n)
        packet, stats = compile_results(base, grammar(base), read(source), record["rows"])
        if (
            stats != record["counts"]
            or sha256(b"".join(packet.parts)).hexdigest() != record["check"]["sha"]
            or packet.n != record["check"]["proofs"]
        ):
            raise ValueError("incorrect premise controls")
        total.update(stats)
    if dict(total) != table["totals"]:
        raise ValueError("inconsistent totals")


def run(a):
    plan = read(Path(__file__).resolve().parents[1] / "plans/open-search.json")
    names = list(read(a.root / "inputs.json"))
    if a.out.exists() and any(a.out.iterdir()):
        raise ValueError("choose an empty folder")
    parallel(
        work,
        [(a, n, plan) for n in names],
        a.workers,
        [
            a.out,
            a.root / "core",
            EXE,
            *(basis(a.root, n) for n in names),
            *(a.root / "discoveries" / n / "theorems.json.gz" for n in names),
        ],
    )
    reports = {n: read(a.out / n / "receipt.json") for n in names}
    totals = sum((Counter(v["counts"]) for v in reports.values()), Counter())
    info = dict(systems=reports, plan=key(plan), official=a.official, totals=totals)
    audit(a.root, info)
    write(a.out / "diagnostic.json.gz", info)
    print("premise controls", dict(totals))


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("--workers", type=int, default=4)
    p.add_argument("--official", action="store_true")
    run(p.parse_args())
