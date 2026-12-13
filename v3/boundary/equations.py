"""Proof-producing probes for auxiliary equations. Every proposed rule needs a PA proof."""

from dataclasses import dataclass
from time import perf_counter

from metamath_generator.model import Node
from pa_prover_v21.atp import DEFINITIONS
from pa_prover_v21.kernel import N, eq
from pa_prover_v21.solver import BudgetExpired
from pa_prover_v21.strategy import Task, induction_plan


@dataclass(frozen=True)
class Law:
    name: str
    left: Node
    right: Node
    variables: tuple[str, ...]
    prerequisites: tuple[str, ...] = ()


def mirror(term, op):
    children = tuple(mirror(t, op) for t in term.args)
    return N(term.op, *(children[::-1] if term.op == op else children))


def laws(database):
    result = {}
    for label, op, name in (("pa_ax3", "+", "zero_add"), ("pa_ax4", "+", "succ_add"),
                            ("pa_ax5", "*", "zero_mul"), ("pa_ax6", "*", "succ_mul")):
        ax = database.logical_assertions[label]
        right, left = ax.conclusion.args[0].args
        result[name] = Law(name, mirror(left, op), mirror(right, op), tuple(sorted(ax.variable_types)))
    x, y, z = map(N, "xyz")
    result["add_assoc"] = Law("add_assoc", N("+", N("+", x, y), z), N("+", x, N("+", y, z)),
                              ("x", "y", "z"))
    result["distribute"] = Law("distribute", N("*", x, N("+", y, z)), N("+", N("*", x, y), N("*", x, z)),
                               ("x", "y", "z"), ("add_assoc",))
    return result


MIRRORS = ("zero_add", "succ_add", "zero_mul", "succ_mul")


def instantiate(term, bindings):
    if not term.args:
        return bindings.get(term.op, term)
    return N(term.op, *(instantiate(c, bindings) for c in term.args))


def match(pattern, term, variables, bindings):
    if pattern.op in variables:
        if pattern.op in bindings:
            return bindings[pattern.op] == term
        bindings[pattern.op] = term
        return True
    return (pattern.op == term.op and len(pattern.args) == len(term.args)
            and all(match(x, y, variables, bindings) for x, y in zip(pattern.args, term.args)))


class Equations:
    """One ordinary induction per goal or independently proved law. No theorem library."""

    def __init__(self, builder, deadline):
        self.b = builder
        self.deadline = deadline
        self.catalog = laws(builder.db)
        self.proved = {}
        self.instances = {}
        self.induction_trials = 0

    def tick(self):
        if perf_counter() >= self.deadline:
            raise BudgetExpired()

    def chain(self, p, q):
        if p.formula.args[0] == p.formula.args[1]:
            return q
        if q.formula.args[0] == q.formula.args[1]:
            return p
        return self.b.trans(p, q)

    def law_instance(self, name, bindings):
        law = self.catalog[name]
        if name not in self.proved:
            fresh = {v: self.b.fresh() for v in law.variables}
            goal = eq(instantiate(law.left, fresh), instantiate(law.right, fresh))
            # Each candidate is a separate theorem, with no facts from the calling goal.
            p = self.prove(goal, law.prerequisites)
            if p is not None and (p.formula != goal or p.assumptions):
                raise ValueError("auxiliary proof has an open assumption or the wrong target")
            self.proved[name] = fresh, p
        fresh, proof = self.proved[name]
        if proof is None:
            return None
        key = (name, tuple(bindings[v] for v in law.variables))
        if key not in self.instances:
            for v in law.variables:
                proof = self.b.forall_elim(self.b.forall_intro(fresh[v], proof), bindings[v])
            self.instances[key] = proof
        return self.instances[key]

    def normalizer(self, enabled, fact=None):
        memo = {}
        def normal(t):
            self.tick()
            if t in memo:
                return memo[t]
            # Try the IH on an entire subterm as well as after simplifying its children.
            if fact is not None and t == fact.formula.args[0]:
                # Normalize its replacement without applying the same IH inside itself.
                tail = self.normalizer(enabled)(fact.formula.args[1])
                memo[t] = self.chain(fact, tail)
                return memo[t]
            p = self.b.refl(t)
            if t.args:
                children = tuple(normal(c) for c in t.args)
                if any(q.formula.args[0] != q.formula.args[1] for q in children):
                    p = self.b.congr(t.op, children)
            u = p.formula.args[1]
            step = None
            if fact is not None and u == fact.formula.args[0]:
                return self.chain(p, self.chain(fact, self.normalizer(enabled)(fact.formula.args[1])))
            if u.op in {"+", "*"}:
                a, b = u.args
                if b == N("0"):
                    label = "pa_ax3" if u.op == "+" else "pa_ax5"
                    step = self.b.sym(self.b.arithmetic(label, {"x": a}))
                elif b.op == "S":
                    label = "pa_ax4" if u.op == "+" else "pa_ax6"
                    step = self.b.sym(self.b.arithmetic(label, {"x": a, "y": b.args[0]}))
                if step is None:
                    for name in enabled:
                        law = self.catalog[name]
                        bindings = {}
                        if match(law.left, u, law.variables, bindings):
                            step = self.law_instance(name, bindings)
                            if step is not None:
                                break
            if step is not None:
                p = self.chain(p, self.chain(step, normal(step.formula.args[1])))
            memo[t] = p
            return p
        return normal

    def bridge(self, left, middle, right):
        return self.chain(left, self.chain(middle, self.b.sym(right)))

    def close(self, goal, enabled, fact=None):
        normal = self.normalizer(enabled, fact)
        left, right = (normal(t) for t in goal.args)
        if left.formula.args[1] == right.formula.args[1]:
            return self.chain(left, self.b.sym(right))
        return None

    def prove(self, goal, enabled):
        self.tick()
        if goal.op == "forall":
            variable, body = goal.args
            p = self.prove(body, enabled)
            return self.b.forall_intro(variable, p) if p is not None else None
        if goal.op == "and":
            left = self.prove(goal.args[0], enabled)
            if left is not None:
                right = self.prove(goal.args[1], enabled)
                if right is not None:
                    return self.b.and_intro(left, right)
            return None
        if "df-" + goal.op in DEFINITIONS:
            label = "df-" + goal.op
            pattern = self.b.db.logical_assertions[label].conclusion.args[0].args[0]
            bridge = self.b.ax(label, {v.op: t for v, t in zip(pattern.args, goal.args)})
            inner = self.prove(bridge.formula.args[1], enabled)
            return self.b.mp(inner, self.b.iff_dir(bridge, 1)) if inner is not None else None
        if goal.op != "=":
            return None
        normal = self.normalizer(enabled)
        lproof, rproof = (normal(t) for t in goal.args)
        left, right = lproof.formula.args[1], rproof.formula.args[1]
        if left == right:
            return self.chain(lproof, self.b.sym(rproof))
        normalized = eq(left, right)
        if left.op == right.op and left.args:
            children = []
            for x, y in zip(left.args, right.args):
                p = self.b.refl(x) if x == y else self.prove(eq(x, y), enabled)
                if p is None:
                    break
                children.append(p)
            else:
                return self.bridge(lproof, self.b.congr(left.op, children), rproof)
        variables = sorted({n.op for n in normalized.walk() if self.b.types.get(n.op) == "var"})
        # PA recurses on the right operand. Try frequently occurring right operands first.
        right_operands = [n.args[1].op for n in normalized.walk() if n.op in {"+", "*"}]
        for variable in sorted(variables, key=lambda v: -right_operands.count(v)):
            self.tick()
            self.induction_trials += 1
            plan = induction_plan(self.b, Task(normalized, ()), variable)
            base = self.close(plan.base, enabled)
            if base is None:
                continue
            il, ir = (normal(t) for t in plan.step_fact.formula.args)
            # Transport P(k) to an equality between the normal forms of its two sides.
            ih = self.bridge(self.b.sym(il), plan.step_fact, self.b.sym(ir))
            for fact in (ih, self.b.sym(ih)):
                step = self.close(plan.step, enabled, fact)
                if step is not None:
                    return self.bridge(lproof, plan.finish(self.b, base, step), rproof)
        return None

    def used_laws(self, proof):
        seen, pending = set(), [proof]
        while pending:
            p = pending.pop()
            if p not in seen:
                seen.add(p)
                pending.extend(p.parents)
        return sorted(name for name, (_, p) in self.proved.items() if p in seen)
