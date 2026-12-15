"""A sparse alternative to guessing coefficientwise contradictions.

Find multipliers of equations E_i=0 such that
sum U_i E_i = 1 + P + sum b_j (x_j-y_j)^2.
All coefficients of P and b_j are nonnegative. Floating point is used
only for proposals. Expand every identity in integers and prove positivity
in PA. All hypotheses, including gap variables, come from the caller.
"""

from dataclasses import dataclass
from fractions import Fraction
from itertools import combinations, combinations_with_replacement
from math import lcm

from .book import N, sq, add, mul, eq, exists, succ
from .bounds import weighted
from .ideal import letters, combination, add_scaled
from .lifts import degree, multiply
from .positive import delta, sign, shifted, contradiction
from .ring import numeral, TWO
from .theory import Theory


def square(i, j):
    diff = {(i,): 1, (j,): -1}
    return multiply(diff, diff)


@dataclass
class Certificate:
    bound: int
    weights: list
    squares: dict
    support: int

    def check(self, rows):
        def coeff(v):
            return type(v) is int and abs(v) < 10**9

        if (
            len(rows) != len(self.weights)
            or any(not coeff(k) for poly in self.weights for k in poly.values())
            or any(
                i == j or not coeff(k) or k <= 0 for (i, j), k in self.squares.items()
            )
        ):
            raise ValueError("invalid coefficients")
        p = combination(rows, self.weights)
        for (i, j), k in self.squares.items():
            add_scaled(p, -k, square(i, j))
        if not sign(p):
            raise ValueError(
                "certificate has a negative coefficient or no strict margin"
            )
        return p

    def record(self, rows):
        remainder = self.check(rows)

        def show(p):
            return [[list(w), k] for w, k in sorted(p.items())]

        return dict(
            bound=self.bound,
            columns=self.support,
            rows=list(map(show, rows)),
            multipliers=list(map(show, self.weights)),
            squares=show(self.squares),
            slack=show(remainder),
        )


def search(rows, bound=3, allow_squares=True, max_columns=5000, restricted=True):
    import numpy as np
    from scipy.optimize import linprog
    from scipy.sparse import coo_matrix

    variables = letters(rows)
    # Prefer multipliers using coordinates involved nonlinearly. This
    # avoids introducing every slack variable into high-degree products.
    active = sorted({v for row in rows for w in row if len(w) >= 2 for v in w})
    columns = []
    monomials = {(): 0}
    rid, cid, values = [], [], []

    def insert(poly, description, orientation):
        if len(columns) >= max_columns:
            raise ValueError("too many products")
        for key, value in poly.items():
            rid.append(monomials.setdefault(key, len(monomials)))
            cid.append(len(columns))
            values.append(-orientation * value)
        columns.append(description)

    for i, row in enumerate(rows):
        if not row:
            continue
        for d in range(bound - degree(row) + 1):
            for term in combinations_with_replacement(
                active if restricted else variables, d
            ):
                if (
                    restricted
                    and degree(row) >= 2
                    and set(term).intersection(letters([row]))
                ):
                    continue
                p = shifted(row, term)
                for orientation in (1, -1):
                    insert(p, (i, term, orientation), orientation)
    if allow_squares and bound >= 2:
        for i, j in combinations(variables, 2):
            insert(square(i, j), (-1, (i, j), 1), -1)
    if not columns:
        return None
    matrix = coo_matrix(
        (values, (rid, cid)), shape=(len(monomials), len(columns))
    ).tocsc()
    target = np.zeros(len(monomials))
    target[0] = -1.0
    cost = np.array([1.0 + 0.2 * len(term) for _, term, _ in columns])
    result = linprog(
        cost, A_ub=matrix, b_ub=target, bounds=(0, None), method="highs-ds"
    )
    if not result.success or not np.isfinite(result.x).all() or result.x.max() <= 0:
        return None
    real = result.x / result.x.max()
    for precision in (1000, 100000, 10000000):
        fractions = [Fraction(float(x)).limit_denominator(precision) for x in real]
        scale = lcm(*(f.denominator for f in fractions))
        if scale >= 10**9:
            continue
        weights = [{} for _ in rows]
        squares = {}
        for (i, term, orient), f in zip(columns, fractions, strict=True):
            if f:
                add_scaled(
                    squares if i < 0 else weights[i], orient, {term: int(scale * f)}
                )
        cert = Certificate(bound, weights, squares, len(columns))
        try:
            cert.check(rows)
        except ValueError:
            continue
        return cert
    return None


def nonnegative(book):
    def proof(b, p, q, x):
        t = Theory(b)
        goal = exists(x, eq(add(sq(p), sq(q)), add(mul(TWO, mul(p, q)), sq(x))))

        def witness(k, e):
            from .bounds import equivalent

            value = equivalent(
                t, add(sq(p), sq(q)), add(mul(TWO, mul(p, q)), sq(k)), [e]
            )
            return t.witness(goal, k, value)

        return t.compare(p, q, witness, lambda w, e: witness(succ(w), e))

    book.add("squaredGap", "a b x0", proof, distinct={("a", "x0"), ("b", "x0")})
    return book


def prove(t, facts, goal, *, bound=3, log=None):
    b = t.b
    rows = [delta(h.formula) for h in facts]
    solution = None
    for k in range(1, bound + 1):
        candidate = search(rows, k) or search(rows, k, restricted=False)
        if candidate is not None:
            solution = candidate
            break
    if solution is None:
        raise ValueError("no nonnegative certificate within degree budget")
    if log is not None:
        log.append(solution.record(rows))
    proofs = [
        weighted(t, h, w) for h, w in zip(facts, solution.weights, strict=True) if w
    ]
    total = proofs[0]
    for h in proofs[1:]:
        total = b.same("+", total, h)

    def combine(acc, items):
        if not items:
            return contradiction(t, [acc], goal, degree=0)
        (i, j), k = items[0]
        h = b.law("squaredGap", N(i), N(j), b.fresh())
        return b.eliminate(
            h,
            lambda w, e: combine(
                b.same("+", acc, b.same("*", b.refl(numeral(k)), e)), items[1:]
            ),
        )

    return combine(total, list(solution.squares.items()))
