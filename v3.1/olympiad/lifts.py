"""Generate new divisibility relations by reducing small multiples.

If U divides V**e and A*V=B*U+R, then U divides R**e. Search is
in integer polynomial arithmetic, never in a trusted external CAS.
Callers must rebuild the chosen instance in the PA proof language.
"""

from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import combinations_with_replacement
from .positive import difference, natural, polynomial, shifted


def multiply(p, q):
    z = defaultdict(int)
    for s, a in p.items():
        for t, b in q.items():
            z[tuple(sorted(s + t))] += a * b
    return {w: n for w, n in z.items() if n}


def power(p, n):
    if type(n) is not int or n < 0:
        raise ValueError("a natural power is required")
    v = {(): 1}
    for _ in range(n):
        v = multiply(v, p)
    return v


def split(p):
    return tuple({w: s * n for w, n in p.items() if s * n > 0} for s in (1, -1))


def degree(p):
    return max(map(len, p), default=-1)


def reduce_multiple(v, u, m):
    """Integral single-divisor reduction in graded monomial order."""
    if degree(u) <= 0:
        raise ValueError("nonconstant modulus required")
    key = lambda w: (len(w), w)  # noqa: E731
    lead = max(u, key=key)
    q = defaultdict(int)
    pending = shifted(v, m)
    remainder = {}
    while pending:
        top = max(pending, key=key)
        powers = Counter(top)
        if not (Counter(lead) <= powers) or pending[top] % u[lead]:
            remainder[top] = pending.pop(top)
            continue
        factor = tuple(sorted((powers - Counter(lead)).elements()))
        scale = pending[top] // u[lead]
        q[factor] += scale
        pending = difference(
            pending, {k: scale * b for k, b in shifted(u, factor).items()}
        )
    return Lift({m: 1}, dict(q), remainder)


def candidates(u, v, budget=2):
    letters = sorted({n for p in (u, v) for w in p for n in w})
    for d in range(budget + 1):
        for word in combinations_with_replacement(letters, d):
            row = reduce_multiple(v, u, word)
            if row.b and row.r:
                row.check(u, v)
                yield row


@dataclass(frozen=True)
class Lift:
    a: dict
    b: dict
    r: dict

    def check(self, u, v):
        if difference(multiply(self.a, v), multiply(self.b, u)) != self.r:
            raise ValueError("invalid polynomial reduction")

    def record(self):
        return {k: sorted(p.items()) for k, p in vars(self).items()}

    def instantiate(self, source, target):
        def sub(p):
            mapping = dict(zip(source, target, strict=True))
            return natural(
                {tuple(sorted(mapping[n].op for n in w)): z for w, z in p.items()}
            )

        return tuple(sub(p) for p in (self.a, self.b, *split(self.r)))


def extract(claim):
    """Read U, V, e from an existential conjunction Su=M, Sv=F, U|V**e."""
    if claim.op != "exists" or claim.args[1].op != "exists":
        raise ValueError("two difference witnesses expected")
    u, t = claim.args
    v, body = t.args
    if u == v or body.op != "and" or body.args[1].op != "and":
        raise ValueError("wrong witnesses")
    left, tail = body.args
    right, constraint = tail.args

    def read(formula, name):
        if (
            formula.op != "="
            or formula.args[0].op != "S"
            or formula.args[0].args != (name,)
        ):
            raise ValueError("successor definition expected")
        p = polynomial(formula.args[1])
        if any(u.op in w or v.op in w for w in p):
            raise ValueError("non-independent definition")
        return difference(p, {(): 1})

    if constraint.op != "divides" or constraint.args[0] != u:
        raise ValueError("wrong divisibility predicate")
    h = polynomial(constraint.args[1])
    e = degree(h)
    if e < 1 or e > 10 or h != {(v.op,) * e: 1}:
        raise ValueError("a power is required")
    return read(left, u), read(right, v), e


def seek(claim, axes, budget=2):
    """Search a symmetric monic quadratic to which a root jump could apply."""
    u, v, e = extract(claim)
    names = tuple(a.op for a in axes)
    x, y, k, z = names
    if len(set(names)) != 4 or any(
        n not in (x, y) for p in (u, v) for w in p for n in w
    ):
        raise ValueError("two independent coordinates and fresh symbols required")
    seen = []
    swap = {x: y, y: x, k: k}
    for lift in candidates(u, v, budget):
        relation = difference(power(lift.r, e), shifted(u, (k,)))
        rows = sorted(
            (c, *(word.count(n) for n in names)) for word, c in relation.items()
        )
        symmetric = all(
            relation.get(tuple(sorted(swap[j] for j in w))) == n
            for w, n in relation.items()
        )
        monic = [r for r in rows if r[1] >= 2] == [(1, 2, 0, 0, 0)]
        ok = symmetric and monic and min(lift.b.values()) > 0
        seen.append(
            dict(
                lift=lift.record(),
                rows=rows,
                symmetric=symmetric,
                monic=monic,
                accepted=ok,
            )
        )
        if ok:
            return lift, rows, seen
    raise ValueError("no symmetric quadratic in the budget")
