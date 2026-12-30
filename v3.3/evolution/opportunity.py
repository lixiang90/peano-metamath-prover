"""Measure candidate co-occurrence and actual joint necessity under the same caps."""

from argparse import ArgumentParser
from collections import Counter
from itertools import combinations
from pathlib import Path

from .decks import Design, restore
from .fusion import ancestry, propose
from .intervention import play, policy_budget
from .ledger import EXE, checksum, read, seed_of, stop, write
from .proof import Derivation, Packet
from .search import Solver
from .slates import joint_counts
from .study import basis, grammar, parallel, validate_receipt
from .terms import alpha_shape
from .validation import checked


def job(args):
    a, n, s = args
    base = basis(a.root, n)
    g = grammar(base)
    folder = a.out / n / str(s)
    past = a.source / n / str(s)
    data = read(past / "episode.json.gz")
    receipt = read(past / "receipt.json")
    validate_receipt(a.source, receipt["job"], True)
    if data["base"] != g.info["sha"]:
        raise ValueError("different theory")
    options = Design(**data["config"])
    packet = Packet(base, g)
    overall = {}
    records = {}
    for method in ("walk", "fusion"):
        stop(a.out)
        table = Counter()
        symbols = set()
        tags = set()
        pairs = [(1 << i) | (1 << j) for i, j in combinations(range(options.size), 2)]
        examples = []
        for turn in restore(data["trace"]):
            past = turn["history"]
            proposals = [turn["pool"][k] for k in turn["chosen"]]
            banned = {x.q.tag() for x in past + turn["pool"]}
            banned.update(x.q.tag() for window in turn["windows"] for _, x in window["batch"])
            for w in turn["windows"]:
                prior = past + w["common"]
                packet.reset()
                for x in prior + proposals:
                    packet.append(x, True)
                current = [t.statement for t in g.blueprints] + [x.q for x in prior]
                source = seed_of(s, turn["generation"], w["lag"], "opportunity")
                batch, counts = propose(
                    g,
                    current,
                    proposals,
                    options.limits(),
                    source,
                    banned,
                    method,
                    options.extension,
                    a.draws,
                )
                table.update(counts)
                solver = Solver(g, [x.q for x in prior + proposals])
                if len(batch) > options.extension:
                    raise ValueError("excess trials")
                for witness in batch:
                    tag = witness.q.tag()
                    tags.add(tag)
                    banned.add(tag)
                    symbols.add(alpha_shape(witness.q, g.outputs))
                    ancestry_mask = ancestry(witness.path, len(current), len(proposals))
                    packet.append(witness)
                    obs = play(solver, witness.q, len(prior), len(proposals), policy_budget(options))
                    for path in obs["paths"]:
                        packet.append(Derivation(witness.q, path))
                    details = [joint_counts(obs, m, len(current)) for m in pairs]
                    table.update(
                        probes=1,
                        base=int(obs["responses"][0][0] >= 0),
                        all=int(obs["responses"][-1][0] >= 0),
                        strong=int(any(c["strong"] for c in details)),
                        complementary=int(any(c["complementary"] for c in details)),
                        both=int(any(c["both"] for c in details)),
                        needed=int(
                            any(c["strong"] and (m & ancestry_mask) == m for m, c in zip(pairs, details))
                        ),
                        variation=int(len({r["win"] for r in details}) == 2),
                    )
                    examples.append(
                        dict(
                            generation=turn["generation"],
                            lag=w["lag"],
                            witness=witness.public(),
                            outcome=obs,
                        )
                    )
        table.update(shapes=len(symbols), statements=len(tags))
        overall[method] = table
        records[method] = examples
    check = checked(packet, folder, "opportunities", a.official)
    write(folder / "probes.json.gz", records)
    write(
        folder / "report.json",
        dict(
            source=checksum(a.source / n / str(s) / "episode.json.gz"),
            stats=overall,
            check=check,
            queries=checksum(folder / "probes.json.gz"),
        ),
    )
    return n, s, overall["walk"]["strong"], overall["fusion"]["strong"]


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    for k in ("root", "source", "out"):
        p.add_argument(k, type=Path)
    p.add_argument("names", nargs="+")
    p.add_argument("--start", type=int, default=430000)
    p.add_argument("--count", type=int, default=6)
    p.add_argument("--draws", type=int, default=120)
    p.add_argument("--workers", type=int, default=3)
    p.add_argument("--official", action="store_true")
    a = p.parse_args()
    items = [(a, n, s) for s in range(a.start, a.start + a.count) for n in a.names]
    parallel(job, items, a.workers, [a.source, a.out, EXE, *(basis(a.root, n) for n in a.names)])
    sums = {}
    rows = {}
    for _, n, s in items:
        r = read(a.out / n / str(s) / "report.json")
        rows.setdefault(n, {})[str(s)] = r["stats"]
        for k, t in r["stats"].items():
            sums.setdefault(k, Counter()).update(t)
    write(a.out / "summary.json", dict(totals=sums, systems=rows))
    for k, totals in sums.items():
        print(k, dict(totals))
