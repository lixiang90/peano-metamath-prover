"""Emit ordinary Metamath applications of the already proved divisibility schemata."""

import hashlib
import json
from functools import lru_cache

from metamath_generator.database import TheoremDatabase
from metamath_generator.export import _SyntaxCompiler
from pa_prover_v21.kernel import N
from v3.boundary.equations import instantiate
from .divisibility import rule_target
from .library import RULES
from .search import ordered_proof


def proof_trace(root):
    steps = ordered_proof(root)
    indices = {s: i for i, s in enumerate(steps)}
    return [{"goal": str(p.goal), "rule": p.rule, "args": list(map(str, p.args)),
             "parents": [indices[q] for q in p.parents]} for p in steps]


def declarations(types):
    return "\n".join(f"$v {v} $.\ndepth_f_{v} $f {typ} {v} $." for v, typ in sorted(types.items())) + "\n"


def proof_key(target, proof):
    signature = json.dumps([target.name, [str(h.expr) for h in target.hypotheses], proof_trace(proof)])
    return hashlib.sha256(signature.encode()).hexdigest()[:20]


class Certificates:
    def __init__(self, db, types):
        self.types = types
        floating = {v: (f"depth_f_{v}", typ) for v, typ in types.items()}
        self.compile = lru_cache(maxsize=16384)(_SyntaxCompiler(TheoremDatabase(db), floating).compile)
        self.rules = {k: rule_target(k) for k in RULES}
        self.rules["mp"] = db.logical_assertions["ax-mp"]
        self.fragments = {}

    def submit(self, target, proof):
        if proof.goal != target.conclusion.args[0] or target.d_constraints:
            raise ValueError("public conclusion or constraints changed")
        key = proof_key(target, proof)
        if key in self.fragments:
            return key
        prefix = f"depth_{target.name}_{key}"
        def tokens(step):
            if step.rule == "hyp":
                i, = step.args
                if target.hypotheses[i].expr != N("|-", step.goal):
                    raise ValueError("unavailable premise")
                return [f"{prefix}_h{i}"]
            rule = self.rules[step.rule]
            names = ("phi", "psi") if step.rule == "mp" else tuple(sorted(rule.variable_types))
            bindings = dict(zip(names, step.args, strict=True))
            if instantiate(rule.conclusion, bindings) != N("|-", step.goal):
                raise ValueError("rule conclusion mismatch")
            if [instantiate(h.expr, bindings) for h in rule.hypotheses] != [N("|-", q.goal) for q in step.parents]:
                raise ValueError("rule premise mismatch")
            # The checked rule library declares term a,b,c,d in that order; ax-mp takes phi,psi.
            result = [label for n in names for label in self.compile(rule.variable_types[n], bindings[n])]
            for q in step.parents:
                result.extend(tokens(q))
            return [*result, rule.name]
        lines = ["${"]
        lines += [f"{prefix}_h{i} $e {h.expr} $." for i, h in enumerate(target.hypotheses)]
        lines += [f"{prefix} $p {target.conclusion} $= {' '.join(tokens(proof))} $.", "$}"]
        self.fragments[key] = "\n".join(lines) + "\n"
        return key
