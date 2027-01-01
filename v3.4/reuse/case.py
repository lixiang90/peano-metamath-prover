"""Export one measured pair as a self-contained Metamath file with exact withdrawals."""

from argparse import ArgumentParser
from pathlib import Path

from evolution.ledger import checksum, read, write
from evolution.proof import Derivation, Packet, replay, rules
from evolution.search import Budget
from evolution.study import basis
from evolution.terms import subst

from .certify import certify
from .common import HERE, PREV, load_base, questions, require
from .diagnostics import Event, classify
from .lock import load_lock
from .panel import load_shelves, masked_results
from .scan import decode
from .tail import bitset, flatten


def show(g, q):
    return dict(statement=g.show(q).strip(), sorts=[g.sorts[x] for x in q.sorts], disjoint=q.dv)


def explain(g, db, item, special):
    types, env, actions, _ = replay(g, db, item)
    names = {-1 - i: f"v{i}" for i in range(len(item.q.sorts))}
    names.update({i: f"u{i}" for i in range(len(types))})

    def text(t):
        return " ".join(g.printed(subst(t, env), names))

    steps = []
    stack = [()]
    for idx, gap in actions:
        at = stack.pop()
        if idx < 0:
            statement = item.q.as_goal().premises[-1 - idx]
            value = dict(address=at, source=f"premise.{-1 - idx}", goal=text(statement))
        else:
            spec = db[idx]
            rule = spec.statement.shifted(gap)
            stack.extend((*at, i) for i in reversed(range(len(rule.premises))))
            value = dict(address=at, source=spec.label, goal=text(rule.goal))
            if idx == special:
                value.update(lemma=True, bindings=[text(gap + i) for i in range(len(rule.sorts))])
        steps.append(value)
    return steps


def run(a):
    lock = load_lock(a.lock)
    root = a.source
    manifest = read(root / "manifest.json")
    if manifest["lock"] != checksum(a.lock / "lock.json"):
        raise ValueError("case uses another model")
    n = a.system
    g = load_base(a.root, n)
    if g.info["sha"] != lock["systems"][n]["base"]:
        raise ValueError("wrong grammar")
    if a.out.exists() and any(a.out.iterdir()):
        raise FileExistsError(a.out)
    scored = root / manifest["score"]
    observed = root / manifest["observed"]
    require(scored, n)
    require(observed, n)
    plan = read(observed / "plan.json")
    cfg = plan["experiment"]
    qs = questions(root / "public", n)
    if checksum(root / "public" / n / "questions.json.gz") != plan["questions"][n]:
        raise ValueError("questions changed")
    data = read(scored / n / "evidence.json.gz")
    records = read(observed / n / "table.json.gz")
    old, extra, picks, indices = load_shelves(a.lock, n, cfg["arms"])
    tag = str(a.rule)
    k = indices.index(a.rule)
    d = extra[k]
    ref = read(a.lock / "banks" / (n + ".json.gz"))["bank"][a.rule]
    active = bitset(picks[a.arm])
    details = data["by_rule"][a.arm][tag]
    found = details["cases"]
    if a.depth:
        require(a.depth, n)
        deeper = read(a.depth / "plan.json")
        if deeper["questions"] != plan["questions"] or deeper["lock"] != plan["lock"]:
            raise ValueError("depth data do not match this case")
        long = read(a.depth / n / "answers.json.gz")
        found = [i for i in found if not long[i][0][0]]
    events = [Event(*data["uses"][str(i)][tag]) for i in found]
    grades = classify(g, qs, events, cfg["split"])
    if a.grade not in grades:
        raise ValueError("no such pair; available " + str(list(grades)))
    examples = []
    packet = Packet(basis(a.root, n), g)
    primary = len(g.blueprints)
    history = {}
    lineage = []
    original = d
    lemma_form = d
    if a.lineage:
        birth, statement, enabled = ref["lineage"]
        candidate = Derivation.read(statement)
        if candidate.q != d.q:
            raise ValueError("different disjointness")
        compact = []
        for token in candidate.path:
            if token < primary:
                compact.append(token)
                continue
            j = token - primary
            if j not in history:
                history[j] = len(packet.db)
                label = packet.append(old[j], promote=True)
                lineage.append(
                    dict(
                        index=j,
                        first=j >= len(old) - cfg["committed"],
                        label=label,
                        claim=show(g, old[j].q),
                    )
                )
            compact.append(history[j])
        if not any(r["first"] for r in lineage):
            raise ValueError("missing first generation")
        lemma_form = Derivation(d.q, tuple(compact))
        d = flatten(g, old, d.q, candidate.path)
        extra[k] = d
    proof_steps = explain(g, packet.db, lemma_form, -999)
    special = len(packet.db)
    lemma = packet.append(lemma_form, promote=True)
    for i in grades[a.grade]:
        base, _, _, trials, _ = decode(records[i])
        _, actual, index, alone, removed = next(
            masked_results(base, trials, {a.arm: active}, Budget(**cfg["budget"]))
        )
        if index != k or base.path or not actual.path or removed.path:
            raise ValueError("failed credit")
        q = qs[i]
        path = []
        for x in actual.path:
            j = x - primary
            if j < 0:
                path.append(x)
            elif j < len(old):
                if j not in history:
                    history[j] = len(packet.db)
                    packet.append(old[j], promote=True)
                path.append(history[j])
            elif j - len(old) == k:
                path.append(special)
            else:
                raise ValueError("another optional rule was used")
        parsed = Derivation(q, tuple(path))
        steps = explain(g, packet.db, parsed, special)
        result = packet.append(parsed)
        full = flatten(g, old + extra, q, actual.path)
        if not all(-1 - j in full.path for j in range(len(q.premises))):
            raise ValueError("unused assumptions")
        flat = packet.append(full)
        event = Event(*data["uses"][str(i)][tag])
        record = dict(
            index=i,
            problem=show(g, q),
            batch=event.batch,
            mode=event.mode,
            certificate=result,
            expanded=flat,
            base=base.public(),
            added=actual.public(),
            alone=alone.public(),
            removed=removed.public(),
            overlap=event.overlap,
            cycle=event.cycle,
            prior=event.prior,
            steps=steps,
            primitive=[g.blueprints[j].label if j >= 0 else j for j in full.path],
        )
        if a.depth:
            record["long"] = long[i][0]
        examples.append(record)
    proof = certify(packet, a.out, "pair", a.official, keep=True)
    synopsis = dict(
        system=n,
        arm=a.arm,
        rule=a.rule,
        condition=a.grade,
        lock=manifest["lock"],
        statement=show(g, d.q),
        proof=proof_steps,
        label=lemma,
        fresh=ref["fresh"],
        cases=len(details["cases"]),
        remaining=len(found),
        examples=examples,
        verified=proof,
    )
    if a.lineage:
        synopsis.update(
            parents=lineage,
            source_index=birth,
            enabled=bool(enabled),
            independent_program=explain(g, rules(g), original, -999),
        )
    write(a.out / "case.json", synopsis)
    print(n, a.arm, a.rule, grades[a.grade], g.show(d.q), proof["proofs"])


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument("out", type=Path)
    p.add_argument("system")
    p.add_argument("arm")
    p.add_argument("rule", type=int)
    p.add_argument("--grade", default="independent")
    p.add_argument("--root", type=Path, default=PREV)
    p.add_argument("--source", type=Path, default=HERE / "evidence/first")
    p.add_argument("--lock", type=Path, default=HERE / "evidence/frozen")
    p.add_argument("--depth", type=Path)
    p.add_argument("--lineage", action="store_true")
    p.add_argument("--official", action="store_true")
    run(p.parse_args())
