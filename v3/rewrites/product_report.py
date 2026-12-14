"""Report training overlap for projected equalities, and account for scoring rows."""

import argparse
from bisect import bisect_left
from pathlib import Path

from v3.generic.study import save
from v3.generic.transfer import read
from v3.reuse.assets import checksum
from v3.scale.trial import fingerprint, jobs, load_lock, validate_plan
from .audit import approved
from .blocks import products
from .generate import load, question
from .product_audit import ARMS

HERE = Path(__file__).parent


class Keys:
    def __init__(self, path, digest, count):
        if path.stat().st_size != 16 * count or checksum(path) != digest:
            raise ValueError("incorrect product index")
        self.data = path.read_bytes()

    def __len__(self):
        return len(self.data) // 16

    def __getitem__(self, i):
        return self.data[i * 16 : i * 16 + 16]

    def __contains__(self, id):
        key = bytes.fromhex(id)
        i = bisect_left(self, key)
        return i < len(self) and self[i] == key


def comparisons(folder, root):
    index = read(folder / "manifest.json")
    first = index[ARMS["raw"]]
    keys = {"roots": Keys(folder / "roots.bin", first["root_digest"], first["roots"])}
    for arm, tag in ARMS.items():
        row = index[tag]
        if (
            row["manifest"] != checksum(root / "packs" / tag / "manifest.json")
            or row["root_digest"] != first["root_digest"]
        ):
            raise ValueError("changed training pack or questions")
        keys[arm] = Keys(folder / (tag + ".bin"), row["sha256"], row["unique"])
    return keys, index


def summarize(outcomes, keys, excluded=None):
    ids = [
        [q.key() for _, q in products(r["intermediate"], r["subgoal"])]
        for r in outcomes
    ]
    n = len(outcomes)
    wins = [bool(r.get("proof")) for r in outcomes]
    total = sum(map(len, ids))
    counts = {}
    common = set()
    for arm, binary in keys.items():
        hits = [[t for t in row if t in binary] for row in ids]
        common.update(i for i, r in enumerate(hits) if r)
        counts[arm] = dict(
            products=sum(map(len, hits)),
            problems=sum(map(bool, hits)),
            solved_with_match=sum(
                win and bool(hit) for win, hit in zip(wins, hits, strict=True)
            ),
        )
    if excluded is not None:
        excluded.update(common)
    return dict(
        problems=n,
        solved=sum(wins),
        unequal_products=total,
        distinct_products=len({t for row in ids for t in row}),
        expanded=sum(r["expanded"] for r in outcomes),
        layout_steps=sum(r["overhead"] for r in outcomes),
        matches=counts,
        without_any=n - len(common),
        solved_without_any=sum(win and i not in common for i, win in enumerate(wins)),
    )


def run(root, folder, dest, dev=False):
    keys, header = comparisons(folder, root)
    split = "limitDev" if dev else "limitTest"
    report = dict(split=split, training=header, runs={})
    items = load(root / "data", split, visible=True)
    tasks = {}
    if dev:
        tasks["parent"] = ("rootDev_parent", "borrowLocal")
    else:
        lock = load_lock(root, HERE / "root_lock.json")
        spec = lock["spec"]
        report["lock"] = fingerprint(HERE / "root_lock.json")
        for job in jobs(spec):
            role = job["role"]
            if role in {"parent", *ARMS}:
                plan = validate_plan(root, lock, job)
                if job["split"] != split or plan["methods"] != [
                    spec["panels"]["primary"]["policy"]
                ]:
                    raise ValueError("expected the same policy for all four weights")
                tasks[role] = (job["name"], job["methods"][0])
    excluded = set()
    for role, (name, method) in tasks.items():
        d = root / "runs" / name
        rows = approved(d)
        plan = read(d / "plan.json")
        if plan["public"] != checksum(root / "data" / (split + ".public.jsonl")):
            raise ValueError("incorrect inputs")
        values = []
        for row, item in zip(rows, items, strict=True):
            q = question(item)
            if row["id"] != q.key():
                raise ValueError("incorrect problem order")
            val = row["results"][method]
            if val.get("proof") and q.replay(val["path"]) != val["destination"]:
                raise ValueError("wrong witness")
            values.append(val)
        obs = summarize(values, keys, excluded)
        obs.update(
            method=method,
            network_rows=plan["total_network_rows"],
            ranking_rows=plan["ranking_rows"],
            methods_in_timing=plan["methods"],
            seconds=plan["seconds"],
            outcomes=checksum(d / "outcomes.jsonl"),
        )
        report["runs"][role] = obs
        print(
            role,
            obs["solved"],
            obs["solved_without_any"],
            obs["without_any"],
            obs["network_rows"],
            obs["ranking_rows"],
        )
    if not dev:
        from v3.scale.outcomes import results, source
        from v3.scale.score import metric

        gold = source(root, split, True)
        data, _, controls = results(root, lock, "primary", gold)
        chosen = spec["policy_model"] + "." + spec["panels"]["primary"]["policy"]
        keep = sorted(set(range(len(items))) - excluded)
        report["common_unmatched"] = dict(n=len(keep))
        if len({gold[i]["seed"] for i in keep}) > 1:
            report["common_unmatched"] = metric(
                gold,
                data,
                keep,
                chosen,
                controls,
                read(HERE / "protocol.json"),
                True,
                False,
            )
    save(dest, report)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("folder", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--dev", action="store_true")
    a = p.parse_args()
    run(a.root, a.folder, a.output, a.dev)
