"""Cross policy and library treatments without confusing them with each other."""

import argparse
from pathlib import Path
from .audit import verify_ledger, comparison, bins
from .core import Arena
from .evaluate import panel
from .memory import intervention
from .records import guard, read, write, check_time


def study(a):
    locations = [a.root / (a.prefix + n) for n in a.treatments]
    extras = [None if n == "-" else a.root / n for n in a.files]
    guard(
        a.base,
        a.panel,
        a.out,
        *locations,
        *([a.counts] if a.counts else []),
        *(p for p in extras if p),
    )
    path = a.panel / "questions.jsonl.gz"
    audit = read(a.panel / "audit.json")
    queries = panel(path)
    common = None
    results = {}
    libs = {}
    info = {}
    flat = {}
    for n, folder, extra in zip(a.treatments, locations, extras, strict=True):
        lib = Arena(a.base, extra)
        rows, meta = verify_ledger(lib, path, folder)
        fixed = [
            meta[k] for k in ("limit", "work", "checks", "queries", "prior", "benefit", "methods")
        ]
        if common is not None and common != fixed:
            raise ValueError("network, selection or budget drift")
        common = fixed
        libs[n] = lib
        results[n] = rows
        info[n] = meta
        flat.update({f"{n}_{k}": v for k, v in rows.items()})
        print("replayed", n, {k: t["solved"] for k, t in meta["results"].items()}, flush=True)
        check_time()
    treatments = {}
    pairs = {}
    if a.counts:
        n = a.treatments[-1]
        rates, rate_info = verify_ledger(libs[n], path, a.counts)
        if (rate_info["limit"], rate_info["work"]) != tuple(common[:2]):
            raise ValueError("incompatible count control")
        if set(rates) & set(results[n]):
            raise ValueError("duplicate control")
        info["counts"] = rate_info
        for label, rows in rates.items():
            tag = n + "_" + label
            flat[tag] = rows
            for left in results[n]:
                pairs[f"{n}_{left}/{tag}"] = ([n + "_" + left], [tag])
    for j, n in enumerate(a.treatments):
        for left, right in [
            ("E2", "K1"),
            ("K1", "heuristic"),
            ("E2", "short"),
            ("F", "E2"),
            ("F", "heuristic"),
            ("F", "short"),
        ]:
            if left in results[n] and right in results[n]:
                pairs[f"{n}_{left}/{n}_{right}"] = ([f"{n}_{left}"], [f"{n}_{right}"])
        for previous in a.treatments[:j]:
            newer, older = libs[n], libs[previous]
            if not newer.text.startswith(older.text):
                raise ValueError("non-nested libraries")
            for method in results[n]:
                key = f"{n}_{method}/{previous}_{method}"
                pairs[key] = ([f"{n}_{method}"], [f"{previous}_{method}"])
                report = intervention(
                    newer, older, queries, results[previous][method], results[n][method], audit
                )
                treatments[key] = report
    groups = bins(audit)
    for k, r in audit.items():
        if "source" in r:
            groups.setdefault("source_" + r["source"], []).append(k)
    sections = {}
    if all("extended" in x for x in audit.values()):
        for k, v in audit.items():
            groups["expanded_source" if v["extended"] else "original_source"].append(k)
            if v["uses_extra"]:
                groups["uses_extra"].append(k)
    for label, subset in groups.items():
        comp = {}
        if label in (
            "all",
            "expanded_source",
            "original_source",
            "uses_extra",
            "strict",
        ) or label.startswith("source_"):
            for name, (left, right) in pairs.items():
                comp[name] = comparison(flat, audit, subset, left, right)
        sections[label] = dict(
            n=len(subset),
            solved={n: sum(rows[k]["won"] for k in subset) for n, rows in flat.items()},
            comparisons=comp,
        )
    write(a.out, dict(verified=info, groups=sections, treatments=treatments))
    print(
        "policy gain",
        [
            (k, c["delta_pp"])
            for k, c in sections["all"]["comparisons"].items()
            if "E2" in k and "K1" in k
        ],
        flush=True,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for field in ("base", "root", "panel", "out"):
        p.add_argument(field, type=Path)
    p.add_argument("--counts", type=Path)
    p.add_argument("--prefix", required=True)
    p.add_argument("--treatments", nargs="+", required=True)
    p.add_argument("--files", nargs="+", required=True)
    study(p.parse_args())
