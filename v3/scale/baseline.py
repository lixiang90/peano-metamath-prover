"""Paired legacy controls. Model choices, proof trees and graph labels are unavailable."""

import argparse
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from time import perf_counter

from v3.bridges.search import setup
from v3.creation.evaluate import rules, usage, challenge
from v3.generic.study import save
from v3.generic.transfer import read
from v3.pipeline.measure import search
from v3.reuse.assets import checksum
from v3.reuse.certify import Certificates
from v3.rounds.data import public_state

from .certify import publish, questions
from .data import PLAN


def solve(folder, queries, double):
    data, parser, index = setup(folder, "expanded")
    cert = Certificates(data)
    results = []
    for q in queries:
        uid, obs = q["id"], q["observation"]
        target = public_state(obs, parser, uid)
        policies = rules(index, target)
        before = perf_counter()
        direct = search(index, target, cert, *PLAN["primary_budget"])
        direct["us"] = round((perf_counter() - before) * 1e6)
        output = {"direct": direct}
        if double:
            before = perf_counter()
            more = search(index, target, cert, *PLAN["secondary_budget"])
            more["us"] = round((perf_counter() - before) * 1e6)
            output["direct2"] = more
        before = perf_counter()
        first = search(index, target, cert, *PLAN["initial_search"])
        first_us = round((perf_counter() - before) * 1e6)
        if first["won"] and not direct["won"]:
            raise ValueError("inconsistent fixed budget")
        residual = [
            b - x for b, x in zip(PLAN["primary_budget"], usage(first), strict=True)
        ]
        for prefix, base, rem, elapsed in [("", first, residual, first_us)] + (
            [("2", direct, PLAN["primary_budget"], direct["us"])] if double else []
        ):
            for k, options in policies.items():
                name = k + prefix
                if base["won"] or not options:
                    output[name] = dict(base, us=elapsed)
                    continue
                hint = options[0]
                start = perf_counter()
                trial = challenge(index, parser, cert, obs, target, hint, rem)
                output[name] = dict(
                    trial,
                    hint=hint,
                    expanded=base["expanded"] + trial["expanded"],
                    work=base["work"] + trial["work"],
                    us=elapsed + round((perf_counter() - start) * 1e6),
                )
        results.append({"id": uid, "results": output})
    return results, cert.fragments


def batch(args):
    root, queries, double, path = args
    rows, proofs = solve(root, queries, double)
    part = path.with_suffix(".tmp")
    save(part, {"records": rows, "fragments": proofs})
    part.replace(path)
    return path


def baseline(root, split, dest, exe, workers, double):
    rows = questions(root, split)
    caps = {
        name: PLAN["primary_budget"]
        for name in ("direct", "copy", "automatic", "alignment")
    }
    if double:
        caps.update({k + "2": PLAN["secondary_budget"] for k in list(caps)})
    if checksum(exe) != read(root / "warm/plan.json")["verifier"]:
        raise ValueError("verifier changed")
    target = root / "runs" / dest
    target.mkdir(exist_ok=True, parents=True)
    plan = {
        "split": split,
        "caps": caps,
        "public": checksum(root / "data" / f"{split}.public.jsonl"),
    }
    if (target / "plan.json").exists() and read(target / "plan.json") != plan:
        raise ValueError("wrong result folder")
    save(target / "plan.json", plan)
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for family in ("pa", "k2"):
            folder = target / family
            raw = folder / "parts"
            raw.mkdir(exist_ok=True, parents=True)
            if (folder / "verified.json").exists():
                continue
            start = perf_counter()
            group = [q for q in rows if q["family"] == family]
            src = root / "warm" / family
            cert = Certificates(setup(src, "expanded")[0])
            jobs = [
                (src, group[i : i + 8], double, raw / f"{i:05d}.json")
                for i in range(0, len(group), 8)
            ]
            todo = [job for job in jobs if not job[-1].exists()]
            for i, _ in enumerate(pool.map(batch, todo), 1):
                if i % 8 == 0:
                    print(
                        family,
                        i,
                        len(todo),
                        round(perf_counter() - start, 1),
                        flush=True,
                    )
            allrows = []
            for _, batch_rows, _, file in jobs:
                data = read(file)
                if [r["id"] for r in data["records"]] != [q["id"] for q in batch_rows]:
                    raise ValueError("missing result")
                if cert.fragments.keys() & data["fragments"].keys():
                    raise ValueError("label collision")
                cert.fragments.update(data["fragments"])
                allrows.extend(data["records"])
            publish(
                folder,
                cert,
                allrows,
                caps,
                exe,
                {q["id"]: q["observation"] for q in group},
            )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("split")
    p.add_argument("name")
    p.add_argument("--metamath", type=Path, required=True)
    p.add_argument("--workers", type=int, default=6)
    p.add_argument("--double", action="store_true")
    a = p.parse_args()
    baseline(a.root, a.split, a.name, a.metamath, a.workers, a.double)
