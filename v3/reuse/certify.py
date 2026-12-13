"""Replay every unique winning path with the original (unindexed) PA kernel."""

from hashlib import sha256
import subprocess
from functools import lru_cache

from metamath_generator.database import TheoremDatabase
from metamath_generator.export import _SyntaxCompiler
from metamath_generator.token_mm import TokenDatabase
from metamath_generator.unification import substitute_simultaneous
from neural_prover.environment import BackwardEnvironment, ProofState
from .assets import checksum


class Certificates:
    def __init__(self, data):
        self.data = data
        self.fragments = {}
        self.environment = BackwardEnvironment(data.db, data.rules.values())
        self.store = TheoremDatabase(data.db)

    def submit(self, target, actions, allowed, *, derived=None):
        if not actions:
            return None
        if any(t.rule.startswith("rl-") and t.rule not in allowed for t in actions):
            raise ValueError("proof uses a lemma absent from its arm")
        identity = (target.name, actions)
        if derived is not None:
            if derived not in self.fragments or not target.hypotheses:
                raise ValueError("a local fact needs a preceding certificate")
            identity += (derived,)
        key = sha256(repr(identity).encode()).hexdigest()[:24]
        if key in self.fragments:
            return key
        state = ProofState.from_theorem(target)
        steps = []
        for tactic in actions:
            step = self.environment.apply(state, tactic)
            steps.append(step)
            state = step.after
        if not state.solved:
            raise ValueError("incomplete solution")
        prefix = "reuse_"+key
        f = {v: (f"{prefix}_f{i}", t) for i, (v, t) in enumerate(sorted(target.variable_types.items()))}
        public = target.hypotheses if derived is None else target.hypotheses[:-1]
        h = {p.expr: f"{prefix}_e{i}" for i, p in enumerate(public)}
        lines = ["${"]
        for v, (label, typ) in f.items():
            lines += [f"$v {v} $.", f"{label} $f {typ} {v} $."]
        lines += [f"$d {x} {y} $." for x, y in sorted(target.d_constraints)]
        lines += [f"{label} $e {expr} $." for expr, label in h.items()]
        if derived is not None:
            # Only the search state has the extra fact. Fill this slot with
            # its proof from the original context, never a new $e assumption.
            fact = target.hypotheses[-1].expr
            if fact in h:
                raise ValueError("local fact is already public")
            mandatory = {n.op for expr in (*h, fact) for n in expr.walk()}
            floats = [label for v, (label, _) in f.items() if v in mandatory]
            h[fact] = " ".join([*floats, *h.values(), "reuse_"+derived])
        syntax = lru_cache(None)(_SyntaxCompiler(self.store, f).compile)
        remaining = iter(steps)

        def prove(goal):
            t = next(remaining)
            if t.before.current_goal != goal:
                raise ValueError("proof order mismatch")
            if t.assertion is None:
                return [h[goal]]
            rule = t.assertion
            env = dict(t.resolved_substitution)
            labels = []
            floats = {p.label for p in rule.floating}
            for p in rule.mandatory_hypotheses:
                if p.label in floats:
                    labels.extend(syntax(p.expr.op, env[p.expr.args[0].op]))
                else:
                    sub = substitute_simultaneous(p.expr, env)
                    labels.extend([h[sub]] if sub in h else prove(sub))
            return labels+[rule.name]

        proof = prove(target.conclusion)
        if next(remaining, None) is not None:
            raise ValueError("unused actions")
        lines += [f"{prefix} $p {target.conclusion} $= {' '.join(proof)} $.", "$}"]
        self.fragments[key] = "\n".join(lines)
        return key

    def verify(self, dest, exe):
        path = dest/"proofs.mm"
        text = "\n".join([self.data.source.isolated_source(), *self.data.includes,
                          *self.fragments.values(), ""])
        path.write_text(text, encoding="utf-8", newline="\n")
        parsed = TokenDatabase.from_file(path)
        for key in self.fragments:
            if "reuse_"+key not in parsed.assertions:
                raise ValueError("missing proof")
        response = subprocess.run([str(exe.resolve())], cwd=dest, timeout=180, capture_output=True,
                                  input=b"read proofs.mm\nverify proof *\nexit\n")
        log = response.stdout+response.stderr
        (dest/"metamath.log").write_bytes(log)
        if response.returncode or b"?Error" in log or b"All proofs in the database were verified" not in log:
            raise ValueError(f"official Metamath rejected {dest}")
        return {"unique_paths": len(self.fragments), "status": "passed", "sha256": checksum(path),
                "verifier": checksum(exe)}
