"""Interleaved CPU-limited random discovery. Replay exact completed prefixes by receipt.

CPU expenditure is not inferred from the number of proofs or successes. Only proposals
from whole blocks measured within the cap are ever admitted for downstream evaluation.
"""

from argparse import ArgumentParser
from collections import Counter
from pathlib import Path
from random import Random
from time import perf_counter, process_time

from evolution.known import Inventory
from evolution.ledger import checksum, key, read, seed_of, stop, write
from evolution.proof import Derivation, replay, rules
from evolution.synthesis import action_count
from evolution.terms import alpha_shape

from .bridges import develop, history
from .common import (
    HERE,
    PREV,
    bases,
    cli,
    declare,
    finish,
    load_base,
    origins,
    parallel,
    pending,
    questions,
    raw,
    require,
    seal,
    surface,
)
from .cuts import abstract
from .distill import portions
from .generate import grow, manifest_paths, validate
from .lock import load_lock
from .panel import load_shelves
from .policy import load
from .tail import flatten


def mode_at(cfg, n, b):
    modes = cfg["modes"].copy()
    epoch, j = divmod(b, len(modes))
    Random(seed_of("stream", n, cfg["seed"], epoch)).shuffle(modes)
    return modes[j]


def rank(d, path):
    return (len(d.q.dv), action_count(d.path), len(d.path), d.path, path)


class Channel:
    def __init__(self, g, n, label, cfg, known, banned, old, shelf, solver):
        self.g, self.n, self.label, self.cfg = g, n, label, cfg
        self.banned = banned
        self.front = set()
        self.paid = old + shelf
        self.offset = len(g.blueprints) + len(old)
        self.solver = solver if label == "recovery" else None
        self.full = raw(g) + [d.q for d in self.paid]
        self.clauses = self.full if label == "inherit" else raw(g)
        self.db = rules(g, self.paid)
        self.arities = [len(c.premises) for c in self.full]
        self.archive = known
        self.cache = {}
        self.items = {}
        self.counts = Counter()
        self.elapsed = 0.0
        self.wall = 0.0
        self.blocks = []
        self.complete = False
        self.excess = None
        self.surfaces = set()

    def generic(self, code, stats):
        if code in self.cache:
            return self.cache[code]
        self.cache[code] = None
        card = self.cfg["cuts"]
        d = abstract(self.g, self.full, code, card["open"], card["words"])
        stats.update(attempted=1)
        if d is None:
            return None
        full = flatten(self.g, self.paid, d.q, d.path)
        if action_count(full.path) > card["expanded"] or any(
            -1 - j not in full.path for j in range(len(d.q.premises))
        ):
            return None
        if self.archive.prior(d.q) is not None:
            stats["covered"] += 1
            return None
        sig = surface(self.g, d.q)
        if sig in self.banned:
            stats["excluded"] += 1
            return None
        replay(self.g, self.db, d)
        replay(self.g, self.g.blueprints, full)
        self.cache[code] = (d.q.tag(), full, d.path, sig)
        return self.cache[code]

    def recover(self, q, b, i, stats):
        # Accept a public statement only. No graph program or generation choices here.
        rng = Random(seed_of("continue", self.cfg["seed"], self.n, b, i))
        result = develop(self.g, q, *self.solver, self.cfg["search"], rng, stats)
        return [tuple(r["response"][0]) for r in result["pivots"] if r["response"][0]]

    def sample(self, b):
        cfg = self.cfg
        mode = mode_at(cfg, self.n, b)
        s = seed_of("meter", cfg["seed"], self.n, b, mode)
        generator = grow(self.g, self.clauses, mode, s, cfg)
        stats = Counter()
        votes = {}
        surfaces = []
        parents = []
        for _ in range(cfg["draws"]):
            d = generator.advance()
            if (
                d is None
                or action_count(d.path) < cfg["min_calls"]
                or (mode == "closed" and d.q.premises)
            ):
                continue
            sig = surface(self.g, d.q)
            if sig in self.banned or sig in self.front:
                continue
            self.front.add(sig)
            surfaces.append(sig)
            i = len(parents)
            parents.append(sig)
            paths = self.recover(d.q, b, i, stats) if self.solver else [d.path]
            seen = {}
            for path in paths:
                replay(self.g, self.db, Derivation(d.q, path))
                stats["proofs"] += 1
                rng = Random(seed_of("cut", cfg["seed"], self.n, b, i, path))
                for code, whole in portions(self.arities, path, cfg["cuts"], rng).items():
                    stats["programs"] += 1
                    record = self.generic(code, stats)
                    if record is None:
                        continue
                    tag, flat, short, identity = record
                    surfaces.append(identity)
                    inherited = any(v >= self.offset for v in short)
                    if tag not in seen:
                        seen[tag] = [flat, short, whole, not whole, inherited]
                    else:
                        prev = seen[tag]
                        if rank(flat, short) < rank(prev[0], prev[1]):
                            prev[:2] = [flat, short]
                        prev[2] |= whole
                        prev[3] |= not whole
                        prev[4] |= inherited
            for tag, row in seen.items():
                votes.setdefault(tag, []).append((i, *row))
            if len(parents) >= cfg["quota"]:
                break
        stats.update(roots=len(parents), voted=len(votes))
        log = [
            b,
            mode,
            key(parents),
            key([(t, [j for j, *_ in rows]) for t, rows in votes.items()]),
            len(parents),
            len(votes),
        ]
        return log, stats, votes, surfaces

    def advance(self, record=None):
        b = len(self.blocks)
        if self.complete:
            raise ValueError("exhausted")
        if record is not None and b >= len(record):
            self.complete = True
            return
        t, c = perf_counter(), process_time()
        log, counts, updates, surfaces = self.sample(b)
        # Prepare a batch-local change set; never let a partial block affect earlier rows.
        changes = {}
        for tag, rows in updates.items():
            current = self.items.get(tag)
            fresh = (
                dict(blocks=0, roots=0, full=0, cut=0, descend=0, first=[b, rows[0][0]])
                if current is None
                else current.copy()
            )
            fresh["blocks"] += 1
            for i, flat, short, complete, partial, inherit in rows:
                fresh["roots"] += 1
                fresh["full"] += int(complete)
                fresh["cut"] += int(partial)
                fresh["descend"] += int(inherit)
                if "proof" not in fresh or rank(flat, short) < rank(fresh["proof"], fresh["short"]):
                    fresh.update(proof=flat, short=short, example=[b, i])
            changes[tag] = fresh
        cost = process_time() - c
        elapsed = perf_counter() - t
        if record is not None:
            if record[b][: len(log)] != log:
                raise ValueError(f"non-reproducible frontier {self.label} {b}")
        elif self.elapsed + cost > self.cfg["seconds"]:
            self.excess = [b, cost]
            self.complete = True
            return
        self.elapsed += cost
        self.wall += elapsed
        self.items.update(changes)
        self.counts.update(counts)
        self.surfaces.update(surfaces)
        self.blocks.append([*log, self.elapsed, elapsed])
        if record is not None and len(self.blocks) == len(record):
            self.complete = True

    def select(self):
        ordered = sorted(
            self.items,
            key=lambda tag: (
                -self.items[tag]["blocks"],
                -self.items[tag]["roots"],
                seed_of("match", self.cfg["seed"], self.n, tag),
            ),
        )
        return sorted(ordered[: self.cfg["retain"]])

    def materialize(self, tags, hist, shape, mem):
        selected = self.select()
        result = []
        for tag in selected:
            r = self.items[tag]
            d = r["proof"]
            q = d.q
            instance = mem.prior(q)
            typ = alpha_shape(q, self.g.outputs)
            uses = r["roots"] if self.label == "recovery" else 0
            result.append(
                dict(
                    tag=tag,
                    derivation=d.public(),
                    shape=typ,
                    previous=tag in hist,
                    production=tag in tags,
                    old_shape=typ in shape,
                    instance=instance,
                    fresh=instance is None and tag not in hist and tag not in tags,
                    graphs=r["blocks"],
                    roots=r["roots"],
                    balanced=r["full"],
                    random=r["cut"],
                    requests=uses,
                    claims=0,
                    intersection=int(uses > 1),
                    support={self.label: r["roots"], "inherited": r["descend"]},
                    cohort=[self.label],
                    examples={self.label: r["example"]},
                    lineage=None,
                    compact=r["short"],
                )
            )
        return result


def interleave(channels, cfg, n, records=None):
    order = list(channels)
    step = 0
    while not all(ch.complete for ch in channels.values()):
        keys = order.copy()
        Random(seed_of("cost", cfg["seed"], n, step)).shuffle(keys)
        for k in keys:
            current = channels[k]
            cap = (1 + step) * cfg["slice"]
            if records is not None:
                while (
                    not current.complete
                    and len(current.blocks) < len(records[k])
                    and records[k][len(current.blocks)][6] <= cap
                ):
                    stop()
                    current.advance(records[k])
                if len(current.blocks) == len(records[k]):
                    current.complete = True
            else:
                while not current.complete and current.elapsed <= cap:
                    stop()
                    current.advance()
        step += 1


def worker(job):
    a, n, plans, files = job
    g = load_base(a.root, n)
    p = next(iter(plans.values()))
    cfg = p["config"]
    old, shelf, _, indices = load_shelves(a.lock, n, [cfg["base"]])
    if g.info["sha"] != p["origins"][n] or [checksum(f) for f in files] != p["excluded"]:
        raise ValueError("inputs changed")
    banned = set()
    for f in files:
        banned.update(read(f))
    bank = read(a.lock / "banks" / (n + ".json.gz"))["bank"]
    known = Inventory(
        g, raw(g) + [v.q for v in old + shelf] + [Derivation.read(row["derivation"]).q for row in bank]
    )
    active = history(g, load(a.lock / "core"), old, shelf, cfg["search"])
    channels = {k: Channel(g, n, k, cfg, known, banned, old, shelf, active) for k in plans}
    records = None
    if a.replay:
        records = {}
        for k in plans:
            src = a.replay / k / n
            rec = read(src / "receipt.json")
            file = src / "blocks.json.gz"
            if rec["blocks.json.gz"] != checksum(file) or rec["base"] != g.info["sha"]:
                raise ValueError("unaudited prefixes")
            records[k] = read(file)
            if not records[k] or records[k][-1][6] > cfg["seconds"]:
                raise ValueError("invalid CPU limit")
    t, c = perf_counter(), process_time()
    interleave(channels, cfg, n, records)
    cpu, wall = process_time() - c, perf_counter() - t
    if (
        checksum(a.tags / n / "public.json.gz") != p["tags"][n]
        or validate(a.training, n, False)["questions.json.gz"] != p["training"][n]
    ):
        raise ValueError("changed tags")
    prior = read(a.tags / n / "public.json.gz")
    hist, shape = set(prior["statements"]), set(prior["shapes"])
    train = questions(a.training / "public", n)
    mem = Inventory(g, train)
    tags = {q.tag() for q in train}
    results = {}
    for k, stream in channels.items():
        folder = a.out / k / n
        t, c = perf_counter(), process_time()
        stock = stream.materialize(tags, hist, shape, mem)
        if not stock:
            raise ValueError("empty channel")
        write(folder / "blocks.json.gz", stream.blocks)
        write(folder / "catalog.json.gz", stock)
        write(folder / "baseline.json.gz", [d.public() for d in stream.paid])
        write(folder / "library.json.gz", [d["derivation"] for d in stock])
        write(folder / "surface.json.gz", sorted(stream.surfaces))
        if a.replay:
            for name in ("catalog.json.gz", "library.json.gz", "surface.json.gz"):
                if read(a.replay / k / n / "receipt.json")[name] != checksum(folder / name):
                    raise ValueError("changed candidate output " + name)
        info = dict(
            system=n,
            plan=key(plans[k]),
            base=g.info["sha"],
            previous=indices,
            cpu=stream.elapsed,
            seconds=stream.wall,
            excess=stream.excess,
            blocks=len(stream.blocks),
            counts=stream.counts,
            available=len(stream.items),
            selected=len(stock),
            collection_cpu=cpu,
            collection_seconds=wall,
            serialization_cpu=process_time() - c,
            serialization_seconds=perf_counter() - t,
        )
        seal(
            folder,
            info,
            [
                "blocks.json.gz",
                "catalog.json.gz",
                "baseline.json.gz",
                "library.json.gz",
                "surface.json.gz",
            ],
        )
        results[k] = (len(stream.blocks), len(stream.items), round(stream.elapsed, 2))
    return n, results


def main():
    p = cli(ArgumentParser(description=__doc__))
    p.add_argument("training", type=Path)
    p.add_argument("--tags", type=Path, default=PREV / "exclusions/devSeen")
    p.add_argument("--lock", type=Path, default=HERE / "evidence/frozen")
    p.add_argument("--exclude", nargs="*", type=Path, default=[])
    p.add_argument("--catalog", nargs="*", type=Path, default=[])
    p.add_argument("--replay", type=Path)
    a = p.parse_args()
    load_lock(a.lock)
    cfg = read(a.config)
    if (
        cfg["stages"] != ["graph", "inherit", "recovery"]
        or min(cfg["seconds"], cfg["slice"], cfg["retain"]) <= 0
    ):
        raise ValueError("unsupported budget")
    files = []
    for src in a.exclude:
        files.extend(manifest_paths(src, read(src / "plan.json")["origins"]))
    for src in a.catalog:
        for n in read(src / "complete.json")["systems"]:
            require(src, n)
            files.append(src / n / "surface.json.gz")
    base = dict(
        config=cfg,
        origins=origins(a),
        lock=checksum(a.lock / "lock.json"),
        excluded=[checksum(f) for f in files],
        tags={n: checksum(a.tags / n / "public.json.gz") for n in a.systems},
        training={n: validate(a.training, n, False)["questions.json.gz"] for n in a.systems},
        replay=bool(a.replay),
    )
    plans = {k: {**base, "channel": k} for k in cfg["stages"]}
    for k, p in plans.items():
        declare(a.out / k, p)
    jobs = []
    for n in a.systems:
        states = [pending(a.out / k, n, a.resume) for k in plans]
        if all(states):
            jobs.append((a, n, plans, files))
        elif any(states):
            raise ValueError("incomplete multi-channel checkpoint")
    paths = [*bases(a), *files, a.lock, a.training / "plan.json", a.training / "public", a.tags, a.out]
    if a.replay:
        paths.append(a.replay)
    parallel(worker, jobs, paths, a.workers)
    for k in plans:
        finish(a.out / k, a.systems)
