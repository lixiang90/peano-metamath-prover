"""Matched large equalities with a random or a left-to-right proof order.

Only consecutive actions on disjoint subtrees may swap. They are moved
together with their exact labels and both programs are independently replayed.
The extra evaluation is distinct from minimumTest and all earlier test sets.
"""

from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from random import Random
import argparse

from v3.generic.study import save
from v3.generic.transfer import read
from v3.reuse.assets import checksum, write
from v3.scale.trial import fingerprint
from .algebra import expanded
from .bounds import lower, validate
from .generate import load, partition, public, scramble
from .minimum import interval, tree
from .terms import SYMBOLS, Question, advance, ends, group, inverse


SETS = {
    "practiceWalk": ("train", 10100000, 128, 64),
    "practiceDev": ("dev", 10200000, 16, 4),
    "practiceTest": ("test", 10300000, 32, 4),
}
ORDERED = "practiceOrder"
HERE = Path(__file__).parent


def ordered_path(q, path):
    """Stable insertion sort of independent steps. Never cross a dependency."""
    states = [q.start]
    for code in path:
        states.append(advance(states[-1], code))
    seen = set(states)
    if len(seen) != len(states):
        raise ValueError("expected a simple original walk")
    actions = []
    count = 0
    for code in path:
        actions.append(code)
        j = len(actions) - 1
        while j:
            a, b = actions[j - 1 : j + 1]
            i, law = divmod(a, 10)
            k = b // 10
            if k >= i:
                break
            # B is strictly to the left of A and does not contain A.
            before, between, after = states[j - 1 : j + 2]
            end = ends(between)[k]
            if end > i:
                break
            delta = len(after) - len(between)
            if len(before) + delta > 95:
                break
            # The second rewrite's new subtree followed by the original
            # suffix preserves exactly the expression on A's site.
            change = after[: end + delta] + before[end:]
            if change in seen:
                break
            seen.remove(between)
            seen.add(change)
            states[j] = change
            actions[j - 1], actions[j] = b, 10 * (i + delta) + law
            j -= 1
            count += 1
    if (
        Counter(a % 10 for a in actions) != Counter(a % 10 for a in path)
        or q.replay(actions) != q.target
        or states[-1] != q.target
    ):
        raise ValueError("reordering changed actions or goal")
    if len(set(states)) != len(states):
        raise ValueError("new cycle after exchanging adjacent moves")
    return actions, count


def sample(job):
    split, seed, quota, reserved = job
    rng = Random(seed)
    items, alternate = [], []
    stats = Counter()
    seen = set(reserved)
    for _ in range(200000):
        stats["draws"] += 1
        size = rng.randint(26, 38)
        t = tree(
            rng, size, rng.sample(SYMBOLS, rng.randint(5, 16)), rng.uniform(0.05, 0.20)
        )
        if "+" not in t:
            continue
        try:
            poly = expanded(t)
        except OverflowError:
            continue
        if not (4 <= len(poly) <= 80 and sum(map(len, poly)) > 48):
            continue
        sig = group(t)
        if partition(sig) != split or sig in seen:
            continue
        seen.add(sig)
        stats["walks"] += 1
        length = rng.randint(40, 64)
        seq, undo = scramble(rng, Question("equal", t, t), length, 95)
        if len(undo) != length:
            continue
        if rng.randrange(2):
            q = Question("equal", seq[-1], t)
            path = list(reversed(undo))
        else:
            q = Question("equal", t, seq[-1])
            path = list(map(inverse, undo))
        bound = lower(q)
        panel = interval(sum(bound.values()))
        if not panel or stats[panel] >= quota:
            continue
        if (
            q.replay(path) != q.target
            or group(q.start) != sig
            or group(q.target) != sig
        ):
            raise ValueError("invalid path")
        validate(bound, path)
        row = dict(
            public(q), seed=seed, path=path, group=sig, panel=panel, required=bound
        )
        items.append(row)
        if split == "train":
            ordered, swaps = ordered_path(q, path)
            stats["moved_steps"] += sum(
                i != j for i, j in zip(ordered, path, strict=True)
            )
            stats["changed"] += int(ordered != path)
            stats["swaps"] += swaps
            alternate.append(dict(row, path=ordered))
        stats[panel] += 1
        stats["actions"] += len(path)
        if len(items) == 2 * quota:
            return items, alternate, stats
    raise ValueError("interval not filled")


def store(data, name, split, items, stats):
    file = data / (name + ".jsonl")
    if file.exists() or len({q["group"] for q in items}) != len(items):
        raise ValueError("existing set or repeated group")
    write(file, items)
    info = dict(
        split=split,
        n=len(items),
        groups=len(items),
        stats=stats,
        sha256=checksum(file),
        required=Counter(sum(r["required"].values()) for r in items),
        laws=Counter(a % 10 for r in items for a in r["path"]),
    )
    if split != "train":
        f = data / (name + ".public.jsonl")
        write(f, [public(Question("equal", r["start"], r["target"])) for r in items])
        info["public"] = checksum(f)
    save(file.with_suffix(".json"), info)
    return info


def generate(root, workers, names, manifest):
    data = root / "data"
    out = read(manifest) if manifest.exists() else {}
    with ProcessPoolExecutor(workers) as pool:
        for name in names:
            split, start, count, quota = SETS[name]
            prev = {
                "train": (),
                "dev": ("dev", "flatDev", "distantDev"),
                "test": ("test", "flatTest", "distantTest", "minimumTest"),
            }[split]
            reserved = {r["group"] for tag in prev for r in load(data, tag)}
            reserved.update(
                group(r["start"]) for r in load(data, "named", visible=True)
            )
            tasks = [(split, i, quota, reserved) for i in range(start, start + count)]
            items, alt = [], []
            stats = Counter()
            for i, (walks, other, c) in enumerate(pool.map(sample, tasks), 1):
                stats.update(c)
                items.extend(walks)
                alt.extend(other)
                if i % 8 == 0 or i == count:
                    print(name, i, len(items), stats["actions"], flush=True)
            out[name] = store(data, name, split, items, stats)
            if split == "train":
                out[ORDERED] = store(data, ORDERED, split, alt, stats)
                if out[ORDERED]["laws"] != out[name]["laws"]:
                    raise ValueError("unmatched law counts")
            save(manifest, out)


def design():
    original = HERE / "frozen.json"
    old = read(original)
    panel = old["spec"]["panels"]["primary"]
    methods = {"model": ["parts"], "random": ["parts"], "prior": ["parts"]}
    methods.update({k: v for k, v in panel["runs"].items() if k.startswith("hand")})
    return dict(
        track="rewrites",
        prefix="practice",
        policy_model="model",
        weights={
            "model": "leftOrder/last",
            "random": "originalOrder/last",
            "prior": old["spec"]["weights"]["model"],
        },
        panels={
            "primary": dict(
                panel, split="practiceTest", runs=methods, cap=64, batch=128
            )
        },
        original_lock=fingerprint(original),
        bounds=fingerprint(HERE / "bounds.py"),
        generator=fingerprint(Path(__file__)),
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("spec", type=Path)
    p.add_argument("manifest", type=Path)
    p.add_argument(
        "--sets",
        nargs="+",
        choices=list(SETS),
        default=["practiceDev", "practiceTest", "practiceWalk"],
    )
    p.add_argument("--workers", type=int, default=6)
    a = p.parse_args()
    save(a.spec, design())
    generate(a.root, a.workers, a.sets, a.manifest)
