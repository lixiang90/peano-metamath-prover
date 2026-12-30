"""Shared structural observation for clauses, actions and anonymous goals.

No text, axiom label, human proof, generator seed or domain indicator enters
an encoding. Constructors have only a local position in the syntax inventory.
"""

from collections import Counter
from dataclasses import dataclass
from math import log1p, sqrt

from .match import Heads
from .synthesis import height
from .terms import Clause, depth, kind, leaves, size, terms

BUCKETS = 96
PAIR_DIM = 22
PROOF_DIM = 8
HISTORY_DIM = 9


def ratio(a, b):
    return a / b if b else 0.0


def jaccard(a, b):
    common = len(a & b)
    return ratio(common, len(a) + len(b) - common)


def norm(x):
    return log1p(max(0, x))


def sym(op, layer, slot):
    return (op + 37) * (layer + 591) * 3001 + (slot + 57) * 479


def dot_features(q):
    """Root identities and typed local neighborhoods as bounded count sketches."""
    bag = [0.0] * BUCKETS

    def put(code, val):
        h = (code * 2654435761) & 0xFFFFFFFF
        bag[(h >> 7) % BUCKETS] += val if h >> 31 else -val

    def visit(t, prev, pos, d):
        if isinstance(t, int):
            h = -2 - q.sorts[t]
        else:
            h = t[0]
            for i, u in enumerate(t[1:]):
                visit(u, h, i, d + 1)
        put(sym(h, 0, 0), 1.0)
        put(sym(h, prev, pos), 1.5 if not d else 0.6)

    visit(q.goal, -6, 0, 0)
    for t in q.premises:
        visit(t, -7, 0, 0)
    factor = 1 / sqrt(1 + q.words())
    return [t * factor for t in bag]


@dataclass(slots=True)
class View:
    q: Clause
    vector: list
    ops: frozenset
    heads: frozenset
    types: frozenset
    root: object
    root_type: int
    slots: tuple
    sizes: tuple
    goal_ops: frozenset
    fact_ops: frozenset
    tokens: frozenset
    dependencies: frozenset


class Space:
    def __init__(self, g):
        self.g = g
        self.n = len(g.blueprints)
        self.target = Heads(g.outputs)
        self.consumer = Heads(g.outputs)
        self.basis = [r.statement for r in g.blueprints]
        self.operators = Counter()
        self.slot_count = 0
        self.stats = {}
        for i, q in enumerate(self.basis):
            self.target.add(i, q.goal, q.sorts)
            for p in q.premises:
                self.consumer.add(self.slot_count, p, q.sorts)
                self.slot_count += 1
            self.operators.update(
                {t[0] for x in q.expressions for t in terms(x) if isinstance(t, tuple)}
            )
        self.cache = {}

    def inspect(self, q):
        hit = self.cache.get(q)
        if hit is not None:
            return hit
        expr = q.expressions
        shapes = tuple(x[0] if isinstance(x, tuple) else None for x in expr)
        sorts = tuple(kind(x, q.sorts, self.g.outputs) for x in expr)
        sizes = tuple(map(size, expr))
        root = set(leaves(q.goal))
        given = Counter(v for p in q.premises for v in leaves(p))
        multiplicity = given.copy()
        multiplicity.update(leaves(q.goal))
        node_sets = [tuple(terms(x)) for x in expr]
        gops = frozenset(x[0] for x in node_sets[0] if isinstance(x, tuple))
        fops = frozenset(x[0] for group in node_sets[1:] for x in group if isinstance(x, tuple))
        ops = gops | fops
        # Structural bigrams are local and never compare variable names across claims.
        edges = frozenset(
            (parent[0], k, child[0] if isinstance(child, tuple) else -1 - q.sorts[child])
            for group in node_sets
            for parent in group
            if isinstance(parent, tuple)
            for k, child in enumerate(parent[1:])
        )
        child_masks = tuple(self.target.mask(x, q.sorts).bit_count() for x in expr)
        adj = self.consumer.mask(q.goal, q.sorts).bit_count()
        n = sum(sizes)
        unique = len({x for group in node_sets for x in group})
        var_count = sum(multiplicity.values())
        free_count = len(q.sorts)
        depths = tuple(map(depth, expr))
        cont = [
            n,
            sizes[0],
            sum(sizes[1:]),
            max(sizes[1:], default=0),
            min(sizes[1:], default=0),
            len(q.premises),
            depths[0],
            max(depths[1:], default=0),
            len(q.dv),
            free_count,
            len(set(q.sorts)),
            len(root),
            len(given),
            len(root & given.keys()),
            len(root - given.keys()),
            len(given.keys() - root),
            max(multiplicity.values(), default=0),
            var_count,
            len(ops),
            len(gops),
            len(fops),
            len(edges),
            len(set(shapes[1:])),
            child_masks[0],
            max(child_masks[1:], default=0),
            min(child_masks[1:], default=0),
            adj,
            min((self.operators[x] for x in ops), default=0),
            max((self.operators[x] for x in ops), default=0),
            sum(1 for v in q.premises if isinstance(v, int)),
        ]
        vector = [
            *map(norm, cont),
            float(isinstance(q.goal, int)),
            float(not q.premises),
            ratio(sizes[0], n),
            ratio(var_count, n),
            ratio(unique, n),
            ratio(free_count, var_count),
            ratio(len(root), free_count),
            ratio(len(root & given.keys()), free_count),
            ratio(len(ops), n),
            jaccard(gops, fops),
            ratio(adj, self.slot_count),
            ratio(child_masks[0], self.n),
            *dot_features(q),
            *[0.0] * PROOF_DIM,
        ]
        obs = View(
            q,
            vector,
            ops,
            frozenset(shapes[1:]),
            frozenset(q.sorts),
            shapes[0],
            sorts[0],
            sorts[1:],
            sizes,
            gops,
            fops,
            edges,
            frozenset(),
        )
        if len(self.cache) >= 3072:
            self.cache.clear()
        self.cache[q] = obs
        return obs

    def derived(self, item, history):
        """Provenance available at admission. Never call on a hidden witness."""
        base = self.inspect(item.q)
        actions = [i for i in item.path if i >= 0]
        depth_of = height(item.path, self.basis + [x.q for x in history])
        leaf_nodes = len(item.path) - len(actions)
        previous = [i for i in actions if i >= self.n]
        structural = [
            len(actions),
            len(set(actions)),
            leaf_nodes,
            depth_of,
            len(previous),
            len(set(previous)),
            max(Counter(actions).values(), default=0),
        ]
        tail = [*map(norm, structural), ratio(len(set(actions)), len(actions))]
        return View(
            item.q,
            base.vector[:-PROOF_DIM] + tail,
            base.ops,
            base.heads,
            base.types,
            base.root,
            base.root_type,
            base.slots,
            base.sizes,
            base.goal_ops,
            base.fact_ops,
            base.tokens,
            frozenset(actions),
        )


def relation(a, b):
    """Directed features, a is a public problem or a rule, b an available action."""
    same = a.root_type == b.root_type
    strict = a.root == b.root and a.root is not None
    compatible = same and (strict or b.root is None)
    contained = (b.root in a.goal_ops or b.root in a.fact_ops) if b.root is not None else False
    return [
        float(same),
        float(strict),
        float(compatible),
        float(contained),
        float(a.root in b.heads),
        float(b.root in a.heads),
        float(b.root_type in a.slots),
        float(a.root_type in b.slots),
        ratio(len(b.heads & a.heads), len(b.heads)),
        ratio(len(b.ops & a.ops), len(b.ops)),
        ratio(len(b.tokens & a.tokens), len(b.tokens)),
        jaccard(a.ops, b.ops),
        jaccard(a.tokens, b.tokens),
        jaccard(a.types, b.types),
        jaccard(a.goal_ops, b.goal_ops),
        jaccard(a.goal_ops, b.fact_ops),
        jaccard(a.fact_ops, b.goal_ops),
        jaccard(a.fact_ops, b.fact_ops),
        jaccard(a.dependencies, b.dependencies),
        abs(norm(a.sizes[0]) - norm(b.sizes[0])),
        abs(norm(sum(a.sizes)) - norm(sum(b.sizes))),
        abs(norm(len(a.slots)) - norm(len(b.slots))),
    ]


def context(items, catalog):
    """Mean pairwise overlap with the knowledge already available at birth."""
    records = []
    for q in items:
        if not catalog:
            records.append([0.0] * (PAIR_DIM + 1))
        else:
            rows = [relation(q, r) for r in catalog]
            records.append([norm(len(rows)), *(sum(col) / len(rows) for col in zip(*rows))])
    return records


def goal_view(q, t, types):
    """Instantiate the current unresolved term with explicit local parameters."""
    ids = {}
    sorts = []

    def convert(node):
        if isinstance(node, int):
            if node not in ids:
                ids[node] = len(ids)
                sorts.append(q.sorts[-1 - node] if node < 0 else types[node])
            return ids[node]
        return (node[0], *(convert(z) for z in node[1:]))

    from .terms import rigid

    goal = convert(t)
    premises = tuple(convert(rigid(p)) for p in q.premises)
    dv = tuple(
        sorted(
            tuple(sorted((ids[-1 - a], ids[-1 - b]))) for a, b in q.dv if -1 - a in ids and -1 - b in ids
        )
    )
    return Clause(goal, premises, tuple(sorts), dv)
