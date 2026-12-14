"""Generate optional consequences using only the givens, without the proof of the goal."""

from dataclasses import replace

from pa_prover_v21.kernel import N
from .calculus import Problem, encode, node, resolve, symbols
from .filter import index


def candidates(lib, target):
    values = {}
    for formula in [target.conclusion, *(h.expr for h in target.hypotheses)]:
        for part in formula.args[0].walk():
            t = target.variable_types.get(part.op, lib.types.get(part.op))
            category = lib.outputs.get(t, t)
            if len(str(part).split()) <= 12:
                item = encode(part, {})
                values.setdefault(category, []).append(item)
                if category == "var":
                    values.setdefault("term", []).append(item)
    return values


def draw_side(p, position, env, types, rng, forbidden):
    """Try another public fact or match a proved zero-premise rule."""
    lib = p.lib
    expr = resolve(position, env)
    available = [i for i in range(len(p.facts)) if i != forbidden]
    rng.shuffle(available)
    for i in available:
        tentative = env.copy()
        if p.unify(expr, p.facts[i], tentative, types):
            return f"@{i}", tentative, types
    closed = index(lib).matches(expr, closed=True)
    for name in rng.sample(closed, min(len(closed), 20)):
        aux = lib.compile(name, 1)
        if aux.distinct:
            continue
        tentative = env.copy()
        kinds = types | aux.types
        if p.unify(expr, aux.conclusion, tentative, kinds):
            return name, tentative, kinds
    return None


def implied(lib, target, rng, requested, space):
    """Extend the context with statements formally implied by the old context.

    At least one public premise must participate. Keep the conclusion only
    when a program can be replayed and it is not already a zero-premise rule.
    """
    if not requested or not target.hypotheses:
        return []
    p = Problem(lib, target)
    vals = candidates(lib, target)
    schemas = [
        name
        for name in lib.labels
        if 1 <= lib.arities[name] <= 2 and not lib.rules[name].d_constraints
    ]
    options = [(name, i) for name in schemas for i in range(lib.arities[name])]
    rng.shuffle(options)
    avoid = {p.root.goals[0], *p.facts}
    out = []
    for name, side in options:
        if len(out) >= requested or space < 2:
            break
        rule = lib.compile(name, 0)
        for i in rng.sample(range(len(p.facts)), len(p.facts)):
            env = {}
            types = rule.types
            if not p.unify(rule.hypotheses[side], p.facts[i], env, types):
                continue
            children = [f"@{i}"] * len(rule.hypotheses)
            if len(children) == 2:
                other = draw_side(p, rule.hypotheses[1 - side], env, types, rng, i)
                if not other:
                    continue
                children[1 - side], env, types = other
            conclusion = resolve(rule.conclusion, env)
            free = sorted({x for x in symbols(conclusion, {}) if isinstance(x, int)})
            if any(types[v] not in vals for v in free):
                continue
            for v in free:
                env[v] = rng.choice(vals[types[v]])
            raw = resolve(conclusion, env)
            if raw in avoid:
                continue
            formula = N("|-", node(raw))
            cost = len(str(formula).split())
            if cost > min(32, space) or target.conclusion.args[0] in set(
                formula.args[0].walk()
            ):
                continue
            trial = Problem(lib, replace(target, conclusion=formula))
            if any(
                trial.apply(trial.root, label) is not None
                for label in index(lib).matches(raw, closed=True)
            ):
                continue
            solved = trial.replay([name, *children])
            if solved:
                out.append((formula, solved[0]))
                avoid.add(raw)
                space -= cost
                break
    return out
