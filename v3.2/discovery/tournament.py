"""Blind, budget-matched counterfactual first actions with a common policy."""

import argparse
from collections import Counter
from pathlib import Path
from random import Random
from time import perf_counter

from .core import Arena, Game, export, label_for
from .evaluate import Model, panel
from .search import engine, legal, tie
from .records import check_time, guard, checksum, write, dump


def shortlist(lib, rows, policy, a):
    attempts = {}
    roots = []
    requests = []
    for k, q in rows:
        game = Game(lib, q)
        opts, used, cut = legal(game, game.root, remaining=a.work, shortcuts=True)
        attempts[k] = dict(id=k, n=len(opts), root_work=used, trials=[])
        if cut or not opts:
            continue
        requests.append((policy.codec.features(game, game.root, opts), opts))
        roots.append((k, game, opts, used))
    tasks = []
    if not requests:
        return attempts, tasks
    for (k, game, opts, used), scores in zip(roots, policy.scores(requests), strict=True):
        rng = Random(int(k, 16) ^ a.seed)
        model_first = min(range(len(opts)), key=lambda j: (-scores[j], tie(game, opts[j])))
        h_first = min(range(len(opts)), key=lambda j: (opts[j].cost, tie(game, opts[j])))
        remaining = list(range(len(opts)))
        rng.shuffle(remaining)
        select = list(dict.fromkeys([model_first, h_first, *remaining]))[: a.branches]
        attempts[k].update(model=opts[model_first].step, hand=opts[h_first].step)
        for j in select:
            entry = dict(step=opts[j].step, proposed=j == model_first, hand=j == h_first)
            attempts[k]["trials"].append(entry)
            gen = engine(
                game, start=opts[j].after, limit=a.limit - 1, work=a.work - used, mode="policy"
            )
            tasks.append((gen, entry, used, None))
    return attempts, tasks


def finish(policy, tasks, stats, a):
    while tasks:
        todo = []
        requests = []
        for gen, entry, used, scores in tasks:
            try:
                game, state, opts = gen.send(scores)
            except StopIteration as end:
                r = end.value
                if r.won and r.path[0] != entry["step"]:
                    raise ValueError("forced action did not occur")
                if r.expanded + 1 > a.limit or r.work + used > a.work:
                    raise ValueError("probe over budget")
                entry.update(r.row())
                entry.update(expanded=r.expanded + 1, work=r.work + used)
                continue
            requests.append((policy.codec.features(game, state, opts), opts))
            todo.append((gen, entry, used))
        stats["policy_decisions"] += len(requests)
        tasks = []
        for start in range(0, len(requests), a.batch):
            order = policy.scores(requests[start : start + a.batch])
            tasks.extend((*t, s) for t, s in zip(todo[start : start + a.batch], order, strict=True))


def probe(a):
    start = perf_counter()
    guard(a.base, a.out, a.queries, a.checkpoint, *([a.extra] if a.extra else []))
    a.out.mkdir(parents=True, exist_ok=False)
    lib = Arena(a.base, a.extra)
    questions = panel(a.queries)
    policy = Model(lib, a.checkpoint, a.device)
    stats = Counter()
    trials = []
    proofs = {}
    for i in range(0, len(questions), a.batch):
        check_time(a.out)
        cases = questions[i : i + a.batch]
        attempt, tasks = shortlist(lib, cases, policy, a)
        finish(policy, tasks, stats, a)
        for k, q in cases:
            trial = attempt[k]
            trials.append(trial)
            wins = [e for e in trial["trials"] if e["won"]]
            m = any(e["proposed"] for e in wins)
            h = any(e["hand"] for e in wins)
            stats["model_first"] += m
            stats["hand_first"] += h
            stats["only_model"] += m and not h
            stats["only_hand"] += h and not m
            stats["success"] += int(bool(wins))
            stats["no_decision"] += int(trial["n"] < 2)
            stats["partial"] += 0 < len(wins) < len(trial["trials"])
            stats["changed"] += bool(wins) and not m
            stats["calls"] += len(trial["trials"])
            stats["won"] += len(wins)
            stats["expanded"] += sum(e["expanded"] for e in trial["trials"])
            stats["work"] += sum(e["work"] for e in trial["trials"])
            for e in wins:
                label = label_for(q, e["path"])
                e["label"] = label
                proofs[label] = (label, q, e["path"])
        if len(trials) % (a.batch * 2) == 0:
            print(
                len(trials),
                stats["model_first"],
                stats["success"],
                round(perf_counter() - start, 1),
                flush=True,
            )
    p = a.out / "replay.jsonl.gz"
    dump(p, trials)
    cert = export(lib, a.out / "replay.mm", proofs.values())
    write(
        a.out / "summary.json",
        dict(
            sha256=checksum(p),
            certificate=cert,
            library=lib.base,
            queries=checksum(a.queries),
            model=checksum(a.checkpoint),
            seed=a.seed,
            stats=stats,
            n=len(trials),
            limit=a.limit,
            work=a.work,
            branches=a.branches,
            seconds=round(perf_counter() - start, 2),
        ),
    )
    print(stats, flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("base", type=Path)
    p.add_argument("queries", type=Path)
    p.add_argument("checkpoint", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("--extra", type=Path)
    p.add_argument("--limit", type=int, default=16)
    p.add_argument("--work", type=int, default=16000)
    p.add_argument("--seed", type=int, default=3289079)
    p.add_argument("--batch", type=int, default=96)
    p.add_argument("--device", default="cuda")
    p.add_argument("--branches", type=int, default=3)
    probe(p.parse_args())
