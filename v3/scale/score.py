"""Paired inference and proof diagnostics for a frozen benchmark.

Each control receives one full budget for its own attempt. Success by a union
of controls is descriptive and never used as a single method's earned score.
"""

import argparse
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean, median

from v3.generic.study import save
from v3.generic.transfer import read
from v3.reuse.assets import checksum

from .comparison import paired
from .outcomes import results, source
from .trial import HERE, fingerprint, load_lock


def quantiles(values):
    if not values:
        return None
    return dict(
        min=min(values),
        max=max(values),
        median=median(values),
        mean=round(mean(values), 4),
    )


def nonliteral(fact, observation):
    # Exact token boundaries, never match substrings of variable names.
    padded = " " + fact + " "
    return not any(
        padded in " " + s + " " for s in [observation["goal"], *observation["premises"]]
    )


def status(result):
    return bool(result.get("proof"))


def details(items, results, arithmetic):
    successful = [(q, r) for q, r in zip(items, results, strict=True) if status(r)]
    measure = "edges" if arithmetic else "work"
    costs = {
        k: dict(
            total=sum(r[k] for r in results),
            solved=sum(r[k] for _, r in successful),
            summary=quantiles([r[k] for r in results]),
        )
        for k in ("expanded", measure)
    }
    if "us" in results[0]:
        costs["cpu_worker_seconds"] = round(sum(r["us"] for r in results) / 1e6, 4)
    summary = dict(n=len(results), wins=len(successful), costs=costs)
    if arithmetic and any(r.get("branch") for r in results):
        summary["routes"] = Counter(r.get("branch", "other") for r in results)
        summary["routes_solved"] = Counter(
            r.get("branch", "other") for _, r in successful
        )
    if not successful:
        return summary
    if arithmetic:
        paths = [len(r["path"]) for q, r in successful]
        summary.update(
            path=quantiles(paths),
            path_hist=Counter(paths),
            shorter=sum(len(r["path"]) < len(q["path"]) for q, r in successful),
            different=sum(r["path"] != q["path"] for q, r in successful),
            move_names=Counter(k % 10 for _, r in successful for k in r["path"]),
            bidirectional=sum(bool(r.get("reverse")) for q, r in successful),
        )
    elif "program" in successful[0][1]:
        heights = [r["depth"] for q, r in successful]
        middle = [r["middle"] for _, r in successful]
        novel = [
            [x for x in r["middle"] if nonliteral(x, q["observation"])]
            for q, r in successful
        ]
        summary.update(
            depth=quantiles(heights),
            depth_hist=Counter(heights),
            rule_steps=quantiles([len(r["steps"]) for _, r in successful]),
            program=quantiles([len(r["program"]) for _, r in successful]),
            used_assumptions=Counter(
                len({t for t in r["program"] if t.startswith("@")})
                for _, r in successful
            ),
            with_intermediate=sum(map(bool, middle)),
            with_nonliteral=sum(map(bool, novel)),
            with_nonliteral_no_dummy=sum(
                any("scale-dummy-" not in x for x in m) for m in novel
            ),
            distinct_intermediate_strings=len({x for m in middle for x in m}),
            top_rule_count=len({r["program"][0] for _, r in successful}),
            rules=len({s for _, r in successful for s in r["steps"]}),
            strategies=Counter(r.get("branch", "fixed") for q, r in successful),
        )
        if "steps" in successful[0][0]:
            summary["different"] = sum(
                q["steps"] != r["program"] for q, r in successful
            )
        if "depth" in successful[0][0]:
            summary["shallower"] = sum(r["depth"] < q["depth"] for q, r in successful)
    return summary


def groups(items, arithmetic):
    main = defaultdict(list)
    cross = defaultdict(list)
    for i, q in enumerate(items):
        panel = q["panel"]
        main["all"].append(i)
        main[panel].append(i)
        family = q["kind" if arithmetic else "family"]
        cross[family].append(i)
        cross[panel + "/" + family].append(i)
        if not arithmetic and "overlap" in q:
            f = q["overlap"]
            if not (f["internal"] or f["used_context"]):
                main["clean"].append(i)
                main[panel + "/clean"].append(i)
                for key in ("goal_shape", "proof_shape", "shape"):
                    if not f[key]:
                        main["clean_new_" + key].append(i)
                        main[panel + "/clean_new_" + key].append(i)
        if "depth" in q:
            cross["ref_depth_" + str(q["depth"])].append(i)
    return main, cross


def by_seed(seeds, flags):
    rows = defaultdict(Counter)
    for i, seed in enumerate(seeds):
        rows[seed]["n"] += 1
        for k, hits in flags.items():
            rows[seed][k] += hits[i]
    keys = ["n", *flags]
    return dict(
        columns=["seed", *keys],
        rows=[[s, *(rows[s][k] for k in keys)] for s in sorted(rows)],
    )


def metric(items, answers, indices, policy, controls, protocol, full, compact):
    flags = {k: [status(rows[i]) for i in indices] for k, rows in answers.items()}
    scores = {k: sum(hits) for k, hits in flags.items()}
    base = max(controls, key=scores.get)
    wins = flags[policy]
    unique = [
        i for i, w in enumerate(wins) if w and not any(flags[k][i] for k in controls)
    ]
    out = dict(
        n=len(indices),
        counts=scores,
        best_fixed=base,
        model_only_vs_all=len(unique),
        delta_pp=round(100 * (scores[policy] - scores[base]) / len(indices), 5),
    )
    if compact:
        return out
    measure = "depth" if "family" in items[0] else "path"

    def depth(i):
        v = answers[policy][indices[i]][measure]
        return v if type(v) is int else len(v)

    successful = [i for i, w in enumerate(wins) if w]
    out.update(
        actual=quantiles([depth(i) for i in successful]),
        beyond_all_actual=quantiles([depth(i) for i in unique]),
    )
    if "seed" not in items[0]:
        return out
    seeds = [items[i]["seed"] for i in indices]
    if len(set(seeds)) < 2:
        return out
    test = paired(seeds, flags, policy, controls, protocol)
    if full:
        out["clusters"] = by_seed(seeds, flags)
    else:
        test.pop("comparisons")
    out["paired"] = test
    return out


def score(root, lock, panel, overlap=None):
    spec = lock["spec"]
    config = spec["panels"][panel]
    track = spec["track"]
    arithmetic = track == "rewrites"
    split = config["split"]
    policy = spec["policy_model"] + "." + config["policy"]
    items = source(root, split, arithmetic, overlap)
    data, proofs, controls = results(root, lock, panel, items)
    protocol = read(HERE.parent / track / "protocol.json")
    if split in ("frontierTest", "distantTest"):
        protocol = read(HERE.parent / track / split.replace("Test", "_protocol.json"))
    elif split == "flatTest":
        protocol = read(HERE.parent / track / "expanded_protocol.json")
    if any(not (len(items) == len(row)) for row in data.values()) or policy not in data:
        raise ValueError("unpaired policy")
    main, other = groups(items, arithmetic)
    detailed = {"all", *(q["panel"] for q in items)}
    if split in ("test", "shuffledTest"):
        detailed.update(["clean", "main/clean", "main/clean_new_shape"])
    summaries = {}
    same = {}
    for tag, ix in main.items():
        source_set = tuple(ix)
        if source_set in same:
            summaries[tag] = dict(same_as=same[source_set], n=len(ix))
            continue
        same[source_set] = tag
        m = metric(items, data, ix, policy, controls, protocol, tag in detailed, False)
        if tag in detailed:
            rows = [items[i] for i in ix]
            m["policy_proofs"] = details(
                rows, [data[policy][i] for i in ix], arithmetic
            )
            m["best_costs"] = details(
                rows, [data[m["best_fixed"]][i] for i in ix], arithmetic
            )["costs"]
        summaries[tag] = m
    cross = {
        tag: metric(items, data, ix, policy, controls, protocol, False, True)
        for tag, ix in other.items()
    }
    diagnostics = {k: details(items, rows, arithmetic) for k, rows in data.items()}
    comparisons = {}
    if "seed" in items[0]:
        seeds = [r["seed"] for r in items]
        flags = {k: list(map(status, rows)) for k, rows in data.items()}
        for key in data.keys() - set(controls) - {policy}:
            comparisons[key] = paired(seeds, flags, policy, [key], protocol)["vs_best"]
    # Secondary candidates were explicitly designated before test inference.
    # They never enter the selection of a training-free baseline or replace the
    # ordinary model, including on the fully distributed polynomial panel.
    alternate = {}
    for k in ("adaptive.planned", "expert.first"):
        if k in data:
            alternate[k] = metric(
                items, data, main["all"], k, controls, protocol, False, False
            )
    summary = dict(
        policy=policy,
        secondary_vs_controls=alternate,
        controls=controls,
        cap=config["cap"],
        split=split,
        n=len(items),
        groups=summaries,
        cells=cross,
        overall=diagnostics,
        other_learned=dict(sorted(comparisons.items())),
    )
    return summary, proofs, items, data


def pair_views(old, new, full):
    """Only on the common parent IDs. Do not treat a duplicate view as a new draw."""
    before = {q["id"]: status(r) for q, r in old}
    pairs = []
    for q, r in new:
        parent = q.get("original_id", q.get("parent", q["id"]))
        pairs.append((before[parent], status(r), q["panel"]))
    result = {}
    for key in ["all", *sorted({v[2] for v in pairs})]:
        matched = [(x, y) for x, y, k in pairs if key == "all" or key == k]
        result[key] = dict(
            n=len(matched),
            original=sum(x for x, y in matched),
            changed=sum(y for x, y in matched),
            gained=sum(y and not x for x, y in matched),
            lost=sum(x and not y for x, y in matched),
        )
    if full and result["all"]["n"] != len(before):
        raise ValueError("unpaired variant")
    return result


def report(root, file, out, labels, panels):
    lock = load_lock(root, file)
    spec = lock["spec"]
    arithmetic = spec["track"] == "rewrites"
    if (
        not arithmetic
        and not spec.get("development")
        and (not labels or checksum(labels) != spec["audit"])
    ):
        raise ValueError("wrong or missing leakage audit")
    proven = {}
    comparisons = {}
    variants = {}
    keys = panels or list(spec["panels"])
    for panel in keys:
        result, records, items, data = score(root, lock, panel, labels)
        comparisons[panel] = result
        repeated = proven.keys() & records.keys()
        if any(proven[k] != records[k] for k in repeated):
            raise ValueError("changed proof between comparisons")
        proven.update(records)
        e = result["groups"]["all"]
        print(
            panel,
            result["policy"],
            e["counts"][result["policy"]],
            "/",
            result["n"],
            e["best_fixed"],
            e["counts"][e["best_fixed"]],
            e["delta_pp"],
            flush=True,
        )
        variants[panel] = list(zip(items, data[result["policy"]], strict=True))
    paired_views = {}
    for tag in keys:
        cfg = spec["panels"][tag]
        if cfg.get("from") in variants:
            paired_views[tag] = pair_views(
                variants[cfg["from"]], variants[tag], not cfg.get("subset")
            )
    record = out.with_name(out.stem + "_verification.json")
    save(record, proven)
    save(
        out,
        dict(
            lock=fingerprint(file),
            verification=fingerprint(record),
            complete=set(keys) == spec["panels"].keys(),
            panels=comparisons,
            paired_views=paired_views,
        ),
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("lock", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--audit", type=Path)
    p.add_argument("--panels", nargs="+")
    a = p.parse_args()
    report(a.root, a.lock, a.output, a.audit, a.panels)
