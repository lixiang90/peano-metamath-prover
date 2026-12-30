"""Paired, seed-clustered policy comparisons on common fresh probes."""

import argparse
from collections import Counter, defaultdict
from pathlib import Path, PureWindowsPath

import numpy as np

from .horizon import read_world
from .records import checksum, load, read, write


def paired(counts, seed=93461, resamples=20000):
    """Micro-average and paired uncertainty. Entire exploration seeds move together."""
    total = Counter()
    for c in counts.values():
        total.update(c)
    active = [x for x in counts.values() if x["n"]]
    if not active:
        return None
    n = len(active)
    differences = np.array([x["gain"] - x["loss"] for x in active], dtype=int)
    sizes = np.array([x["n"] for x in active], dtype=int)
    observed = int(differences.sum())
    # Exact two-sided paired sign randomization via convolution.
    distribution = Counter({0: 1})
    for x in differences.tolist():
        expanded = Counter()
        for d, k in distribution.items():
            expanded[d + x] += k
            expanded[d - x] += k
        distribution = expanded
    p = sum(k for d, k in distribution.items() if abs(d) >= abs(observed)) / 2**n
    rng = np.random.default_rng(seed)
    take = rng.integers(0, n, size=(resamples, n))
    delta = differences[take].sum(1) / sizes[take].sum(1)
    return dict(
        **total,
        net=observed,
        delta=float(observed / total["n"]),
        clusters=n,
        better=int((differences > 0).sum()),
        worse=int((differences < 0).sum()),
        tied=int((differences == 0).sum()),
        ci=np.quantile(delta, [0.025, 0.975]).tolist() if n >= 3 else None,
        sign_flip=p,
        by_seed={str(s): dict(z) for s, z in counts.items()},
    )


def evaluate(folder):
    report = read(folder / "complete.json")
    if report["plan"] != checksum(folder / "plan.json"):
        raise ValueError("changed evaluation plan")
    plan = read(folder / "plan.json")
    outcomes = {}
    info = {}
    for job in plan["jobs"]:
        path = folder / job["name"]
        if report["results"][job["name"]] != checksum(path / "result.json"):
            raise ValueError("altered endpoint")
        result = read(path / "result.json")
        ledger = path / "solutions.jsonl.gz"
        if (
            result["ledger"] != checksum(ledger)
            or result["job"] != job
            or result["panel"] != plan["panel"]
        ):
            raise ValueError("changed solutions")
        hits = {r["id"]: r for r in load(ledger)}
        if (
            len(hits) != result["attempted"]
            or sum(bool(r["steps"]) for r in hits.values()) != result["won"]
        ):
            raise ValueError("missing search result")
        k = job["seed"], job["generation"], job["arm"]
        if k in outcomes and (job["arm"] != "initial" or set(outcomes[k]) & hits.keys()):
            raise ValueError("duplicate score")
        outcomes.setdefault(k, {}).update(hits)
        info[k] = job
    return plan, outcomes, info


def locate(job, root):
    """Resolve the last two components under the verified experiment root.

    A restored Windows ledger can be rescored from a different working copy.
    """
    parts = PureWindowsPath(job["world"]).parts[-2:]
    if len(parts) != 2 or any(not p.replace("_", "").replace("-", "").isalnum() for p in parts):
        raise ValueError("invalid trajectory identity")
    path = root.joinpath(*parts)
    if not path.resolve().is_relative_to(root.resolve()):
        raise ValueError("world outside experiment")
    return path


def totals(outcomes, info, root=None):
    result = defaultdict(Counter)
    for (seed, j, arm), job in info.items():
        if arm == "initial":
            continue
        origin = locate(job, root) if root else Path(job["world"])
        data = read_world(origin)
        if data["rounds"][j - 1]["output"] != job["library"]:
            raise ValueError("evaluated another library")
        spec = data["spec"]
        row = result[f"g{j}_{arm}"]
        row["seeds"] += 1
        history = set()
        previous = set()
        useful = set()
        depth = {}
        for g in data["rounds"][:j]:
            row["draw_cap"] += spec["samples"] * spec["graphs"]
            row["raw_draws"] += sum(
                detail.get("random", detail.get("attempts", 0))
                for batch in g["reports"]
                for detail in batch
            )
            for k in ("attempted", "trials", "hypotheses", "solved"):
                row[k] += g[k]
            row["structural"] += g["outcomes"].get("structural", 0)
            row["kept"] += len(g["kept"])
            row["search_cut"] += int(g.get("search_cut", False))
            row["screen_cut"] += int(g.get("screen_cut", False))
            row["committed"] += g.get("committed", g["attempted"])
            row["added_bytes"] += g["added_bytes"]
            row.update(g["search"])
            for k, v in g["screening"].items():
                row["filter_" + k] += v
            for k, v in g["seconds"].items():
                row["seconds_" + k] += v
            for r in load(origin / f"g{g['generation']}.jsonl.gz"):
                calls = set(r["steps"]) & previous
                if r["id"] not in history:
                    row["fresh"] += 1
                    if r["mode"] in ("chart", "structural") and calls:
                        row["reuse_proofs"] += 1
                        useful.update(calls)
                history.add(r["id"])
                n = "closed." + r["id"]
                if n in g["kept"]:
                    depth[n] = 1 + max((depth[p] for p in calls), default=0)
                    row["kept_reusing"] += int(bool(calls))
            previous.update(g["kept"])
        row["depth_sum"] += max(depth.values(), default=0)
        row["reused"] += len(useful)
    return result


def analyze(folder, baseline):
    plan, values, info = evaluate(folder)
    arms = sorted({m for s, j, m in info if m != "initial"})
    if baseline not in arms:
        raise ValueError("missing baseline")
    seeds = sorted({s for s, j, m in info if m != "initial"})
    times = sorted({j for s, j, m in info if m != "initial"})
    anchor = values.get((0, 0, "initial"))
    comparisons = {}
    for j in times:
        grouped = defaultdict(lambda: defaultdict(Counter))
        for seed in seeds:
            systems = {m: values[seed, j, m] for m in arms}
            reference = systems[baseline]
            if anchor:
                systems["initial"] = {i: anchor[i] for i in reference}
            if any(t.keys() != reference.keys() for t in systems.values()):
                raise ValueError("unpaired evaluation tasks")
            for i, r in reference.items():
                direct = any(t[i]["direct"] for t in systems.values())
                sections = [r["mechanism"], "all"]
                if r["mechanism"] in {"mixed", "graph"}:
                    sections.append("outside")
                for group in sections:
                    for m, t in systems.items():
                        z = t[i]
                        k = group, m
                        y = group + "+direct", m
                        for cell in [y] if direct else [k, y]:
                            c = grouped[cell][seed]
                            c["n"] += 1
                            c["reference"] += int(bool(r["steps"]))
                            c["won"] += int(bool(z["steps"]))
                            c["gain"] += int(bool(z["steps"]) and not r["steps"])
                            c["loss"] += int(not z["steps"] and bool(r["steps"]))
                            c["steps"] += len(z["steps"])
                            c["trials"] += len(z["trials"])
                            c["new_use"] += int(any(n.startswith("closed.") for n in z["steps"]))
                            c["search_work"] += z.get("work", 0)
                            c["expanded"] += z.get("expanded", 0)
                            c.update(z["usage"])
                            if anchor:
                                c["over_initial"] += int(
                                    bool(z["steps"]) and not anchor[i]["steps"]
                                )
                                c["below_initial"] += int(
                                    not z["steps"] and bool(anchor[i]["steps"])
                                )
        res = defaultdict(dict)
        for (k, m), rows in sorted(grouped.items()):
            res[k][m] = paired(rows)
        comparisons[f"g{j}"] = res
    return dict(
        panel=plan["panel"],
        sources=checksum(folder / "complete.json"),
        baseline=baseline,
        paired_shards=plan["paired"],
        comparisons=comparisons,
        exploration=totals(values, info, folder.parent),
    )


def run(a):
    report = analyze(a.folder, a.baseline)
    write(a.folder / "analysis.json", report)
    for j, result in report["comparisons"].items():
        for k, rows in result.items():
            if "+" in k:
                continue
            print(
                j,
                k,
                next(iter(rows.values()))["n"],
                {m: (v["won"], v["gain"], v["loss"]) for m, v in rows.items()},
            )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("--baseline", default="short")
    run(p.parse_args())
