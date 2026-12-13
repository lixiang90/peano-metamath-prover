"""Bounded, two-sided joins over raw Metamath words. No AST or operator table."""

from collections import Counter, defaultdict

from metamath_generator.generic import GenericGenerator, MatchBudget, SamplingFailure, statement_key
from metamath_generator.token_mm import substitute
from .trace import apply_shape, profile, trace


def align(left, right, types, nullable, budget, rng):
    """A finite subset of word unification. Each branch eliminates one unknown.

    Integer slots distinguish the two assertion namespaces, even if their $f
    names coincide. Strings (including variables fixed by earlier joins) are
    rigid. We do not introduce fresh word variables for partial overlaps.
    """
    pending = [(left, right, {}, None)]
    max_width = 2*(len(left)+len(right))
    while pending:
        budget.spend()
        a, b, env, edit = pending.pop()
        if edit is not None:
            a, b = substitute(a, edit), substitute(b, edit)
            if max(len(a), len(b)) > max_width:
                continue
            env = {**{i: substitute(w, edit) for i, w in env.items()}, **edit}
        while a and b and a[0] == b[0]:
            a, b = a[1:], b[1:]
        while a and b and a[-1] == b[-1]:
            a, b = a[:-1], b[:-1]
        if not a and not b:
            yield env
            continue
        options = []
        for x, y in ((a, b), (b, a)):
            if not x or x[0] not in types:
                continue
            v = x[0]
            lo = int(types[v] not in nullable)
            hi = y.index(v) if v in y else len(y)
            if len(x) == 1:
                lo = max(lo, len(y))
            for length in range(lo, hi+1):
                if (len(x) > 1 and x[1] not in types and length < len(y)
                        and y[length] not in types and x[1] != y[length]):
                    continue
                options.append((v, y[:length]))
        rng.shuffle(options)
        # Defer substitution until a branch is actually visited.
        pending.extend((a, b, env, {v: value}) for v, value in options)


def nullable_types(rules):
    """Overestimate which types might admit an empty replacement, including under $e."""
    empty = set()
    while True:
        n = len(empty)
        for r in rules:
            types = r.variable_types
            if all(types.get(x) in empty for x in r.expression[1:]):
                empty.add(r.expression[0])
        if len(empty) == n:
            return empty


class JoinGenerator(GenericGenerator):
    """Keep the v1 proof constructor, limits, rule scheduling, kernel and exporter."""

    def __init__(self, database, config=None, *, cover=True, joint=True, rigid=False, focus=False):
        super().__init__(database, config)
        self.cover = cover
        self.joint = joint
        self.rigid = rigid
        self.focus = focus
        self.nullable = nullable_types(self.source_rules)
        self.roots = {r.label: r.label for r in self.source_rules}
        self.edges = Counter()
        self.templates = {}
        self.shapes = Counter()
        self.connections = Counter()
        self.grammar = defaultdict(list)
        self.unspecific = defaultdict(list)
        self.typed = {}
        for rule in self.source_rules:
            if rule.essential:
                continue
            expr = rule.expression
            if len(expr) > 1 and expr[1] not in rule.variable_types:
                self.grammar[expr[:2]].append(rule)
            else:
                self.unspecific[expr[0]].append(rule)

    def _resolve_type(self, goal, budget, depth, trail=frozenset()):
        """Prove $f by consuming typed spans; cache only successful closed witnesses."""
        budget.spend()
        existing = self.by_expression.get(goal)
        if existing:
            return min(existing, key=lambda f: (len(f.hypotheses), f.depth, len(f.proof)))
        if goal in self.typed:
            return self.typed[goal]
        if goal in trail or depth <= 0:
            return None
        rules = list(self.grammar.get(goal[:2], ())) + list(self.unspecific.get(goal[0], ()))
        for rule in rules:
            budget.spend()
            pattern, types = rule.expression, rule.variable_types
            if len(pattern) > 1 and pattern[-1] not in types and pattern[-1] != goal[-1]:
                continue
            if len(goal) < sum(types.get(t) not in self.nullable for t in pattern):
                continue
            pending = [(1, 1, {})]
            while pending:
                budget.spend()
                i, j, bindings = pending.pop()
                if i == len(pattern):
                    if j == len(goal):
                        try:
                            result = self._construct(rule, bindings, {})
                        except SamplingFailure:
                            continue
                        if not result.hypotheses and len(self.typed) < self.config.max_pool_nodes:
                            self.typed[goal] = result
                        return result
                    continue
                v = pattern[i]
                if v not in types or v in bindings:
                    word = bindings[v].expression[1:] if v in types else (v,)
                    if goal[j:j+len(word)] == word:
                        pending.append((i+1, j+len(word), bindings))
                    continue
                tail = pattern[i+1:]
                hi = len(goal) - sum(types.get(t) not in self.nullable for t in tail)
                lo = j + int(types[v] not in self.nullable)
                if not tail:
                    lo = max(lo, len(goal))
                for end in range(lo, hi+1):
                    if tail and tail[0] not in types and goal[end:end+1] != tail[:1]:
                        continue
                    w = self._resolve_type((types[v], *goal[j:end]), budget, depth-1, trail | {goal})
                    if w is not None:
                        pending.append((i+1, end, {**bindings, v: w}))
        return None

    def _complete(self, rule, bound, budget, *, instantiate=False):
        """Use different leaves when possible, keeping existing bindings rigid."""
        typed = self._witnesses(rule, bound, budget)
        if typed is None:
            return None
        used = {t for value in bound.values() for t in value}
        for v, typ in rule.variable_types.items():
            if v in typed:
                continue
            options = list(self.leaves[typ])
            self.rng.shuffle(options)
            options.sort(key=lambda w: w.expression[1] in used)
            if instantiate:
                pool = self.by_type[typ]
                options = self.rng.sample(pool, min(len(pool), 4)) + options
            for w in options:
                budget.spend()
                trial = {k: f.expression[1:] for k, f in typed.items()}
                trial[v] = w.expression[1:]
                if rule.disjoints and self._witnesses(rule, trial, budget) is None:
                    continue
                typed[v] = w
                used.update(w.expression[1:])
                break
            else:
                return None
        return typed

    def _join(self, rule, index, bound, parent, budget, state=None):
        """Keep successful joins schematic. Recheck all producers after each refinement."""
        types = dict(state[0]) if state else {}
        def slots(assertion, initial):
            result = dict(initial)
            for v, typ in assertion.variable_types.items():
                if v not in result:
                    key = len(types)
                    types[key] = typ
                    result[v] = (key,)
            return result

        lhs = state[1] if state else slots(rule, bound)
        previous = state[2] if state else {}
        if self.rigid:
            counts = Counter()
            rhs = {}
            for v, t in parent.variable_types.items():
                rhs[v] = (v,) if v in self.variables else self.leaves[t][counts[t]].expression[1:]
                counts[t] += 1
        else:
            rhs = slots(parent, {})
        a = substitute(rule.essential[index].expression, lhs)
        b = substitute(parent.expression, rhs)
        for changes in align(a, b, types, self.nullable, budget, self.rng):
            used = set() if state else {t for value in bound.values() for t in value}
            symbolic = {v: substitute(w, changes) for v, w in lhs.items()}
            producers = {k: (p, {v: substitute(w, changes) for v, w in args.items()})
                         for k, (p, args) in {**previous, index: (parent, rhs)}.items()}
            # Resolve free slots on both sides in a common typed namespace.
            free = {}
            words = [*symbolic.values(), *(s for _, args in producers.values() for s in args.values())]
            for slot in sorted({v for w in words for v in w if v in types}):
                options = self.leaves[types[slot]]
                fresh = [w for w in options if w.expression[1] not in used]
                free[slot] = self.rng.choice(fresh or options).expression[1:]
                used.update(free[slot])
            proposed = {v: substitute(w, free) for v, w in symbolic.items()
                        if v in bound or v in rule.essential[index].expression}
            if self._witnesses(rule, proposed, budget) is None:
                continue
            proofs = {}
            for k, (p, args) in producers.items():
                bindings = {v: substitute(w, free) for v, w in args.items()}
                witnesses = self._witnesses(p, bindings, budget)
                if witnesses is None:
                    break
                try:
                    proof = self._construct(p, witnesses, {})
                except SamplingFailure:
                    break
                if proof.expression in proof.hypotheses:
                    break
                proofs[k] = proof
            else:
                yield proposed, proofs, (types, symbolic, producers)

    def _producers(self, rule, index, n, prefer_closed=False):
        pattern = rule.essential[index].expression
        pool = self.by_type.get(pattern[0], ())
        batch = self.rng.sample(pool, min(len(pool), 4*n))
        options = []
        for p in batch:
            producer = self.assertions.get(p.proof[-1])
            if producer is None or p.depth >= self.config.max_proof_depth:
                continue
            if (len(pattern) > 1 and len(p.expression) > 1 and pattern[1] != p.expression[1]
                    and pattern[1] not in rule.variable_types and p.expression[1] not in self.variables):
                continue
            options.append(producer)
        if self.cover and self.rng.random() < .5:
            root = self.roots[rule.label]
            # A new lemma name cannot make a frequent underlying rule rare again.
            def priority(p):
                op = self.roots[p.label]
                return (1+self.edges[root, index, op])**.5 * self.rng.random()
            options.sort(key=priority)
        if prefer_closed:
            # An open producer can expose the intended hidden argument verbatim.
            options.sort(key=lambda p: len(p.essential))
        return options[:n]

    def _plan(self, rule, budget, count, focus=False):
        indices = list(range(len(rule.essential)))
        self.rng.shuffle(indices)
        connected = []
        if focus:
            for v in rule.variable_types:
                links = [i for i in indices if v in rule.essential[i].expression]
                if v not in rule.expression and len(links) >= 2:
                    connected.append(links)
        reserved = 0
        if connected:
            # If any occurrence were kept open the model could simply copy the word.
            required = self.rng.choice(connected)
            indices = [i for i in indices if i in required or self.rng.random() < .5]
            reserved = len(rule.essential) - len(indices)
        elif len(indices) > 1 and self.rng.random() < self.config.partial_premise_probability:
            reserved = self.rng.randint(1, len(indices)-1) if self.cover else 1
            del indices[-reserved:]
        if not self.cover or self.rng.random() < .7:
            indices.sort(key=lambda i: -sum(t not in rule.variable_types for t in rule.essential[i].expression))
        bound, parents, state = {}, {}, None
        for index in indices:
            for producer in self._producers(rule, index, count, bool(connected)):
                if budget.remaining < 30:
                    break
                self.stats["parent_attempts"] += 1
                cap = min(budget.remaining-20, max(120, self.config.match_budget//5))
                part = MatchBudget(cap)
                try:
                    for trial, proofs, update in self._join(rule, index, bound, producer, part, state):
                        bound = trial
                        parents.update(proofs)
                        if self.joint:
                            state = update
                        break
                except SamplingFailure as exc:
                    if str(exc) != "search_budget":
                        raise
                    self.stats["shortened_joins"] += 1
                finally:
                    budget.remaining -= cap-max(0, part.remaining)
                if index in parents:
                    break
        if not parents:
            raise SamplingFailure("no_matched_premise")
        witnesses = self._complete(rule, bound, budget,
                                   instantiate=self.rng.random() < self.config.instance_probability)
        if witnesses is None:
            raise SamplingFailure("no_typed_substitution")
        fact = self._construct(rule, witnesses, parents)
        public = (fact.expression, *fact.hypotheses)
        hidden = any(v not in rule.expression and len(f.expression) >= 2
                     and (set(f.expression) & self.variables) <= {t for w in public for t in w}
                     and not any(w[i:i+len(f.expression)-1] == f.expression[1:]
                                 for w in public for i in range(1, len(w)))
                     for v, f in witnesses.items())
        return (fact, parents, reserved), hidden

    def _rank(self, rule, fact, parents):
        args = []
        for i in range(len(rule.essential)):
            if i not in parents:
                args.append(i)
                continue
            p = parents[i].proof[-1]
            args.append(self.templates.get(p, (p, tuple(range(len(self.assertions[p].essential))))))
        if rule.label in self.templates:
            tree = apply_shape(self.templates[rule.label], args)
        else:
            tree = (rule.label, tuple(args))
        features = profile(tree)
        novelty = 1/(1+self.shapes[features["shape"]])
        joins = sum(1/(1+self.connections[e]) for e in features["edges"])
        return (int(features["depth"] >= 3) + novelty + min(1, joins)
                + .5*int(len(parents) >= 2) + .5*int(not fact.hypotheses)
                + self.rng.random()*.2 + self.feedback_bonus(features))

    def feedback_bonus(self, features):
        """Optional search evidence. Default sampling is independent of downstream tasks."""
        return 0.0

    def _sample(self, rule, budget):
        if not rule.essential:
            return super()._sample(rule, budget)
        if not self.cover:
            return self._plan(rule, budget, self.config.match_candidates)[0]
        # Compare up to three completions of the SAME selected rule. Partition
        # the original candidate count and share the original search budget.
        plans = min(3, self.config.match_candidates)
        best, score, reason = None, -1, "no_matched_premise"
        for i in range(plans):
            if budget.remaining < 30:
                break
            count = (self.config.match_candidates+i)//plans
            try:
                candidate, hidden = self._plan(rule, budget, count, self.focus and i > 0)
            except SamplingFailure as exc:
                reason = str(exc)
                continue
            fact, parents, _ = candidate
            if fact.expression in fact.hypotheses:
                reason = "public_goal"
                continue
            if statement_key(fact.expression, fact.hypotheses, fact.disjoints, self.variable_types) in self.seen:
                reason = "duplicate"
                continue
            value = self._rank(rule, fact, parents) + 2*int(hidden)
            if value > score:
                best, score = candidate, value
        if best is None:
            raise SamplingFailure(reason)
        return best

    def export(self, directory, typecode=None):
        import json
        paths = super().export(directory, typecode=typecode)
        summary = paths["summary"]
        report = json.loads(summary.read_text(encoding="utf-8"))
        report.update(algorithm="generic-token-join-v3", compare=self.cover, joint=self.joint,
                      rigid=self.rigid, focus=self.focus)
        summary.write_text(json.dumps(report, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
        return paths

    def _admit(self, fact, rule, parents, reserved):
        if not super()._admit(fact, rule, parents, reserved):
            return False
        root = self.roots[rule.label]
        g = self.generated[-1]
        self.roots[g.assertion.label] = root
        tree, _, _ = trace(self, g.assertion, g.proof, self.templates)
        self.templates[g.assertion.label] = tree
        features = profile(tree)
        self.shapes[features["shape"]] += 1
        self.connections.update(features["edges"])
        for i, parent in parents.items():
            self.edges[root, i, self.roots[parent.proof[-1]]] += 1
        return True
