"""Prospective experiments. Algorithms write their own libraries, with no future targets."""

from argparse import ArgumentParser
from collections import Counter
from dataclasses import asdict, dataclass, replace
from functools import lru_cache
from pathlib import Path
from random import Random
from time import perf_counter, process_time

from .experiment import earlier, input_info, network, options, record, run_batch
from .harness import Decisions, priority
from .ledger import checksum, key, read, seed_of, stop, write
from .proof import Derivation, Packet, extra
from .study import basis, safe_name
from .synthesis import Frontier, Limits, action_count, height
from .terms import alpha_shape
from .validation import checked


@dataclass(frozen=True, slots=True)
class Growth:
    generations: int = 4
    draws: int = 120
    pool: int = 24
    open: int = 4
    scale: int = 72
    actions: int = 11
    cold: bool = False
    modes: tuple = ("walk", "pool", "branch")

    def __post_init__(self):
        if (
            min(self.generations, self.draws, self.pool, self.actions, self.open, self.scale) < 1
            or not self.modes
        ):
            raise ValueError("growth budget")
        if self.pool > 50:
            raise ValueError("at most 50 proposals for exact tie ordering")


def grow(space, model, rates, old, seed, plan, method, shapes=None):
    spec = Growth(**plan["growth"])
    settings = replace(Decisions(**plan["decisions"]), **method.get("settings", {}))
    base = space.basis
    steps = []
    history = []
    seen = set()
    public = set()
    cost = Counter()
    limits = Limits(spec.open, spec.scale, spec.actions)
    for i in range(spec.generations):
        stop()
        now = process_time()
        library = base + [x.q for x in history]
        mode = Random(seed_of(seed, "mechanism", i)).choice(spec.modes)
        generator = Frontier(space.g, library, seed_of(seed, "proposals", i), limits, mode)
        products = generator.run(spec.draws)
        pool = []
        for item in products:
            tag = item.q.tag()
            public.add(tag)
            if tag in seen:
                continue
            if spec.cold and tag in old:
                continue
            if shapes is not None and alpha_shape(item.q, space.g.outputs) in shapes:
                continue
            seen.add(tag)
            pool.append(item)
            if len(pool) == spec.pool:
                break
        public.update(item.q.tag() for item in products)
        cost.update(
            generation=process_time() - now,
            draws=generator.stats["draws"],
            created=len(products),
            proposals=len(pool),
        )
        now = process_time()
        if len(pool) >= 2:
            chosen, note = priority(
                space,
                model,
                rates,
                history,
                pool,
                method["policy"],
                settings,
                random_key=seed_of(seed, "admission", i),
                shrink=method.get("shrink"),
            )
        else:
            chosen = list(range(len(pool)))
            note = dict(tested=0, score=None)
        cost.update(
            selection=process_time() - now,
            accepted=len(chosen),
            shortage=2 - len(chosen),
            pairs=note["tested"],
        )
        for k in chosen:
            item = pool[k]
            cost.update(
                reuses=int(any(v >= len(base) for v in item.path)),
                unseen=int(item.q.tag() not in old),
                height=height(item.path, library),
                words=item.q.words(),
                length=action_count(item.path),
            )
        steps.append(
            dict(
                step=i,
                mode=mode,
                pool=[item.public() for item in pool],
                chosen=chosen,
                events=generator.stats,
                decision=note,
            )
        )
        history.extend(pool[k] for k in chosen)
    if cost["draws"] != spec.generations * spec.draws:
        raise ValueError("draw budget")
    cost.update(
        shapes=len({alpha_shape(x.q, space.g.outputs) for x in history}),
        patterns=len({tuple(t for t in x.path if t >= 0) for x in history}),
    )
    return steps, public, cost


def materialize(steps, packet=None):
    """No within-round dependencies. Emit each pool member before promoting any."""
    if packet is not None:
        packet.reset()
    history = []
    for i, row in enumerate(steps):
        keep = row["chosen"]
        pool = [Derivation.read(x) for x in row["pool"]]
        if (
            row["step"] != i
            or len(keep) > 2
            or len(set(keep)) != len(keep)
            or not all(0 <= k < len(pool) for k in keep)
        ):
            raise ValueError("illegal admission")
        if packet is not None:
            labels = [packet.append(item) for item in pool]
            packet.db.extend(extra(pool[k].q, labels[k]) for k in keep)
        history.extend(pool[k] for k in keep)
    return history


def point(label, limit):
    return label + "_g" + str(limit)


def library_names(plan):
    labels = set(plan["methods"])
    return labels | {point(k, r) for k in labels for r in plan.get("snapshots", [])}


@lru_cache(maxsize=4)
def old_shapes(path, name):
    return set(read(path / name / "public.json.gz")["shapes"])


@lru_cache(maxsize=6)
def training_union(first, next_data, name, shapes):
    load = old_shapes if shapes else earlier
    src = load(first, name)
    return src if next_data is None else src | load(next_data, name)


def job(args):
    a, t = args
    tic = perf_counter()
    n, s, plan = t["name"], t["seed"], t["plan"]
    folder = a.out / n / str(s)
    stop(a.out)
    base = basis(a.root, n)
    sp, model, rates, meta = network(a.root, a.models, n, plan["pilot"])
    if input_info(a.root, a.models, n) != plan["inputs"]:
        raise ValueError("changed inputs")
    if meta["source"] != checksum(a.fit / n / "summary.json"):
        raise ValueError("wrong training data")
    old = training_union(a.fit, a.additional, n, False)
    shapes = training_union(a.fit, a.additional, n, True) if plan.get("new_shapes") else None
    packet = Packet(base, sp.g)
    methods = {}
    stats = {}
    exposures = set()
    first = None
    for label, spec in plan["methods"].items():
        steps, used, cost = grow(sp, model, rates, old, s, plan, spec, shapes)
        tag = key(steps[0]["pool"])
        if first is None:
            first = tag
        if first != tag:
            raise ValueError("different starting pool")
        history = materialize(steps, packet)
        methods[label] = [item.public() for item in history]
        for limit in plan.get("snapshots", []):
            ident = point(label, limit)
            if ident in methods or ident in plan["methods"]:
                raise ValueError("duplicate snapshot")
            methods[ident] = [item.public() for item in materialize(steps[:limit])]
        if plan["growth"]["cold"] and cost["unseen"] != len(history):
            raise ValueError("public train formula in cold cohort")
        stats[label] = cost
        exposures.update(used)
        write(folder / (label + ".json.gz"), steps)
    write(folder / "libraries.json.gz", methods)
    write(folder / "public.json.gz", dict(statements=sorted(exposures)))
    check = checked(packet, folder, "commit", not plan["pilot"])
    files = ["libraries.json.gz", "public.json.gz", *(k + ".json.gz" for k in stats)]
    record(folder, t, files, counts=stats, first=first, check=check, elapsed=perf_counter() - tic)
    return n, s, len(exposures), packet.n, round(perf_counter() - tic, 2)


def run(a):
    config = read(a.config)
    for label in config["methods"]:
        safe_name(label)
        if label in {"base", "libraries", "public"}:
            raise ValueError("reserved name")
    growth = asdict(Growth(**config.get("growth", {})))
    growth["modes"] = list(growth["modes"])
    decisions = asdict(Decisions(**config.get("decisions", {})))
    inputs = {}
    specs = {}
    paths = []
    for name in a.names:
        paths.extend((basis(a.root, name), a.models / name, a.fit / name))
        if checksum(a.fit / name / "public.json.gz") != read(a.fit / name / "summary.json")["public"]:
            raise ValueError("training digest mismatch")
        inputs[name] = dict(
            pilot=a.pilot,
            growth=growth,
            decisions=decisions,
            methods=config["methods"],
            inputs=input_info(a.root, a.models, name),
            program=checksum(a.config),
        )
        cycle = read(a.models / name / "model.json").get("cycle")
        if cycle is not None:
            if a.additional is None or cycle["observations"] != checksum(
                a.additional / name / "summary.json"
            ):
                raise ValueError("include the self-play observations used by this model")
        if a.additional is not None:
            more = a.additional / name
            if read(more / "summary.json")["public"] != checksum(more / "public.json.gz"):
                raise ValueError("incorrect extra exposure file")
            inputs[name]["additional"] = checksum(more / "summary.json")
            paths.append(more)
        if config.get("snapshots"):
            values = config["snapshots"]
            if not all(0 < x < growth["generations"] for x in values):
                raise ValueError("bad snapshot")
            inputs[name]["snapshots"] = values
        if config.get("new_shapes"):
            if not growth["cold"]:
                raise ValueError("shape exclusion requires unsupported statements")
            inputs[name]["new_shapes"] = True
        specs[name] = {s: {} for s in range(a.start, a.start + a.count)}
    run_batch(a, "growth", job, inputs, specs, paths)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    options(parser, "root", "fit", "models", "out", "config")
    parser.add_argument("names", nargs="+")
    parser.add_argument("--start", type=int, required=True)
    parser.add_argument("--count", type=int, required=True)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--additional", type=Path)
    run(parser.parse_args())
