"""Blind evaluation. Search processes only open public problems and admitted libraries."""

from argparse import ArgumentParser
from dataclasses import asdict, replace
from random import Random
from time import perf_counter, process_time_ns

from .experiment import cohort, input_info, network, options, record, run_batch
from .explore import library_names
from .harness import Decisions, Library
from .ledger import checksum, read, seed_of, stop, write
from .panel import validate
from .proof import Derivation, Packet
from .search import Budget
from .study import basis, safe_name
from .terms import Clause
from .validation import checked


def strategy(row, base, settings):
    budget = replace(base, **row.get("budget", {}))
    settings = replace(settings, **row.get("settings", {}))
    get = row.get("retrieve", "full")
    mode = row.get("guide", "none")
    return budget, settings, get, mode


def measure(sp, net, library, queries, row, base, settings, *, clock=None):
    limit, opts, get, mode = strategy(row, base, settings)
    tick = perf_counter()
    now = process_time_ns()
    engine = row.get("engine", "classic")
    if engine == "classic":
        agent = Library(sp, net, library)
    elif engine in ("board", "plain", "stable"):
        from .control import Controller

        agent = Controller(sp, net, library, rigid=engine != "plain")
        agent.pointwise = engine == "stable"
        if "access" in row:
            from .access import Access

            agent.solver.access = Access(row["access"])
    else:
        raise ValueError("invalid search engine")
    records = []
    for q in queries:
        stop()
        answer, mask = agent.solve(q, limit, opts, retrieve=get, guide=mode)
        if answer.expanded > limit.expansions or answer.tested > limit.tests:
            raise ValueError("search ran out of bounds")
        records.append((answer.public(), mask))
        if clock is not None:
            clock.append(perf_counter() - tick)
    cpu = (process_time_ns() - now) * 1e-9
    seconds = perf_counter() - tick
    return records, dict(agent.stats, cpu=cpu, wall=seconds)


def certify_answers(g, base, plan, inputs, queries, answers):
    """Check every success in its exact library and mask. Emit identical proofs once."""
    packet = Packet(base, g)
    n = len(g.blueprints)
    used = {}
    for key in sorted({row["using"] for row in plan["arms"].values()}):
        prior = inputs[key]
        packet.reset()
        for item in prior:
            packet.append(item, True)
        seen = {}
        for name, spec in plan["arms"].items():
            if spec["using"] != key:
                continue
            limit, opts, get, mode = strategy(
                spec, Budget(**plan["budget"]), Decisions(**plan["decisions"])
            )
            labels = []
            for index, (q, (response, mask)) in enumerate(zip(queries, answers[name], strict=True)):
                path, e, t, why = response
                if not (0 <= e <= limit.expansions and 0 <= t <= limit.tests):
                    raise ValueError("invalid costs")
                if bool(path) != (why in ("solved", "assumption")):
                    raise ValueError("disagreement on status")
                k = len(prior)
                if mask is None:
                    if get != "full" and k > opts.retrieve:
                        raise ValueError("missing retrieval")
                elif (
                    not 0 <= mask < 1 << k or get == "full" or mask.bit_count() != min(k, opts.retrieve)
                ):
                    raise ValueError("unfair retrieval")
                if mask is not None and any(x >= n and not mask & (1 << (x - n)) for x in path):
                    raise ValueError("retrieved forbidden rule")
                if not path:
                    labels.append(None)
                    continue
                pair = index, tuple(path)
                if pair not in seen:
                    seen[pair] = packet.append(Derivation(q, tuple(path)))
                labels.append(seen[pair])
            used[name] = labels
    return packet, used


def job(args):
    a, task = args
    tick = perf_counter()
    stop(a.out)
    plan = task["plan"]
    n, s = task["name"], str(task["seed"])
    folder = a.out / n / s
    source = a.growth / n / s / "libraries.json.gz"
    public = a.panel / "public" / n / (s + ".json.gz")
    if (
        checksum(source) != task["job"]["knowledge"]
        or checksum(public) != task["job"]["public"]
        or input_info(a.root, a.models, n) != plan["inputs"]
    ):
        raise ValueError("changed blind inputs")
    sp, model, _, _ = network(a.root, a.models, n, plan["pilot"])
    commitments = read(source)
    if "base" in commitments:
        raise ValueError("reserved")
    knowledge = {name: [Derivation.read(x) for x in library] for name, library in commitments.items()}
    knowledge["base"] = []
    qs = [Clause.read(x) for x in read(public)]
    for q in qs:
        sp.g.validate(q)
    if len(qs) != len({x.tag() for x in qs}):
        raise ValueError("duplicate query")
    if {item.q.tag() for h in knowledge.values() for item in h} & {x.tag() for x in qs}:
        raise ValueError("visible target")
    base = Budget(**plan["budget"])
    settings = Decisions(**plan["decisions"])
    results = {}
    stats = {}
    order = list(plan["arms"])
    Random(seed_of(s, "order")).shuffle(order)
    for label in order:
        spec = plan["arms"][label]
        rows, times = measure(sp, model, knowledge[spec["using"]], qs, spec, base, settings)
        results[label] = rows
        stats[label] = times
    packet, labels = certify_answers(sp.g, basis(a.root, n), plan, knowledge, qs, results)
    check = checked(packet, folder, "answers", not plan["pilot"])
    write(folder / "answers.json.gz", dict(order=order, results=results, labels=labels))
    record(folder, task, ["answers.json.gz"], stats=stats, check=check, elapsed=perf_counter() - tick)
    return n, s, len(qs), len(order), packet.n, round(perf_counter() - tick, 2)


def run(a):
    registry = read(a.panel / "complete.json")
    program = read(a.panel / "plan.json")
    if registry["stage"] != "panel" or registry["plan"] != checksum(a.panel / "plan.json"):
        raise ValueError("no target commitment")
    config = read(a.config)
    budget = asdict(Budget(**config.get("budget", {})))
    opts = asdict(Decisions(**config.get("decisions", {})))
    inputs = {}
    specs = {}
    paths = [a.panel / "public"]
    panels = {}
    for task, note in cohort(a.growth, "growth"):
        name = task["name"]
        seed = task["seed"]
        if name not in inputs:
            p = program["systems"][name]
            if p["growth"] != checksum(a.growth / "complete.json") or registry["systems"][
                name
            ] != checksum(a.panel / name / "panel.json"):
                raise ValueError("changed commitments")
            panels[name] = validate(a.panel, name, p, hidden=False)
            if task["plan"]["inputs"] != input_info(a.root, a.models, name):
                raise ValueError("different model")
            for k, row in config["arms"].items():
                safe_name(k)
                if row["using"] not in library_names(task["plan"]) | {"base"}:
                    raise ValueError("unknown library")
            inputs[name] = dict(
                pilot=p["pilot"],
                inputs=task["plan"]["inputs"],
                budget=budget,
                decisions=opts,
                arms=config["arms"],
                program=checksum(a.config),
            )
            specs[name] = {}
            paths.extend([basis(a.root, name), a.models / name])
        f = a.growth / name / str(seed) / "libraries.json.gz"
        paths.append(f)
        specs[name][seed] = dict(
            public=panels[name]["files"][str(seed)]["public"],
            knowledge=note["files"]["libraries.json.gz"],
        )
    # Children cannot open any hidden subdirectory, development examples or
    # training data. The parent checks hashes before launching these workers.
    run_batch(a, "search", job, inputs, specs, paths)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    options(parser, "root", "models", "growth", "panel", "out", "config")
    run(parser.parse_args())
