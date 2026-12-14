"""Measure reuse in the proofs actually returned, separately from reference trees.

Reconstruct the exact dependencies and cut away branches replaced by available
facts. Restrict attention to internal conclusions outside the visible formulas,
with no dummy binder and a nonempty support. Compare with all training roots,
their minimal used contexts and their internal claims. This never changes a run.
"""

from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
import argparse
import json
from pathlib import Path

from v3.generic.study import save
from v3.generic.transfer import read
from v3.reuse.assets import checksum, write, records
from v3.rounds.data import public_state
from .calculus import Problem, resolve, symbols
from .data import identity
from .outcomes import source, approved_job
from .overlap import library, project, dimensions, subclaims, blocks
from .score import nonliteral
from .trial import jobs, load_lock, fingerprint


PANELS = ("primary", "joined", "deep", "far")


def derived(p, obs, path):
    state = p.root
    for label in path:
        state = p.apply(state, label)
        if state is None:
            raise ValueError("invalid derivation")
    if state.goals:
        raise ValueError("open goals")
    env = p.fill(state, lambda: None)
    if env is None:
        raise ValueError("unresolved variables")
    steps = iter(enumerate(path))
    claims = []

    def visit(skip=False):
        i, label = next(steps)
        if label.startswith("@"):
            return {int(label[1:])}, 0
        r = p.lib.compile(label, i)
        expr = resolve(r.conclusion, env)
        skip = skip or expr in p.fact_set
        fragments = [visit(skip) for _ in r.hypotheses]
        if skip:
            return ({p.facts.index(expr)} if expr in p.fact_set else set()), 0
        deps = set().union(*(child[0] for child in fragments))
        length = 1 + sum(child[1] for child in fragments)
        if i and r.hypotheses:
            words = list(symbols(expr, {}))
            fact = " ".join(words)
            premises = [obs["premises"][j] for j in sorted(deps)]
            c = project(words, premises, p.public)
            claims.append(
                dict(
                    formula=fact,
                    index=i,
                    steps=length,
                    rule=label,
                    used=sorted(deps),
                    signature=identity(c),
                    dimensions=dimensions(c),
                )
            )
        return deps, length

    leaves, size = visit()
    if next(steps, None) is not None:
        raise ValueError("extra actions")
    return sorted(claims, key=lambda r: r["index"]), leaves, size


def inspect(root, lock, labels):
    candidates = []
    for panel in PANELS:
        (job,) = [
            j
            for j in jobs(lock["spec"])
            if j["panel"] == panel and j["role"] == "model"
        ]
        items = source(root, job["split"], False, labels)
        answers, _ = approved_job(root, lock, job, items)
        method = lock["spec"]["panels"][panel]["policy"]
        for row, data in zip(items, answers, strict=True):
            obs = row["observation"]
            answer = data[method]
            result = dict(
                id=row["id"],
                panel=panel,
                group=row["panel"],
                family=row["family"],
                proof=answer["proof"],
                claims=[],
            )
            candidates.append(result)
            if not result["proof"]:
                continue
            parser, lib = library(root / "warm" / row["family"])
            p = Problem(lib, public_state(obs, parser, row["id"]))
            all_claims, support, size = derived(p, obs, answer["program"])
            if [c["formula"] for c in all_claims] != answer["middle"] or size != len(
                answer["steps"]
            ):
                raise ValueError("different intermediate proof")
            result["used"] = sorted(support)
            result["middle"] = len(all_claims)
            proposed = [
                c
                for c in all_claims
                if c["used"]
                and c["steps"] >= 2
                and c["formula"] != obs["goal"]
                and "scale-dummy-" not in c["formula"]
                and nonliteral(c["formula"], obs)
            ]
            if not proposed:
                continue
            refs, _, _ = derived(p, obs, row["steps"])
            seen = {c["formula"] for c in refs}
            for claim in proposed:
                claim["reference"] = claim["formula"] in seen
            result["claims"] = proposed
        print("extracted", panel, len(candidates), flush=True)
    return candidates


def init(root, keys, dims):
    global WORK
    WORK = root, keys, dims


def batch(lines):
    root, keys, dims = WORK
    found = defaultdict(set)
    n = 0
    for line in lines:
        row = json.loads(line)
        parser, lib = library(root / "warm" / row["family"])
        obs = row["observation"]
        if row["key"] in keys:
            found["root"].add(row["key"])
        p = Problem(lib, public_state(obs, parser, row["id"]))
        items = subclaims(p, obs, row["steps"], dims)
        if items is None:
            raise ValueError("could not restore a training tree")
        for role, key in items:
            if key in keys:
                found[role].add(key)
        n += 1
    return n, found


def training(root, targets, signatures, audit, workers):
    results = defaultdict(set)
    total = 0
    with ProcessPoolExecutor(
        workers, initializer=init, initargs=(root, targets, signatures)
    ) as pool:
        for name, manifest in audit["training"].items():
            file = root / "data" / (name + ".jsonl")
            if checksum(file) != manifest["sha256"]:
                raise ValueError("modified training data")
            count = 0
            with file.open("rb") as f:
                for n, hits in pool.map(batch, blocks(f)):
                    count += n
                    for key, values in hits.items():
                        results[key].update(values)
            if count != manifest["counts"]["programs_reconstructed"]:
                raise ValueError("different training proof count")
            total += count
            print(
                "searched",
                name,
                total,
                {k: len(v) for k, v in results.items()},
                flush=True,
            )
    return total, results


def measure(rows, seen):
    by_panel = defaultdict(Counter)
    all_keys = set()
    unseen_keys = set()
    for r in rows:
        claims = r["claims"]
        for c in claims:
            c["trained_in"] = sorted(k for k, v in seen.items() if c["signature"] in v)
        new = [c for c in claims if not c["trained_in"]]
        all_keys.update(c["signature"] for c in claims)
        unseen_keys.update(c["signature"] for c in new)
        stats = dict(
            n=1,
            solved=int(bool(r["proof"])),
            candidate=bool(claims),
            unmatched=bool(new),
            unmatched_not_reference=any(not c["reference"] for c in new),
            unmatched_two_premises=any(len(c["used"]) >= 2 for c in new),
            unmatched_two_not_reference=any(
                len(c["used"]) >= 2 and not c["reference"] for c in new
            ),
        )
        by_panel[r["panel"]].update(**stats)
        by_panel[r["panel"] + "/" + r["group"]].update(**stats)
        by_panel[r["panel"] + "/" + r["family"]].update(**stats)
    return dict(panels=by_panel, signatures=len(all_keys), unmatched=len(unseen_keys))


def run(root, lockfile, auditfile, out, workers):
    lock = load_lock(root, lockfile)
    if checksum(auditfile) != lock["spec"]["audit"]:
        raise ValueError("different overlap check")
    dest = root / "claims.jsonl"
    draft = root / "claims_draft.jsonl"
    tag = fingerprint(lockfile)
    if draft.exists():
        memo = read(draft.with_suffix(".json"))
        if memo != dict(
            lock=tag, script=fingerprint(Path(__file__)), sha256=checksum(draft)
        ):
            raise ValueError("stale draft")
        rows = records(draft)
    else:
        rows = inspect(root, lock, auditfile)
        write(draft, rows)
        save(
            draft.with_suffix(".json"),
            dict(lock=tag, script=fingerprint(Path(__file__)), sha256=checksum(draft)),
        )
    targets = {c["signature"] for r in rows for c in r["claims"]}
    signatures = {
        (a, tuple(b)) for r in rows for c in r["claims"] for a, b in [c["dimensions"]]
    }
    print("unique claims", len(targets), flush=True)
    n, seen = training(root, targets, signatures, read(auditfile), workers)
    summary = measure(rows, seen)
    write(dest, rows)
    save(
        out,
        dict(
            summary,
            training_rows=n,
            by_source={k: len(v) for k, v in seen.items()},
            lock=tag,
            audit=checksum(auditfile),
            claims=checksum(dest),
        ),
    )
    for name in PANELS:
        print(name, summary["panels"][name])


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("lock", type=Path)
    p.add_argument("audit", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("--workers", type=int, default=5)
    a = p.parse_args()
    run(a.root, a.lock, a.audit, a.out, a.workers)
