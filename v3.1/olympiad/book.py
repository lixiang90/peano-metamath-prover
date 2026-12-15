"""A small natural deduction frontend to the existing PA Metamath emitter.

Implication and generalization are temporary nodes. The lowering pass proves
each open subgraph under the conjunction of exactly its assumptions. This
avoids exponential duplication for nested cases. No such operations go
through the final emitter; it gets only closed applications of original
assertions or previously emitted, closed $p statements.
"""

from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
import re
from time import perf_counter

from metamath_generator.parser import parse
from pa_prover_v21.kernel import N, Evidence, Builder, imp, eq as eq, neg, replace
from v3.depth.divisibility import theorem
from v3.fermat.induction import Proof, ZERO as ZERO, ONE as ONE, nat as nat
from v3.fermat.compressed import export
from v3.reuse.assets import SOURCE


def conj(a, b):
    return N("and", a, b)


def either(a, b):
    return N("or", a, b)


def iff(a, b):
    return N("iff", a, b)


def allof(x, p):
    return N("forall", x, p)


def exists(x, p):
    return N("exists", x, p)


def lt(a, b):
    return N("<", a, b)


def succ(x):
    return N("S", x)


def add(a, b):
    return N("+", a, b)


def mul(a, b):
    return N("*", a, b)


def sq(a):
    return mul(a, a)


def div(a, b):
    return N("divides", a, b)


def chain_imp(*items):
    p = items[-1]
    for a in reversed(items[:-1]):
        p = imp(a, p)
    return p


def apply(fn, *args, engine):
    for arg in args:
        fn = engine.mp(arg, fn)
    return fn


def ded(b, p, *assumptions):
    for a in reversed(assumptions):
        p = b.deduct(a, p)
    return p


class Blob:
    def write_bytes(self, data):
        self.data = data


@dataclass
class Entry:
    name: str
    arguments: tuple
    formula: object
    nodes: int
    data: bytes
    elapsed: float


class Book:
    """Only explicitly supplied public variables can occur in a claim."""

    def __init__(self, verbose=False):
        self.db = parse(SOURCE)
        self.verbose = verbose
        self.entries = {}
        self.ambient = {
            h.expr.args[0].op: h for h in self.db.active_floating_hypotheses.values()
        }
        if self.db.proved_theorems:
            raise ValueError("unexpected source theorems")

    def start(self, args, raw=False, distinct=()):
        types = {a: self.ambient[a].expr.op for a in args}
        builder = (Proof if raw else Prover)(self.db, types, distinct)
        builder.book = self
        return builder

    def add(self, name, args, fn, *, raw=False, expected=None, distinct=()):
        if not re.fullmatch(r"[a-z][a-zA-Z0-9_]*", name) or name in self.entries:
            raise ValueError("invalid label")
        args = tuple(args.split() if isinstance(args, str) else args)
        if len(args) != len(set(args)):
            raise ValueError("repeated public variable")
        distinct = {tuple(sorted(pair)) for pair in distinct}
        if any(a == b or a not in args or b not in args for a, b in distinct):
            raise ValueError("invalid $d")
        start = perf_counter()
        b = self.start(args, raw, distinct)
        proof = fn(b, *map(N, args))
        goal = proof.formula
        if proof.assumptions or (expected is not None and goal != expected):
            raise ValueError(
                f"unclosed or wrong claim {name}: {goal} assumed {proof.assumptions}"
            )
        label = "o31_" + name
        if label in self.db.logical_assertions:
            raise ValueError("overlapping with database")
        rule = theorem(label, [], goal, {a: b.types[a] for a in args})
        rule.d_constraints = distinct
        rule.floating = tuple(h for v, h in self.ambient.items() if v in args)
        if not raw:
            proof = b.lower(proof)
        path = Blob()
        nodes = export(b, proof, rule, path)
        data = path.data.replace(b"v21_result", label.encode()).replace(
            b"v21_", (label + "_").encode()
        )
        if (
            data.count(b"$p") != 1
            or b"?" in data
            or b"$a" in data
            or b"$e" in data
            or b"$[" in data
        ):
            raise ValueError("closed theorem fragment required")
        self.db.logical_assertions[label] = rule
        self.entries[name] = Entry(
            name, args, goal, nodes, data, perf_counter() - start
        )
        if self.verbose:
            print(
                name,
                nodes,
                "nodes",
                len(data),
                "bytes",
                round(perf_counter() - start, 3),
                flush=True,
            )
        return goal

    def write(self, dest):
        dest = Path(dest)
        dest.parent.mkdir(parents=True, exist_ok=True)
        with dest.open("wb") as f:
            f.write(f"$[ {SOURCE.name} $]\n".encode("ascii"))
            for ent in self.entries.values():
                f.write(ent.data)
        return dest


def lift_raw(raw, db, name, *terms):
    args = db.entries[name].arguments
    return raw.ax("o31_" + name, dict(zip(args, terms, strict=True)))


class Prover(Proof):
    def law(self, name, *terms):
        return lift_raw(self, self.book, name, *terms)

    def ap(self, fn, *args):
        return apply(fn, *args, engine=self)

    def ded(self, proof, *assumptions):
        return ded(self, proof, *assumptions)

    def deduct(self, a, p):
        if a not in p.assumptions:
            return self.lift(p, a)
        return Evidence(imp(a, p.formula), "_intro", {}, (p,), p.assumptions - {a})

    def forall_intro(self, x, p):
        if (
            self.types.get(x.op) != "var"
            or x.args
            or any(x in set(a.walk()) for a in p.assumptions)
        ):
            raise ValueError(f"invalid eigenvariable {x}")
        return Evidence(allof(x, p.formula), "_all", {}, (p,), p.assumptions)

    def and_intro(self, p, q):
        return self.ap(self.law("pair", p.formula, q.formula), p, q)

    def and_elim(self, p, index):
        if index not in (0, 1) or p.formula.op != "and":
            raise ValueError("not a conjunction projection")
        return self.mp(p, self.law("proj" + str(index), *p.formula.args))

    def identity(self, a):
        return self.law("id", a)

    def dne(self, p):
        return self.mp(p, self.law("dne", p.formula.args[0].args[0]))

    def contrapose(self, p):
        return self.mp(p, self.law("contra", *p.formula.args))

    def raa(self, target, positive, negative):
        if negative.formula != neg(positive.formula):
            raise ValueError("inconsistent contradiction inputs")
        return self.ap(
            self.law("raa", target, positive.formula),
            self.deduct(neg(target), positive),
            self.deduct(neg(target), negative),
        )

    def induction(self, n, pred, base_fn, step_fn):
        """The predicate may contain other arbitrary parameters and quantifiers."""
        from pa_prover_v21.strategy import Task, induction_plan

        v = self.fresh()
        goal = pred(v)
        if goal.op == "forall":
            raise ValueError("wrap leading quantifiers in an implication")
        plan = induction_plan(self, Task(goal, ()), v.op)
        base = base_fn()
        step = step_fn(plan.x, plan.step_fact)
        if base.formula != plan.base or step.formula != plan.step:
            raise ValueError(
                f"induction mismatch {base.formula} / {plan.base}, {step.formula} / {plan.step}"
            )
        result = plan.finish(self, base, step)
        return self.forall_elim(self.forall_intro(v, result), n)

    def formula_subst(self, formula, x, t, equality):
        if formula.op == "prime" and x in set(formula.walk()):
            # Unfold with one common fresh divisor variable. Only equality
            # congruence of the body is needed, not a separate prime axiom.
            v = self.fresh()
            other = replace(formula, x, t)
            f = self.ax("df-prime", dict(a=formula.args[0], x0=v))
            g = self.ax("df-prime", dict(a=other.args[0], x0=v))
            change = self.formula_subst(f.formula.args[1], x, t, equality)

            def direction(before, after, i):
                u = before.formula.args[0]
                e = self.at(before, 0, self.hyp(u))
                return self.deduct(u, self.at(after, 1, self.at(change, i, e)))

            return self.iff_intro(direction(f, g, 0), direction(g, f, 1))
        if formula.op == "divides" and x in set(formula.walk()):
            parts = [self.term_subst(c, x, t, equality) for c in formula.args]
            a, b = formula.args
            c, d = replace(formula, x, t).args
            return self.ap(self.law("cong_divides", a, b, c, d), *parts)
        if formula.op in {"iff", "or"} and x in set(formula.walk()):
            parts = [self.formula_subst(c, x, t, equality) for c in formula.args]
            a, b = formula.args
            c, d = replace(formula, x, t).args
            return self.ap(self.law("cong_" + formula.op, a, b, c, d), *parts)
        return super().formula_subst(formula, x, t, equality)

    def via(self, proof, *args):
        """Apply a sequence of universally quantified specializations."""
        for x in args:
            proof = self.forall_elim(proof, x)
        return proof

    def gen(self, proof, *variables):
        for v in reversed(variables):
            proof = self.forall_intro(v, proof)
        return proof

    def at(self, p, direction, proof):
        return self.mp(proof, self.iff_dir(p, direction))

    def or_intro(self, disjunction, index, proof):
        a, b = disjunction.args
        if (
            disjunction.op != "or"
            or index not in (0, 1)
            or proof.formula != disjunction.args[index]
        ):
            raise ValueError("wrong alternative")
        rhs = (
            self.lift(proof, neg(a))
            if index
            else self.deduct(neg(a), self.explosion(proof, self.hyp(neg(a)), b))
        )
        return self.at(self.ax("df-or", dict(phi=a, psi=b)), 1, rhs)

    def split(self, either_proof, left, right):
        a, b = either_proof.formula.args
        p, q = left(self.hyp(a)), right(self.hyp(b))
        if p.formula != q.formula:
            raise ValueError("case conclusions differ")
        return self.ap(
            self.law("cases", a, b, p.formula),
            either_proof,
            self.deduct(a, p),
            self.deduct(b, q),
        )

    def exclude(self, hypothesis, pos, bad):
        if bad.formula != neg(pos.formula):
            raise ValueError("no contradiction")
        return self.ap(
            self.law("exclude", hypothesis, pos.formula),
            self.deduct(hypothesis, pos),
            self.deduct(hypothesis, bad),
        )

    def eliminate(self, p, fn):
        """Open an existential with its fresh bound variable, then discharge it."""
        if p.formula.op != "exists":
            raise ValueError("not an existential")
        v, body = p.formula.args
        h = self.hyp(body)
        result = fn(v, h)
        goal = result.formula
        if v in set(goal.walk()):
            raise ValueError("existential witness escaped")
        contradiction = self.mp(
            self.hyp(neg(goal)), self.contrapose(self.deduct(body, result))
        )
        univ = self.forall_intro(v, contradiction)
        definition = self.ax("exists_def", dict(x=v, phi=body))
        return self.raa(goal, univ, self.at(definition, 0, p))

    def lower(self, root):
        """Compile Γ ⊢ p to a Hilbert proof ⊢ (∧Γ → p), using Γ only when needed."""
        if root.assumptions:
            raise ValueError("open proof")
        r = Builder(self.db, self.types, self.distinct)
        number = {a: i for i, a in enumerate(self._hypotheses)}

        def law(name, *terms):
            return lift_raw(r, self.book, name, *terms)

        @lru_cache(None)
        def context(xs):
            if len(xs) == 1:
                return xs[0]
            return conj(context(xs[:-1]), xs[-1])

        def compose(p, q):
            a, b = p.formula.args
            return apply(law("compose", a, b, q.formula.args[1]), p, q, engine=r)

        @lru_cache(None)
        def project(xs, ys):
            # Prove (and xs) -> (and ys). ys need not be a prefix of xs.
            h = context(xs)
            if xs == ys:
                return law("id", h)
            if len(ys) == 1:
                if xs[-1] == ys[0]:
                    return law("proj1", *h.args)
                head = law("proj0", *h.args)
                if xs[:-1] == ys:
                    return head
                return compose(head, project(xs[:-1], ys))
            return apply(
                law("split", h, context(ys[:-1]), ys[-1]),
                project(xs, ys[:-1]),
                project(xs, ys[-1:]),
                engine=r,
            )

        @lru_cache(None)
        def under(p, xs):
            ys = tuple(sorted(p.assumptions, key=number.__getitem__))
            if ys != xs:
                if not set(ys).issubset(xs):
                    raise ValueError("cannot add a missing premise")
                q = under(p, ys)
                return r.lift(q, context(xs)) if not ys else compose(project(xs, ys), q)
            h = context(xs) if xs else None
            if p.rule == "hyp":
                proof = law("id", p.formula)
            elif p.rule == "_intro":
                a, b = p.formula.args
                inner = under(p.parents[0], xs + (a,))
                proof = r.mp(inner, law("curry", h, a, b)) if xs else inner
            elif p.rule == "_all":
                x, body = p.formula.args
                inner = under(p.parents[0], xs)
                proof = (
                    r.ax("alpha_2", dict(phi=h, chi=body, x=x), inner)
                    if xs
                    else r.forall_intro(x, inner)
                )
            elif p.rule == "ax-mp" and xs:
                minor, major = p.parents
                proof = apply(
                    r.ax("ax-2", dict(phi=h, psi=minor.formula, chi=p.formula)),
                    under(major, xs),
                    under(minor, xs),
                    engine=r,
                )
            elif xs:
                raise ValueError(f"open non-MP inference {p.rule}")
            else:
                proof = r.ax(p.rule, p.subst, *(under(q, ()) for q in p.parents))
            if proof.assumptions or proof.formula != (
                imp(h, p.formula) if xs else p.formula
            ):
                raise ValueError("context compilation mismatch")
            return proof

        # Precompute each node in its minimal context. Long chains of
        # multiplication proofs otherwise exhaust Python's call stack.
        pending = [(root, False)]
        done = set()
        while pending:
            proof, ready = pending.pop()
            if proof in done:
                continue
            if ready:
                under(proof, tuple(sorted(proof.assumptions, key=number.__getitem__)))
                done.add(proof)
            else:
                pending.append((proof, True))
                pending.extend((q, False) for q in reversed(proof.parents))
        result = under(root, ())
        under.cache_clear()
        project.cache_clear()
        context.cache_clear()
        return result


def logic(book):
    """Bootstrap closed combinators in the v2.1 Hilbert builder."""

    def primitive(name, variables, fn):
        book.add(name, variables, fn, raw=True)

    primitive("id", "phi", lambda b, x: b.identity(x))
    primitive(
        "pair", "phi psi", lambda b, x, y: ded(b, b.and_intro(b.hyp(x), b.hyp(y)), x, y)
    )
    for i in (0, 1):
        primitive(
            "proj" + str(i),
            "phi psi",
            lambda b, x, y: b.deduct(conj(x, y), b.and_elim(b.hyp(conj(x, y)), i)),
        )

    def compose(b, x, y, z):
        p, q = imp(x, y), imp(y, z)
        return ded(b, b.mp(b.mp(b.hyp(x), b.hyp(p)), b.hyp(q)), p, q, x)

    def curry(b, x, y, z):
        h = imp(conj(x, y), z)
        p = apply(lift_raw(b, book, "pair", x, y), b.hyp(x), b.hyp(y), engine=b)
        return ded(b, b.mp(p, b.hyp(h)), h, x, y)

    def split(b, x, y, z):
        f, g = imp(x, y), imp(x, z)
        p = apply(
            lift_raw(b, book, "pair", y, z),
            b.mp(b.hyp(x), b.hyp(f)),
            b.mp(b.hyp(x), b.hyp(g)),
            engine=b,
        )
        return ded(b, p, f, g, x)

    primitive("compose", "phi psi chi", compose)
    primitive("curry", "phi psi chi", curry)
    primitive("split", "phi psi chi", split)
    primitive(
        "dne", "phi", lambda b, x: b.deduct(neg(neg(x)), b.dne(b.hyp(neg(neg(x)))))
    )
    primitive(
        "contra",
        "phi psi",
        lambda b, x, y: b.deduct(imp(x, y), b.contrapose(b.hyp(imp(x, y)))),
    )

    def by_contradiction(b, x, y):
        a, c = imp(neg(x), y), imp(neg(x), neg(y))
        h = b.hyp(neg(x))
        return ded(b, b.raa(x, b.mp(h, b.hyp(a)), b.mp(h, b.hyp(c))), a, c)

    primitive("raa", "phi psi", by_contradiction)
    return book


def connectives(book):
    def cases(b, a, c, t):
        o = either(a, c)
        h, j = imp(a, t), imp(c, t)
        no = b.mp(b.hyp(neg(t)), b.contrapose(b.hyp(h)))
        right = b.mp(no, b.at(b.ax("df-or", dict(phi=a, psi=c)), 0, b.hyp(o)))
        result = b.raa(t, b.mp(right, b.hyp(j)), b.hyp(neg(t)))
        return b.ded(result, o, h, j)

    def exclude(b, a, t):
        first, second = imp(a, t), imp(a, neg(t))
        h = b.dne(b.hyp(neg(neg(a))))
        return b.ded(
            b.raa(neg(a), b.mp(h, b.hyp(first)), b.mp(h, b.hyp(second))), first, second
        )

    book.add("cases", "phi psi chi", cases)
    book.add("exclude", "phi psi", exclude)

    def connective(op):
        def prove(b, x, y, u, v):
            lhs, rhs = iff(x, u), iff(y, v)

            def direction(a, c, d, e, i):
                before, after = N(op, a, c), N(op, d, e)
                p, q = b.hyp(lhs), b.hyp(rhs)
                z = b.hyp(before)
                if op == "or":
                    result = b.split(
                        z,
                        lambda h: b.or_intro(after, 0, b.at(p, i, h)),
                        lambda h: b.or_intro(after, 1, b.at(q, i, h)),
                    )
                else:
                    forward = b.at(q, i, b.at(z, 0, b.at(p, 1 - i, b.hyp(d))))
                    backward = b.at(p, i, b.at(z, 1, b.at(q, 1 - i, b.hyp(e))))
                    result = b.iff_intro(b.deduct(d, forward), b.deduct(e, backward))
                return b.deduct(before, result)

            return b.ded(
                b.iff_intro(direction(x, y, u, v, 0), direction(u, v, x, y, 1)),
                lhs,
                rhs,
            )

        return prove

    for op in ("iff", "or"):
        book.add("cong_" + op, "phi psi chi theta", connective(op))
    return book
