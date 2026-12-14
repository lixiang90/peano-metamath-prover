"""Collect examples from a sealed run and replay them without a model.

Collection reopens the original verified predictions. The replay mode uses
the small casebook plus the two public rule libraries only. It rebuilds both
the proof tree and the actual Metamath statement, including distinctness.
"""

import argparse
from collections import defaultdict
from pathlib import Path

from v3.extraction.extract import K2, build
from v3.generic.study import save
from v3.generic.transfer import read
from v3.reuse.assets import checksum, records, write
from .certify import (
    Certificates,
    Library,
    Problem,
    public_state,
    publish,
    setup,
    with_dummies,
)
from .intermediates import derived
from .outcomes import results, source
from .trial import fingerprint, load_lock

HERE = Path(__file__).parent


def collect(root, overlap):
    original = HERE / "frozen.json"
    lock = load_lock(root, original)
    stats = read(HERE / "results.json")
    if (
        stats["lock"] != fingerprint(original)
        or not stats["complete"]
        or lock["spec"]["audit"] != checksum(overlap)
    ):
        raise ValueError("unsealed comparison")
    path = root / "unique_examples.jsonl"
    out = []
    for tag in ("primary", "far", "joined", "deep"):
        config = lock["spec"]["panels"][tag]
        panel = stats["panels"][tag]
        items = source(root, config["split"], False, overlap)
        solved, _, controls = results(root, lock, tag, items)
        if set(panel["controls"]) != set(controls):
            raise ValueError("different controls")
        n = 0
        for i, item in enumerate(items):
            model = solved[panel["policy"]][i]
            if not model["proof"] or any(solved[k][i]["proof"] for k in controls):
                continue
            n += 1
            out.append(
                dict(
                    id=item["id"],
                    family=item["family"],
                    observation=item["observation"],
                    panel=tag,
                    group=item["panel"],
                    cap=config["cap"],
                    reference_depth=item["depth"],
                    method=panel["policy"],
                    controls=controls,
                    answer={
                        k: model[k]
                        for k in (
                            "program",
                            "depth",
                            "expanded",
                            "work",
                            "proof",
                            "steps",
                            "won",
                        )
                    },
                )
            )
        if n != panel["groups"]["all"]["model_only_vs_all"]:
            raise ValueError("wrong exclusive count")
    write(path, out)
    save(
        path.with_suffix(".json"),
        dict(sha256=checksum(path), score=fingerprint(HERE / "results.json")),
    )
    print(len(out), flush=True)


def select(root):
    path = root / "unique_examples.jsonl"
    if read(path.with_suffix(".json")) != dict(
        sha256=checksum(path), score=fingerprint(HERE / "results.json")
    ):
        raise ValueError("wrong solutions")
    strict = read(HERE / "formula_audit.json")
    log = root / "formula_claims.jsonl"
    if strict["claims"] != checksum(log):
        raise ValueError("changed intermediate findings")
    meta = {r["id"]: r for r in records(log)}
    out = []
    for r in records(path):
        claims = meta[r["id"]]
        if claims["proof"] != r["answer"]["proof"] or claims["panel"] != r["panel"]:
            raise ValueError("different proof")
        candidates = [
            c
            for c in claims["claims"]
            if len(c["used"]) >= 2 and not c["trained_in"] and not c["reference"]
        ]
        if not candidates:
            continue
        r["claim"] = min(
            candidates,
            key=lambda c: (
                c["formula_in_training"] or c["reference_mod_rename"],
                len(c["formula"]),
                -c["steps"],
            ),
        )
        out.append(r)

    def length(r):
        q = r["observation"]
        return sum(
            len(s.split()) for s in [q["goal"], *q["premises"], r["claim"]["formula"]]
        )

    chosen = []
    for family in ("pa", "k2"):
        group = [r for r in out if r["family"] == family]
        for name, pool, order in [
            ("short", [r for r in group if r["panel"] == "primary"], length),
            (
                "deepest",
                [r for r in group if r["panel"] == "far"],
                lambda r: (-r["answer"]["depth"], length(r)),
            ),
            (
                "unseen",
                [
                    r
                    for r in group
                    if not r["claim"]["formula_in_training"]
                    and not r["claim"]["reference_mod_rename"]
                ],
                length,
            ),
        ]:
            pool = [r for r in pool if all(x["id"] != r["id"] for x in chosen)]
            if pool:
                chosen.append(dict(min(pool, key=order), example=name))
    if not chosen:
        raise ValueError("no eligible examples")
    return chosen


def replay(base, cases, dest, exe):
    grouped = defaultdict(list)
    for r in cases:
        grouped[(r["family"], r["panel"])].append(r)
    verified = {}
    for (family, panel), batch in grouped.items():
        folder = base / family
        if not folder.exists():
            build(folder, K2 if family == "k2" else None, exe)
        data, parser, index = setup(folder, "expanded")
        lib, cert = Library(index), Certificates(data)
        rows = []
        observations = {}
        (method,) = {r["method"] for r in batch}
        caps = {method: batch[0]["cap"]}
        for r in batch:
            a = r["answer"]
            if caps[method] != r["cap"]:
                raise ValueError("inconsistent limits")
            obs = r["observation"]
            problem = Problem(lib, public_state(obs, parser, r["id"]))
            program = a["program"]
            actions, depth, _ = problem.replay(program)
            claims, _, _ = derived(problem, obs, program)
            selected = r["claim"]
            if not any(
                all(
                    c[k] == selected[k]
                    for k in ("index", "formula", "used", "rule", "steps", "signature")
                )
                for c in claims
            ):
                raise ValueError("intermediate did not participate")
            key = cert.submit(
                with_dummies(problem.target, actions), actions, data.rules
            )
            if (
                key != a["proof"]
                or depth != a["depth"]
                or a["steps"] != [x.rule for x in actions]
            ):
                raise ValueError("different solution")
            print(r["example"], r["id"], depth, selected["formula"], flush=True)
            observations[r["id"]] = obs
            rows.append(dict(id=r["id"], results={method: a}))
        name = family + "_" + panel
        verified[name] = publish(dest / name, cert, rows, caps, exe, observations)
    return verified


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    group = p.add_mutually_exclusive_group(required=True)
    group.add_argument("--collect", type=Path)
    group.add_argument("--select", type=Path)
    group.add_argument("--replay", type=Path)
    p.add_argument("--metamath", type=Path)
    a = p.parse_args()
    if a.collect:
        collect(a.root, a.collect)
    else:
        if not a.metamath:
            p.error("provide an official verifier")
        rows = select(a.root) if a.select else read(a.replay)["cases"]
        checked = replay(a.root / "warm", rows, a.root / "casebook", a.metamath)
        if a.select:
            save(
                a.select,
                dict(
                    cases=rows,
                    verified=checked,
                    scores=fingerprint(HERE / "results.json"),
                    claims=fingerprint(HERE / "formula_audit.json"),
                ),
            )
