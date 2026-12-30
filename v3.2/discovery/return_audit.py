"""Verify opportunity windows and recompute summary statistics from proof logs."""

import argparse
from collections import Counter
from pathlib import Path

from .core import Claim
from .delayed import credit, load_events, describe
from .horizon import label
from .peers import validation
from .records import checksum, guard, load, read, write
from .surface import undirected


def audit(folder, peer, training):
    report = read(folder / "report.json")
    extra = read(peer / "report.json")
    rounds = load_events(folder)
    s = rounds[0]["seed"]
    if (
        s != report["seed"]
        or s != extra["seed"]
        or not 3500000 <= s < 3600000
        or extra["horizon"] != report["horizon"]
        or report["horizon"] != 2
    ):
        raise ValueError("mixed trajectory sources")
    if checksum(peer / "peers.jsonl.gz") != extra["ledger"]:
        raise ValueError("changed peer evidence")
    assignments, flags, returns, work, control = credit(rounds, 2, report["controls"])
    by_key = {(g["generation"], r["id"]): r for g in rounds for r in g["records"]}
    by_name = {label(r): r for r in by_key.values() if r["admitted"]}
    expected = {
        (g, n, r["id"]): (c, a) for (g, n), jobs in work.items() for r, c, a in jobs if c or a
    }
    for r in load(folder / "without.jsonl.gz"):
        g, n, k = r["g"], r["hidden"], r["target"]
        if n in r["steps"] or expected.pop((g, n, k)) != (r["cited"], r["audit"]):
            raise ValueError("invalid removal evidence")
        j = g - assignments[n]
        original = by_key[g, k]
        path = r["steps"]
        if j != r["lag"] or len(original["steps"]) != r["original"]:
            raise ValueError("wrong chronology")
        slot = returns[n][j - 1]
        if r["cited"]:
            if path:
                slot["replaceable"] += 1
                slot["saved"] += len(path) - r["original"]
            else:
                slot["needed"] += 1
                slot["needed_structural"] += int(original["mode"] == "structural")
                slot["needed_kept"] += int(label(original) in rounds[g - 1]["kept"])
        if r["audit"]:
            slot["audited"] += 1
            slot["gain"] += int(not path and r["original"] > 0)
            slot["loss"] += int(bool(path) and not r["original"])
    if expected:
        raise ValueError("missing alternate proofs")
    for (g, k), r in by_key.items():
        if any(r[t] != v for t, v in flags[g, k].items()):
            raise ValueError("incorrect exposure status")
        actual = returns[label(r)] if r["mature"] else None
        if actual != r["returns"]:
            raise ValueError("changed reward")
    totals = describe(rounds, flags, returns, control)
    if totals != report["totals"]:
        raise ValueError("incorrect return summary")
    shadow = {n: [Counter(), Counter()] for n in returns}
    seen = set()
    controls = Counter()
    for r in load(peer / "peers.jsonl.gz"):
        q = Claim.read(r["q"])
        g = r["generation"]
        donor = r["seed"] - g + 1
        if validation(donor) != validation(s) or donor == s or donor not in training:
            raise ValueError("peer leak across fitting boundary")
        if q.identity() != r["id"] or undirected(q) in seen:
            raise ValueError("duplicate or altered outside probe")
        seen.add(undirected(q))
        hit = r["result"]
        controls["asked"] += 1
        if hit["trials"][-1] == "direct":
            controls["direct"] += 1
            continue
        pending = set(r["without"])
        for n, cells in shadow.items():
            i = g - assignments[n]
            if i not in (1, 2):
                continue
            cell = cells[i - 1]
            cell["opportunities"] += 1
            if n in hit["steps"]:
                cell["cited"] += 1
                pending.remove(n)
                alt = r["without"][n]["steps"]
                if n in alt:
                    raise ValueError("withdrawn action in alternative proof")
                cell["replaceable" if alt else "needed"] += 1
        if pending:
            raise ValueError("unexpected outside removal")
    if shadow != extra["returns"]:
        raise ValueError("incorrect peer returns")
    cells = Counter()
    demos = []
    known = set()
    for n, slots in returns.items():
        known.add(n)
        local = sum(t["needed"] for t in slots)
        off = sum(t["needed"] for t in shadow[n])
        cells[("local" if local else "none") + "_" + ("other" if off else "none")] += 1
        if not slots[0]["cited"] and slots[1]["needed"]:
            demos.append(
                dict(
                    world=folder.name,
                    seed=s,
                    rule=n,
                    statement=by_name[n]["q"],
                    generation=assignments[n],
                    late=slots[1]["needed"],
                )
            )
    return dict(
        seed=s,
        local=totals,
        peer=extra["totals"],
        sample=controls,
        cross=cells,
        held=validation(s),
        mature=sorted(known),
        examples=demos,
        events=report["events"],
        without=report["without"],
        external=extra["ledger"],
    )


def run(a):
    guard(*a.events, *a.peers, a.out)
    sources = [p.parent for d in a.events for p in sorted(d.glob("*/report.json"))]
    shadows = {p.parent.name: p.parent for d in a.peers for p in d.glob("*/report.json")}
    training = {read(f / "report.json")["seed"] for f in sources}
    if len(training) != len(sources) or len(sources) != len(shadows):
        raise ValueError("unpaired worlds")
    worlds = {f.name: audit(f, shadows[f.name], training) for f in sources}
    groups = {}
    for split in ("all", "fit", "held"):
        selected = [v for v in worlds.values() if split == "all" or v["held"] == (split == "held")]
        agg = dict(worlds=len(selected), unique=len({n for v in selected for n in v["mature"]}))
        for k in ("local", "peer", "sample", "cross"):
            c = Counter()
            for v in selected:
                c.update(v[k])
            agg[k] = c
        groups[split] = agg
    write(a.out, dict(groups=groups, worlds=worlds))
    print(groups["all"])


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("out", type=Path)
    p.add_argument("--events", type=Path, nargs="+", required=True)
    p.add_argument("--peers", type=Path, nargs="+", required=True)
    run(p.parse_args())
