"""Measure generated proof structure both with and without lemma boundaries."""

import argparse
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from dataclasses import dataclass
from functools import lru_cache
from types import SimpleNamespace

from metamath_generator.parser import MetamathParser, parse
from metamath_generator.token_mm import TokenDatabase, TokenHypothesis, _uncomment
from v3.generic.trace import digest, trace, public_key
from v3.generic.transfer import read
from v3.reuse.assets import SOURCE, checksum, records, schema, write
from v3.reuse.search import Index, Indexed, match
from .study import visible


def templates(db):
    """Read dependency trees from a verified, uncompressed database. Do not expand yet."""
    tokens = _uncomment(db.source_tokens)
    context = SimpleNamespace(assertions=db.assertions, floating={})
    result = {}
    for i, word in enumerate(tokens):
        label = tokens[i - 1]
        if word == "$f":
            context.floating[label] = TokenHypothesis(label, "$f", tuple(tokens[i + 1 : i + 3]))
        elif word == "$p" and tokens[i + 1] == "|-":
            start = tokens.index("$=", i + 1) + 1
            if tokens[start] == "(":
                raise ValueError("this study requires uncompressed proofs")
            proof = tokens[start : tokens.index("$.", start)]
            result[label] = trace(context, db.assertions[label], proof, {})[0]
    return result


@dataclass(frozen=True)
class Shape:
    topology: str
    root: str
    rules: frozenset
    branch: bool


OPEN = Shape("open", "", frozenset(), False)


def expand(trees, stop):
    """Hash ordered dependency trees bottom-up, erasing rule names from topology.
    Substituting an argument reuses its hash even in a large Hilbert proof.
    """

    @lru_cache(maxsize=32768)
    def step(label, args):
        if label not in stop:
            return visit(trees[label], args)
        topo = digest(tuple(a.topology for a in args)) if args else "leaf"
        rules = frozenset([label]).union(*(a.rules for a in args))
        branch = sum(bool(a.root) for a in args) >= 2 or any(a.branch for a in args)
        return Shape(topo, label, rules, branch)

    def visit(t, bindings):
        if isinstance(t, int):
            return bindings[t]
        name, children = t
        return step(name, tuple(visit(c, bindings) for c in children))

    def measure(name, n):
        return step(name, (OPEN,) * n)

    return measure


class OneStep:
    """Independent PA+ sensitivity check. Match all public premises, including reuse.
    The grammar fixes the typed AST. No open-ended search for missing variables.
    """

    def __init__(self, db, names):
        self.parser = MetamathParser()
        self.parser.database = parse(SOURCE)
        rules = [schema(self.parser, db.assertions[k], k) for k in names if db.assertions[k].kind == "$p"]
        self.index = Index(self.parser.database, rules)

    def check(self, raw):
        t = schema(self.parser, raw, raw.label)
        env = Indexed(self.index, t)
        if t.conclusion in env.facts:
            return True

        def finish(rule, index, subst):
            if index == len(rule.hypotheses):
                return env.valid(rule, subst)
            pattern = rule.hypotheses[index].expr
            for fact in env.facts:
                update = subst.copy()
                if match(pattern, fact, rule.variable_types, update) and finish(rule, index + 1, update):
                    return True
            return False

        for key in (t.conclusion.args[0].op, None):
            for rule in self.index.rules[key]:
                subst = {}
                if match(rule.conclusion, t.conclusion, rule.variable_types, subst) and finish(
                    rule, 0, subst
                ):
                    return True
        return False


def goal_key(raw):
    types = raw.variable_types
    names = {}
    return digest(
        tuple((types[w], names.setdefault(w, len(names))) if w in types else w for w in raw.expression)
    )


def batch(job, *, rule_arm=None):
    folder, arm, seed, steps, verifier = job
    path = folder / arm / str(seed)
    header = read(path / "run.json")
    meta = read(folder / "manifest.json")
    if not (
        meta["official"] == verifier
        and header["verification"] == "official"
        and header["source"] == meta["sha256"] == checksum(folder / "rules.mm")
        and header["sha256"] == checksum(path / "generated.mm")
        and header["audit"] == checksum(path / "audit.jsonl")
        and header["examples"] == checksum(path / "cuts.jsonl")
        and header["theorems"] == checksum(path / "theorems.jsonl")
        and (header["arm"], header["seed"], header["steps"]) == (arm, seed, steps)
    ):
        raise ValueError(f"unverified or changed batch {path}")
    db = TokenDatabase.from_file(path / "generated.mm")
    trees = templates(db)
    actions = set(visible(meta, rule_arm or arm))
    surface = expand(trees, actions)
    kernel = expand(trees, {k for k, r in db.assertions.items() if r.kind == "$a"})
    one = OneStep(db, visible(meta, "all"))
    cuts = {r["metadata"]["id"]: r for r in records(path / "cuts.jsonl")}
    results = []
    for r in records(path / "audit.jsonl"):
        name = r["id"]
        raw = db.assertions[name]
        view = surface(name, len(raw.essential))
        base = kernel(name, len(raw.essential))
        if (
            public_key(raw) != r["problem"]
            or set(r["rules"]) != view.rules
            or view.root != r["root"]
            or (name in cuts) != r["cut"]
        ):
            raise ValueError(f"invalid theorem trace at {path}/{name}")
        deep = r["depth"] >= 3
        eligible = deep and not one.check(raw)
        if deep and r["direct"] == "excluded" and not eligible:
            raise ValueError("disagreement with conservative exclusion")
        novel = False
        if r["cut"]:
            cut = db.assertions[name + "-cut"]
            if (
                cut.expression != tuple(cuts[name]["target"]["formula"])
                or not cut.disjoints <= raw.disjoints
                or not cut.variable_types.items() <= raw.variable_types.items()
                or [h.expression for h in cut.essential] != [h.expression for h in raw.essential]
            ):
                raise ValueError("bad intermediate scope")
            words = cut.expression[1:]
            novel = not any(
                seq[i : i + len(words)] == words
                for seq in [raw.expression, *(h.expression for h in raw.essential)]
                for i in range(1, len(seq) - len(words) + 1)
            )
        results.append(
            {
                "seed": seed,
                "id": name,
                "problem": r["problem"],
                "goal": goal_key(raw),
                "depth": r["depth"],
                "typed": eligible,
                "cut": r["cut"],
                "novel": novel,
                "direct": r["direct"],
                "root": view.root,
                "shape": r["shape"],
                "topology": view.topology,
                "kernel": base.topology,
                "primitive_root": base.root,
                "axiom_set": digest(sorted(base.rules)),
                "branched": view.branch,
                "hypotheses": len(raw.essential),
                "tokens": r["tokens"],
                "uses_extract": bool(view.rules.intersection(meta["rules"])),
                "uses_theorem": any(
                    meta["rules"][k]["kind"] == "$p" for k in view.rules if k in meta["rules"]
                ),
            }
        )
    return results


def measure(root, dest, workers):
    plan = read(root / "plan.json")
    jobs = [
        (root / name, arm, s, plan["steps"], plan["verifier"])
        for name, arms in plan["arms"].items()
        for arm in arms
        for s in plan["seeds"]
    ]
    dest.mkdir(parents=True, exist_ok=False)
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for i, (job, rows) in enumerate(zip(jobs, pool.map(batch, jobs), strict=True), 1):
            folder, arm, s, _, _ = job
            write(dest / f"{folder.name}-{arm}-{s}.jsonl", rows)
            if i % 8 == 0:
                print(i, len(jobs), flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("dest", type=Path)
    p.add_argument("--workers", type=int, default=6)
    a = p.parse_args()
    measure(a.root, a.dest, a.workers)
