"""Can an oracle intermediate from a solved proof unblock the same heuristic?

An explanatory intervention, never a solver score. Restrict to verified neural
wins missed by every hand control. Select one previously unseen formula before
trying the heuristic. Check the *original* problem after replacing the extra
premise by its proof, and verify the combined PA+ programs in Metamath.
"""

import argparse
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from v3.generic.study import save
from v3.generic.transfer import read
from v3.reuse.assets import checksum, records
from .certify import (
    Certificates,
    Library,
    Problem,
    public_state,
    publish,
    setup,
    with_dummies,
)
from .hand import prepare, Lookahead
from .intermediates import derived
from .trial import fingerprint

HERE = Path(__file__).parent
ARMS = ("ordinary", "reflexive", "oracle")


def direct(p):
    """Zero or one public rule applied to the supplied premises in this engine."""

    def close(s):
        if not s:
            return False
        if not s.goals:
            return p.fill(s, lambda: None) is not None
        return any(close(p.apply(s, label)) for label in p.hyp)

    return p.root.goals[0] in p.fact_set or any(
        close(p.apply(p.root, name)) for name in p.lib.labels
    )


def subtree(sequence, i, arities):
    remaining = 1
    for j in range(i, len(sequence)):
        label = sequence[j]
        remaining += (0 if label.startswith("@") else arities[label]) - 1
        if remaining == 0:
            return sequence[i : j + 1]
    raise ValueError("incomplete subtree")


def choose(task):
    root, row = task
    obs = row["observation"]
    parser, lib, _ = prepare(root / "warm" / row["family"])
    program = row["answer"]["program"]
    original = Problem(lib, public_state(obs, parser, row["id"]))
    material, _, _ = derived(original, obs, program)
    for c in row["choices"]:
        claim = c["formula"]
        if not any(
            all(
                c[k] == x[k] for k in ("index", "steps", "formula", "used", "signature")
            )
            for x in material
        ):
            raise ValueError("misidentified claim")
        goal = dict(obs, goal=claim)
        via_goal = dict(goal, premises=[*obs["premises"], obs["goal"]])
        if direct(Problem(lib, public_state(via_goal, parser, "via_goal"))):
            continue
        path = subtree(program, c["index"], lib.arities)
        if not Problem(lib, public_state(goal, parser, "claim")).replay(path):
            raise ValueError("not a separate lemma")
        extra = dict(obs, premises=[*obs["premises"], claim])
        easy = direct(Problem(lib, public_state(extra, parser, "final")))
        return dict(id=row["id"], claim=c, path=path, single=easy)
    return None


def run_one(task):
    root, row, chosen = task
    parser, lib, buckets = prepare(root / "warm" / row["family"])
    obs = row["observation"]
    original = Problem(lib, public_state(obs, parser, row["id"]))
    placeholder = "@" + str(len(obs["premises"]))
    out = {}
    for name in ARMS:
        if name == "ordinary":
            q = original
            path = []
            claim = None
        else:
            artificial = name == "reflexive"
            claim = "= 0 0" if artificial else chosen["claim"]["formula"]
            path = ["eq-refl"] if artificial else chosen["path"]
            extra = dict(obs, premises=[*obs["premises"], claim])
            q = Problem(lib, public_state(extra, parser, row["id"]))
        result = Lookahead(q, buckets, row["cap"], "order").result()
        short = result.pop("program")
        if name == "ordinary" and result["won"]:
            raise ValueError("failed baseline reproduced a solution")
        result["raw_solved"] = result["won"]
        result["used"] = short.count(placeholder)
        # If the hint became implicit after delayed substitution it may have
        # no explicit reference. Only an exact replay with the hint earns credit.
        joined = [
            a for step in short for a in (path if step == placeholder else [step])
        ]
        ok = original.replay(joined) if joined else None
        actual = bool(ok and result["used"] and claim in ok[2])
        result.update(
            won=actual,
            program=joined if actual else [],
            proof=None,
            residual=short,
            spliced=bool(ok),
        )
        out[name] = result
    return dict(id=row["id"], results=out)


def eligible(root):
    index = root / "unique_examples.jsonl"
    if read(index.with_suffix(".json")) != dict(
        sha256=checksum(index), score=fingerprint(HERE / "results.json")
    ):
        raise ValueError("different exclusive wins")
    log = root / "formula_claims.jsonl"
    parent = read(HERE / "formula_audit.json")
    if checksum(log) != parent["claims"]:
        raise ValueError("different auxiliary test")
    by_id = {r["id"]: r for r in records(log)}
    for r in records(index):
        m = by_id[r["id"]]
        if m["proof"] != r["answer"]["proof"]:
            raise ValueError("different neural proof")
        options = [
            c
            for c in m["claims"]
            if not c["formula_in_training"]
            and not c["reference_mod_rename"]
            and len(c["used"]) >= 2
        ]
        if options:
            yield dict(r, choices=sorted(options, key=lambda c: c["index"]))


def replay(root, dest, batch, exe):
    groups = defaultdict(list)
    counts = defaultdict(Counter)
    detail = []
    for q, c, r in batch:
        if q["id"] != r["id"] or r["id"] != c["id"]:
            raise ValueError("mismatched identifiers")
        groups[(q["family"], q["panel"])].append((q, r))
        keys = [q["panel"], "all", "one" if c["single"] else "multi"]
        for k in keys:
            counts[k]["n"] += 1
            for name, value in r["results"].items():
                for field in ("won", "raw_solved", "spliced"):
                    counts[k][name + "_" + field] += int(value[field])
        detail.append(
            dict(
                id=q["id"],
                panel=q["panel"],
                family=q["family"],
                formula=c["claim"]["formula"],
                index=c["claim"]["index"],
                hint_steps=c["claim"]["steps"],
                one_step_finish=c["single"],
                expanded={k: v["expanded"] for k, v in r["results"].items()},
                wins=[k for k, v in r["results"].items() if v["won"]],
            )
        )
    checked = {}
    for (family, panel), rows in groups.items():
        data, parser, index = setup(root / "warm" / family, "expanded")
        cert, lib = Certificates(data), Library(index)
        payload = []
        observations = {}
        caps = {k: rows[0][0]["cap"] for k in ARMS}
        for q, r in rows:
            observations[q["id"]] = q["observation"]
            p = Problem(lib, public_state(q["observation"], parser, q["id"]))
            for name, a in r["results"].items():
                if a["won"]:
                    actions, depth, _ = p.replay(a["program"])
                    a["proof"] = cert.submit(
                        with_dummies(p.target, actions), actions, data.rules
                    )
                    a["depth"] = depth
            payload.append(r)
        tag = family + "_" + panel
        checked[tag] = publish(dest / tag, cert, payload, caps, exe, observations)
    return dict(counts=counts, checked=checked, questions=detail)


def experiment(root, dest, exe, workers, report):
    groups = list(eligible(root))
    if checksum(exe) != read(root / "warm/plan.json")["verifier"]:
        raise ValueError("wrong verifier")
    print("eligible", len(groups), flush=True)
    with ProcessPoolExecutor(workers) as pool:
        options = list(pool.map(choose, [(root, q) for q in groups]))
        jobs = [(root, q, c) for q, c in zip(groups, options, strict=True) if c]
        print("after direct filter", len(jobs), flush=True)
        answers = list(pool.map(run_one, jobs))
    packet = replay(
        root, dest, [(q, c, r) for (_, q, c), r in zip(jobs, answers, strict=True)], exe
    )
    packet.update(
        eligible=len(groups),
        source=fingerprint(Path(__file__)),
        audit=fingerprint(HERE / "formula_audit.json"),
        comparison=fingerprint(HERE / "results.json"),
    )
    save(report, packet)
    print(dict(packet["counts"]), flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("dest", type=Path)
    p.add_argument("--metamath", type=Path, required=True)
    p.add_argument("--workers", type=int, default=5)
    p.add_argument("--out", type=Path, default=HERE / "impact.json")
    a = p.parse_args()
    experiment(a.root, a.dest, a.metamath, a.workers, a.out)
