"""Layered proof search over a finite, public or proposed arithmetic term vocabulary."""

from collections import defaultdict, deque
from dataclasses import dataclass
from itertools import combinations, product

from pa_prover_v21.kernel import N
from .divisibility import div
from .panel import add, mul


def arithmetic(node, types):
    return [n for n in node.walk() if n.op in {"0", "S", "+", "*"} or n.op in types]


def factor(t):
    if t.op == "+":
        left, right = t.args
        if left.op == right.op == "*" and left.args[0] == right.args[0]:
            return mul(left.args[0], add(left.args[1], right.args[1]))
    return None


def regroup(t):
    if t.op == "+" and t.args[1].op == "+":
        x, right = t.args
        y, z = right.args
        return add(add(x, y), z)
    return None


def public_terms(target):
    roots = [target.conclusion, *(h.expr for h in target.hypotheses)]
    return list(dict.fromkeys(t for root in roots for t in arithmetic(root, target.variable_types)))


def vocabulary(target, policy, limit, work=None, *, closure_depth=128):
    public = public_terms(target)
    terms = set(public)
    proposed = []
    if policy == "surface" or limit == 0:
        return terms, proposed
    if policy == "enumerate":
        seeds = sorted(public, key=lambda t: (sum(1 for _ in t.walk()), str(t)))
        for a, b in product(seeds, repeat=2):
            for t in (add(a, b), mul(a, b)):
                if t not in terms:
                    proposed.append(t)
                    terms.add(t)
                    if len(proposed) >= limit:
                        return terms, proposed
        return terms, proposed
    if policy not in {"factor", "algebra", "focused", "two_ended", "pairs", "structural", "feedback"}:
        raise ValueError(policy)
    queue = deque(public)
    visible = {x.op for x in target.conclusion.walk() if x.op in target.variable_types}
    anchors, pairs, supported = set(), set(), set()
    goal = target.conclusion.args[0]
    if policy in {"two_ended", "pairs", "structural", "feedback"} and goal.op == "divides":
        divisors = set(goal.args[0].walk())
        for h in target.hypotheses:
            fact = h.expr.args[0]
            if fact.op == "divides" and fact.args[0] in divisors:
                names = {x.op for x in fact.args[1].walk() if x.op in target.variable_types}
                anchors.update(names)
                if policy in {"pairs", "structural", "feedback"}:
                    pairs.update(combinations(sorted(names), 2))
                if fact.args[1].op == "+":
                    supported.add(fact.args[1].args)
    priorities = {}
    def support(t):
        # Compare operand pairs structurally, including after peeling common left factors.
        for s in t.walk():
            if s.op != "+":
                continue
            left, right = s.args
            for other in (right, right.args[0]) if right.op == "+" else (right,):
                a, b = left, other
                while True:
                    if (a, b) in supported:
                        return 1
                    if a.op != "*" or b.op != "*" or a.args[0] != b.args[0]:
                        break
                    a, b = a.args[1], b.args[1]
        return 0
    def priority(t):
        if t not in priorities:
            symbols = {x.op for x in t.walk()}
            hits = sum(x in symbols and y in symbols for x, y in pairs)
            exact = support(t) if policy in {"structural", "feedback"} else 0
            priorities[t] = (exact, len(symbols & visible), hits, len(symbols & anchors))
        return priorities[t]
    next_refresh = 0
    while queue and len(proposed) < limit:
        if policy == "feedback" and goal.op == "divides" and len(proposed) >= next_refresh:
            available = set()
            proof, stats = solve(target, terms, max_depth=closure_depth, observed=available)
            if work is not None:
                work["feedback_calls"] = work.get("feedback_calls", 0) + 1
                work["feedback_firings"] = work.get("feedback_firings", 0) + stats["firings"]
            if proof:
                break
            supported.update(y.args for f in available if f.op == "divides"
                             for x, y in (f.args,) if x in divisors and y.op == "+")
            priorities.clear()
            next_refresh = len(proposed)+4
        if policy in {"focused", "two_ended", "pairs", "structural", "feedback"}:
            # Prioritize terms sharing object variables with the current goal, regardless of their source.
            t = max(queue, key=priority)
            queue.remove(t)
        else:
            t = queue.popleft()
        options = (factor(t),) if policy == "factor" else (factor(t), regroup(t))
        for new in options:
            if new is None or new in terms:
                continue
            proposed.append(new)
            for part in arithmetic(new, target.variable_types):
                if part not in terms:
                    terms.add(part)
                    queue.append(part)
            if len(proposed) >= limit:
                break
    return terms, proposed


@dataclass(eq=False, frozen=True)
class Step:
    goal: object
    rule: str
    args: tuple = ()
    parents: tuple = ()


def ordered_proof(root):
    seen, order = set(), []
    def visit(p):
        if p not in seen:
            seen.add(p)
            for q in p.parents:
                visit(q)
            order.append(p)
    visit(root)
    return order


def proof_stats(root):
    levels, witnesses = {}, {}
    order = ordered_proof(root)
    for p in order:
        levels[p] = 1 + max((levels[q] for q in p.parents), default=-1)
        if p.goal.op != "divides":
            continue
        if p.rule == "hyp":
            witnesses[p] = N(f"w{p.args[0]}")
        elif p.rule in {"sum", "trans"}:
            u, v = (witnesses[q] for q in p.parents)
            witnesses[p] = (add if p.rule == "sum" else mul)(u, v)
        else:
            witnesses[p] = witnesses[p.parents[0]]
    stats = {"depth": levels[root], "uses": sum(p.rule != "hyp" for p in order)}
    if root in witnesses:
        w = witnesses[root]
        stats.update(witness=str(w), witness_nodes=sum(bool(t.args) for t in w.walk()), witness_depth=w.depth-1)
    return stats


def firings(frontier, known, sums, scales, rewrites):
    outgoing, incoming, implications = defaultdict(list), defaultdict(list), defaultdict(list)
    for known_step in known.values():
        goal = known_step.goal
        if goal.op == "divides":
            a, b = goal.args
            outgoing[a].append(known_step)
            incoming[b].append(known_step)
        elif goal.op == "implies":
            implications[goal.args[0]].append(known_step)
    for p in frontier:
        for major in implications[p.goal]:
            result = major.goal.args[1]
            yield Step(result, "mp", (p.goal, result), (p, major))
        if p.goal.op != "divides":
            continue
        a, b = p.goal.args
        for q in outgoing[b]:
            c = q.goal.args[1]
            yield Step(div(a, c), "trans", (a, b, c), (p, q))
        for q in incoming[a]:
            c = q.goal.args[0]
            yield Step(div(c, b), "trans", (c, a, b), (q, p))
        for term in sums[b]:
            x, y = term.args
            left, right = known.get(div(a, x)), known.get(div(a, y))
            if left and right:
                yield Step(div(a, term), "sum", (a, x, y), (left, right))
        for k, numerator in scales[b].items():
            denominator = scales[a].get(k)
            if denominator is not None:
                yield Step(div(denominator, numerator), "scale", (a, b, k), (p,))
        for new, kind, parameters in rewrites[b]:
            yield Step(div(a, new), kind, (*parameters, a), (p,))


def solve(target, terms, max_depth=128, max_firings=None, observed=None):
    goal = target.conclusion.args[0]
    sums, scales, rewrites = defaultdict(list), defaultdict(dict), defaultdict(list)
    for t in sorted(terms, key=str):
        if t.op == "*":
            k, x = t.args
            scales[x][k] = t
        if t.op == "+":
            x, y = t.args
            sums[x].append(t)
            if y != x:
                sums[y].append(t)
            f, r = factor(t), regroup(t)
            if f is not None and f in terms:
                rewrites[f].append((t, "spread", (x.args[0], x.args[1], y.args[1])))
            if r is not None and r in terms:
                rewrites[r].append((t, "regroup", (x, *y.args)))
    known = {h.expr.args[0]: Step(h.expr.args[0], "hyp", (i,)) for i, h in enumerate(target.hypotheses)}
    frontier = list(known.values())
    total, depth, status = 0, 0, "exhausted"
    while goal not in known and frontier:
        if depth >= max_depth:
            status = "depth_cap"
            break
        next_layer = {}
        for step in firings(frontier, known, sums, scales, rewrites):
            if max_firings is not None and total >= max_firings:
                status = "firing_cap"
                break
            total += 1
            if step.goal not in known:
                next_layer.setdefault(step.goal, step)
        known.update(next_layer)
        frontier = list(next_layer.values())
        depth += 1
        if status == "firing_cap":
            break
    proof = known.get(goal)
    row = {"status": "found" if proof else status, "rounds": depth, "firings": total, "facts": len(known)}
    if proof:
        row.update(proof_stats(proof))
    if observed is not None:
        observed.update(known)
    return proof, row
