"""Compile leakage-resistant multi-task training rows from autonomous trajectories."""

import argparse
from collections import Counter
from math import log1p
from pathlib import Path

import numpy as np

from .chronicle import agenda_for
from .core import Arena, Claim, tokens
from .delayed import load_events
from .horizon import label
from .peers import validation
from .records import check_time, checksum, guard, read, write
from .surface import Surface, anonymous, undirected


TARGETS = (
    "structural",
    "cited",
    "usage",
    "needed",
    "marginal",
    "later",
    "descendant",
    "peer_cited",
    "peer_needed",
    "peer_marginal",
)


def amount(n, opportunities):
    """Bounded utility per 64 distinct opportunities, damped for heavy tails."""
    return min(1.0, log1p(64 * n / max(1, opportunities)) / log1p(32))


def returns(row, peer):
    """Unknown targets use the -1 mask and never act as a zero label."""
    targets = [-1.0] * len(TARGETS)
    if row["mode"] != "budget":
        targets[0] = float(row["mode"] == "structural")
    counts = [-1] * 7
    if not row["mature"]:
        if row["returns"] is not None:
            raise ValueError("immature label")
        return targets, counts
    if not row["admitted"] or row["mode"] != "structural":
        raise ValueError("no evidence of admission")
    slots = row["returns"]
    if len(slots) != 2:
        raise ValueError("expected two complete future generations")
    if all(s.get("opportunities", 0) for s in slots):
        totals = Counter()
        for s in slots:
            totals.update(s)
        cited, needed = totals["cited"], totals["needed"]
        later = slots[-1].get("needed", 0)
        if needed > cited or needed + totals["replaceable"] != cited:
            raise ValueError("incomplete counterfactuals")
        denom = totals["opportunities"]
        targets[1:7] = [
            float(cited > 0),
            amount(cited, denom),
            float(needed > 0),
            amount(needed, denom),
            float(later > 0),
            float(totals["kept"] > 0),
        ]
        counts[:5] = [cited, needed, later, totals["kept"], denom]
    if peer and len(peer) == 2 and all(s.get("opportunities", 0) for s in peer):
        total = Counter()
        for s in peer:
            total.update(s)
        if total["needed"] + total["replaceable"] != total["cited"]:
            raise ValueError("missing independent probe")
        targets[7:] = [
            float(total["cited"] > 0),
            float(total["needed"] > 0),
            amount(total["needed"], total["opportunities"]),
        ]
        counts[5:] = [total["needed"], total["opportunities"]]
    return targets, counts


def anchor_claim(q, relations):
    if q.facts or not isinstance(q.goal, tuple) or len(q.goal) != 3:
        return False
    h, a, b = q.goal
    fields = set(dict(q.types))
    return (
        h in relations
        and a != b
        and any(
            (isinstance(x, tuple) or x not in fields) and fields <= set(tokens(x)) for x in (a, b)
        )
    )


def skeleton(q):
    """Abstract constructor identities and both orientations for a strict audit."""
    if q.facts or not isinstance(q.goal, tuple) or len(q.goal) != 3:
        return anonymous(q)
    h, x, y = q.goal
    reverse = Claim((h, y, x), (), q.types, q.distinct).canonical()[0]
    return min(anonymous(q), anonymous(reverse))


def remove_shapes(rounds, excluded):
    clean = []
    for g in rounds:
        pool = [r for r in g["pool"] if skeleton(Claim.read(r["q"])) not in excluded]
        ok = {r["id"] for r in pool}
        rows = [r for r in g["records"] if r["id"] in ok]
        kept = [n for n in g["kept"] if n.removeprefix("closed.") in ok]
        clean.append(dict(g, pool=pool, records=rows, kept=kept))
    return clean


def world_rows(agenda, rounds, peer, excluded=None):
    active = {n for links in agenda.anchor.values() for n, *_ in links}
    lib = agenda.tools.lib
    anchors = [lib.rules_as_claims[n] for n in sorted(active)]
    if excluded:
        anchors = [q for q in anchors if skeleton(q) not in excluded]
    seed = rounds[0]["seed"]
    for g in rounds:
        check_time()
        # The entire pool is public before proofs. Compute all embeddings
        # together, then join separately collected proof and value outcomes.
        if not g["pool"]:
            if g["records"] or g["kept"]:
                raise ValueError("no public candidates")
            continue
        x, z, m = Surface(anchors, g["pool"]).matrix()
        lookup = {r["id"]: j for j, r in enumerate(g["pool"])}
        for r in g["records"]:
            i = lookup[r["id"]]
            q = Claim.read(r["q"])
            if q.identity() != r["id"] or q != Claim.read(g["pool"][i]["q"]):
                raise ValueError("target changed")
            y, counts = returns(r, peer.get(label(r)))
            yield dict(
                x=x[i],
                z=z[i, : m[i].sum()],
                y=y,
                counts=counts,
                identity=q.identity(),
                family=undirected(q),
                shape=anonymous(q),
                seed=seed,
                generation=g["generation"],
                words=q.words(),
                variables=len(q.types),
                steps=len(r["steps"]),
                held=validation(seed),
                repeated=r["repeated"],
                lottery=g["screening"] == "lottery",
            )
        choices = {label(r): r for r in g["records"] if r["admitted"]}
        if set(choices) != set(g["kept"]):
            raise ValueError("inconsistent history")
        for n in g["kept"]:
            q = Claim.read(choices[n]["q"])
            if anchor_claim(q, agenda.relations):
                anchors.append(q)


def assemble(rows):
    features = {}
    for k in rows[0]:
        if k == "z":
            continue
        features[k] = np.asarray(
            [r[k] for r in rows], dtype=np.float32 if k in {"x", "y"} else None
        )
    z = np.zeros(
        (len(rows), max(len(r["z"]) for r in rows), rows[0]["z"].shape[1]), dtype=np.float32
    )
    mask = np.zeros(z.shape[:2], dtype=bool)
    for i, r in enumerate(rows):
        n = len(r["z"])
        z[i, :n] = r["z"]
        mask[i, :n] = True
    features.update(z=z, mask=mask)
    return features


def run(a):
    guard(a.base, a.initial, a.out, *a.events, *a.peers)
    a.out.mkdir(parents=True, exist_ok=False)
    agenda = agenda_for(Arena(a.base, a.initial))
    peers = {}
    for folder in a.peers:
        for p in sorted(folder.glob("*/report.json")):
            report = read(p)
            if checksum(p.parent / "peers.jsonl.gz") != report["ledger"]:
                raise ValueError("changed peer replay")
            if report["seed"] in peers:
                raise ValueError("duplicate peer observation")
            peers[report["seed"]] = (p, report["returns"])
    blocked = set()
    if a.disjoint:
        for folder in a.events:
            for p in sorted(folder.glob("*/report.json")):
                if validation(read(p)["seed"]):
                    groups = load_events(p.parent)
                    blocked.update(
                        skeleton(Claim.read(r["q"]))
                        for g in groups
                        for r in g["records"]
                        if r["mature"]
                    )
    rows = []
    sources = {}
    seen = {"fit": set(), "validation": set()}
    for folder in a.events:
        for p in sorted(folder.glob("*/report.json")):
            check_time(a.out)
            rounds = load_events(p.parent)
            seed = rounds[0]["seed"]
            if not 3500000 <= seed < 3600000 or seed in sources:
                raise ValueError("only distinct training worlds are allowed")
            if any(g["parent"] != agenda.tools.lib.base for g in rounds[:1]):
                raise ValueError("training basis changed")
            if a.require_peers and seed not in peers:
                raise ValueError("independent probe not finished")
            ref, peer = peers.get(seed, (None, {}))
            sources[seed] = dict(
                world=p.parent.name, events=checksum(p), peers=checksum(ref) if ref else None
            )
            section = "validation" if validation(seed) else "fit"
            removed = blocked if not validation(seed) else set()
            if removed:
                rounds = remove_shapes(rounds, removed)
            for g in rounds:
                seen[section].update(undirected(Claim.read(r["q"])) for r in g["pool"])
            rows.extend(world_rows(agenda, rounds, peer, removed))
            print(p.parent.name, len(rows), flush=True)
    arrays = assemble(rows)
    dest = a.out / "data.npz"
    np.savez_compressed(dest, **arrays)
    stats = {}
    for v, mode in enumerate(("fit", "validation")):
        keep = arrays["held"] == bool(v)
        y = arrays["y"][keep]
        stats[mode] = dict(
            n=int(keep.sum()),
            unique=len(set(arrays["identity"][keep])),
            worlds=len(set(arrays["seed"][keep])),
            proposals=len(seen[mode]),
            counts=(y >= 0).sum(axis=0).tolist(),
            positives=(y > 0).sum(axis=0).tolist(),
        )
    write(
        a.out / "manifest.json",
        dict(
            targets=TARGETS,
            sources=sources,
            stats=stats,
            data=checksum(dest),
            inputs=agenda.tools.lib.base,
            **({"blocked": sorted(blocked)} if a.disjoint else {}),
        ),
    )
    print(stats, flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for k in ("base", "initial", "out"):
        p.add_argument(k, type=Path)
    p.add_argument("--events", type=Path, nargs="+", required=True)
    p.add_argument("--peers", type=Path, nargs="+", default=[])
    p.add_argument("--require-peers", action="store_true")
    p.add_argument(
        "--disjoint",
        action="store_true",
        help="remove all held mature anonymous shapes from fit features and targets",
    )
    run(p.parse_args())
