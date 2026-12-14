"""Write a standard compressed Metamath proof from a closed Builder DAG.

A saved step reuses an identical, typed subexpression or proof node. Consumers
need only a standard Metamath verifier. No additional axioms or hypotheses.
"""

from collections import Counter
from functools import lru_cache
from textwrap import wrap

from metamath_generator.database import TheoremDatabase
from metamath_generator.export import _SyntaxCompiler, _ordered_application_proof
from pa_prover_v21.kernel import N


def number(k):
    if type(k) is not int or k <= 0:
        raise ValueError("positive compressed proof index required")
    k, d = divmod(k - 1, 20)
    out = chr(65 + d)
    while k:
        k, d = divmod(k - 1, 5)
        out = chr(85 + d) + out
    return out


class Graph:
    def __init__(self):
        self.nodes = []
        self.index = {}
        self.users = Counter()

    def add(self, stack):
        op = stack[-1]
        children = tuple(stack[:-1])
        if not isinstance(op, str) or any(
            type(i) is not int or not 0 <= i < len(self.nodes) for i in children
        ):
            raise ValueError("malformed application")
        key = (op, children)
        if key not in self.index:
            self.index[key] = len(self.nodes)
            self.nodes.append(key)
            self.users.update(children)
        return [self.index[key]]

    def serialize(self, root, mandatory):
        uses = Counter()
        seen = set()

        # Deep nested inductions can exceed Python's call stack. Visit
        # children in the original left-to-right order in both passes.
        stack = [root]
        while stack:
            i = stack.pop()
            op, children = self.nodes[i]
            if i in seen and children:
                continue
            uses[op] += 1
            seen.add(i)
            stack.extend(reversed(children))

        others = [s for s, _ in uses.most_common() if s not in mandatory]
        names = mandatory + others
        codes = {s: number(i + 1) for i, s in enumerate(names)}
        saved = {}
        parts = []

        work = [(root, False)]
        while work:
            i, done = work.pop()
            if i in saved:
                parts.append(saved[i])
                continue
            op, children = self.nodes[i]
            if children and not done:
                work.append((i, True))
                work.extend((j, False) for j in reversed(children))
                continue
            parts.append(codes[op])
            if children and self.users[i] > 1:
                parts.append("Z")
                saved[i] = number(len(names) + len(saved) + 1)

        text = "".join(parts)
        body = "\n".join(text[i : i + 96] for i in range(0, len(text), 96))
        header = "\n".join(
            wrap(
                " ".join(others),
                width=96,
                break_long_words=False,
                break_on_hyphens=False,
            )
        )
        return "( " + header + " )\n" + body


def export(builder, proof, target, path):
    if (
        proof.formula != target.conclusion.args[0]
        or proof.assumptions
        or target.hypotheses
    ):
        raise ValueError("closed proof of the exact target required")
    db = builder.db
    lines = ["${"]
    ambient = {h.expr: label for label, h in db.active_floating_hypotheses.items()}
    floating = {}
    order = [
        h.expr.args[0].op
        for h in db.active_floating_hypotheses.values()
        if h.expr.args[0].op in builder.types
    ]
    for i, (name, t) in enumerate(sorted(builder.types.items())):
        label = ambient.get(N(t, N(name)))
        if label is None:
            if name not in db.variables:
                lines.append(f"$v {name} $.")
            label = f"v21_f{i}"
            lines.append(f"{label} $f {t} {name} $.")
            order.append(name)
        floating[name] = (label, t)
    for a, b in sorted(builder.distinct):
        lines.append(f"$d {a} {b} $.")
    required = {n.op for n in target.conclusion.walk() if n.op in builder.types}
    if required != set(target.variable_types):
        raise ValueError("unexpected public variable")
    mandatory = [floating[v][0] for v in order if v in required]
    if len(set(mandatory)) != len(required) or len(mandatory) != len(required):
        raise ValueError("ambiguous declaration order")

    graph = Graph()
    compiler = _SyntaxCompiler(TheoremDatabase(db), floating)
    compile_one = compiler.compile

    @lru_cache(maxsize=None)
    def atom(expected, node):
        # Recursive calls in compile_one return singleton graph references.
        return graph.add(compile_one(expected, node))

    compiler.compile = atom

    completed = {}
    active = set()
    todo = [(proof, None)]
    while todo:
        p, fs = todo.pop()
        if p in completed:
            continue
        if p.rule == "hyp" or p.assumptions:
            raise ValueError("dangling local hypothesis")
        ax = db.logical_assertions[p.rule]
        if fs is None:
            if p in active:
                raise ValueError("cyclic proof")
            active.add(p)
            fs = [atom(h.expr.op, p.subst[h.expr.args[0].op]) for h in ax.floating]
            todo.append((p, fs))
            todo.extend((q, None) for q in reversed(p.parents))
        else:
            active.remove(p)
            args = [completed[q] for q in p.parents]
            completed[p] = graph.add(_ordered_application_proof(ax, fs, args))

    root = completed[proof][0]
    count = len(completed)
    completed.clear()
    lines += [
        "${",
        f"v21_result $p {target.conclusion} $= "
        + graph.serialize(root, mandatory)
        + " $.",
        "$}",
        "$}",
    ]
    path.write_bytes(("\n".join(lines) + "\n").encode("ascii"))
    atom.cache_clear()
    return count
