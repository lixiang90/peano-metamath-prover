"""Control the public hypotheses carried through random Metamath joins."""

from collections import defaultdict
from dataclasses import dataclass
from itertools import combinations

from metamath_generator.generic import GenericConfig
from v3.extraction.study import Staged, library, view, visible

RULES = "staged_axioms"  # K2 retains every public original $p.


@dataclass(frozen=True)
class Policy:
    limit: int = 8
    mode: str = "original"


POLICIES = {
    "staged": Policy(),
    "cap3": Policy(3),
    "fill3": Policy(3, "closed"),
    "link3": Policy(3, "links"),
    "link2": Policy(2, "links"),
    "soft": Policy(8, "links"),
    "indexed": Policy(8, "indexed"),
    "balanced": Policy(8, "balanced"),
}


def outside(expr, public, variables):
    """The expression fits the original scope but is not a contiguous public span."""
    words = expr[1:]
    if not words or (set(words) & variables) - {w for seq in public for w in seq}:
        return False
    return not any(
        seq[i : i + len(words)] == words for seq in public for i in range(1, len(seq) - len(words) + 1)
    )


class Connect(Staged):
    def __init__(self, db, original, seed, policy):
        self.policy = policy
        self.buckets = defaultdict(list)
        self.history = {}
        self.links = {}
        cfg = GenericConfig(
            seed=seed,
            max_hypotheses=policy.limit,
            partial_premise_probability=0.30 if policy.mode == "original" else 0.0,
        )
        super().__init__(db, cfg, original)

    def _add_pool(self, fact):
        size = len(self.pool)
        super()._add_pool(fact)
        if (
            self.policy.mode not in {"indexed", "balanced"}
            or len(self.pool) == size
            or fact.depth >= self.config.max_proof_depth
        ):
            return
        r = self.assertions.get(fact.proof[-1])
        if r is None:
            return
        w = r.expression
        head = w[1] if len(w) > 1 and w[1] not in r.variable_types else None
        self.buckets[w[0], head].append(r)

    def _indexed(self, rule, index, n):
        pattern = rule.essential[index].expression
        if len(pattern) < 2 or pattern[1] in rule.variable_types:
            return super()._producers(rule, index, n)
        # Draw from compatible outer constants plus open-headed producers.
        # A hit only qualifies for the usual joint unification and proof checks.
        pool = self.buckets[pattern[:2]] + self.buckets[pattern[0], None]
        batch = self.rng.sample(pool, min(4 * n, len(pool)))
        root = self.roots[rule.label]

        def priority(r):
            count = self.edges[root, index, self.roots[r.label]]
            return (1 + count) ** 0.5 * self.rng.random()

        batch.sort(key=priority)
        return batch[:n]

    def _producers(self, rule, index, n, prefer_closed=False):
        if self.policy.mode == "closed":
            return super()._producers(rule, index, n, True)
        if self.policy.mode in {"indexed", "balanced"}:
            options = self._indexed(rule, index, n)
        else:
            options = super()._producers(rule, index, n, prefer_closed)
        if self.policy.mode in {"links", "indexed", "balanced"} and len(rule.essential) > 1:
            # Preserve the random shortlist and the number of unification attempts.
            # Keep room for a second path. Sometimes retain the original order.
            if self.policy.mode == "balanced":
                # Mix a short, easily discharged side with a longer path.
                target = self.rng.choice([1, 2, 2, 3, 4])
                options.sort(
                    key=lambda r: abs(self.rule_depths.get(r.label, 1) - target)
                    + 0.45 * len(r.essential)
                    + self.rng.random() * 2
                )
            elif self.rng.random() < 0.80:

                def priority(r):
                    depth = self.rule_depths.get(r.label, 1)
                    return (
                        len(r.essential)
                        + 0.3 * max(0, depth - 4)
                        - 1.55 * (depth >= 2)
                        + self.rng.random() * 1.35
                    )

                options.sort(key=priority)
        return options

    def _join(self, rule, index, bound, parent, budget, state=None):
        for trial, proofs, update in super()._join(rule, index, bound, parent, budget, state):
            if self.policy.mode in {"links", "indexed", "balanced"}:
                inherited = {h for p in proofs.values() for h in p.hypotheses}
                if len(inherited) > self.policy.limit:
                    # Sparsify early. Later substitutions could in principle merge hypotheses.
                    self.stats["over_provisional_limit"] += 1
                    break
                if len({p.expression for p in proofs.values()}) < len(proofs):
                    self.stats["repeated_parent"] += 1
                    break
            yield trial, proofs, update

    def _independent(self, parents):
        # Two different multistep results already generated in this batch.
        # Neither depends on the other. They may still share earlier ancestors.
        paths = [
            (p.proof[-1], p.expression) for p in parents.values() if self.rule_depths.get(p.proof[-1], 1) >= 2
        ]
        return any(
            a != b and x != y and a not in self.history[b] and b not in self.history[a]
            for (a, x), (b, y) in combinations(paths, 2)
        )

    def _rank(self, rule, fact, parents):
        score = super()._rank(rule, fact, parents)
        if self.policy.mode not in {"links", "indexed", "balanced"}:
            return score
        public = (fact.expression, *fact.hypotheses)
        novel = any(p.depth >= 2 and outside(p.expression, public, self.variables) for p in parents.values())
        # Reward actual connections and pay for the union of inherited and new premises.
        # No task-specific symbols or formula templates enter this score.
        return (
            score
            + 1.5 * (len(parents) >= 2)
            + 1.3 * self._independent(parents)
            + 1.7 * novel
            + 0.6 * (len(parents) == len(rule.essential))
            + 0.55 * max(0, 4 - len(fact.hypotheses))
        )

    def _admit(self, fact, rule, parents, reserved):
        if not super()._admit(fact, rule, parents, reserved):
            return False
        item = self.generated[-1]
        label = item.assertion.label
        deps = {name for name in item.proof if name in self.history}
        self.history[label] = deps.union(*(self.history[k] for k in deps))
        inherited = {h for p in parents.values() for h in p.hypotheses}
        if not inherited.issubset(fact.hypotheses):
            raise ValueError("lost inherited premises")
        different = len({p.expression for p in parents.values()}) >= 2
        fork = self._independent(parents)
        self.links[label] = {
            "arity": len(rule.essential),
            "matched": len(parents),
            "reserved": reserved,
            "missed": item.unmatched_premises,
            "inherited": len(inherited),
            "new": len(fact.hypotheses) - len(inherited),
            "distinct_parents": different,
            "filled": different and len(parents) == len(rule.essential),
            "fork": fork,
            "contains_fork": fork or any(self.links[k]["contains_fork"] for k in deps),
            "parents": [p.proof[-1] for p in parents.values()],
        }
        return True


def sampler(folder, arm, seed):
    db, meta = library(folder)
    return Connect(view(db, visible(meta, RULES)), meta["source"], seed, POLICIES[arm])
