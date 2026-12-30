"""Seal unseen, axiom-only goals. Keep construction proofs outside the search sandbox."""

from argparse import ArgumentParser
from collections import Counter
from dataclasses import asdict, dataclass
from pathlib import Path
from time import perf_counter

from .experiment import cohort, options
from .ledger import EXE, checksum, key, read, seed_of, stop, write
from .match import Table, choose
from .proof import Packet
from .study import basis, grammar, manifest, parallel, safe_name
from .synthesis import Frontier, Limits, action_count, height
from .terms import alpha_shape
from .validation import checked


class Splice(Frontier):
    """Unseen mechanism: frequently attach two nontrivial earlier fragments."""

    def __init__(self, g, available, seed, limits):
        super().__init__(g, available, seed, limits, "pool")

    def draw(self):
        if len(self.pieces) > self.start + 1 and self.rng.random() < 0.76:
            for _ in range(4):
                idx = self.rng.randrange(self.start, len(self.pieces))
                q = self.pieces[idx].q
                mask = self.edges.mask(q.goal, q.sorts) & ~self.old_edges
                if mask:
                    outer, slot = self.inputs[choose(self.rng, mask)]
                    if self.cost[outer] + self.cost[idx] <= self.limits.actions:
                        return outer, slot, idx
        return super().draw()


@dataclass(frozen=True, slots=True)
class Panel:
    per_mode: int = 12
    min_steps: int = 3
    hard: int = 5
    min_hard: int = 4
    draws: int = 1200
    modes: tuple = ("pool", "walk", "splice")
    open: int = 4
    scale: int = 92
    actions: int = 15

    def __post_init__(self):
        if self.min_steps < 2 or not 0 <= self.min_hard <= self.per_mode or self.hard < self.min_steps:
            raise ValueError("panel quotas")
        if not self.modes or len(self.modes) != len(set(self.modes)):
            raise ValueError("panel modes")


def make_batch(g, seed, mode, spec, banned, shapes):
    if mode in ("erase", "abstract"):
        from .mutation import candidates

        return candidates(g, seed, mode, spec, banned, shapes)
    limit = Limits(spec.open, spec.scale, spec.actions)
    library = [x.statement for x in g.blueprints]
    if mode == "closed":
        from .closure import Closure

        prog = Closure(g, library, seed, limit)
    elif mode == "splice":
        prog = Splice(g, library, seed, limit)
    else:
        prog = Frontier(g, library, seed, limit, mode)
    result = []
    costs = Counter()
    depth_count = 0
    for j in range(spec.draws):
        if not j % 32:
            stop()
        item = prog.advance()
        if item is None:
            continue
        if mode == "closed" and item.q.premises:
            costs["open"] += 1
            continue
        n = action_count(item.path)
        if n < spec.min_steps:
            costs["easy"] += 1
            continue
        tag = item.q.tag()
        if tag in banned:
            costs["blocked"] += 1
            continue
        h = height(item.path, library)
        if h < spec.hard and len(result) - depth_count >= spec.per_mode - spec.min_hard:
            costs["quota"] += 1
            continue
        pattern = alpha_shape(item.q, g.outputs)
        banned.add(tag)
        depth_count += int(h >= spec.hard)
        meta = dict(
            mode=mode,
            steps=n,
            height=h,
            tag=tag,
            shape=pattern,
            newshape=pattern not in shapes,
            premises=len(item.q.premises),
            pattern=key(tuple(i for i in item.path if i >= 0)),
        )
        result.append((item, meta))
        if len(result) == spec.per_mode:
            break
    return result, dict(events=prog.stats, filter=costs, n=len(result), deep=depth_count)


def one(args):
    a, name, plan = args
    start = perf_counter()
    stop(a.out)
    base = basis(a.root, name)
    g = grammar(base)
    if g.info["sha"] != plan["base"]:
        raise ValueError("new axioms")
    packet = Packet(base, g)
    baseline = Table(g)
    cfg = Panel(**plan["config"])
    seeds = plan["seeds"]
    banned = set()
    counts = Counter()
    shapes = set()
    for i, d in enumerate(a.exclude):
        pub = d / name / "public.json.gz"
        if checksum(pub) != plan["exclude"][i]:
            raise ValueError("changed reference")
        data = read(pub)
        banned.update(data["statements"])
        shapes.update(data.get("shapes", ()))
        counts["after_" + str(i)] = len(banned)
    histories = []
    for s in seeds:
        f = a.growth / name / str(s)
        b = read(f / "public.json.gz")
        banned.update(b["statements"])
        histories.extend(t[0] for library in read(f / "libraries.json.gz").values() for t in library)
    counts["excluded"] = len(banned)
    from .terms import Clause

    extras = {Clause.read(q) for q in histories}
    if not all(q.tag() in banned for q in extras):
        raise ValueError("missing proposal")
    # Keep the entire pool blind to the search algorithm. The same denominator
    # across strategies includes questions matching one new rule. A secondary
    # analysis can remove these from ALL arms together.
    public_root = a.out / "public" / name
    hidden_root = a.out / "hidden" / name
    covered = set()
    patterns = set()
    statements = set()
    files = {}
    for s in seeds:
        stop(a.out)
        qs = []
        answers = []
        details = {}
        by_arm = read(a.growth / name / str(s) / "libraries.json.gz")
        local = Table(g, list({Clause.read(item[0]) for library in by_arm.values() for item in library}))
        for mode in cfg.modes:
            batch, cost = make_batch(g, seed_of(s, "separate", mode), mode, cfg, banned, shapes)
            details[mode] = cost
            counts["draws"] += cost["events"]["draws"]
            counts["missing"] += cfg.per_mode - len(batch)
            for item, meta in batch:
                unwitnessed = "candidate" in meta
                target = Clause.read(meta.pop("candidate")) if unwitnessed else item.q
                if target.tag() != meta["tag"]:
                    raise ValueError("changed proposal")
                if baseline.direct(target) is not None:
                    raise ValueError("direct axiom")
                immediate = local.direct(target) is not None
                meta["direct"] = immediate
                label = packet.append(item)
                qs.append(target.public())
                if unwitnessed:
                    answers.append(dict(parent=item.public(), meta=meta, parent_label=label))
                    counts["unwitnessed"] += 1
                else:
                    answers.append(dict(witness=item.path, meta=meta, label=label))
                counts.update(
                    total=1,
                    deep=int(meta["height"] >= cfg.hard),
                    direct=int(immediate),
                    fresh=int(meta["newshape"]),
                    closed=int(not target.premises),
                )
                statements.add(meta["tag"])
                covered.add(meta["shape"])
                patterns.add(meta["pattern"])
        if not qs:
            raise ValueError("no unseen questions")
        public = public_root / (str(s) + ".json.gz")
        hidden = hidden_root / (str(s) + ".json.gz")
        write(public, qs)
        write(hidden, dict(samples=answers, details=details))
        files[str(s)] = dict(public=checksum(public), hidden=checksum(hidden), count=len(qs))
    if len(statements) != counts["total"]:
        raise ValueError("repeated target")
    counts.update(shapes=len(covered), patterns=len(patterns))
    write(a.out / name / "public.json.gz", dict(statements=sorted(statements), shapes=sorted(covered)))
    check = checked(packet, hidden_root, "targets", not plan["pilot"])
    elapsed = perf_counter() - start
    write(
        a.out / name / "panel.json",
        dict(
            identity=key(plan),
            files=files,
            check=check,
            stats=counts,
            public=checksum(a.out / name / "public.json.gz"),
            elapsed=elapsed,
        ),
    )
    return name, counts["total"], counts["deep"], counts["missing"], round(elapsed, 1)


def validate(out, name, plan, hidden=True):
    data = read(out / name / "panel.json")
    if key(plan) != data["identity"] or (not plan["pilot"] and "verifier" not in data["check"]):
        raise ValueError("uncertified test set")
    if data["public"] != checksum(out / name / "public.json.gz"):
        raise ValueError("edited labels")
    for s, info in data["files"].items():
        for k in ("public", "hidden") if hidden else ("public",):
            if checksum(out / k / name / (s + ".json.gz")) != info[k]:
                raise ValueError("target changed")
    return data


def run(a):
    cfg = asdict(Panel(**read(a.config)))
    cfg["modes"] = list(cfg["modes"])
    inputs = {}
    for task, note in cohort(a.growth, "growth"):
        name = task["name"]
        safe_name(name)
        if name not in inputs:
            inputs[name] = dict(
                base=task["plan"]["inputs"]["axioms"],
                seeds=[],
                config=cfg,
                exclude=[checksum(d / name / "public.json.gz") for d in a.exclude],
                growth=checksum(a.growth / "complete.json"),
                pilot=task["plan"]["pilot"],
            )
        if not task["plan"]["pilot"] and "verifier" not in note["check"]:
            raise ValueError("missing admission proof")
        inputs[name]["seeds"].append(task["seed"])
    manifest(a.out, dict(stage="panel", systems=inputs))
    jobs = []
    for n, plan in inputs.items():
        if (a.out / n / "panel.json").exists():
            if not a.resume:
                raise ValueError("existing output")
            validate(a.out, n, plan)
        else:
            jobs.append((a, n, plan))
    parallel(
        one, jobs, a.workers, [a.out, a.growth, EXE, *a.exclude, *(basis(a.root, n) for n in inputs)]
    )
    ids = {}
    for n, plan in inputs.items():
        note = validate(a.out, n, plan)
        ids[n] = checksum(a.out / n / "panel.json")
        print(n, dict(note["stats"]))
    write(a.out / "complete.json", dict(stage="panel", plan=checksum(a.out / "plan.json"), systems=ids))


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    options(parser, "root", "growth", "out", "config")
    parser.add_argument("--exclude", type=Path, nargs="+", required=True)
    run(parser.parse_args())
