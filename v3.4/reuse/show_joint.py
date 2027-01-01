"""Export a measured multi-rule intervention and its fully expanded certificate."""

from argparse import ArgumentParser
from pathlib import Path

from evolution.ledger import checksum, read, write
from evolution.proof import Derivation, Packet
from evolution.search import Answer
from evolution.study import basis
from .case import show, explain
from .certify import certify
from .common import HERE, PREV, load_base, questions, require
from .diagnostics import Event, ancestor_repeat, classify
from .inside_dev import inventory
from .joint import outside
from .live import members
from .lock import load_lock
from .tail import flatten


def run(a):
    spec = load_lock(a.lock)
    n = a.system
    g = load_base(a.root, n)
    observed = a.data / a.observed
    score = a.data / a.score
    source = a.data / a.source / "public"
    plan = read(score / "plan.json")
    if (
        plan["observed"] != checksum(observed / "complete.json")
        or plan["lock"] != checksum(a.lock / "lock.json")
        or plan["questions"][n] != checksum(source / n / "questions.json.gz")
        or spec["systems"][n]["base"] != g.info["sha"]
    ):
        raise ValueError("wrong experiment")
    require(observed, n)
    require(score, n)
    if a.out.exists() and any(a.out.iterdir()):
        raise FileExistsError(a.out)
    cfg = plan["config"]
    old, early, later, indices = inventory(g, a.lock, n, cfg["book"], plan["committed"])
    first = sorted(read(a.earlier / "admit" / (n + ".json"))["distinct"])
    earlier = read(a.earlier / "banks" / (n + ".json.gz"))["bank"]
    if early != [Derivation.read(earlier[j]["derivation"]) for j in first]:
        raise ValueError("other first generation")
    qs = questions(source, n)
    ledger = read(observed / n / "ledger.json.gz")
    detail = read(score / n / "events.json.gz")
    ids = sorted(set(a.rules))
    if ids != a.rules or not (1 <= len(ids) <= 2):
        raise ValueError("one ID or an increasing pair required")
    key_ = ",".join(map(str, ids))
    group = "singles" if len(ids) == 1 else "pairs"
    events = {r[0]: Event(*r) for r, deep in detail[group][key_]["events"] if deep or not a.deep}
    if a.targets:
        targets = a.targets
        if not set(targets) <= set(events):
            raise ValueError("wrong evidence")
    else:
        targets = classify(g, qs, list(events.values()), cfg["split"])[a.grade]
    if len(targets) == 2 and "independent" not in classify(
        g, qs, [events[k] for k in targets], cfg["split"]
    ):
        raise ValueError("no independent pair")
    optional = early + later
    library = old + optional
    packet = Packet(basis(a.root, n), g)
    offset = len(g.blueprints) + len(old)
    aliases = {}
    lemmas = []
    for j in ids:
        d = optional[j]
        number = first[j] if j < len(early) else indices[j - len(early)]
        alias = len(packet.db)
        aliases[offset + j] = alias
        body = explain(g, packet.db, d, -999)
        label = packet.append(d, promote=True)
        lemmas.append(
            dict(
                slot=j,
                bank=number,
                round=1 + int(j >= len(early)),
                label=label,
                statement=show(g, d.q),
                body=body,
                cycle=ancestor_repeat(g, d),
            )
        )
    examples = []
    for i in targets:
        q = qs[i]
        actual = ledger["answers"]["both"][i]
        base = ledger["answers"]["prior"][i]
        table = ledger["alternatives"][str(i)]
        small = table["bundle" if len(ids) > 1 else "s" + key_]
        if (
            base[0]
            or not all(offset + j in actual[0] for j in ids)
            or any(table[f"d{j}"][0] for j in ids)
            or members(small[0], offset) != ids
        ):
            raise ValueError("withdrawal failed")
        if len(ids) > 1 and any(table[f"s{j}"][0] for j in ids):
            raise ValueError("not a joint use")
        for answer in (actual, small):
            if outside(g, library, answer[0], [offset + j for j in ids]) is None:
                raise ValueError("unsupported invocation")
        remap = []
        for v in Answer.read(small).path:
            if v < len(g.blueprints):
                remap.append(v)
            else:
                if v not in aliases:
                    if v >= offset:
                        raise ValueError("unexpected extra lemma")
                    aliases[v] = len(packet.db)
                    packet.append(old[v - len(g.blueprints)], promote=True)
                remap.append(aliases[v])
        proof = Derivation(q, tuple(remap))
        steps = explain(g, packet.db, proof, aliases[offset + ids[0]])
        for j in ids[1:]:
            other = explain(g, packet.db, proof, aliases[offset + j])
            for index, item in enumerate(other):
                if item.get("lemma"):
                    steps[index] = item
        label = packet.append(proof)
        primitive = flatten(g, library, q, small[0])
        if not all(-1 - j in primitive.path for j in range(len(q.premises))):
            raise ValueError("unused premise")
        flat = packet.append(primitive)
        event = events[i]
        examples.append(
            dict(
                target=i,
                batch=event.batch,
                mode=event.mode,
                problem=show(g, q),
                proof=label,
                steps=steps,
                expanded=flat,
                cycle=event.cycle,
                overlap=event.overlap,
                prior=base,
                full=actual,
                selected=small,
                controls=table,
            )
        )
    proof = certify(packet, a.out, "uses", a.official, keep=True)
    write(
        a.out / "record.json",
        dict(
            system=n,
            lemmas=lemmas,
            examples=examples,
            verified=proof,
            plan=checksum(observed / "plan.json"),
            lock=plan["lock"],
            scored=checksum(score / n / "events.json.gz"),
        ),
    )
    print(n, ids, targets, proof["proofs"])


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument("out", type=Path)
    p.add_argument("system")
    p.add_argument("rules", type=int, nargs="+")
    p.add_argument("--data", type=Path, default=HERE / "evidence/joint")
    p.add_argument("--root", type=Path, default=PREV)
    p.add_argument("--lock", type=Path, default=HERE / "evidence/successor")
    p.add_argument("--earlier", type=Path, default=HERE / "evidence/frozen")
    p.add_argument("--observed", default="live")
    p.add_argument("--score", default="live-score")
    p.add_argument("--source", default="joins")
    p.add_argument("--grade", default="independent")
    p.add_argument("--deep", action="store_true")
    p.add_argument("--targets", type=int, nargs="+")
    p.add_argument("--official", action="store_true")
    run(p.parse_args())
