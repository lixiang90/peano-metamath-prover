"""Publish the entire strict open test set's successful primitive certificates.

This corpus is a result only, never a training source. All eligible entries
are included, not just the best examples or those selected in the half quota.
"""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from pathlib import Path

from .experiment import cohort
from .ledger import checksum, read, stop, write
from .proof import Derivation, Packet
from .prove import as_text
from .reconstruct import double
from .study import basis, grammar
from .terms import Clause
from .validation import checked


def run(a):
    root = a.root
    search = root / "testOpenSearch"
    panel = root / "testOpenPanel"
    records = read(root / "openStrict.json.gz")
    details = read(root / "testOpenDiversity.json.gz")
    commit = read(root / "testOpenRanks/commit.json")
    rankfile = root / "testOpenRanks/ranking.json.gz"
    if (
        records["run"] != checksum(search / "complete.json")
        or records["panel"] != checksum(panel / "complete.json")
        or commit["rows"] != checksum(rankfile)
        or records["rank"] != checksum(rankfile.parent / "commit.json")
        or details["summary"] != checksum(root / "openStrict.json.gz")
    ):
        raise ValueError("changed source")
    ranks = read(rankfile)
    decisions = defaultdict(dict)
    programs = defaultdict(list)
    for row in details["examples"]["policywide"]:
        decisions[row["system"]][row["seed"], row["index"]] = row
    for t, meta in cohort(search, "search"):
        if "verifier" not in meta["check"] or t["plan"]["arms"]["policywide"]["using"] != "base":
            raise ValueError("wrong search")
        programs[t["name"]].append(t)
    registry = {}
    total = Counter()
    published = []
    for n, trials in programs.items():
        base = basis(root, n)
        g = grammar(base)
        pack = Packet(base, g)
        report = []
        census = Counter()
        links = read(root / "motifs" / (n + ".json.gz"))["scores"]
        folder = a.out / n
        for t in trials:
            stop(a.out)
            s = str(t["seed"])
            targets = panel / "public" / n / (s + ".json.gz")
            group = ranks[n]["problems"][s]
            if t["job"]["public"] != checksum(targets) or group["public"] != checksum(targets):
                raise ValueError("different targets")
            shortlist = set(group["ranking"]["feedback"][: group["quota"]])
            results = read(search / n / s / "answers.json.gz")["results"]["policywide"]
            for j, (raw, ((path, *_), _)) in enumerate(zip(read(targets), results, strict=True)):
                q = Clause.read(raw)
                if not path or not all(-k - 1 in path for k in range(len(q.premises))):
                    continue
                note = decisions[n][t["seed"], j]
                item = Derivation(q, tuple(path))
                label = pack.append(item)
                detail = links[note["pattern"]]
                report.append(
                    dict(
                        **note,
                        label=label,
                        prioritized=j in shortlist,
                        statement=as_text(g, q),
                        path=[
                            g.blueprints[x].label if x >= 0 else "premise." + str(-1 - x) for x in path
                        ],
                        derivation=item.public(),
                        local=detail,
                    )
                )
                census.update(
                    solved=1,
                    selected=int(j in shortlist),
                    closed=int(not q.premises),
                    unseen=int(note["unknown"]),
                    new_edges=int(bool(detail["newpairs"])),
                    new_triples=int(bool(detail["newtriples"])),
                )
                published.append([n, t["seed"], j, note["mechanism"]])
        if len(report) != len(decisions[n]):
            raise ValueError("bad coverage")
        certificate = checked(pack, folder, "proofs", True, keep=True)
        double(pack, certificate)
        write(folder / "theorems.json.gz", report)
        registry[n] = dict(
            counts=census, check=certificate, claims=checksum(folder / "theorems.json.gz")
        )
        total.update(census)
    if sorted(published) != sorted(records["wins"]["policywide"]):
        raise ValueError("changed claims")
    write(a.out / "catalog.json", dict(system=registry, totals=total, study=records["run"]))
    print(dict(total))


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("out", type=Path)
    run(p.parse_args())
