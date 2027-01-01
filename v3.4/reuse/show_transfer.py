"""Export a complete dependency chain, two independent uses and the control answers."""

from argparse import ArgumentParser
from pathlib import Path

from evolution.ledger import checksum, read, write
from evolution.proof import Derivation, Packet
from evolution.study import basis
from evolution.terms import Clause
from .case import explain, show
from .certify import certify
from .common import HERE, PREV, load_base, questions, require
from .diagnostics import Event, classify
from .joint import outside
from .lock import load_lock
from .tail import flatten
from .transfer import library, reference


class Document:
    def __init__(self, g, root, n):
        self.g = g
        self.packet = Packet(basis(root, n), g)
        self.aliases = {}
        self.rows = []
        self.first = len(g.blueprints)

    def label(self, d, role, code):
        if d not in self.aliases:
            steps = explain(self.g, self.packet.db, d, -999)
            self.aliases[d] = len(self.packet.db)
            name = self.packet.append(d, promote=True)
            self.rows.append(
                dict(role=role, entry=code, label=name, statement=show(self.g, d.q), steps=steps)
            )
        return self.aliases[d]

    def convert(self, q, path, bank):
        def id_(v):
            if v < self.first:
                return v
            d = bank[v - self.first]
            return self.label(d, "background", v - self.first)

        return Derivation(q, tuple(map(id_, path)))

    def use(self, q, path, bank, marker):
        d = self.convert(q, path, bank)
        steps = explain(self.g, self.packet.db, d, marker)
        if not any(row.get("lemma") for row in steps):
            raise ValueError("not a use")
        name = self.packet.append(d)
        flat = flatten(self.g, bank, q, path)
        if not all(-1 - k in flat.path for k in range(len(q.premises))):
            raise ValueError("inactive hypothesis")
        long = self.packet.append(flat)
        return dict(problem=show(self.g, q), label=name, steps=steps, expanded=long)


def inherit(doc, folder, earlier, n, old, item):
    if "parents" not in item:
        return [], Derivation.read(item["derivation"])
    data = read(folder / "lineage" / (n + ".json.gz"))
    source = read(earlier / "banks" / (n + ".json.gz"))
    if [Derivation.read(d) for d in source["prior"]] != old:
        raise ValueError("conflicting background")
    ancestors = [Derivation.read(d["derivation"]) for d in source["bank"]]
    bank = old + ancestors
    proof = Derivation.read(item["derivation"])
    origins = []
    for j, i in zip(item["parents"], item["acquired"], strict=True):
        alias = doc.label(ancestors[j], "parent", j)
        q = Clause.read(data["questions"][str(i)])
        _, batch, mode, _, path = next(r for r in data["events"][str(j)] if r[0] == i)
        event = doc.use(q, path, bank, alias)
        origins.append(dict(parent=j, target=i, batch=batch, mode=mode, **event))
    if flatten(doc.g, bank, proof.q, item["compact"]) != proof:
        raise ValueError("different parent proof")
    return origins, doc.convert(proof.q, item["compact"], bank)


def run(a):
    spec = load_lock(a.lock)
    n = a.system
    g = load_base(a.root, n)
    plan = read(a.score / "plan.json")
    if (
        plan["observed"] != checksum(a.observed / "complete.json")
        or plan["lock"] != checksum(a.lock / "lock.json")
        or plan["questions"][n] != checksum(a.source / "public" / n / "questions.json.gz")
        or g.info["sha"] != spec["systems"][n]["base"]
    ):
        raise ValueError("studies disagree")
    if "ancestor" in spec["inputs"]:
        load_lock(a.earlier)
        if spec["inputs"]["ancestor"] != checksum(a.earlier / "lock.json"):
            raise ValueError("different ancestor")
    require(a.score, n)
    require(a.observed, n)
    if a.out.exists() and any(a.out.iterdir()):
        raise FileExistsError(a.out)
    cfg = plan["config"]
    qs = questions(a.source / "public", n)
    old, peers, masks, ids, cut = library(a.lock, n, cfg)
    j = cut + ids.index(a.rule)
    if not masks[a.arm] & (1 << j):
        raise ValueError("not available")
    base = reference(cfg, a.arm)
    offset = len(g.blueprints) + len(old)
    book = old + peers
    data = read(a.score / n / "events.json.gz")["groups"][a.arm][str(a.rule)]
    records = {e[0]: (Event(*e), stable, cycle) for e, stable, cycle in data["events"]}
    selected = a.targets if a.targets else data["sets"][a.level]["grades"][a.grade]
    if len(selected) != 2:
        raise ValueError("specify a pair")
    grades = classify(g, qs, [records[i][0] for i in selected], cfg["split"])
    if a.grade not in grades or "independent" not in grades:
        raise ValueError("dependent examples")
    ledger = read(a.observed / n / "ledger.json.gz")
    doc = Document(g, a.root, n)
    item = read(a.lock / "banks" / (n + ".json.gz"))["bank"][a.rule]
    acquired, lemma = inherit(doc, a.lock, a.earlier, n, old, item)
    key = len(doc.packet.db)
    body = explain(g, doc.packet.db, lemma, -999)
    doc.aliases[peers[j]] = key
    label = doc.packet.append(lemma, promote=True)
    examples = []
    for i in selected:
        ev, stable, cyclic = records[i]
        current = ledger["answers"][a.arm][i]
        prior = ledger["answers"][base][i]
        controls, large = ledger["interventions"][str(i)]
        without, solo = controls[a.arm][str(j)]
        if (
            prior[0]
            or without[0]
            or not current[0]
            or not solo[0]
            or outside(g, book, current[0], [offset + j]) is None
            or tuple(ev.context) != outside(g, book, solo[0], [offset + j])
            or stable != (not any(x[0] for x in large[base]))
        ):
            raise ValueError("no measured gain")
        if a.level in ("hard", "detour", "deep") and not stable:
            raise ValueError("baseline succeeds at depth")
        if a.level in ("clean", "hard", "detour") and (ev.prior or ev.cycle):
            raise ValueError("previously covered or cyclic")
        if a.level == "detour" and (cyclic or ev.overlap):
            raise ValueError("same route")
        proof = doc.use(qs[i], solo[0], book, key)
        examples.append(
            dict(
                target=i,
                batch=ev.batch,
                mode=ev.mode,
                **proof,
                prior=prior,
                full=current,
                without=without,
                only=solo,
                deep=large[base],
                external=ev.context,
                overlap=ev.overlap,
                cycle=ev.cycle,
                full_cycle=cyclic,
            )
        )
    checked = certify(doc.packet, a.out, "uses", a.official, keep=True)
    write(
        a.out / "record.json",
        dict(
            system=n,
            arm=a.arm,
            index=a.rule,
            lock=plan["lock"],
            score=checksum(a.score / n / "events.json.gz"),
            prior=base,
            budget=cfg["budget"],
            stress=cfg["stress"],
            dependencies=doc.rows,
            acquisitions=acquired,
            lemma=dict(label=label, statement=show(g, lemma.q), method=item.get("method"), steps=body),
            examples=examples,
            grades=grades,
            verified=checked,
        ),
    )
    print(n, a.rule, a.arm, selected, checked["proofs"])


def main():
    p = ArgumentParser(description=__doc__)
    for key in ("out", "lock", "source", "observed", "score"):
        p.add_argument(key, type=Path)
    p.add_argument("system")
    p.add_argument("rule", type=int)
    p.add_argument("--root", type=Path, default=PREV)
    p.add_argument("--earlier", type=Path, default=HERE / "evidence/future")
    p.add_argument("--arm", default="reuse")
    p.add_argument("--grade", default="replicated")
    p.add_argument("--level", choices=("raw", "clean", "deep", "hard", "detour"), default="hard")
    p.add_argument("--targets", type=int, nargs=2)
    p.add_argument("--official", action="store_true")
    run(p.parse_args())
