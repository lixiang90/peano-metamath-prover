"""Predecision observations and delayed supervision from disjoint libraries."""

import argparse
from collections import Counter, defaultdict
from dataclasses import asdict
from io import BytesIO
from itertools import combinations
from pathlib import Path
from random import Random
from time import perf_counter

import numpy as np

from .decks import Design, compact_order, restore
from .features import Space, context, goal_view, relation
from .ledger import atomic, checksum, read, seed_of, stop, write
from .match import choose
from .search import Solver
from .signals import labels, responses, transforms
from .study import basis, grammar, parallel, validate_receipt
from .terms import alpha_shape, subst, unify


def action_stream(solver, q, path, rng):
    """Training-only action supervision. Reconstruct the prefix before each choice.

    The binding of a variable determined by a *later* action cannot enter
    the state of an earlier one. Nonchosen actions are alternatives, not
    counterexamples. Local assumptions stay in the symbolic engine.
    """
    visible = q.as_goal()
    todo = [visible.goal]
    env = {}
    types = []
    examples = []
    for step in path:
        cur = todo.pop()
        if step < 0:
            root = visible.premises[-step - 1]
        else:
            before = subst(cur, env)
            possible = solver.table.index.mask(before, types, q.sorts)
            if not (possible >> step) & 1:
                raise ValueError("witness cannot be proposed")
            opponents = possible & ~(1 << step)
            if opponents:
                state = goal_view(q, before, types)
                examples.append((state, step, opponents))
            rule = solver.shifted(step, len(types))
            types.extend(rule.sorts)
            root = rule.goal
            todo.extend(reversed(rule.premises))
        if not unify(cur, root, env, types, solver.g.outputs, q.sorts):
            raise ValueError("invalid trace")
    if todo:
        raise ValueError("unfinished proof")
    if examples:
        # No task family receives a fixed method. One random decision per
        # proof prevents long derivations from dominating the mini-batch.
        chosen, positive, available = rng.choice(examples)
        picked = [positive]
        while len(picked) < 5 and available:
            action = choose(rng, available)
            picked.append(action)
            available &= ~(1 << action)
        return chosen, picked
    return None


class Examples:
    def __init__(self, g, cfg):
        self.g = g
        self.cfg = cfg
        self.space = Space(g)
        self.rows = defaultdict(list)
        self.matrices = transforms(cfg.size)
        self.tags = set()
        self.shapes = set()
        self.actions = {}
        self.n = 0
        self.n_probes = 0
        self.counts = Counter()

    def expose(self, item):
        tag = item.q.tag()
        if tag not in self.tags:
            self.shapes.add(alpha_shape(item.q, self.g.outputs))
            self.tags.add(tag)

    def action(self, solver, q, paths, witness, rng, group):
        if paths:
            path = min(paths, key=len)
        else:
            path = witness
        pair = action_stream(solver, q, path, rng)
        if pair is None:
            return
        goal, candidates = pair
        qview = self.space.inspect(goal)
        bank = [self.space.inspect(solver.table.clauses[i]) for i in candidates]
        rel = [relation(qview, r) for r in bank]
        ids = []
        for entry in bank:
            if entry.q not in self.actions:
                self.actions[entry.q] = len(self.actions)
                self.rows["av"].append(entry.vector)
            ids.append(self.actions[entry.q])
        while len(ids) < 5:
            ids.append(-1)
            rel.append(rel[0])
        self.rows["aq"].append(qview.vector)
        self.rows["am"].append(ids)
        self.rows["ar"].append(rel)
        self.rows["ag"].append(group)
        self.counts["policy"] += 1
        self.counts["policy_from_witness"] += int(not paths)

    def update(self, data):
        cfg = self.cfg
        if data["base"] != self.g.info["sha"] or data["config"] != asdict(cfg):
            raise ValueError("mixed experiment")
        rows = self.rows
        rng = Random(seed_of(data["seed"], "action"))
        for turn, answers in zip(restore(data["trace"]), data["outcomes"], strict=True):
            group = self.n
            self.n += 1
            history = turn["history"]
            stocks = [self.space.derived(x, history[:j]) for j, x in enumerate(history)]
            for item in turn["pool"]:
                self.expose(item)
            proposals = [turn["pool"][k] for k in turn["chosen"]]
            reps = [self.space.derived(p, history) for p in proposals]
            edges = list(combinations(range(len(reps)), 2))
            rows["seed"].append(data["seed"])
            rows["tag"].append([p.q.tag() for p in proposals])
            rows["shape"].append([alpha_shape(p.q, self.g.outputs) for p in proposals])
            rows["short"].append(np.argsort(compact_order(proposals)))
            rows["x"].append([r.vector for r in reps])
            rows["ctx"].append(context(reps, stocks))
            rows["edge"].append(
                [[relation(reps[i], reps[j]), relation(reps[j], reps[i])] for i, j in edges]
            )
            # No probe information has been used to build this observation.
            tables = []
            solved = []
            types = []
            work = np.zeros((2, 1 << cfg.size, 2), dtype=np.float64)
            for w, target_rows in zip(turn["windows"], answers, strict=True):
                prior = history + w["common"]
                for x in w["common"]:
                    self.expose(x)
                solver = Solver(self.g, [p.q for p in prior + proposals])
                if not target_rows:
                    continue
                uv, hits, y = responses(target_rows, cfg, solver.n + len(prior))
                tables.append(uv)
                solved.append(hits)
                for (source, item), target, u in zip(w["batch"], target_rows, y, strict=True):
                    self.n_probes += 1
                    self.expose(item)
                    typ = int(source == "extension")
                    types.append(typ)
                    work[typ] += np.asarray(target["responses"])[:, 1:]
                    rows["qi"].append(group)
                    view = self.space.inspect(item.q)
                    rows["qx"].append(view.vector)
                    rows["qr"].append([relation(view, r) for r in reps])
                    rows["qy"].append(u)
                    rows["qt"].append([typ, w["lag"]])
                    self.action(solver, item.q, target["paths"], item.path, rng, group)
            if not tables:
                raise ValueError("no exposure")
            if len(tables) != len(turn["windows"]):
                raise ValueError("missing window")
            rows["count"].append(np.bincount(types, minlength=2))
            rows["cost"].append(work)
            y, z, utility, hits, visible = labels(
                np.vstack(tables), np.vstack(solved), np.asarray(types), self.matrices
            )
            for k, v in (("y", y), ("z", z), ("u", utility), ("wins", hits), ("valid", visible)):
                rows[k].append(v)

    def arrays(self):
        result = {}
        for n, rows in self.rows.items():
            dtype = (
                "S32"
                if n in ("tag", "shape")
                else (
                    np.int32
                    if n in ("seed", "ag", "am", "qt", "qi", "short", "cost", "count")
                    else np.float32
                )
            )
            result[n] = np.asarray(rows, dtype=dtype)
        return result


def save_npz(file, arrays):
    buf = BytesIO()
    np.savez_compressed(buf, **arrays)
    atomic(file, buf.getvalue())


def make_job(payload):
    root, source, dest, name, certified = payload
    start = perf_counter()
    plan = read(source / "plan.json")
    check = read(source / "complete.json")
    if checksum(source / "plan.json") != check["plan"]:
        raise ValueError("changed plan")
    jobs = [t for t in plan["jobs"] if t["name"] == name]
    origin = basis(root, name)
    examples = Examples(grammar(origin), Design(**jobs[0]["config"]))
    for j, t in enumerate(jobs):
        stop(dest)
        folder = source / name / str(t["seed"])
        validate_receipt(source, t, certified)
        if check["systems"][name]["receipts"][str(t["seed"])] != checksum(folder / "receipt.json"):
            raise ValueError("different receipts")
        examples.update(read(folder / "episode.json.gz"))
    path = dest / name
    path.mkdir(exist_ok=True, parents=True)
    arrays = examples.arrays()
    save_npz(path / "arrays.npz", arrays)
    write(
        path / "public.json.gz", dict(statements=sorted(examples.tags), shapes=sorted(examples.shapes))
    )
    report = dict(
        system=name,
        episodes=len(jobs),
        base=examples.g.info["sha"],
        plan=check["plan"],
        source=checksum(source / "complete.json"),
        certified=certified,
        groups=examples.n,
        probes=examples.n_probes,
        counts=examples.counts,
        statements=len(examples.tags),
        shapes=len(examples.shapes),
        support=len(np.unique(arrays["tag"])),
        seconds=perf_counter() - start,
        feature=checksum(path / "arrays.npz"),
        public=checksum(path / "public.json.gz"),
    )
    write(path / "summary.json", report)
    return name, report["groups"], report["support"], report["probes"], round(report["seconds"], 2)


def load_arrays(folder, *, require=True):
    info = read(folder / "summary.json")
    if (require and not info["certified"]) or (
        info["feature"] != checksum(folder / "arrays.npz")
        or info["public"] != checksum(folder / "public.json.gz")
    ):
        raise ValueError("unconfirmed dataset")
    with np.load(folder / "arrays.npz", allow_pickle=False) as a:
        data = {k: a[k] for k in a.files}
    if info["groups"] != len(data["x"]) or info["probes"] != len(data["qx"]):
        raise ValueError("bad observation dimensions")
    return info, data


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("root", "source", "dest"):
        p.add_argument(name, type=Path)
    p.add_argument("--names", nargs="+")
    p.add_argument("--workers", type=int, default=3)
    p.add_argument("--pilot", action="store_true")
    p.add_argument("--resume", action="store_true")
    a = p.parse_args()
    names = a.names or list(read(a.source / "complete.json")["systems"])
    pending = []
    for name in names:
        if (a.dest / name / "summary.json").exists():
            if not a.resume:
                raise ValueError("use --resume")
            meta, _ = load_arrays(a.dest / name, require=not a.pilot)
            if meta["source"] != checksum(a.source / "complete.json"):
                raise ValueError("wrong inputs")
        else:
            pending.append((a.root, a.source, a.dest, name, not a.pilot))
    paths = [basis(a.root, n) for n in names] + [a.source, a.dest]
    parallel(make_job, pending, a.workers, paths)
