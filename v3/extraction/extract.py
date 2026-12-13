"""Derive explicit-premise $p assertions from PA+ judgments, retaining their proofs."""

from collections import Counter
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
import subprocess

from metamath_generator.database import TheoremDatabase
from metamath_generator.export import _SyntaxCompiler
from metamath_generator.model import Node
from metamath_generator.parser import MetamathParser, parse
from metamath_generator.token_mm import TokenDatabase
from pa_prover_v21.kernel import Builder, N, imp
from v3.generic.study import save
from v3.generic.trace import public_key
from v3.reuse.assets import SOURCE, checksum, schema
from v3.rounds.next_round import snapshot

K2 = Path(__file__).parents[1] / "rounds/results/promote/k2"
JOIN = "xr-and-intro"


@dataclass(frozen=True)
class Claim:
    inputs: tuple[Node, ...]
    goal: Node
    proof: tuple[str, ...]


def compiler(db, types):
    # The temporary symbols are replaced by local hypothesis labels at export.
    local = {v: (f"@f{i}", t) for i, (v, t) in enumerate(types.items())}
    return lru_cache(None)(_SyntaxCompiler(TheoremDatabase(db), local).compile)


def scope(name, types, disjoints, claim):
    lines = ["${"]
    labels = {}
    for i, (v, t) in enumerate(types.items()):
        key = labels[f"@f{i}"] = f"{name}-f{i}"
        lines += [f"$v {v} $.", f"{key} $f {t} {v} $."]
    for a, b in sorted(disjoints):
        lines.append(f"$d {a} {b} $.")
    for i, h in enumerate(claim.inputs):
        key = labels[f"@e{i}"] = f"{name}-e{i}"
        lines.append(f"{key} $e |- {h} $.")
    proof = " ".join(labels.get(v, v) for v in claim.proof)
    lines.extend([f"{name} $p |- {claim.goal} $= {proof} $.", "$}"])
    return "\n".join(lines) + "\n"


def conjunction(db):
    """Prove A,B |- A and B once. This internal helper is never a generator action."""
    types = {"xr-left": "wff", "xr-right": "wff"}
    a, b = map(N, types)
    builder = Builder(db, types)
    proof = builder.and_intro(builder.hyp(a), builder.hyp(b))
    compile_type = compiler(db, types)

    def emit(p):
        if p.rule == "hyp":
            yield "@e" + str((a, b).index(p.formula))
            return
        parents = iter(p.parents)
        for h in db.logical_assertions[p.rule].mandatory_hypotheses:
            if h.expr.op == "|-":
                yield from emit(next(parents))
            else:
                yield from compile_type(h.expr.op, p.subst[h.expr.args[0].op])
        yield p.rule

    return scope(JOIN, types, (), Claim((a, b), proof.formula, tuple(emit(proof))))


def proposals(db, parser, raw):
    """Turn leading implications into premises. An iff may be used in either direction."""
    source = schema(parser, raw, raw.label)
    types = raw.variable_types
    compile_type = compiler(db, types)

    def syntax(a, b):
        return tuple(compile_type("wff", a) + compile_type("wff", b))

    def consume(claim):
        inputs = list(claim.inputs)

        def establish(a):
            if a.op == "and":
                x, y = a.args
                return syntax(x, y) + establish(x) + establish(y) + (JOIN,)
            if a not in inputs:
                inputs.append(a)
            return (f"@e{inputs.index(a)}",)

        goal, proof = claim.goal, claim.proof
        while goal.op == "implies":
            a, b = goal.args
            proof = syntax(a, b) + establish(a) + proof + ("ax-mp",)
            goal = b
        return Claim(tuple(inputs), goal, proof)

    premises = tuple(h.expr.args[0] for h in source.hypotheses)
    labels = tuple(f"@f{i}" for i in range(len(types))) + tuple(f"@e{i}" for i in range(len(premises)))
    start = Claim(premises, source.conclusion.args[0], labels + (raw.label,))
    current = consume(start)
    if current != start:
        yield "imp", current
    if current.goal.op == "iff":
        a, b = current.goal.args
        for kind, x, y, rule in (("forward", a, b, "bi1"), ("reverse", b, a, "bi2")):
            target = imp(x, y)
            proof = syntax(current.goal, target) + current.proof + syntax(a, b) + (rule, "ax-mp")
            yield kind, consume(Claim(current.inputs, target, proof))


def derive(source, max_premises=4):
    """The parsed source may expose a subset of the proven $p library."""
    db = parse(SOURCE)
    parser = MetamathParser()
    parser.database = db
    seen = {public_key(raw) for raw in source.assertions.values() if raw.expression[0] == "|-"}
    blocks = [source.isolated_source(), conjunction(db)]
    candidates = {}
    skipped = Counter()
    for name, raw in source.assertions.items():
        if raw.expression[:2] not in (("|-", "iff"), ("|-", "implies")):
            continue
        for kind, claim in proposals(db, parser, raw):
            if claim.goal in claim.inputs or len(claim.inputs) == len(raw.essential):
                skipped["trivial_or_no_new_input"] += 1
                continue
            if len(claim.inputs) > max_premises:
                skipped["too_many_inputs"] += 1
                continue
            label = f"xr-{name}-{kind}"
            block = scope(label, raw.variable_types, raw.disjoints, claim)
            candidates[label] = (name, kind, block)
    # Replay all candidates before admitting any. Mandatory variables and $d
    # are computed by Metamath itself. Never manufacture an extra $a.
    parsed = TokenDatabase.from_text("".join(blocks) + "".join(b for _, _, b in candidates.values()))
    catalog = {}
    for label, (parent, kind, block) in candidates.items():
        rule = parsed.assertions[label]
        key = public_key(rule)
        if key in seen:
            skipped["duplicate"] += 1
            continue
        if (
            rule.kind != "$p"
            or rule.disjoints != source.assertions[parent].disjoints
            or rule.variable_types != source.assertions[parent].variable_types
        ):
            raise ValueError(f"scope changed in {label}")
        seen.add(key)
        blocks.append(block)
        catalog[label] = {
            "source": parent,
            "kind": source.assertions[parent].kind,
            "direction": kind,
            "arity": len(rule.essential),
            "key": key,
        }
    return "".join(blocks), catalog, skipped


def build(folder, archive=None, verifier=None):
    folder.mkdir(parents=True, exist_ok=False)
    source = snapshot(archive)[0] if archive else TokenDatabase.from_file(SOURCE)
    text, rules, skipped = derive(source)
    path = folder / "rules.mm"
    path.write_text(text, encoding="utf8", newline="\n")
    checked = TokenDatabase.from_file(path)
    if checked.verified_proofs != source.verified_proofs + 1 + len(rules):
        raise ValueError("invalid certificate count")
    if verifier:
        p = subprocess.run(
            [str(verifier.resolve())],
            cwd=folder,
            capture_output=True,
            timeout=120,
            input=b"read rules.mm\nverify proof *\nexit\n",
        )
        log = p.stdout + p.stderr
        (folder / "metamath.log").write_bytes(log)
        if p.returncode or b"?Error" in log or b"All proofs in the database were verified" not in log:
            raise ValueError(f"official Metamath rejected {folder}")
    report = {
        "archive": bool(archive),
        "source": list(source.assertions),
        "rules": rules,
        "skipped": skipped,
        "arity": Counter(r["arity"] for r in rules.values()),
        "sha256": checksum(path),
        "verified": checked.verified_proofs,
        "official": checksum(verifier) if verifier else None,
    }
    save(folder / "manifest.json", report)
    return report
