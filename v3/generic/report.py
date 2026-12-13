"""Reopen certified runs, compare at equal sample size and export a balanced diagnostic set."""

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import json
from math import comb
from pathlib import Path
from statistics import median
from types import SimpleNamespace

from metamath_generator.token_mm import TokenDatabase, TokenHypothesis
from .study import save
from .trace import digest, profile, trace
from .transfer import read


def topology(tree):
    """Erase all rule labels, retaining the distinction between public and proved leaves."""
    if not isinstance(tree, tuple):
        return "open"
    return tuple(topology(t) for t in tree[1])


def compress(tree):
    """Erase repeated runs of the very same unary operation, for sampling only."""
    if not isinstance(tree, tuple):
        return "open"
    label, children = tree
    if not children:
        return "leaf"
    while (len(children) == 1 and isinstance(children[0], tuple)
           and children[0][0] == label and len(children[0][1]) == 1):
        children = children[0][1]
    return label, tuple(compress(child) for child in children)


def equal_size(values, k):
    """Expected distinct values after uniform sampling without replacement."""
    hist, n = Counter(values), len(values)
    return round(sum(1-comb(n-c, k)/comb(n, k) for c in hist.values()), 2)


def lines(path):
    with path.open(encoding="utf-8") as file:
        for line in file:
            yield json.loads(line)


def inspect_batch(folder):
    info = read(folder/"run.json")
    file = folder/"generated.mm"
    if info["verification"] != "official" or sha256(file.read_bytes()).hexdigest() != info["sha256"]:
        raise ValueError("unverified or changed batch")
    db = TokenDatabase.from_file(file)
    active = {}
    tokens = db.source_tokens
    for i, t in enumerate(tokens):
        if t == "$f" and i+2 < len(tokens):
            active[tokens[i-1]] = TokenHypothesis(tokens[i-1], "$f", tuple(tokens[i+1:i+3]))
    g = SimpleNamespace(floating=active, assertions=db.assertions)
    templates, rows = {}, []
    for raw, row in zip(lines(folder/"theorems.jsonl"), lines(folder/"audit.jsonl"), strict=True):
        a = db.assertions[raw["label"]]
        tree, parts, _ = trace(g, a, raw["proof"], templates)
        templates[a.label] = tree
        if a.label != row["id"] or row["shape"] != profile(tree)["shape"]:
            raise ValueError("proof structure changed")
        row["topology"] = digest(topology(tree))
        row["compressed"] = digest(compress(tree))
        if row["cut"]:
            formula = db.assertions[a.label+"-cut"].expression
            bridge = next(p for p in parts if p.expr == formula and isinstance(p.tree, tuple) and p.tree[1])
            row["producer"] = bridge.tree[0]
        row["seed"] = info["seed"]
        rows.append(row)
    return info, rows


def summary(rows, runs, k):
    cuts = [r for r in rows if r["cut"]]
    def tally(key):
        hist = Counter(r[key] for r in cuts)
        return {"distinct": len(hist), "expected": equal_size([r[key] for r in cuts], k),
                "effective": round(len(cuts)**2/sum(n*n for n in hist.values()), 2) if cuts else 0}
    secs = sum(r["with_audit_s"] for r in runs)
    return {"attempts": sum(r["steps"] for r in runs), "generated": sum(r["all_generated"] for r in runs),
            "judgments": len(rows), "direct": dict(Counter(r["direct"] for r in rows)),
            "cuts": len(cuts), "per_seed": [sum(r["seed"] == p["seed"] for r in cuts) for p in runs],
            "closed": sum(not r["premises"] for r in cuts),
            "multiple_matches": sum(r["multi"] for r in cuts),
            "noncopy": sum(r["hidden"] for r in cuts),
            "different_rules": len({rule for r in cuts for rule in r["rules"]}),
            "different_edges": len({tuple(t) for r in cuts for t in r["edges"]}),
            "dominant_roots": Counter(r["root"] for r in cuts).most_common(5),
            "depths": dict(sorted(Counter(r["depth"] for r in cuts).items())),
            "median_public_tokens": median(r["tokens"] for r in cuts) if cuts else None,
            "equal_n": k, **{key: tally(key) for key in ("problem", "proof", "shape", "topology", "compressed")},
            "generation_s": round(sum(r["generation_s"] for r in runs), 3),
            "generation_and_audit_s": round(secs, 3),
            "cuts_per_worker_second": round(len(cuts)/secs, 2),
            "certificate_batches": {r["seed"]: r["sha256"] for r in runs}}


def archive(out, source, candidates, folders):
    """Keep useful intermediates in the working pool. Thin only the exported training view."""
    examples = {}
    for (mode, seed), folder in folders.items():
        for row in lines(folder/"cuts.jsonl"):
            examples[mode, seed, row["metadata"]["id"]] = row
    keys, shapes, counts, original = set(), set(), Counter(), []
    score = lambda r: (not r["hidden"], not r["multi"], bool(r["premises"]), r["tokens"],
                       r["problem"], r["mode"], r["seed"], r["id"])
    with (out/f"{source}.jsonl").open("x", encoding="utf-8", newline="\n") as f:
        for r in sorted(candidates, key=score):
            if r["problem"] in keys or r["shape"] in shapes or counts[r["topology"]] >= 2:
                continue
            keys.add(r["problem"])
            shapes.add(r["shape"])
            counts[r["topology"]] += 1
            original.append(r)
            item = examples[r["mode"], r["seed"], r["id"]]
            item["metadata"].update({k: r[k] for k in ("mode", "seed", "topology", "depth", "hidden")})
            f.write(json.dumps(item, separators=(",", ":"))+"\n")
    def distribution(rows):
        pairs = Counter((r["root"], r["producer"]) for r in rows)
        return {"examples": len(rows), "root_counts": dict(Counter(r["root"] for r in rows)),
                "roles": len(pairs), "largest_role_count": max(pairs.values(), default=0),
                "effective_roles": round(len(rows)**2/sum(v*v for v in pairs.values()), 2) if pairs else 0,
                "noncopy": sum(r["hidden"] for r in rows),
                "topologies": len({r["topology"] for r in rows})}

    # Round robin over the source roots of the final goal and proposed subgoal.
    # Neither is a generated lemma ID. The pair need not be an adjacent edge.
    buckets = defaultdict(list)
    for r in sorted(candidates, key=score, reverse=True):
        buckets[r["root"], r["producer"]].append(r)
    chosen, used, compressed, bare = [], set(), set(), Counter()
    order = sorted(buckets, key=lambda pair: (len(buckets[pair]), pair))
    balanced = out/f"{source}-balanced.jsonl"
    with balanced.open("x", encoding="utf-8", newline="\n") as f:
        for _ in range(8):
            for pair in order:
                while buckets[pair]:
                    r = buckets[pair].pop()
                    if r["problem"] in used or r["compressed"] in compressed or bare[r["topology"]] >= 2:
                        continue
                    chosen.append(r)
                    used.add(r["problem"])
                    compressed.add(r["compressed"])
                    bare[r["topology"]] += 1
                    ex = examples[r["mode"], r["seed"], r["id"]]
                    ex["metadata"].update({k: r[k] for k in ("mode", "seed", "topology", "depth", "hidden",
                                                             "compressed", "root", "producer")})
                    f.write(json.dumps(ex, separators=(",", ":"))+"\n")
                    break
    return {**distribution(original), "sha256": sha256((out/f"{source}.jsonl").read_bytes()).hexdigest(),
            "balanced": {**distribution(chosen), "sha256": sha256(balanced.read_bytes()).hexdigest()}}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("out", type=Path)
    p.add_argument("pools", type=Path, nargs="+")
    args = p.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    configs = [read(d/"manifest.json") for d in args.pools]
    first = configs[0]
    if any(c[k] != first[k] for c in configs for k in ("verifier", "sources", "config", "seeds", "steps", "head")):
        raise ValueError("experiments have different budgets, seeds or sources")
    result = {"config": first, "modes": [m for c in configs for m in c["modes"]], "systems": {}}
    if len(set(result["modes"])) != len(result["modes"]):
        raise ValueError("overlapping modes")
    for source in first["sources"]:
        groups, runs, folders = defaultdict(list), defaultdict(list), {}
        for pool, cfg in zip(args.pools, configs):
            for mode in cfg["modes"]:
                for seed in cfg["seeds"]:
                    folder = pool/source/mode/str(seed)
                    info, rows = inspect_batch(folder)
                    if (info["mode"], info["seed"], info["steps"]) != (mode, seed, cfg["steps"]):
                        raise ValueError("batch metadata mismatch")
                    runs[mode].append(info)
                    groups[mode].extend(dict(r, mode=mode) for r in rows)
                    folders[mode, seed] = folder
        hashes = {r["source_hash"] for batch in runs.values() for r in batch}
        if len(hashes) != 1:
            raise ValueError("changed source")
        k = min(sum(r["cut"] for r in rows) for rows in groups.values())
        metrics = {m: summary(rows, runs[m], k) for m, rows in groups.items()}
        selected = archive(args.out, source, [r for rows in groups.values() for r in rows if r["cut"]], folders)
        result["systems"][source] = {"source_hash": hashes.pop(), "modes": metrics, "archive": selected}
        print(source, k, selected["examples"], {m: row["topology"]["expected"] for m, row in metrics.items()})
    save(args.out/"results.json", result)


if __name__ == "__main__":
    main()
