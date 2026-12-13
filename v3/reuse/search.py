"""Indexed proposal generation for the repository's heuristic best-first PA prover.

Only the public goal, hypotheses, variable types, $d and exposed assertion schemas
enter search. Winning paths are independently replayed before batch verification.
"""
from collections import defaultdict
from itertools import islice, product
from time import perf_counter_ns

from metamath_generator.model import Node
from metamath_generator.unification import substitute_simultaneous as subst
from neural_prover.environment import BackwardEnvironment, ProofState, Tactic, Transition
from neural_prover.search import HeuristicPolicy, NeuralBestFirstSearch


def match(pattern, target, variables, env):
    """One-way schematic matching. Target variables are rigid, including operator slots."""
    if pattern.op in variables:
        value = Node(target.op) if pattern.args else target
        if env.setdefault(pattern.op, value) != value:
            return False
        if not pattern.args:
            return True
    elif pattern.op != target.op:
        return False
    return len(pattern.args) == len(target.args) and all(
        match(x, y, variables, env) for x, y in zip(pattern.args, target.args))


class Index:
    """Index by conclusion head, with a separate list for schematic heads."""
    def __init__(self, database, lemmas):
        self.database = database
        self.lemmas = tuple(lemmas)
        self.rules = defaultdict(list)
        self.closed = defaultdict(list)
        self.majors = defaultdict(list)
        self.syntax = {}
        for output, productions in database.syntax_rules.items():
            for r in productions:
                head = r.pattern[0]
                if head not in r.variable_types:
                    self.syntax[head] = (output, tuple(r.variable_types[t] for t in r.pattern[1:]))
        self.operators = {}
        for output, productions in database.syntax_rules.items():
            for r in productions:
                if r.pattern[0] in r.variable_types and len(r.pattern) > 1:
                    self.operators[r.variable_types[r.pattern[0]]] = (output, tuple(
                        r.variable_types[t] for t in r.pattern[1:]))
        for r in [*database.logical_assertions.values(), *lemmas]:
            f = r.conclusion.args[0]
            key = None if f.op in r.variable_types else f.op
            self.rules[key].append(r)
            if not r.hypotheses:
                self.closed[key].append(r)
                if f.op == "implies":
                    tail = f.args[1]
                    self.majors[None if tail.op in r.variable_types else tail.op].append(r)


class Indexed(BackwardEnvironment):
    def __init__(self, index, target, work_limit=None):
        super().__init__(index.database, index.lemmas)
        self.index = index
        self.types = target.variable_types
        self.facts = tuple(h.expr for h in target.hypotheses)
        self.distinct = target.d_constraints
        self.typed = {}
        self.closed = {}
        self.proposals = {}
        self.checks = 0
        self.instances = 0
        self.work_limit = work_limit
        self.considered = set()
        self.costs = []

    def spend(self, instance=False):
        if self.work_limit is not None and self.instances+self.checks >= self.work_limit:
            raise WorkLimit
        if instance:
            self.instances += 1
        else:
            self.checks += 1

    def type_of(self, node):
        if node in self.typed:
            return self.typed[node]
        if node.op in self.types:
            typ, children = self.types[node.op], ()
        else:
            typ, children = self.index.syntax.get(node.op, (None, ()))
        if node.args and typ in self.index.operators:
            typ, children = self.index.operators[typ]
        if len(node.args) != len(children) or any(not self.accepts(arg, expected)
                                                 for arg, expected in zip(node.args, children)):
            typ = None
        self.typed[node] = typ
        return typ

    def accepts(self, x, typ):
        got = self.type_of(x)
        return got == typ or (typ == "term" and got == "var")

    def valid(self, rule, mapping):
        self.spend(True)
        if any(v not in mapping or not self.accepts(mapping[v], typ) for v, typ in rule.variable_types.items()):
            return False
        for a, b in rule.d_constraints:
            for v in mapping[a].walk():
                if v.op not in self.types:
                    continue
                for w in mapping[b].walk():
                    if w.op in self.types and tuple(sorted((v.op, w.op))) not in self.distinct:
                        return False
        return True

    def closing(self, goal):
        if goal in self.closed:
            return self.closed[goal]
        head = goal.args[0].op
        for bucket in (head, None):
            for r in self.index.closed[bucket]:
                self.spend()
                binding = {}
                if match(r.conclusion, goal, r.variable_types, binding) and self.valid(r, binding):
                    if r.name.startswith("rl-"):
                        self.considered.add(r.name)
                    self.closed[goal] = Tactic.create(r.name, binding)
                    return self.closed[goal]
        self.closed[goal] = None
        return None

    def directly_closable(self, state, goal):
        return goal in self.facts or self.closing(goal) is not None

    def mp_minors(self, goal, local):
        # A matching major premise fixes the minor; propose it before unrelated subformulas.
        target = goal.args[0]
        for h in self.facts:
            f = h.args[0]
            if f.op == "implies" and f.args[1] == target:
                yield f.args[0]
        for key in (target.op, None):
            for r in self.index.majors[key]:
                self.spend()
                left, right = r.conclusion.args[0].args
                env = {}
                if match(right, target, r.variable_types, env) and self.valid(r, env):
                    if r.name.startswith("rl-"):
                        self.considered.add(r.name)
                    yield subst(left, env)
        yield from (h.args[0] for h in self.facts)
        yield from (n for n in local if self.accepts(n, "wff"))

    def completions(self, r, goal, initial, local):
        vs = r.variable_types
        missing = sorted(set(vs)-initial.keys())
        if not missing:
            yield initial
            return
        if r.name == "ax-mp":
            seen = {goal.args[0]}
            for p in self.mp_minors(goal, local):
                if p not in seen:
                    yield {**initial, "phi": p}
                    seen.add(p)
                    if len(seen) >= 9:
                        break
            return
        # Also support rules whose hidden arguments are constrained by several facts.
        partial = [initial]
        for h in r.hypotheses:
            if not any(n.op in missing for n in h.expr.walk()):
                continue
            updates = []
            for binding in partial:
                for fact in self.facts:
                    trial = binding.copy()
                    self.spend()
                    if (match(h.expr, fact, vs, trial) and len(trial) > len(binding)
                            and trial not in updates):
                        updates.append(trial)
            partial = sorted(updates+partial, key=lambda b: -len(b))[:6]
        for b in partial:
            rest = [v for v in missing if v not in b]
            domains = [[n for n in local if self.accepts(n, vs[v])][:4] for v in rest]
            for args in islice(product(*domains), 8):
                yield {**b, **dict(zip(rest, args))}

    def alternatives(self, goal):
        if goal in self.facts:
            return [(Tactic.create("<ASSUMPTION>"), ())]
        direct = self.closing(goal)
        if direct:
            return [(direct, ())]
        if goal in self.proposals:
            return self.proposals[goal]
        local = tuple(dict.fromkeys(n for f in (goal, *self.facts) for n in f.args[0].walk()))
        results, seen = [], set()
        for key in (goal.args[0].op, None):
            for r in self.index.rules[key]:
                if not r.hypotheses:
                    continue
                self.spend()
                base = {}
                if not match(r.conclusion, goal, r.variable_types, base):
                    continue
                accepted = 0
                for mapping in self.completions(r, goal, base, local):
                    if not self.valid(r, mapping):
                        continue
                    parents = tuple(subst(h.expr, mapping) for h in r.hypotheses)
                    pending = tuple(x for x in parents if x not in self.facts)
                    if goal in pending or pending in seen:
                        continue
                    seen.add(pending)
                    tactic = Tactic.create(r.name, mapping)
                    if not pending:
                        self.proposals[goal] = [(tactic, ())]
                        return self.proposals[goal]
                    results.append((tactic, pending))
                    accepted += 1
                    if accepted == 8:
                        break
        self.proposals[goal] = results
        return results

    def enumerate_tactics(self, state, **kwargs):
        self.metrics.tactic_enumerations += 1
        self.costs.append(self.instances+self.checks)
        choices = self.alternatives(state.current_goal)
        for tactic, pending in choices:
            after = ProofState(state.hypotheses, (*pending, *state.goals[1:]),
                               state.d_constraints, state.variable_types)
            self._transition_cache[state, tactic] = Transition(
                state, tactic, after, pending, tactic.substitution, self.assertions.get(tactic.rule))
            if tactic.rule.startswith("rl-"):
                self.considered.add(tactic.rule)
        self.metrics.candidates_returned += len(choices)
        return [t for t, _ in choices]


class WorkLimit(Exception):
    pass


def solve(index, target, budget, *, work_limit=None):
    start = perf_counter_ns()
    env = Indexed(index, target, work_limit)
    search = NeuralBestFirstSearch(env, HeuristicPolicy(env), max_depth=14, branching=12)
    try:
        result = search.prove(ProofState.from_theorem(target), simulations=budget)
    except WorkLimit:
        result = None
    elapsed = perf_counter_ns()-start
    actions = result.actions if result and result.solved else ()
    row = {"won": bool(actions), "steps": len(actions), "expanded": len(env.costs), "limited": result is None,
           "checks": env.checks, "instances": env.instances, "candidates": env.metrics.candidates_returned,
           "us": round(elapsed/1000), "used": [t.rule for t in actions if t.rule.startswith("rl-")],
           "path": [t.rule for t in actions], "considered": sorted(env.considered)}
    return row, actions
