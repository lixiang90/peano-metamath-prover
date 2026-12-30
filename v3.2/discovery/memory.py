"""Release only entire libraries that pass an independent training-side screen.
Track each promoted theorem back to a derivation over the original rule set.
"""

import argparse
from collections import Counter
from pathlib import Path

from .audit import verify_ledger, comparison
from .core import Arena, Claim, Game, export
from .mine import candidates
from .produce import one
from .records import checksum, guard, read, write


def unfold(lib, steps, ledger, stop=()):
    """Inline proved macros, preserving the binding order chosen for each rule."""

    def walk(plan, slots, active):
        cursor = iter(plan)

        def scan():
            step = next(cursor)
            if step.startswith("@"):
                return (step,) if slots is None else slots[int(step[1:])]
            children = {j: scan() for j in lib.order[step]}
            if step in ledger and step not in stop:
                if step in active:
                    raise ValueError("cyclic lemma")
                return walk(ledger[step]["steps"], children, active | {step})
            return (step, *(s for child in children.values() for s in child))

        result = scan()
        if next(cursor, None) is not None:
            raise ValueError("unused tail in proof")
        return result

    return walk(steps, None, set())


def lineage(lib):
    """Read only logical action labels, skipping syntax proofs in the stack code."""
    ledger = {}
    for name in lib.lemmas:
        rule = lib.raw.assertions[name]
        # The library emitter writes explicit Metamath labels. Recover the
        # tree in the order actually used by the solver, ignoring syntax.
        sentence = lib.text.split("\n" + name + " $p |-", 1)[1].split("$.", 1)[0]
        proof = sentence.split("$=", 1)[1].split()
        hypotheses = {h.label: i for i, h in enumerate(rule.essential)}
        stack = []
        for lab in proof:
            if lab in hypotheses:
                stack.append(("@" + str(hypotheses[lab]),))
            elif lab in lib.rules:
                children = [stack.pop() for i in range(lib.arities[lab])]
                children.reverse()
                stack.append((lab, *(s for j in lib.order[lab] for s in children[j])))
        if len(stack) != 1:
            raise ValueError("malformed library")
        ledger[name] = {"steps": stack[0]}
    return ledger


def intervention(lib, old, queries, reference, after, audit, eligible=None):
    added = set(lib.lemmas) - set(old.lemmas)
    stats = Counter()
    cases = []
    sources = set()
    uses = Counter()
    for k, q in queries:
        if eligible is not None and k not in eligible:
            continue
        x, y = reference[k], after[k]
        present = set(y["path"]) & added
        uses.update(present)
        stats["n"] += 1
        stats["before"] += x["won"]
        stats["after"] += y["won"]
        stats["actual_calls"] += bool(present)
        stats["work_delta"] += y["work"] - x["work"]
        if x["won"] and y["won"]:
            stats["saved_on_both"] += x["expanded"] - y["expanded"]
        if x["won"] == y["won"]:
            continue
        if x["won"]:
            stats["lost"] += 1
            reason = "lost"
        elif one(Game(lib, q)):
            stats["direct"] += 1
            reason = "direct"
        else:
            stats["gained"] += 1
            sources.add(audit[k]["seed"])
            if present:
                stats["gained_using_lemma"] += 1
            reason = "new"
        cases.append(dict(id=k, change=reason, used=sorted(present)))
    stats["net"] = stats["gained"] - stats["lost"]
    stats["graphs"] = len(sources)
    stats["additions"] = len(added)
    return dict(stats=dict(stats), uses=dict(uses), changes=cases)


def screen(a):
    names = ["base", "promote", "frequency", "random"]
    folders = {n: a.parent / (a.prefix + n) for n in names}
    guard(
        a.base,
        a.proposals,
        a.trials,
        a.panel,
        a.out,
        *folders.values(),
        *([a.previous] if a.previous else []),
    )
    if a.out.exists() and any(a.out.iterdir()):
        raise FileExistsError(a.out)
    a.out.mkdir(parents=True, exist_ok=True)
    initial = Arena(a.base)
    old = Arena(a.base, a.previous)
    audit = read(a.panel / "audit.json")
    from .evaluate import panel

    path = a.panel / "questions.jsonl.gz"
    queries = panel(path)
    raw = {}
    signatures = set()
    evaluations = {}
    ranking = read(a.trials / "ranking.json")
    pool = candidates(a.proposals)
    for n in names:
        snapshot = a.previous if n == "base" else a.trials / (n + ".mm")
        lib = Arena(a.base, snapshot)
        if not lib.text.startswith(old.text):
            raise ValueError("wrong parent library")
        results, meta = verify_ledger(lib, path, folders[n])
        signatures.add((meta["queries"], meta["limit"], meta["work"]))
        raw[n] = results["heuristic"]
        if n == "base":
            continue
        selected = ranking["selected"][n]
        if lib.base != selected["certificate"]["sha256"]:
            raise ValueError("unscreened proposals")
        lemmas = [pool[i] for i in selected["indices"]]
        if tuple(z["label"] for z in lemmas) != lib.lemmas[len(old.lemmas) :]:
            raise ValueError("changed candidate order")
        report = intervention(lib, old, queries, raw["base"], raw[n], audit)
        report["raw_pairing"] = comparison(raw, audit, list(audit), [n], ["base"])
        report["library"] = lib.base
        evaluations[n] = report
        print(n, report["stats"], flush=True)
    if signatures != {(checksum(path), a.limit, 16000)}:
        raise ValueError("unmatched resources")
    if len({r["stats"]["additions"] for r in evaluations.values()}) > 1:
        raise ValueError("different library sizes")
    screen = evaluations["promote"]["stats"]
    passed = bool(
        screen["net"] >= 8
        and screen["graphs"] >= 4
        and screen["net"] > evaluations["random"]["stats"]["net"]
    )
    choice = a.trials / "promote.mm" if passed else a.previous
    lib = Arena(a.base, choice)
    ledger = lineage(lib)
    for n in lib.lemmas:
        lib.raw.assertions[n]
        q = lib.rules_as_claims[n]
        # Convert raw hypothesis positions to the solver's premise sequence.
        h = {f"@{j}": f"@{i}" for i, j in enumerate(lib.order[n])}
        path = tuple(h.get(s, s) for s in ledger[n]["steps"])
        if not Game(lib, q).complete(path):
            raise ValueError("lemma path mismatch")
        expanded = unfold(lib, path, ledger)
        if set(expanded) & set(lib.lemmas) or not Game(initial, q).complete(expanded):
            raise ValueError("failed to flatten a learned rule")
        ledger[n].update(q=q.public(), expanded=expanded)
    cert = export(
        initial,
        a.out / "flat.mm",
        ((n, Claim.read(row["q"]), row["expanded"]) for n, row in ledger.items()),
    )
    write(a.out / "lemmas.json", ledger)
    write(
        a.out / "gate.json",
        dict(
            passed=passed,
            selected=str(choice or a.base / "base.mm"),
            digest=lib.base,
            prior=old.base,
            source=checksum(a.trials / "ranking.json"),
            queries=checksum(a.panel / "questions.jsonl.gz"),
            evaluations=evaluations,
            flat=cert,
        ),
    )
    print("released", passed, "total", len(ledger), flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("base", type=Path)
    p.add_argument("proposals", type=Path)
    p.add_argument("trials", type=Path)
    p.add_argument("panel", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("--parent", type=Path, required=True)
    p.add_argument("--prefix", required=True)
    p.add_argument("--limit", type=int, default=16)
    p.add_argument("--previous", type=Path)
    screen(p.parse_args())
