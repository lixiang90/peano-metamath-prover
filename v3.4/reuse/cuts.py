"""Random connected proof cuts. Infer an interface, without copying its instance.

Cut edges may become distinct hypotheses, or multiple uses of the same one.
Only the original rule indices and hole identities survive. Re-infer all term
sharing and variable restrictions from the edges. No term from a target enters
this calculation.
"""

from argparse import ArgumentParser
from collections import Counter
from pathlib import Path
from random import Random
from time import perf_counter, process_time

from evolution.fragments import Extraction, fragments
from evolution.ledger import checksum, key, read, seed_of, stop, write
from evolution.match import Table
from evolution.proof import Derivation, replay
from evolution.synthesis import action_count
from evolution.terms import alpha_shape, distinct, normalize, size, subst, unify

from .common import (
    bases,
    cli,
    declare,
    finish,
    load_base,
    origins,
    parallel,
    pending,
    raw,
    seal,
    surface,
    witnesses,
)
from .generate import validate


def apart(path):
    """Give each occurrence of a cut edge its own identity."""
    n = 0
    result = []
    for v in path:
        if v < 0:
            n -= 1
            v = n
        result.append(v)
    return tuple(result)


def abstract(g, clauses, program, max_open=4, max_size=96):
    """Principal rule for a proof program, with equality of repeated leaves.

    Variables from separate uses of the same input rule always start fresh.
    Same negative action = use the *same* hypothesis. The only restrictions
    on such a leaf are the constraints inferred from its consumers.
    """
    if not program or program[0] < 0:
        raise ValueError("missing rule")
    pending = []
    types = []
    dv = []
    env = {}
    slots = {}
    for j, idx in enumerate(program):
        if j and not pending:
            raise ValueError("trailing step")
        if idx < 0:
            goal = pending.pop()
            previous = slots.setdefault(idx, goal)
            if not unify(goal, previous, env, types, g.outputs):
                return None
            continue
        rule = clauses[idx].shifted(len(types))
        types.extend(rule.sorts)
        dv.extend(rule.dv)
        if j == 0:
            root = rule.goal
        elif not unify(pending.pop(), rule.goal, env, types, g.outputs):
            return None
        pending.extend(reversed(rule.premises))
    if pending:
        raise ValueError("truncated proof")
    goal = subst(root, env)
    facts = tuple(subst(x, env) for x in slots.values())
    pool = set(facts)
    if goal in pool or len(pool) > max_open or size(goal) + sum(map(size, pool)) > max_size:
        return None
    required = distinct(dv, env)
    if required is None:
        return None
    q, where = normalize(goal, facts, types, required)
    names = {i: -1 - k for i, k in zip(slots, where, strict=True)}
    return Derivation(q, tuple(v if v >= 0 else names[v] for v in program))


def tree(arities, path):
    stack = []
    for i in reversed(path):
        args = () if i < 0 else tuple(stack.pop() for _ in range(arities[i]))
        stack.append((i, args))
    if len(stack) != 1:
        raise ValueError("unbalanced proof")
    return stack[0]


def random_cuts(arities, path, rng, attempts, maximum):
    """Nonuniform-depth cuts from random connected subsets. No formula features."""
    root = tree(arities, path)
    starts = []
    queue = [root]
    while queue:
        p = queue.pop()
        children = [a for a in p[1] if a[0] >= 0]
        if children:
            starts.append(p)
        queue.extend(children)
    if not starts:
        return
    for _ in range(attempts):
        first = rng.choice(starts)
        want = rng.randint(2, maximum)
        active = [((), first)]
        chosen = set()
        while active and len(chosen) < want:
            addr, node = active.pop(rng.randrange(len(active)))
            chosen.add(addr)
            active.extend(((*addr, j), t) for j, t in enumerate(node[1]) if t[0] >= 0)
        pending = [((), first)]
        labels = {}
        program = []
        while pending:
            pos, node = pending.pop()
            v, children = node
            if pos in chosen:
                program.append(v)
                pending.extend(((*pos, j), children[j]) for j in reversed(range(len(children))))
            else:
                # Never identify unrelated subproofs by their top rule.
                code = v if v < 0 else pos
                program.append(labels.setdefault(code, -1 - len(labels)))
        if len(chosen) >= 2:
            yield tuple(program)


def catalog(g, items, graph_ids, cfg, random_seed):
    """Support by independent source graph as well as by distinct statement."""
    clauses = raw(g)
    arities = [len(q.premises) for q in clauses]
    baseline = Table(g)
    limits = Extraction(max_actions=cfg["balanced_calls"], max_depth=cfg["balanced_depth"])
    occurrences = {}
    rng = Random(random_seed)
    for j, (item, graph) in enumerate(zip(items, graph_ids, strict=True)):
        if j % 128 == 0:
            stop()
        conventional = {apart(p) for p in fragments(arities, item.path, limits)}
        extra = set(random_cuts(arities, item.path, rng, cfg["samples"], cfg["max_calls"]))
        extra.update(apart(x) for x in tuple(extra))
        # A graph can contribute at most one unit to the same cut's graph count.
        for program in conventional | extra:
            box = occurrences.setdefault(program, [0, 0, 0, 0])
            box[0] |= 1 << graph
            box[1] += 1
            box[2] += int(program in conventional)
            box[3] += int(program in extra)
    stats = Counter(patterns=len(occurrences), sources=len(items))
    found = {}
    surface_by_rule = {}
    for program, (mask, total, regular, stochastic) in occurrences.items():
        graphs = mask.bit_count()
        if graphs < cfg["min_graphs"]:
            continue
        stats["recurrent"] += 1
        proposal = abstract(g, clauses, program, cfg["open"], cfg["scale"])
        if proposal is None or baseline.direct(proposal.q) is not None:
            continue
        # Do not sum support for different derivations of one interface.
        q = proposal.q
        ident = q.tag()
        value = (graphs, total, -len(q.dv), -action_count(program), regular, program)
        if ident in found and value <= found[ident][0]:
            continue
        found[ident] = (value, proposal, regular, stochastic, mask)
    exposed = {x.q.tag() for x in items}
    rows = []
    for tag, ((graphs, total, _, _, _, program), d, regular, stochastic, mask) in sorted(
        found.items(), key=lambda x: (-x[1][0][0], -x[1][0][1], x[0])
    )[: cfg["cap"]]:
        replay(g, g.blueprints, d)
        row = dict(
            derivation=d.public(),
            tag=tag,
            shape=alpha_shape(d.q, g.outputs),
            graphs=graphs,
            roots=total,
            balanced=regular,
            random=stochastic,
            source_mask=hex(mask),
            seen=tag in exposed,
            pattern=program,
        )
        surface_by_rule[tag] = surface(g, d.q)
        rows.append(row)
        stats.update(
            closed=int(not d.q.premises),
            absent=int(not row["seen"]),
            random_only=int(regular == 0),
            multi_premise=int(len(d.q.premises) > 1),
        )
    stats.update(unique=len(found), selected=len(rows))
    return rows, stats, list(surface_by_rule.values())


def main_job(job):
    a, n, plan = job
    tic = perf_counter()
    cpu = process_time()
    folder = a.out / n
    g = load_base(a.root, n)
    info = validate(a.source, n)
    if info["base"] != g.info["sha"] or checksum(a.source / "complete.json") != plan["source"]:
        raise ValueError("wrong origin")
    items = witnesses(a.source, n)
    origin = read(a.source / "hidden" / n / "sources.json.gz")
    parent = {}
    graph_ids = [parent.setdefault((b, mode), len(parent)) for b, mode, *_ in origin]
    cfg = plan["config"]
    rows, stats, surfaces = catalog(g, items, graph_ids, cfg, seed_of("connected", cfg["seed"], n))
    write(folder / "catalog.json.gz", rows)
    write(folder / "surface.json.gz", sorted(surfaces))
    note = dict(
        system=n,
        plan=key(plan),
        base=g.info["sha"],
        graphs=len(parent),
        counts=stats,
        seconds=perf_counter() - tic,
        cpu=process_time() - cpu,
    )
    seal(folder, note, ["catalog.json.gz", "surface.json.gz"])
    return n, stats["selected"], stats["absent"], stats["random_only"], round(note["seconds"], 1)


def main():
    p = cli(ArgumentParser(description=__doc__))
    p.add_argument("source", type=Path)
    a = p.parse_args()
    cfg = read(a.config)
    if read(a.source / "plan.json")["config"]["stage"] not in cfg["sources"]:
        raise ValueError("must use the proposal partition")
    plan = dict(config=cfg, origins=origins(a), source=checksum(a.source / "complete.json"))
    declare(a.out, plan)
    parallel(
        main_job,
        [(a, n, plan) for n in a.systems if pending(a.out, n, a.resume)],
        [*bases(a), a.source, a.out],
        a.workers,
    )
    finish(a.out, a.systems)
