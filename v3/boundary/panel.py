"""A fixed diagnostic panel for the PA+ heuristic boundary experiment."""

import json
from dataclasses import dataclass

from metamath_generator.model import Node, Theorem
from pa_prover_v21.kernel import N, eq
from pa_prover_v21.engine import from_record


@dataclass(frozen=True)
class Case:
    name: str
    group: str
    goal: Node

    def theorem(self):
        names = {t.op for t in self.goal.walk() if t.op in ("x0", "x1", "x2")}
        return Theorem(self.name, [], N("|-", self.goal),
                       variable_types={name: "var" for name in sorted(names)})

    def record(self):
        return {"id": self.name, "group": self.group, "goal": str(self.goal)}


@dataclass(frozen=True)
class FrozenCase:
    row: dict
    target: Theorem

    @property
    def name(self):
        return self.target.name

    @property
    def goal(self):
        return self.target.conclusion.args[0]

    def theorem(self):
        return self.target

    def record(self):
        return {"id": self.name, "group": self.row["family"], "goal": str(self.goal),
                "variable_types": self.target.variable_types, "hypotheses": self.row["hypotheses"],
                "d_constraints": self.row["d_constraints"]}


def frozen_panel(path, database):
    if path.suffix == ".json":
        # The compact study report preserves the complete public contract of each frozen test.
        saved = json.loads(path.read_text(encoding="utf-8"))["populations"]["frozen"]
        rows = [{**r, "family": r["group"], "split": "test", "conclusion": "|- " + r["goal"]} for r in saved]
    else:
        rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    return [FrozenCase(r, from_record(r, database)) for r in rows if r["split"] == "test"]


def panel():
    a, b, c = (N(f"x{i}") for i in range(3))
    zero = N("0")

    def s(x):
        return N("S", x)

    def add(x, y):
        return N("+", x, y)

    def mul(x, y):
        return N("*", x, y)

    return [
        Case("add_step", "controls", eq(add(a, s(b)), s(add(a, b)))),
        Case("zero_add", "controls", eq(add(zero, a), a)),
        Case("succ_add", "controls", eq(add(s(a), b), s(add(a, b)))),
        Case("add_assoc", "controls", eq(add(add(a, b), c), add(a, add(b, c)))),
        Case("zero_mul", "controls", eq(mul(zero, a), zero)),
        Case("neutral_suffix", "contexts", eq(add(b, add(zero, a)), add(add(b, a), mul(b, zero)))),
        Case("mul_context_zero", "contexts", eq(mul(b, add(zero, a)), mul(b, a))),
        Case("mul_context_succ", "contexts", eq(mul(b, add(s(a), c)), mul(b, s(add(a, c))))),
        Case("add_comm", "additive", eq(add(a, b), add(b, a))),
        Case("permute_three", "additive", eq(add(a, add(b, c)), add(b, add(a, c)))),
        Case("natdiff_one", "definitions", N("natdiff", s(a), a, s(zero))),
        Case("inteq_balanced", "definitions", N("inteq", a, a, b, b)),
        Case("mul_comm", "multiplicative", eq(mul(a, b), mul(b, a))),
        Case("distribute", "multiplicative", eq(mul(a, add(b, c)), add(mul(a, b), mul(a, c)))),
        Case("mul_assoc", "multiplicative", eq(mul(mul(a, b), c), mul(a, mul(b, c)))),
    ]
