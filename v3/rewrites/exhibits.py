"""Cross-check lower bounds against every solution and replay selected hard proofs.

Selection is descriptive and never influences a solver. Pick successes outside
the union of all manual solvers where possible. Include the reverse counts.
"""

import argparse
from collections import Counter
from pathlib import Path

from v3.depth.certificates import declarations
from v3.generic.study import save
from v3.generic.transfer import read
from v3.reuse.assets import checksum
from v3.scale.outcomes import results, source
from v3.scale.trial import load_lock, fingerprint
from .audit import approved
from .bounds import counts, lower, strengthened, validate
from .generate import public, question
from .hardness import bucket, checked
from .library import attach, verify
from .proof import TYPES, compiler, goal, submit
from .terms import LAWS, parts


def limits(root, split, items, answers):
    reference = root / "runs" / ("reference_" + split)
    plan = read(reference / "plan.json")
    if plan["public"] != checksum(root / "data" / (split + ".public.jsonl")):
        raise ValueError("changed reference set")
    for item, row in zip(items, approved(reference), strict=True):
        result = row["results"]["reference"]
        if (
            row["id"] != item["id"]
            or not result.get("proof")
            or item["path"] != result["path"]
        ):
            raise ValueError("wrong reference proof")
    if split in ("test", "flatTest", "distantTest"):
        return checked(root, split, items, answers)
    rows, checks = [], Counter()
    for i, row in enumerate(items):
        q = question(row)
        raw = lower(q)
        # Unlike the panels selected by a lower bound, fully expanded
        # squares are sampled by width alone. Compute their bounds here.
        if split == "limitTest" and "required" not in row:
            if q.kind != "square" or len(q.start) != 95 or row["leaves"] != 48:
                raise ValueError("incorrect full-width challenge")
        elif row["required"] != raw:
            raise ValueError("incorrect supplied bound")
        level = strengthened(q)
        rows.append(dict(id=q.key(), kind=q.kind, raw=raw, limit=level))
        for name, path in [
            ("reference", row["path"]),
            *((k, r[i]["path"]) for k, r in answers.items()),
        ]:
            if path is not None:
                if not validate(raw, path) <= level <= len(path):
                    raise ValueError("failed lower bound")
                checks[name] += 1
    return rows, dict(
        n=len(rows), hist=Counter(r["limit"] for r in rows), checked=checks
    )


def performance(subset, policy, controls, solved, uncertain):
    n = len(subset)
    best = max(controls, key=lambda k: len(subset & solved[k]))
    union = set().union(*(solved[k] for k in controls)) & subset
    model = subset & solved[policy]
    return dict(
        n=n,
        solved=len(model),
        best=best,
        best_score=len(solved[best] & subset),
        any_control=len(union),
        model_only=len(model - union),
        control_only=len(union - model),
        neither=n - len(model | union),
        model_only_even_if_overflows_solved=len(model - union - uncertain),
    )


def describe(root, file, panel):
    lock = load_lock(root, file)
    spec = lock["spec"]
    split = spec["panels"][panel]["split"]
    policy = spec["policy_model"] + "." + spec["panels"][panel]["policy"]
    items = source(root, split, True)
    data, _, controls = results(root, lock, panel, items)
    limits_by_id, summary = limits(root, split, items, data)
    solved = {
        k: {i for i, row in enumerate(values) if row.get("proof")}
        for k, values in data.items()
    }
    disputed = {i for k in controls for i, r in enumerate(data[k]) if "overflow" in r}
    summary["overflow_ids"] = [items[i]["id"] for i in sorted(disputed)]
    summary["control_count"] = len(controls)
    summary["by_bound"] = {}
    regions = set(range(len(items)))
    all_hand = set().union(*(solved[k] for k in controls))
    for label in ["all", *sorted(set(bucket(x["limit"]) for x in limits_by_id))]:
        subset = {
            i
            for i in regions
            if label == "all" or bucket(limits_by_id[i]["limit"]) == label
        }
        summary["by_bound"][label] = performance(
            subset, policy, controls, solved, disputed
        )
    summary["by_kind"] = {}
    examples = {}
    if panel != "extra":
        for kind in sorted({r["kind"] for r in items}):
            subset = {i for i in regions if items[i]["kind"] == kind}
            summary["by_kind"][kind] = performance(
                subset, policy, controls, solved, disputed
            )
            active = solved[policy] & subset
            if not active:
                continue

            def rank(i):
                return (
                    int(i not in (all_hand | disputed)),
                    limits_by_id[i]["limit"],
                    -len(items[i]["start"] + items[i]["target"]),
                    items[i]["id"],
                )

            index = max(active, key=rank)
            key = split + "_" + kind
            row, result = items[index], data[policy][index]
            examples[key] = dict(
                public=public(question(row)),
                path=result["path"],
                label=result["proof"],
                policy=policy,
                expanded=result["expanded"],
                cap=spec["panels"][panel]["cap"],
                reference_length=len(row["path"]),
                reference_different=result["path"] != row["path"],
                training_free_solved=[k for k in controls if index in solved[k]],
                training_free_count=len(controls),
                overflow=index in disputed,
                raw=limits_by_id[index]["raw"],
                bound=limits_by_id[index]["limit"],
            )
    return summary, examples


def replay(root, folder, cases, exe, wsl):
    cert = compiler()
    folder.mkdir(exist_ok=False, parents=True)
    dest = folder / "exhibits.mm"
    illustrated = {}
    with dest.open("wb") as file:
        meta = attach(root, file)
        file.write(("\n${\n" + declarations(TYPES)).encode("ascii"))
        for name, row in cases.items():
            q = question(row["public"])
            if (
                row["public"] != public(q)
                or row["bound"] != strengthened(q)
                or lower(q) != row["raw"]
            ):
                raise ValueError("wrong public observation or bound")
            path = row["path"]
            if not all(type(k) is int for k in path) or not (
                validate(row["raw"], path)
                <= row["bound"]
                <= len(path)
                <= row["expanded"]
                <= row["cap"]
            ):
                raise ValueError("invalid public certificate length")
            terminal = q.replay(path)
            key = submit(cert, q, path)
            fragment = cert.fragments.pop(key)
            if row["label"] != f"depth_rewrite_{q.key()}_{key}" or any(
                x in fragment for x in (" $a ", " $e ", "$[")
            ):
                raise ValueError("different claimed proof or added assumption")
            file.write(fragment.encode("ascii"))
            illustrated[name] = dict(
                row,
                actual=counts(path),
                terminal=terminal,
                assertion=str(goal(q)),
                witness=None if q.kind == "equal" else parts(terminal)[1],
            )
        file.write(b"$}\n")
    result = verify(dest, exe, wsl)
    if result["source"] != meta["source"] or result["verifier"] != meta["verifier"]:
        raise ValueError("wrong verifier or source")
    return dict(
        theorems=illustrated, verification=result, laws=LAWS, library=meta["sha256"]
    )


def main(args):
    if args.replay:
        source_file = read(args.replay)
        report = replay(
            args.root, args.folder, source_file["theorems"], args.metamath, args.wsl
        )
        if any(source_file[k] != report[k] for k in ("theorems", "library")):
            raise ValueError("mismatched replay")
    else:
        audit, all_cases, locks = {}, {}, {}
        for file in args.locks:
            spec = read(file)["spec"]
            locks[file.name] = fingerprint(file)
            for panel in spec["panels"]:
                name = spec["prefix"] + "_" + panel
                summary, cases = describe(args.root, file, panel)
                if name in audit or all_cases.keys() & cases.keys():
                    raise ValueError("duplicate panel")
                audit[name] = summary
                all_cases.update(cases)
                print(name, summary["by_bound"]["all"], flush=True)
        report = replay(args.root, args.folder, all_cases, args.metamath, args.wsl)
        report.update(panels=audit, locks=locks)
    save(args.folder / "exhibits.json", report)
    if args.report:
        save(args.report, report)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("folder", type=Path)
    p.add_argument("--metamath", type=Path, required=True)
    p.add_argument("--wsl", action="store_true")
    p.add_argument("--report", type=Path)
    choice = p.add_mutually_exclusive_group(required=True)
    choice.add_argument("--locks", type=Path, nargs="+")
    choice.add_argument("--replay", type=Path)
    main(p.parse_args())
