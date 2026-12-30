"""Learn held-out utility from random continuations of machine-derived rules.

No selected item changes the questions. All four possible seeds can have
descendants. Commit choices on B before its first target is generated.
"""

from argparse import ArgumentParser
from collections import Counter
from itertools import combinations
from pathlib import Path
from random import Random

import numpy as np

from .access import Access
from .control import Controller
from .crossed import subset
from .decks import compact_order
from .experiment import input_info, network
from .features import context, relation
from .harness import Decisions, float_array
from .ledger import EXE, checksum, key, read, seed_of, stop, write
from .match import Heads, Table, choose
from .proof import Derivation, Packet
from .reach import sources
from .reconstruct import double
from .search import Budget
from .study import basis, manifest, parallel
from .synthesis import Limits, action_count, atom, connect
from .validation import checked
from .withdraw import execute

COUPLES = list(combinations(range(4), 2))
SINGLES = [1 << i for i in range(4)]
DUOS = [SINGLES[i] | SINGLES[j] for i, j in COUPLES]
MASKS = [0, *SINGLES, *DUOS]


class Extension:
    def __init__(self, g, cfg):
        self.g = g
        self.cfg = cfg
        self.rules = [atom(r.statement, i) for i, r in enumerate(g.blueprints)]
        self.slots = []
        self.consumer = Heads(g.outputs)
        self.producer = Heads(g.outputs)
        self.limits = Limits(**cfg["limit"])
        for i, r in enumerate(self.rules):
            self.producer.add(i, r.q.goal, r.q.sorts)
            for j, t in enumerate(r.q.premises):
                self.consumer.add(len(self.slots), t, r.q.sorts)
                self.slots.append((i, j))

    def grow(self, item, rng):
        for attempt in range(self.cfg["attempts"]):
            if not item.q.premises or rng.random() < 0.5:
                mask = self.consumer.mask(item.q.goal, item.q.sorts)
                if not mask:
                    continue
                root, slot = self.slots[choose(rng, mask)]
                left, right = self.rules[root], item
            else:
                slot = rng.randrange(len(item.q.premises))
                mask = self.producer.mask(item.q.premises[slot], item.q.sorts)
                if not mask:
                    continue
                left, right = item, self.rules[choose(rng, mask)]
            result = connect(self.g.outputs, left, slot, right, rng, self.limits)
            if result is not None:
                return result
        return None

    def goals(self, candidates, seed, blocked, prior, census):
        table = Table(self.g, [x.q for x in prior + candidates])
        result = []
        for j, candidate in enumerate(candidates):
            for draw in range(self.cfg["walks"]):
                rng = Random(seed_of(seed, j, draw))
                item = candidate
                for depth in range(1, self.cfg["steps"] + 1):
                    census["extensions"] += 1
                    item = self.grow(item, rng)
                    if item is None:
                        census["failed"] += 1
                        break
                    if depth not in self.cfg["observe"]:
                        continue
                    tag = item.q.tag()
                    if tag in blocked:
                        census["duplicate"] += 1
                        continue
                    if table.direct(item.q) is not None:
                        census["direct"] += 1
                        continue
                    blocked.add(tag)
                    result.append((item, j, depth))
                    census["targets"] += 1
        return result


def measure(sp, model, prior, offered, public, packet, cfg, shrink=True):
    # Only public statements are supplied. Source programs are over the
    # original rules. The indices of absent rules are always masked out.
    agent = Controller(sp, model, prior + offered)
    agent.pointwise = True
    if shrink:
        agent.solver.access = Access("smaller")
    budget = Budget(**cfg["budget"])
    options = Decisions(extension=0, agenda=3.2, rank_cap=12)
    packet.reset()
    for item in prior + offered:
        packet.append(item, True)
    fallback = (1 << len(prior)) - 1
    rows = []
    for q in public:
        stop()
        solved = {}
        records = []
        for selection in MASKS:
            mask = fallback | (selection << len(prior))
            answer = execute(agent, q, budget, options, mask)
            label = None
            if answer.path:
                p = tuple(answer.path)
                if p not in solved:
                    solved[p] = packet.append(Derivation(q, p))
                label = solved[p]
            records.append([answer.public(), label])
        rows.append(records)
    return rows


def rollout(sp, model, generator, prior, items, cfg, name, split, blocked, packet):
    groups = []
    counter = Counter()
    for k in range(0, len(items), 4):
        stop()
        offered = items[k : k + 4]
        seed = seed_of(cfg["seed"], name, split, k // 4)
        batch = generator.goals(offered, seed, blocked, prior, counter)
        origins = []
        packet.reset()
        for item, j, depth in batch:
            origins.append(dict(proof=item.public(), parent=j, depth=depth, label=packet.append(item)))
        data = measure(sp, model, prior, offered, [item.q for item, _, _ in batch], packet, cfg)
        groups.append(dict(origins=origins, answers=data))
    counter["trials"] = counter["targets"] * len(MASKS)
    return groups, counter


def results(group, depth=0):
    total = np.zeros(len(MASKS), dtype=np.int64)
    n = 0
    for info, row in zip(group["origins"], group["answers"], strict=True):
        if depth and info["depth"] != depth:
            continue
        total += np.array([int(bool(entry[0][0])) for entry in row])
        n += 1
    return total, n


def targets(games):
    total = np.asarray([results(g)[0] for g in games])
    delta = total[:, 1:5] - total[:, :1]
    residual = (
        total[:, 5:] - total[:, :1] - np.stack([delta[:, i] + delta[:, j] for i, j in COUPLES], axis=1)
    )
    return delta, residual


def regression(x, y, penalty):
    x = np.asarray(x, dtype=np.float64).reshape(-1, x.shape[-1])
    y = np.asarray(y, dtype=np.float64).ravel()
    if len(x) != len(y):
        raise ValueError("wrong labels")
    mean = x.mean(0)
    scale = x.std(0).clip(0.08)
    z = (x - mean) / scale
    w = np.linalg.solve(z.T @ z + penalty * np.eye(z.shape[-1]), z.T @ (y - y.mean())) / scale
    return dict(weights=w.tolist(), bias=float(y.mean() - mean @ w))


def predict(x, h):
    return x @ np.array(h["weights"]) + h["bias"]


def signals(sp, net, rates, prior, items):
    views = [sp.derived(x, []) for x in items]
    vectors = float_array([v.vector for v in views])
    data = rates.lookup(np.array([x.q.tag() for x in items]))
    if (data[:, 6:] != 0).any():
        raise ValueError("known label")
    info = float_array(context(views, [sp.derived(x, []) for x in prior]))
    base = net.items(vectors, info, data)[0][:, 4]
    codes, edges = encodings(net, views, vectors)
    return codes, edges, base.reshape(-1, 4)


def encodings(net, views, vectors):
    codes = net.encode(vectors).reshape(len(views) // 4, 4, -1)
    edges = []
    for j, b in enumerate(codes):
        batch = views[j * 4 : j * 4 + 4]
        edge = []
        for u, v in COUPLES:
            x = np.array(relation(batch[u], batch[v]))
            y = np.array(relation(batch[v], batch[u]))
            edge.append(np.concatenate((np.abs(b[u] - b[v]), b[u] * b[v], x + y, np.abs(x - y))))
        edges.append(edge)
    return codes, np.asarray(edges)


def select(sp, net, rates, prior, early, late, games, config, name):
    dy, interaction = targets(games)
    x, z, _ = signals(sp, net, rates, prior, early)
    value = regression(x, dy, config["penalty"])
    pair = regression(z, interaction, config["penalty"])
    first, second, prior_scores = signals(sp, net, rates, prior, late)
    score = predict(first, value)
    correction = predict(second, pair)
    choices = []
    for k in range(len(late) // 4):
        entries = late[k * 4 : k * 4 + 4]
        tie = list(range(len(COUPLES)))
        Random(seed_of(config["seed"], name, "order", k)).shuffle(tie)

        def best(single, extra=None):
            weights = [
                single[u] + single[v] + (0 if extra is None else extra[j])
                for j, (u, v) in enumerate(COUPLES)
            ]
            return DUOS[max(tie, key=lambda j: weights[j])]

        shortest = compact_order(entries)[:2]
        choices.append(
            dict(
                empty=0,
                random=DUOS[tie[0]],
                short=sum(1 << j for j in shortest),
                long=best([action_count(x.path) for x in entries]),
                prior=best(prior_scores[k]),
                score=best(score[k]),
                joint=best(score[k], correction[k]),
            )
        )
    return dict(
        orders=choices,
        head=value,
        pairs=pair,
        nonzero=int(np.count_nonzero(dy)),
        changed=int(np.count_nonzero(interaction)),
        predictions=score.tolist(),
        residual=correction.tolist(),
    )


def experiment(job):
    a, n, plan = job
    stop(a.out)
    cfg = plan["config"]
    sp, model, rates, _ = network(a.root, a.models, n, False)
    g = sp.g
    base = basis(a.root, n)
    task, library = next(subset(a.previous, n, "growth"))
    if plan["inputs"][n] != task["plan"]["inputs"]:
        raise ValueError("prior model")
    prior = [Derivation.read(x) for x in read(library / "libraries.json.gz")["historic"]]
    records = sources(a.pool, n, "log.json", ("admitted.json.gz", "archived"))
    source = [Derivation.read(x["proof"]) for x in records]
    if len(source) != 384:
        raise ValueError("incomplete candidates")
    early, late = source[:192], source[192:]
    blocked = {x.q.tag() for x in source + prior}
    for path, digest in zip(a.exclude, plan["exclude"][n], strict=True):
        f = path / n / "public.json.gz"
        if checksum(f) != digest:
            raise ValueError("different exclusions")
        blocked.update(read(f)["statements"])
    generator = Extension(g, cfg)
    folder = a.out / n
    train = Packet(base, g)
    games, counts = rollout(sp, model, generator, prior, early, cfg, n, "A", blocked, train)
    status = checked(train, folder, "training", True)
    double(train, status)
    write(folder / "learning.json.gz", games)
    ranking = select(sp, model, rates, prior, early, late, games, cfg, n)
    write(folder / "book.json", ranking)
    frozen = checksum(folder / "book.json")
    write(
        folder / "commit.json",
        dict(
            training=status,
            decisions=frozen,
            stats=counts,
            design=key(plan),
            learning=checksum(folder / "learning.json.gz"),
        ),
    )
    test = Packet(base, g)
    evaluation, events = rollout(sp, model, generator, prior, late, cfg, n, "B", blocked, test)
    checked_test = checked(test, folder, "future", True)
    double(test, checked_test)
    if checksum(folder / "book.json") != frozen:
        raise ValueError("changed choice")
    write(folder / "evaluation.json.gz", evaluation)
    write(
        folder / "result.json",
        dict(
            commit=checksum(folder / "commit.json"),
            check=checked_test,
            evaluation=checksum(folder / "evaluation.json.gz"),
            stats=events,
        ),
    )
    return n, counts["targets"], events["targets"], ranking["nonzero"], ranking["changed"]


def run(a):
    from .slates import holm
    from .stats import paired

    params = read(a.config)
    systems = list(read(a.pool / "complete.json")["systems"])
    plan = dict(
        config=params,
        pool=checksum(a.pool / "complete.json"),
        previous=checksum(a.previous / "complete.json"),
        inputs={n: input_info(a.root, a.models, n) for n in systems},
        exclude={n: [checksum(f / n / "public.json.gz") for f in a.exclude] for n in systems},
    )
    manifest(a.out, plan)
    jobs = [(a, n, plan) for n in systems if not (a.out / n / "result.json").is_file()]
    if len(jobs) != len(systems) and not a.resume:
        raise ValueError("existing trial")
    allowed = [
        a.out,
        a.pool,
        a.previous,
        a.models,
        EXE,
        *(basis(a.root, n) for n in systems),
        *(f / n / "public.json.gz" for f in a.exclude for n in systems),
    ]
    parallel(experiment, jobs, a.workers, allowed)
    report = {}
    for depth in (0, *params["observe"]):
        per_system = {}
        total = Counter()
        rows = [Counter() for _ in range(48)]
        for n in systems:
            folder = a.out / n
            log = read(folder / "result.json")
            initial = read(folder / "commit.json")
            if (
                checksum(folder / "commit.json") != log["commit"]
                or checksum(folder / "evaluation.json.gz") != log["evaluation"]
                or initial["decisions"] != checksum(folder / "book.json")
                or initial["design"] != key(plan)
                or initial["learning"] != checksum(folder / "learning.json.gz")
            ):
                raise ValueError("changed game")
            book = read(folder / "book.json")
            games = read(folder / "evaluation.json.gz")
            stats = Counter()
            for i, (trial, policy) in enumerate(zip(games, book["orders"], strict=True)):
                response, count = results(trial, depth)
                values = Counter({m: int(response[MASKS.index(id)]) for m, id in policy.items()})
                values.update(
                    n=count,
                    oracle=int(response[5:].max()),
                    minimum=int(response[5:].min()),
                    nontrivial=int(np.ptp(response[5:]) > 0),
                    groups=1,
                    joint_changed=int(policy["score"] != policy["joint"]),
                )
                for stat in (total, stats, rows[i]):
                    stat.update(values)
            per_system[n] = dict(
                totals=stats,
                train=initial["stats"],
                test=log["stats"],
                train_effect=book["nonzero"],
                train_interaction=book["changed"],
                certificates=[initial["training"], log["check"]],
            )

        def col(method):
            return np.array([q[method] for q in rows])

        tests = {}
        for method in params["primary"]:
            top, base = method.split("/")
            tests[method] = paired(col("n"), col(top), col(base))
        if depth == 0:
            holm(tests)
        report[str(depth)] = dict(totals=total, systems=per_system, contrasts=tests, rows=rows)
        print(depth, dict(total))
    write(a.out / "summary.json.gz", dict(plan=checksum(a.out / "plan.json"), endpoints=report))


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    for k in ("root", "models", "pool", "previous", "config", "out"):
        p.add_argument(k, type=Path)
    p.add_argument("--exclude", nargs="+", type=Path, required=True)
    p.add_argument("--resume", action="store_true")
    p.add_argument("--workers", type=int, default=4)
    run(p.parse_args())
