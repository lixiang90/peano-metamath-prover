"""Classify all zeros of an integer quadratic in a box by splitting cones.

At a node, s[:6] are the constant, x, y, xx, xy, yy coefficients.
s[6:9] and s[9:] describe u*x+v*y <= w as (w,u,v). Both local
coordinates are natural numbers. The coordinates not occurring in either
bound have already been eliminated. All proof decisions are local.
"""

from dataclasses import dataclass

# code 0,1: separate x=0 from x>0. code 2,3: likewise for y.
# code 4,5,6: separate equality, x>y and x<y. Substitutions below are
# x=I+A*u+B*v and y=J+D*u+E*v. All cover the *entire* corresponding cell.
CHILD = ((0, 1), (2, 3), (4, 5, 6))
SUB = (
    (0, 0, 0, 0, 0, 1),
    (1, 1, 0, 0, 0, 1),
    (0, 1, 0, 0, 0, 0),
    (0, 1, 0, 1, 0, 1),
    (0, 1, 0, 0, 1, 0),
    (1, 1, 1, 0, 0, 1),
    (0, 1, 0, 1, 1, 1),
)


def substitute(s, k):
    i, a, b, j, d, e = SUB[k]
    f, x, y, p, q, r, u, v, w, h, m, n = s
    g = x + 2 * p * i + q * j
    l1 = y + 2 * r * j + q * i
    return (
        f + i * (x + p * i + q * j) + j * (y + r * j),
        a * g + d * l1,
        b * g + e * l1,
        p * a * a + q * a * d + r * d * d,
        2 * p * a * b + q * (a * e + b * d) + 2 * r * d * e,
        p * b * b + q * b * e + r * e * e,
        u - v * i - w * j,
        v * a + w * d,
        v * b + w * e,
        h - m * i - n * j,
        m * a + n * d,
        m * b + n * e,
    )


def choice(s):
    """-4 bound contradiction, -3 equation contradiction, -2 point,
    -1 policy decision, 0/1 forced cut of the only remaining axis.
    """
    if s[6] < 0 or s[9] < 0:
        return -4
    lo = min(s[1], s[2], s[3], s[4], s[5])
    hi = max(s[1], s[2], s[3], s[4], s[5])
    if (s[0] > 0 and lo >= 0) or (s[0] < 0 and hi <= 0):
        return -3
    if s[7] + s[10] == 0:
        if s[8] + s[11] == 0:
            return -2
        return 1
    if s[8] + s[11] == 0:
        return 0
    return -1


def start(coeff, lo, hi):
    if (
        len(coeff) != 6
        or len(lo) != 2
        or len(hi) != 2
        or any(type(z) is not int for z in (*coeff, *lo, *hi))
        or any(not 0 <= x <= y for x, y in zip(lo, hi, strict=True))
    ):
        raise ValueError("integer quadratic and a finite box on naturals expected")
    c, x, y, a, b, d = coeff
    i, j = lo
    return (
        c + i * (x + a * i + b * j) + j * (y + d * j),
        x + 2 * a * i + b * j,
        y + 2 * d * j + b * i,
        a,
        b,
        d,
        hi[0] - i,
        1,
        0,
        hi[1] - j,
        0,
        1,
    )


def extent(s, axis):
    out = 0
    for offset in (6, 9):
        slope = s[offset + 1 + axis]
        if slope:
            x = s[offset] // slope + 1
            if not out or x < out:
                out = x
    return out


def hand(s, method):
    """Baselines use only the same active coefficients and box as the policy."""
    if method == "side":
        return int(extent(s, 0) > extent(s, 1))
    if method == "slope":
        return int(abs(s[1]) + abs(s[3]) < abs(s[2]) + abs(s[5]))
    if method == "diagonal":
        return 2
    if method == "cone":
        # Opposite signs on the axes, or a large interaction opposing both
        # squares, make a comparison attractive.
        a, b, d = s[3:6]
        if (a * d < 0 or b * a < 0 and b * d < 0 or a == d == 0 and b) and min(
            extent(s, 0), extent(s, 1)
        ) > 1:
            return 2
        return hand(s, "slope")
    if method == "look":
        # Two steps of exact sign/bound lookahead.
        def estimate(row, depth):
            action = choice(row)
            if action < -1:
                return 1.0
            if depth == 0:
                return (5.0 if action >= 0 else 12.0) + 0.001 * min(
                    100, extent(row, 0) + extent(row, 1)
                )
            return 1 + min(
                sum(estimate(substitute(row, k), depth - 1) for k in CHILD[t])
                for t in (range(3) if action == -1 else (action,))
            )

        return min(
            range(3), key=lambda i: sum(estimate(substitute(s, k), 1) for k in CHILD[i])
        )
    raise ValueError("unknown baseline")


@dataclass
class Node:
    s: tuple
    action: int
    sub: tuple = ()

    def record(self):
        return [self.action, *[c.record() for c in self.sub]]

    def points(self, hi):
        if self.action == -2:
            yield (hi[0] - self.s[6], hi[1] - self.s[9])
        else:
            for c in self.sub:
                yield from c.points(hi)


class Exhausted(Exception):
    """The result cannot be treated as a complete classification."""


def solve(coeff, lo, hi, policy="cone", budget=2048, max_depth=160):
    root = start(coeff, lo, hi)
    stats = dict(nodes=0, decisions=0, depth=0, actions=[0, 0, 0])

    def walk(s, depth):
        if depth > max_depth or stats["nodes"] >= budget:
            raise Exhausted(stats.copy())
        stats["nodes"] += 1
        stats["depth"] = max(depth, stats["depth"])
        action = choice(s)
        if action == -1:
            action = hand(s, policy) if isinstance(policy, str) else policy(s)
            if type(action) is not int or not 0 <= action < 3:
                raise ValueError("illegal split")
            stats["decisions"] += 1
            stats["actions"][action] += 1
        return Node(
            s,
            action,
            tuple(walk(substitute(s, k), depth + 1) for k in CHILD[action])
            if action >= 0
            else (),
        )

    plan = walk(root, 0)
    pts = sorted(plan.points(hi))
    if len(set(pts)) != len(pts) or any(start(coeff, p, hi)[0] for p in pts):
        raise ArithmeticError("incorrect search tree")
    return plan, pts, stats
