"""Translate a naked sequence of rewrite actions into a closed PA+ proof tree."""

from functools import lru_cache

from metamath_generator.parser import parse
from pa_prover_v21.kernel import N, eq
from v3.depth.certificates import Certificates
from v3.depth.divisibility import div, theorem
from v3.depth.panel import add, mul
from v3.depth.search import Step
from v3.reuse.assets import SOURCE
from .library import rules
from .terms import LAWS, SYMBOLS, advance, parts

TYPES = {"rw_" + v: "term" for v in SYMBOLS}


@lru_cache(maxsize=32768)
def node(term):
    if len(term) == 1:
        return N("rw_" + term)
    a, b = parts(term)
    return N(term[0], node(a), node(b))


def goal(q):
    t = node(q.start)
    if q.kind == "equal":
        return eq(t, node(q.target))
    if q.kind == "divides":
        return div(node(q.target), t)
    return N(q.kind, t)


def refl(t):
    return Step(eq(t, t), "refl", (t,))


def chain(p, q):
    a, b = p.goal.args
    c, d = q.goal.args
    if b != c:
        raise ValueError("broken equality chain")
    return Step(eq(a, d), "chain", (a, b, d), (p, q))


def congr(op, p, q):
    a, b = p.goal.args
    c, d = q.goal.args
    name = "add_eq" if op == "+" else "mul_eq"
    return Step(eq(N(op, a, c), N(op, b, d)), name, (a, b, c, d), (p, q))


def swap(op, a, b):
    return Step(
        eq(N(op, a, b), N(op, b, a)), "add_comm" if op == "+" else "mul_comm", (a, b)
    )


def local(source, dest, code):
    if code in (3, 5, 7, 9):
        step = local(dest, source, code - 1)
        return Step(eq(source, dest), "flip", (dest, source), (step,))
    x, y = source.args
    if code < 2:
        return swap("+" if not code else "*", x, y)
    if code in (2, 4):
        a, b = x.args
        return Step(eq(source, dest), LAWS[code], (a, b, y))
    if code == 6:
        return Step(eq(source, dest), "distribute", (x, *y.args))
    if code != 8:
        raise ValueError("unknown law")
    # (a+b)*y = y*(a+b) = y*a+y*b = a*y+b*y
    a, b = x.args
    normal = add(mul(y, a), mul(y, b))
    middle = Step(eq(mul(y, x), normal), "distribute", (y, a, b))
    finish = congr("+", swap("*", y, a), swap("*", y, b))
    return chain(chain(swap("*", x, y), middle), finish)


def lift(source, dest, pos, code):
    if not pos:
        return local(node(source), node(dest), code)
    x, y = parts(source)
    a, b = parts(dest)
    if pos <= len(x):
        return congr(source[0], lift(x, a, pos - 1, code), refl(node(y)))
    return congr(source[0], refl(node(x)), lift(y, b, pos - len(x) - 1, code))


def derive(q, path, limit=95):
    term = q.start
    steps = []
    for action in path:
        result = advance(term, action, limit)
        proof = lift(term, result, *divmod(action, 10))
        if proof.goal != eq(node(term), node(result)):
            raise ValueError("changed the wrong subtree")
        steps.append(proof)
        term = result
    if not q.done(term):
        raise ValueError("proof does not close the public goal")
    if not steps:
        steps.append(refl(node(term)))
    # Balanced association avoids deep recursion in the public proof exporter.
    while len(steps) > 1:
        steps = [
            chain(steps[i], steps[i + 1]) if i + 1 < len(steps) else steps[i]
            for i in range(0, len(steps), 2)
        ]
    equality = steps[0]
    if q.kind == "equal":
        return equality
    a, b = node(term).args
    if q.kind == "divides":
        return Step(goal(q), "multiple", (a, node(q.start), b), (equality,))
    name = "square" if q.kind == "square" else "double"
    return Step(goal(q), name, (a, node(q.start)), (equality,))


def compiler():
    db = parse(SOURCE)
    cert = Certificates(db, TYPES)
    cert.rules = rules(db)
    return cert


def submit(cert, q, path, limit=95):
    target = theorem("rewrite_" + q.key(), [], goal(q), TYPES)
    proof = derive(q, path, limit)
    return cert.submit(target, proof)
