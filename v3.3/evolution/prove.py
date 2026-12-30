"""Run the learned harness on a typed public goal and export a Metamath certificate.

No torch dependency, original witness, human tactic or generation context.
Input can be a token question or a list of public blind panel statements.
"""

from argparse import ArgumentParser
from copy import copy
from pathlib import Path

from .casefiles import describe, slice_library
from .examine import measure
from .experiment import network
from .features import Space
from .harness import Decisions
from .ledger import EXE, checksum, guard, read, write
from .lineage import LibraryCost
from .narrow import verify
from .proof import Derivation, Packet
from .search import Budget
from .study import basis, grammar
from .terms import Clause, leaves, normalize
from .validation import checked


def as_text(g, q):
    names = ["v" + str(i) for i in range(len(q.sorts))]
    return dict(
        variables={k: g.sorts[t] for k, t in zip(names, q.sorts, strict=True)},
        goal=" ".join(g.printed(q.goal, names)),
        premises=[" ".join(g.printed(x, names)) for x in q.premises],
        distinct=[[names[a], names[b]] for a, b in q.dv],
    )


def parse(g, data):
    if not isinstance(data, dict):
        raise ValueError("expected a public question")
    if set(data) - {"goal", "variables", "premises", "distinct"}:
        raise ValueError("unexpected private fields")
    # The chart parser can infer new judgement frames at import time. Do not
    # let a query extend the immutable grammar already associated with weights.
    parser = copy(g)
    parser.forms = list(g.forms)
    parser.skeletons = dict(g.skeletons)
    parser.counts = g.counts.copy()
    parser.sorts = list(g.sorts)
    table = data.get("variables", {})
    if not isinstance(table, dict) or not isinstance(data.get("premises", []), list):
        raise ValueError("expected a variable object and an array of premises")
    if len(data.get("premises", [])) > 6:
        raise ValueError("at most 6 assumptions for canonical text input")
    names = tuple(table)
    ids = {v: i for i, v in enumerate(names)}
    if any(not v or v.split() != [v] or "$" in v or v in g.constants for v in names):
        raise ValueError("invalid parameter name")
    sorts = tuple(g.sorts.index(t) for t in table.values())
    if None in table.values():
        raise ValueError("raw judgment as a variable")

    def statement(line):
        seq = tuple(line.split())
        if not seq or set(seq) - set(ids) - g.constants or g.judgment in seq:
            raise ValueError("expected an expression in this database, omit the judgment marker")
        t = parser.parse(seq, ids, sorts)
        if len(parser.forms) != len(g.forms) or g.printed(t, names) != seq:
            raise ValueError("outside the loaded grammar")
        return t

    goal = statement(data["goal"])
    premises = tuple(statement(x) for x in data.get("premises", []))
    if set(ids.values()) != {u for t in (goal, *premises) for u in leaves(t)}:
        raise ValueError("unused parameter")
    dv = set()
    for a, b in data.get("distinct", []):
        if a == b or a not in ids or b not in ids:
            raise ValueError("bad distinct pair")
        dv.add(tuple(sorted((ids[a], ids[b]))))
    # Normalize text inputs using the same convention as the controlled panels.
    q, _ = normalize(goal, premises, sorts, dv)
    g.validate(q)
    return q


def run(a):
    base = basis(a.root, a.system)
    sources = [a.query, base, EXE, a.out]
    if a.library:
        sources.append(a.library)
    if a.models:
        sources.append(a.models / a.system)
    guard(*sources)
    if a.models:
        sp, model, _, info = network(a.root, a.models, a.system, a.pilot)
    else:
        if a.guide != "none":
            raise ValueError("provide --models or use --guide none")
        sp = Space(grammar(base))
        model = None
    g = sp.g
    data = read(a.query)
    if isinstance(data, list):
        if not 0 <= a.index < len(data):
            raise ValueError("problem index")
        q = Clause.read(data[a.index])
    else:
        if a.index:
            raise ValueError("scalar question")
        q = parse(g, data)
    g.validate(q)
    history = []
    if a.library is not None:
        book = read(a.library)
        if a.using not in book:
            raise ValueError("unknown library")
        history = [Derivation.read(x) for x in book[a.using]]
        # Validate the entire chain before invoking a policy, even unused rules.
        prior = Packet(base, g)
        for item in history:
            prior.append(item, True)
        verify(b"".join(prior.parts).decode("utf8").split())
    elif a.using is not None:
        raise ValueError("missing --library")
    settings = Decisions(extension=0, agenda=a.agenda, retrieve=a.k, rank_cap=12)
    budget = Budget(a.expansions, a.tests, 9)
    config = dict(guide=a.guide, engine="stable", retrieve=a.retrieve)
    if a.access:
        config["access"] = a.access
    rows, stats = measure(sp, model, history, [q], config, budget, settings)
    (path, expanded, tested, reason), mask = rows[0]
    out = dict(
        system=a.system,
        base=g.info["sha"],
        question=as_text(g, q),
        stats=stats,
        search=dict(
            guide=a.guide,
            access=a.access,
            agenda=a.agenda,
            using=a.using,
            retrieval=a.retrieve,
            limit=a.k,
            available=len(history),
            mask=mask,
            expansions=a.expansions,
            tests=a.tests,
        ),
        reason=reason,
    )
    if a.models:
        out["model"] = checksum(a.models / a.system / "model.json")
    print(g.show(q))
    print(reason, expanded, "expansions", tested, "tests")
    if path:
        answer = Derivation(q, tuple(path))
        selected, entry, kept = slice_library(g, history, answer)
        flat = LibraryCost(g, selected).unfold(entry)
        packet = Packet(base, g)
        for item in selected:
            packet.append(item, True)
        packet.append(entry)
        if selected:
            packet.reset()
            packet.append(flat)
        receipt = checked(packet, a.out, "proof", a.official, keep=True)
        checks = verify((a.out / "proof.mm").read_text(encoding="utf8").split())
        if checks["proofs"] != packet.n:
            raise ValueError("kernel disagreement")
        out.update(
            lemmas=[describe(g, x) for x in selected],
            kept=kept,
            proof=describe(g, entry),
            expansion=describe(g, flat),
            check=receipt,
        )
        print(" ".join(out["proof"]["steps"]))
        print(a.out / "proof.mm")
    write(a.out / "report.json", out)


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("system")
    p.add_argument("query", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("--index", type=int, default=0)
    p.add_argument("--models", type=Path)
    p.add_argument("--pilot", action="store_true")
    p.add_argument("--library", type=Path)
    p.add_argument("--using")
    p.add_argument("--access", choices=("index", "finish", "smaller", "local", "rigid"))
    p.add_argument(
        "--retrieve",
        default="full",
        choices=("full", "short", "overlap", "effect", "gain", "safe", "cited"),
    )
    p.add_argument(
        "--guide", default="fork", choices=("none", "frequency", "fork", "early", "cascade", "rootfull")
    )
    p.add_argument("--agenda", type=float, default=3.2)
    p.add_argument("--k", type=int, default=3)
    p.add_argument("--expansions", type=int, default=9)
    p.add_argument("--tests", type=int, default=176)
    p.add_argument("--official", action="store_true")
    a = p.parse_args()
    if a.out.exists() and any(a.out.iterdir()):
        p.error("choose an empty output folder")
    if a.retrieve not in ("full", "short", "overlap") and not a.models:
        p.error("learned retrieval needs a model")
    run(a)
