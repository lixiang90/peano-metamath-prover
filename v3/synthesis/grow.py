"""Compose randomly chosen, freshened PA rules by first-order unification."""

from collections import defaultdict
from functools import lru_cache
from random import Random

from metamath_generator.unification import UnificationError, substitute, unify
from pa_prover_v21.kernel import N
from v3.boundary.equations import instantiate
from v3.depth.divisibility import theorem
from v3.depth.search import Step, ordered_proof
from .rules import LAWS


class Reject(Exception):
    """A bounded attempt can fail without changing any later attempt's random stream."""


class Generator:
    def __init__(self, catalog, head_weights=None):
        self.catalog = catalog
        self.by_head = defaultdict(list)
        for name, target in catalog.items():
            self.by_head[target.conclusion.args[0].op].append(name)
        self.heads = sorted(self.by_head)
        self.weights = [head_weights[h] for h in self.heads] if head_weights else None

    @lru_cache(maxsize=1024)
    def fresh(self, rule, index):
        target = self.catalog[rule]
        mapping = {v: N(f"?{index}_{v}") for v in sorted(target.variable_types)}
        head = instantiate(target.conclusion.args[0], mapping)
        parents = tuple(instantiate(h.expr.args[0], mapping) for h in target.hypotheses)
        return head, parents, tuple(mapping.values())

    def draw(self, seed, index, *, steps=None, exploratory=True):
        rng = Random(f"pa-synthesis-v1/{seed}/{index}")
        budget = steps or (rng.randint(6, 20) if exploratory else rng.randint(4, 14))
        op = rng.choices(self.heads, weights=self.weights)[0] if self.weights else rng.choice(self.heads)
        name = rng.choice([r for r in self.by_head[op] if r not in LAWS])
        head, parents, args = self.fresh(name, 0)
        goals = [head, *parents]
        edges = {0: (name, args, tuple(range(1, len(goals))))}
        pending = list(edges[0][2])
        ancestors = {i: {0} for i in pending}
        bindings = {}
        # A new branch may share a previously completed subproof. Only completed nodes
        # can be reused, which prevents a proof from depending on its own conclusion.
        completed = set()
        for serial in range(1, budget):
            if not pending:
                break
            i = pending.pop(rng.randrange(len(pending)))
            g = substitute(goals[i], bindings)
            if completed and rng.random() < .28:
                options = [j for j in sorted(completed) if goals[j].op == g.op and j not in ancestors[i]]
                rng.shuffle(options)
                for j in options:
                    try:
                        changes = unify(g, substitute(goals[j], bindings))
                    except UnificationError:
                        continue
                    bindings.update(changes)
                    edges[i] = ("reuse", (), (j,))
                    break
                if i in edges:
                    completed.add(i)
                    continue
            # Sometimes close a leaf early, keeping it as an explicit public premise.
            if pending and rng.random() < (.07 if exploratory else .15):
                completed.add(i)
            else:
                choices = [r for r in self.by_head[g.op] if r not in LAWS or exploratory]
                rng.shuffle(choices)
                if exploratory:
                    # Vary branching pressure. Nullary laws are most useful away from the root.
                    if len(pending) == 0 and serial < budget//2:
                        choices.sort(key=lambda r: -len(self.catalog[r].hypotheses))
                    elif rng.random() < .5:
                        choices.sort(key=lambda r: (r.startswith("open_"), r == "flip"))
                for rule in choices:
                    new_head, new_parents, args = self.fresh(rule, serial)
                    try:
                        changes = unify(g, new_head)
                    except UnificationError:
                        continue
                    proposed = {**bindings, **changes}
                    before = {substitute(goals[j], proposed) for j in ancestors[i] | {i}}
                    if any(substitute(p, proposed) in before for p in new_parents):
                        continue
                    bindings.update(changes)
                    first = len(goals)
                    goals.extend(new_parents)
                    children = tuple(range(first, len(goals)))
                    for j in children:
                        ancestors[j] = ancestors[i] | {i}
                    pending.extend(children)
                    edges[i] = (rule, args, children)
                    break
                if i not in edges:
                    completed.add(i)
            for parent in reversed(list(edges)):
                if all(child in completed for child in edges[parent][2]):
                    completed.add(parent)

        resolved = [substitute(g, bindings) for g in goals]
        if sum(sum(1 for _ in g.walk()) for g in resolved) > 420:
            raise Reject("size")
        if len(edges) < 3:
            raise Reject("short")
        variables = sorted({v.op for g in resolved for v in g.walk() if v.op.startswith("?")})
        rng.shuffle(variables)
        renaming = {v: N(f"sv{i}") for i, v in enumerate(variables)}
        concrete = [instantiate(g, renaming) for g in resolved]
        leaves = list(dict.fromkeys(g for i, g in enumerate(concrete) if i not in edges))
        rng.shuffle(leaves)
        if concrete[0] in leaves or any(g.op in {"=", "divides"} and g.args[0] == g.args[1] for g in concrete):
            raise Reject("trivial")
        public_vars = {v.op for g in [*leaves, concrete[0]] for v in g.walk() if not v.args}
        if public_vars != {v.op for v in renaming.values()}:
            raise Reject("private_variable")
        types = dict.fromkeys(sorted(public_vars), "var")
        target = theorem(f"sample_{seed}_{index}", leaves, concrete[0], types)
        hypotheses = {g: Step(g, "hyp", (j,)) for j, g in enumerate(leaves)}

        @lru_cache(None)
        def reconstruct(i):
            goal = concrete[i]
            if i not in edges:
                return hypotheses[goal]
            rule, args, children = edges[i]
            if rule == "reuse":
                return reconstruct(children[0])
            if goal in hypotheses:
                raise Reject("shortcut")
            actual = tuple(instantiate(substitute(t, bindings), renaming) for t in args)
            return Step(goal, rule, actual, tuple(map(reconstruct, children)))

        root = reconstruct(0)
        reconstruct.cache_clear()
        trace = ordered_proof(root)
        if len({p.goal for p in trace}) != len(trace):
            raise Reject("repeated_fact")
        return target, root
