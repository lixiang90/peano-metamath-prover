"""Prospective shelf choices. This stage has no measurement questions or answers."""

from argparse import ArgumentParser
from heapq import heapify, heappop, heappush
from pathlib import Path
from time import perf_counter, process_time

import numpy as np

from evolution.ledger import checksum, key, read, seed_of, stop, write
from evolution.match import Table
from evolution.proof import Derivation
from evolution.synthesis import action_count

from .common import bases, cli, declare, finish, load_base, origins, parallel, pending, require, seal
from .profiles import FIELD
from .tail import bitset
from .value import features, load_value, predict


def ranked(g, library, scores, k, valid, coverage=None, blend=0.0, cores=None):
    """A lazy greedy pass under the same directional redundancy filter.

    Scores are nonnegative. Recompute a decreasing utility only after a higher
    priority entry actually changes the covered set. Deterministic tie order
    comes from the catalog (surface digest), never from future problems.
    """
    if not np.isfinite(scores).all() or min(scores) < 0 or not 0 <= blend <= 1:
        raise ValueError("invalid admission scores")
    if len(scores) != len(library) or len(valid) != len(scores):
        raise ValueError("incomplete candidates")
    pool = [(-float(v), i, 0) for i, v in enumerate(scores) if valid[i]]
    heapify(pool)
    covered = 0
    selected = []
    admitted = set()
    tbl = Table(g, [])
    while pool and len(selected) < k:
        _, i, round_id = heappop(pool)
        if coverage is not None and round_id < len(selected):
            c = coverage[i]
            fraction = (c & ~covered).bit_count() / c.bit_count() if c else 1.0
            value = float(scores[i]) * (1 - blend + blend * fraction)
            heappush(pool, (-value, i, len(selected)))
            continue
        if cores is not None and cores[i] in admitted:
            continue
        if tbl.direct(library[i].q) is not None:
            continue
        selected.append(i)
        if cores is not None:
            admitted.add(cores[i])
        tbl.add(library[i].q)
        if coverage is not None:
            covered |= coverage[i]
    return selected


def alternatives(data, cat, library, weights, old, seed):
    preds = predict(weights, features(data, "all", old))
    blind = predict(weights, features(data, "all", old, False))
    n = len(library)

    def attr(column):
        return np.asarray([d[column] for d in cat], np.float64)

    def probe(column):
        return data["all"][:, FIELD[column]].astype(np.float64)

    # Length and proof size are structural. No sign or operator name is inspected.
    short = sorted(
        range(n),
        key=lambda i: (
            library[i].q.words(),
            len(library[i].q.premises),
            action_count(library[i].path),
            i,
        ),
    )
    brevity = np.empty(n, dtype=np.float64)
    brevity[short] = np.arange(n, 0, -1)
    history = attr("graphs") + 0.001 * attr("roots")
    scores = dict(
        random=np.random.default_rng(seed).random(n),
        short=brevity,
        balanced=attr("balanced"),
        graphs=history,
        demands=attr("requests") + 0.001 * attr("claims"),
        wins=probe("strict"),
        credit=probe("solo_credit"),
        allwins=probe("wins"),
        general=blind[:, 0],
        anticipated=blind[:, 1],
        predict=preds[:, 0],
        reward=preds[:, 1],
        variety=preds[:, 2],
        repeat=preds[:, 3],
    )
    return scores, preds, blind


def decide(g, n, cat, library, data, weights, spec, cfg, coverage, out=None):
    scores, pred, blind = alternatives(
        data, cat, library, weights, spec["prior"], seed_of("admit", n, cfg["seed"])
    )
    groups = {
        "all": [True] * len(cat),
        "cut": [v["roots"] > 0 for v in cat],
        "request": [v["requests"] > 0 for v in cat],
        "obstacle": [not v["roots"] for v in cat],
        "novel": [v["fresh"] for v in cat],
        "known": [not v["fresh"] for v in cat],
        "production": [v["production"] for v in cat],
        "intersection": [v["intersection"] > 0 for v in cat],
        "stochastic": [v["balanced"] == 0 and v["random"] > 0 for v in cat],
        "unfitted": (data["fold"] == 3).tolist(),
    }
    cores = None
    if cfg.get("channels"):
        from .topology import channels

        extra, cores = channels(g, cat, library)
        groups.update(extra)
        if cfg.get("match"):
            # Shared, deterministic proposal limit prior to any utility sorting.
            # No future question or intervention statistic enters the cap.
            for label, quota in cfg["match"].items():
                ids = [i for i, ok in enumerate(extra[label]) if ok]
                if len(ids) < quota:
                    raise ValueError("too few proposals for " + label)
                ids.sort(
                    key=lambda i: (
                        -cat[i]["support"][label],
                        seed_of("match", cfg["seed"], n, cat[i]["tag"]),
                    )
                )
                keep = set(ids[:quota])
                groups[label + "_same"] = [i in keep for i in range(len(cat))]
        for arm in cfg["arms"].values():
            groups.setdefault(arm.get("pool", "all"), [False] * len(cat))
    chosen = {}
    for name, s in cfg["arms"].items():
        stop(out)
        base = s["score"]
        factor = s.get("diversify", 0.0)
        objective = scores[base]
        if s.get("reliable"):
            # Require support in both disjoint probe halves for a reliability bonus.
            counts = [data[part][:, FIELD["strict"]] for part in ("a", "b")]
            objective = objective + 2.0 * np.sqrt(counts[0] * counts[1])
        if "prior" in s:
            # Shrink sparse counts towards a prospective count estimate.
            objective = objective + s["prior"] * scores[s["estimate"]]
        chosen[name] = ranked(
            g,
            library,
            objective,
            s.get("max", cfg["max"]),
            groups[s.get("pool", "all")],
            coverage if factor else None,
            factor,
            cores if s.get("dedup") else None,
        )
    return chosen, groups, pred, blind


def choose(job):
    a, n, plan = job
    tic, cpu = perf_counter(), process_time()
    folder = a.out / n
    g = load_base(a.root, n)
    cfg = plan["config"]
    for src, k in [(a.catalog, "catalog"), (a.profiles, "profiles")]:
        if require(src, n)["base"] != g.info["sha"] or checksum(src / "complete.json") != plan[k]:
            raise ValueError("wrong observation set")
    spec = read(a.profiles / "plan.json")
    if spec["catalog"] != plan["catalog"] or spec["model"] != plan["model"]:
        raise ValueError("wrong pool in estimates")
    cat = read(a.catalog / n / "catalog.json.gz")
    library = [Derivation.read(r["derivation"]) for r in cat]
    if [d.q.tag() for d in library] != sorted(r["tag"] for r in cat):
        raise ValueError("candidate order mismatch")
    with np.load(a.profiles / n / "features.npz", allow_pickle=False) as f:
        data = {k: f[k] for k in f.files}
    probe = read(a.profiles / n / "sets.json.gz")
    coverage = [bitset(x) for x in probe["strict"]]
    weights = load_value(a.value, a.model)
    if checksum(a.value / "value.json") != plan["value"]:
        raise ValueError("different readout")
    chosen, groups, pred, blind = decide(g, n, cat, library, data, weights, spec, cfg, coverage, a.out)
    write(folder / "chosen.json.gz", chosen)
    write(folder / "estimates.json.gz", dict(blind=blind.tolist(), future=pred.tolist()))
    info = dict(
        system=n,
        plan=key(plan),
        base=g.info["sha"],
        available={k: sum(v) for k, v in groups.items()},
        counts={k: len(v) for k, v in chosen.items()},
        seconds=perf_counter() - tic,
        cpu=process_time() - cpu,
    )
    seal(folder, info, ["chosen.json.gz", "estimates.json.gz"])
    return (
        n,
        len(chosen),
        min(info["counts"].values()),
        max(info["counts"].values()),
        round(info["seconds"], 1),
    )


def main():
    p = cli(ArgumentParser(description=__doc__))
    for k in ("catalog", "profiles", "model", "value"):
        p.add_argument(k, type=Path)
    a = p.parse_args()
    plan = dict(
        config=read(a.config),
        origins=origins(a),
        catalog=checksum(a.catalog / "complete.json"),
        profiles=checksum(a.profiles / "complete.json"),
        model=checksum(a.model / "model.json"),
        value=checksum(a.value / "value.json"),
    )
    declare(a.out, plan)
    parallel(
        choose,
        [(a, n, plan) for n in a.systems if pending(a.out, n, a.resume)],
        [*bases(a), a.profiles, a.catalog, a.model, a.value, a.out],
        a.workers,
    )
    finish(a.out, a.systems)
