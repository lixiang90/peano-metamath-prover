"""Audit visible goals, program shapes and reconstructed subproofs in training.

This is a read-only diagnostic. It never passes test IDs or results back to
the policy, search or training. An exact root match is a hard failure.
"""

import argparse
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from itertools import islice
import json
from pathlib import Path

from v3.bridges.search import setup
from v3.generic.study import save
from v3.generic.trace import digest
from v3.generic.transfer import read
from v3.reuse.assets import checksum, write
from v3.rounds.data import public_state
from .calculus import Library, Problem, resolve, symbols
from .data import identity, load

TRAIN = [
    "warm",
    "bulk",
    "composeTrain",
    "composeMore",
    "composeHard",
    "contextual",
    "composeCompact",
]
PANELS = ["test", "composedTest", "stressTest", "frontierTest"]
PROFILES = ("goal_shape", "proof_shape", "shape")


def familiar(words, types):
    names = {}
    return digest(
        (
            "|-",
            *(
                (types[t], names.setdefault(t, len(names))) if t in types else t
                for t in words
            ),
        )
    )


def dimensions(obs):
    return len(obs["goal"].split()), tuple(
        sorted(len(p.split()) for p in obs["premises"])
    )


@lru_cache(maxsize=2)
def library(folder):
    _, parser, index = setup(folder, "expanded")
    return parser, Library(index)


def project(words, facts, vs):
    """Only variables occurring in this subgoal and its own used assumptions."""
    present = set(words)
    for fact in facts:
        present.update(fact.split())
    kinds = {t: vs[t] for t in sorted(present & vs.keys())}
    for t in present:
        if t.startswith("scale-dummy-"):
            kinds[t] = "var"
    return dict(
        goal=" ".join(words),
        premises=facts,
        variable_types=kinds,
        disjoints=[],
        proved_intermediates=[],
    )


def subclaims(p, obs, path, dimensions_needed):
    state = p.root
    for label in path:
        if not state or not state.goals:
            return None
        state = p.apply(state, label)
    if not state or state.goals:
        return None
    env = p.fill(state, lambda: None)
    if env is None:
        return None
    items = []
    parts = []
    for i in reversed(range(len(path))):
        label = path[i]
        if label.startswith("@"):
            parts.append({int(label[1:])})
            continue
        r = p.lib.compile(label, i)
        leaves = set()
        for _ in r.hypotheses:
            leaves.update(parts.pop())
        conclusion = resolve(r.conclusion, env)
        if conclusion in p.fact_set:
            leaves = {p.facts.index(conclusion)}
        else:
            words = list(symbols(conclusion, {}))
            facts = [obs["premises"][k] for k in sorted(leaves)]
            signature = len(words), tuple(sorted(len(t.split()) for t in facts))
            if signature in dimensions_needed:
                claim = project(words, facts, p.public)
                items.append(("internal" if i else "used_context", identity(claim)))
        parts.append(leaves)
    if len(parts) != 1:
        raise ValueError("incomplete tree")
    return items


def initialize(root, reserved, signatures, shapes):
    global POOL
    POOL = root, reserved, signatures, shapes


def scan(batch):
    root, reserved, signatures, shapes = POOL
    hist = Counter()
    matches = defaultdict(set)
    keys = []
    for line in batch:
        q = json.loads(line)
        parser, lib = library(root / "warm" / q["family"])
        obs = q["observation"]
        key = identity(obs)
        if key != q["key"] or key in reserved:
            raise ValueError("changed root or overlap with evaluation")
        keys.append(key)
        for name in PROFILES:
            # Augmented rows preserve goal and program of an earlier source.
            if q.get(name) in shapes[name]:
                matches[name].add(q[name])
        if (
            q.get("goal_shape")
            and familiar(obs["goal"].split(), obs["variable_types"]) != q["goal_shape"]
        ):
            raise ValueError("inconsistent goal fingerprint")
        p = Problem(lib, public_state(obs, parser, q["id"]))
        found = subclaims(p, obs, q["steps"], signatures)
        hist["roots"] += 1
        if found is None:
            hist["not_reconstructed"] += 1
            continue
        hist["programs_reconstructed"] += 1
        hist["candidate_claims"] += len(found)
        for group, subkey in found:
            if subkey in reserved:
                matches[group].add(subkey)
                hist[group + "_matches"] += 1
    return hist, matches, keys


def blocks(stream):
    while rows := list(islice(stream, 256)):
        yield rows


def run(root, out, training, workers, take, instance=False):
    folder = root / "data"
    names = [*PANELS, "instanceTest"] if instance else PANELS
    panels = {tag: load(folder, tag) for tag in names}
    if instance and "instanceMixed" not in training:
        training = [*training, "instanceMixed"]
    protected = set()
    for src in sorted(folder.glob("*.public.jsonl")):
        if not instance and src.name.startswith("instance"):
            continue
        for q in load(folder, src.name.removesuffix(".public.jsonl"), visible=True):
            protected.add(identity(q["observation"]))
    dims = set()
    profiles = defaultdict(set)
    for items in panels.values():
        for q in items:
            if q["key"] != identity(q["observation"]) or q["key"] not in protected:
                raise ValueError("unexpected protected problem")
            dims.add(dimensions(q["observation"]))
            for k in PROFILES:
                profiles[k].add(q[k])
    rows = set()
    found = defaultdict(set)
    sources = {}
    with ProcessPoolExecutor(
        workers, initializer=initialize, initargs=(root, protected, dims, profiles)
    ) as pool:
        for name in training:
            path = folder / f"{name}.jsonl"
            info = read(path.with_suffix(".json"))
            if (folder / f"{name}.public.jsonl").exists() or checksum(path) != info[
                "sha256"
            ]:
                raise ValueError("unapproved training data")
            stats = Counter()
            with path.open("rb") as f:
                it = blocks(islice(f, take) if take else f)
                while jobs := list(islice(it, workers * 8)):
                    for hist, matched, keys in pool.map(scan, jobs):
                        stats.update(hist)
                        rows.update(keys)
                        for field, values in matched.items():
                            found[field].update(values)
            sources[name] = dict(sha256=info["sha256"], counts=stats)
            if not take and stats["roots"] != info["n"]:
                raise ValueError("missing training rows")
            print(name, len(rows), dict(stats), flush=True)
    if len(rows) != sum(r["counts"]["roots"] for r in sources.values()):
        raise ValueError("duplicate training data")
    labels = []
    highlight = {}
    for tag, items in panels.items():
        totals = defaultdict(Counter)
        for q in items:
            flags = {k: q[k] in found[k] for k in PROFILES}
            flags.update(
                {k: q["key"] in found[k] for k in ("used_context", "internal")}
            )
            labels.append(dict(id=q["id"], split=tag, **flags))
            totals[q["panel"]].update(n=1, **flags)
        highlight[tag] = dict(sha256=checksum(folder / f"{tag}.jsonl"), panels=totals)
    dest = out.with_suffix(".jsonl")
    write(dest, labels)
    save(
        out,
        dict(
            take=take,
            training=sources,
            n=len(rows),
            protected=len(protected),
            hits=len(rows & protected),
            labels=checksum(dest),
            evaluation=highlight,
        ),
    )
    print(highlight)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("--training", nargs="+", default=TRAIN)
    p.add_argument("--workers", type=int, default=7)
    p.add_argument("--take", type=int)
    p.add_argument("--instance", action="store_true")
    args = p.parse_args()
    run(args.root, args.out, args.training, args.workers, args.take, args.instance)
