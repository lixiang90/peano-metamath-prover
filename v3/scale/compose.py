"""Grow longer proof trees by typed backward composition, with no formula templates.

Pick a branching or unary rule, unify its open slots with independently renamed
source rules and retain some slots as assumptions. A complete witness is then
rediscovered from the rule program, using only the public scope.
"""

from collections import Counter
from dataclasses import dataclass
from itertools import chain

from metamath_generator.token_mm import TokenHypothesis, make_assertion
from v3.generic.trace import public_key, profile
from v3.rounds.data import public_state
from .calculus import Problem, resolve, symbols
from .data import branches, identity
from .generate import flatten
from .hand import Buckets
from .permutation import reorder


def raw_statement(obs):
    vs = obs["variable_types"]
    hs = [TokenHypothesis(v, "$f", (t, v)) for v, t in vs.items()]
    hs.extend(
        TokenHypothesis(str(i), "$e", ("|-", *h.split()))
        for i, h in enumerate(obs["premises"])
    )
    return make_assertion(
        "draft", "$p", ("|-", *obs["goal"].split()), hs, set(vs), obs["disjoints"]
    )


def distinct(pairs, env):
    edges = set()
    for a, b in pairs:
        xs = {v for v in symbols(a, env) if isinstance(v, int)}
        ys = {v for v in symbols(b, env) if isinstance(v, int)}
        if xs & ys:
            return None
        edges.update(tuple(sorted((x, y))) for x in xs for y in ys)
    return edges


def project(goal, leaves, types, edges):
    """Publish mandatory variables only. Fresh proof-local binders stay private."""
    names = {}

    def render(expr):
        return " ".join(
            names.setdefault(t, f"v{len(names)}") if isinstance(t, int) else t
            for t in symbols(expr, {})
        )

    result = render(goal)
    premises = list(map(render, leaves))
    pairs = [
        sorted((names[a], names[b])) for a, b in edges if a in names and b in names
    ]
    return {
        "goal": result,
        "premises": premises,
        "variable_types": {n: types[v] for v, n in names.items()},
        "disjoints": sorted(pairs),
        "proved_intermediates": [],
    }


@dataclass(frozen=True)
class Target:
    depth: int
    max_nodes: int
    max_open: int = 8
    max_tokens: int = 160
    max_variables: int = 20
    close_sides: bool = False
    compact: bool = False


class Composer:
    def __init__(self, lib, rng, labels=None):
        self.lib = lib
        self.rng = rng
        self.allowed = set(lib.labels if labels is None else labels)
        self.roots = [n for n in lib.labels if lib.arities[n] and n in self.allowed]
        self.buckets = Buckets(lib)
        # The only method used here is schematic unification. No theorem facts
        # or constraints from this arbitrary source rule are available in grow().
        self.unifier = Problem(lib, lib.rules[self.roots[0]])
        self.stats = Counter()

    def extend(
        self, open_slots, tree, types, env, pairs, goal, plan, force, close=False
    ):
        rng = self.rng
        candidates = list(open_slots)
        rng.shuffle(candidates)
        if close:
            if force:
                # Preserve one maximally deep open leaf to allow the chain to continue.
                candidates.remove(max(candidates, key=len))
            candidates.sort(key=len)
        elif force:
            candidates.sort(key=lambda p: -len(p))
        elif len(open_slots) > plan.max_open:
            candidates.sort(key=lambda p: len(p))
        old_counts = Counter(tree.values())
        for path in candidates[: (10 if close else 5)]:
            target = resolve(open_slots[path], env)
            choices = self.buckets.matches(target, closed=close)
            proposals = []
            for label in rng.sample(
                choices,
                len(choices)
                if close
                else min(56 if plan.compact else 32, len(choices)),
            ):
                if label not in self.allowed:
                    continue
                rule = self.lib.compile(label, len(tree))
                n = len(rule.hypotheses)
                if not close and force and (len(path) < plan.depth - 1 and not n):
                    continue
                remaining = plan.max_nodes - len(tree) - len(open_slots)
                if (
                    n > remaining
                    or len(open_slots) + n - 1 > plan.max_open + 2
                    or old_counts[label] >= (5 if plan.close_sides else 3)
                    or (label == tree.get(path[:-1]) and (n > 1 or plan.close_sides))
                ):
                    continue
                variables = types | rule.types
                trial = env.copy()
                self.stats["unifications"] += 1
                if not self.unifier.unify(target, rule.conclusion, trial, variables):
                    continue
                children = tuple(resolve(h, trial) for h in rule.hypotheses)
                if resolve(target, trial) in children or len(set(children)) != len(
                    children
                ):
                    continue
                if distinct(pairs + rule.distinct, trial) is None:
                    continue
                slots = {k: v for k, v in open_slots.items() if k != path}
                slots.update((path + (j,), h) for j, h in enumerate(rule.hypotheses))
                words = list(
                    chain.from_iterable(
                        symbols(t, trial) for t in (goal, *slots.values())
                    )
                )
                variables_used = len({w for w in words if isinstance(w, int)})
                if len(words) > plan.max_tokens or variables_used > plan.max_variables:
                    continue
                slack = plan.max_open - len(open_slots)
                score = (
                    rng.random() * 3.5
                    - 0.7 * old_counts[label]
                    - 0.011 * len(words)
                    - max(0, n - 1) * (1.4 if slack <= 1 else 0.15)
                    + (0.6 if not n and not force else 0)
                    - (
                        2.3 * n + 0.2 * len(words) + variables_used
                        if plan.compact
                        else 1.75 * n + 0.08 * len(words)
                        if plan.close_sides
                        else 0
                    )
                )
                proposals.append(
                    (
                        score,
                        slots,
                        tree | {path: label},
                        variables,
                        trial,
                        pairs + rule.distinct,
                    )
                )
                if len(proposals) >= (10 if plan.compact else 4):
                    break
            if proposals:
                return max(proposals, key=lambda x: x[0])[1:]
        return None

    def grow(self, plan):
        label = self.rng.choice(self.roots)
        rule = self.lib.compile(label, 0)
        slots = {(i,): h for i, h in enumerate(rule.hypotheses)}
        tree, types, env, pairs = {(): label}, rule.types, {}, rule.distinct
        target_nodes = self.rng.randint(plan.depth, min(plan.max_nodes, plan.depth + 6))
        while slots and len(tree) < plan.max_nodes:
            depth = 1 + max(map(len, tree))
            force = depth < plan.depth
            if not force and len(tree) >= target_nodes and len(slots) <= plan.max_open:
                break
            next_step = None
            if plan.close_sides and (
                len(slots) >= plan.max_open
                or (force and len(slots) > 2 and self.rng.random() < 0.45)
            ):
                next_step = self.extend(
                    slots,
                    tree,
                    types,
                    env,
                    pairs,
                    rule.conclusion,
                    plan,
                    force,
                    close=True,
                )
            if not next_step:
                next_step = self.extend(
                    slots, tree, types, env, pairs, rule.conclusion, plan, force
                )
            if not next_step:
                break
            slots, tree, types, env, pairs = next_step
        goal = resolve(rule.conclusion, env)
        leaves = [resolve(slots[k], env) for k in sorted(slots)]
        if (
            1 + max(map(len, tree)) < plan.depth
            or goal in leaves
            or len(leaves) > plan.max_open
            or len(tree) + len(leaves) > plan.max_nodes
            or len(set(tree.values())) < min(4, plan.depth)
        ):
            self.stats["rejected_size"] += 1
            return None
        ids = {t: i for i, t in enumerate(dict.fromkeys(leaves))}
        edges = distinct(pairs, env)
        if edges is None:
            raise ValueError("inconsistent $d")
        obs = project(goal, list(ids), types, edges)

        def visit(path):
            if path in slots:
                return ids[resolve(slots[path], env)]
            name = tree[path]
            return name, tuple(
                visit(path + (i,)) for i in range(self.lib.arities[name])
            )

        program = visit(())
        steps = list(flatten(program))
        if len(steps) != len(tree) + len(leaves):
            raise ValueError("incomplete tree")
        return obs, program

    def draw(self, plan, parser, one, seen):
        self.stats["trials"] += 1
        candidate = self.grow(plan)
        if candidate is None:
            return None
        obs, program = candidate
        raw = raw_statement(obs)
        if one and one.check(raw):
            self.stats["one_step"] += 1
            return None
        key = identity(obs)
        if key in seen:
            self.stats["duplicate"] += 1
            return None
        props = profile(program)
        row = reorder({"observation": obs, "steps": list(flatten(program))}, self.rng)
        uid = public_key(raw)
        p = Problem(self.lib, public_state(row["observation"], parser, uid))
        solved = p.replay(row["steps"])
        if not solved or solved[1] < plan.depth:
            self.stats["no_replay_or_redundant"] += 1
            return None
        seen.add(key)
        self.stats["admitted"] += 1
        row.update(
            id=uid,
            key=key,
            depth=props["depth"],
            proof_shape=props["proof"],
            shape=props["shape"],
            branches=branches(row["steps"], self.lib.arities),
        )
        return row, p, solved
