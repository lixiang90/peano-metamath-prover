"""Value-guided growth of the existing proof DAG. No formula templates or online solver."""

from collections import Counter
from dataclasses import dataclass
from functools import lru_cache

from v3.bridges.generator import Connect, POLICIES, RULES
from v3.extraction.diversity import templates, expand
from v3.extraction.study import library, view, visible


@dataclass(frozen=True)
class Mode:
    mixing: float = 0
    novelty: bool = False
    guard: bool = False
    engine: str = "balanced"
    productive: bool = False


MODES = {
    "balanced": Mode(),
    "staged": Mode(engine="staged"),
    "cover": Mode(novelty=True),
    "value": Mode(1.0),
    "guided": Mode(0.45, True, True),
    "efficient": Mode(novelty=True, productive=True),
    "feedback": Mode(0.4, True, True, productive=True),
}


@lru_cache(maxsize=2)
def primitive_rules(db):
    source = {k for k, r in db.assertions.items() if r.kind == "$a"}
    measure = expand(templates(db), source)
    return {
        k: measure(k, len(r.essential)).rules for k, r in db.assertions.items() if r.expression[0] == "|-"
    }


def canonical(words, types):
    names = {}
    return tuple((types[w], names.setdefault(w, len(names))) if w in types else w for w in words)


def shape(tree, arguments=()):
    """Erase rule names and keep ordered dependencies and open positions."""
    if isinstance(tree, int):
        return arguments[tree] if arguments else None
    return tuple(shape(t, arguments) for t in tree[1])


def mixed_weights(base, scores, mix):
    """Reserve 1-mix of the original probability mass, including for unscored rules."""
    if not mix:
        return base
    directed = [b * 2 ** (2.3 * s) for b, s in zip(base, scores, strict=True)]
    scale = sum(base) / sum(directed)
    return [(1 - mix) * b + mix * scale * d for b, d in zip(base, directed, strict=True)]


class Growth(Connect):
    def __init__(self, db, original, seed, mode, credit, exposure=None, support=None):
        self.mode = mode
        self.tables = credit if mode.mixing else {}
        self.goals = Counter()
        self.trees = Counter()
        self.action_counts = Counter()
        self.contexts = Counter()
        self.join_counts = Counter()
        self.values = {}
        self.support = dict(support or {})
        self.combinations = Counter()
        self.reach = {}
        if mode.productive:
            if not exposure or not support:
                raise ValueError("missing rule exposure or primitive library")
            for name, (n, viable) in exposure.items():
                rate = (viable + 4) / (n + 12)
                self.reach[name] = max(0.20, min(2.5, ((0.1 + rate) / 0.5) ** 1.45))
        super().__init__(db, original, seed, POLICIES[mode.engine])

    def metric(self, key, label):
        return self.tables.get(key, {}).get(label, (0, 0, 0))[2]

    def value(self, label):
        if label not in self.values:
            final = self.metric("final", label)
            earlier = self.metric("earlier", label)
            self.values[label] = max(-1.0, min(3.0, max(final, 0.76 * earlier)))
        return self.values[label]

    def affinity(self, consumer, producer):
        pair = self.metric("join", consumer + "/" + producer)
        single = self.metric("parent", producer)
        earlier = self.metric("earlier", producer)
        bonus = 0.65 * pair + 0.22 * single + 0.13 * earlier
        if self.mode.guard:
            bonus /= (1 + 0.35 * self.join_counts[consumer, producer]) ** 0.5
        return bonus

    def _choose_rule(self, rules):
        if not self.mode.mixing and not self.mode.productive:
            return super()._choose_rule(rules)
        # The same lottery still selects closed vs conditional and old vs generated rules.
        # A generated alias inherits its source's usage penalty.
        base = [1 / (1 + self.rule_uses[r.label]) ** 0.5 for r in rules]
        if self.mode.productive and rules[0].essential:
            # Weight only source rules with measured opportunity counts. New nodes
            # get a neutral prior, and remain fully eligible as producers.
            base = [b * self.reach.get(r.label, 1.0) for b, r in zip(base, rules, strict=True)]
        if not self.mode.mixing:
            return self.rng.choices(rules, weights=base, k=1)[0]
        scores = []
        for r in rules:
            root = self.roots[r.label]
            s = self.value(root)
            if self.mode.guard:
                s /= (1 + 0.08 * self.action_counts[root]) ** 0.5
            scores.append(s)
        self.stats["value_lotteries"] += 1
        return self.rng.choices(rules, weights=mixed_weights(base, scores, self.mode.mixing), k=1)[0]

    def _producers(self, rule, index, n, prefer_closed=False):
        options = super()._producers(rule, index, n, prefer_closed)
        if not self.mode.mixing or len(options) < 2:
            return options
        label = self.roots[rule.label]

        def priority(t):
            i, r = t
            return i - n * self.mode.mixing * self.affinity(label, self.roots[r.label])

        ordered = [r for _, r in sorted(enumerate(options), key=priority)]
        self.stats["changed_first_parent"] += ordered[0] != options[0]
        return ordered

    def _topology(self, rule, parents):
        args = []
        for i in range(len(rule.essential)):
            if i not in parents:
                args.append(None)
                continue
            label = parents[i].proof[-1]
            if label in self.templates:
                args.append(shape(self.templates[label]))
            else:
                args.append((None,) * len(self.assertions[label].essential))
        if rule.label in self.templates:
            return shape(self.templates[rule.label], args)
        return tuple(args)

    def _rank(self, rule, fact, parents):
        score = super()._rank(rule, fact, parents)
        label = self.roots[rule.label]
        if self.mode.novelty:
            key = canonical(fact.expression, self.variable_types)
            tree = self._topology(rule, parents)
            score += (
                2.6 / (1 + self.goals[key])
                + 2.8 / (1 + self.trees[tree])
                + 1 / (1 + self.contexts[label, key])
            )
        if self.mode.productive and fact.expression[0] == "|-":
            used = self._support(rule, parents)
            score += 3 / (1 + self.combinations[used])
        if self.mode.mixing and parents:
            affinity = max(self.affinity(label, self.roots[p.proof[-1]]) for p in parents.values())
            score += self.mode.mixing * 2 * max(0, affinity)
        return score

    def _support(self, rule, parents):
        return self.support[rule.label].union(*(self.support[p.proof[-1]] for p in parents.values()))

    def _admit(self, fact, rule, parents, reserved):
        if not super()._admit(fact, rule, parents, reserved):
            return False
        item = self.generated[-1]
        name = item.assertion.label
        root = self.roots[rule.label]
        if fact.expression[0] == "|-":
            if self.mode.productive:
                used = self.support[name] = self._support(rule, parents)
                self.combinations[used] += 1
            tree = shape(self.templates[name])
            key = canonical(fact.expression, self.variable_types)
            self.goals[key] += 1
            self.trees[tree] += 1
            self.contexts[root, key] += 1
            self.action_counts[root] += 1
            for p in parents.values():
                self.join_counts[root, self.roots[p.proof[-1]]] += 1
            self.links[name].update(
                attempt=self.stats["attempts"],
                work=self.stats["match_states"],
                operation=root,
                goal_frequency=self.goals[key],
                shape_frequency=self.trees[tree],
            )
        return True


def sampler(folder, arm, seed, credit):
    db, meta = library(folder)
    mode = MODES[arm]
    if meta["sha256"] != credit["library"]:
        raise ValueError("the available library changed since calibration")
    support = primitive_rules(db) if mode.productive else None
    return Growth(
        view(db, visible(meta, RULES)),
        meta["source"],
        seed,
        mode,
        credit["tables"],
        credit.get("exposure"),
        support,
    )
