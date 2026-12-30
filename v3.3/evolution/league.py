"""Evolve sets of proved rules with the measured downstream performance of one frozen solver.

There are two matched policies. Both start with the same most-used cuts,
use the same random challengers and work on fresh training goals each round.
One competes with the full alternative, one with random partial replacements.
Neither learner is given a solution trajectory or a formal evaluation label.
"""

from argparse import ArgumentParser
from collections import Counter
from dataclasses import asdict, dataclass
from pathlib import Path
from random import Random
from time import perf_counter

from .decks import compact_order
from .examine import measure
from .experiment import input_info, network
from .fragments import load
from .harness import Decisions
from .ledger import EXE, checksum, key, read, seed_of, stop, write
from .match import Table
from .proof import Derivation, Packet
from .reconstruct import double
from .search import Budget
from .shelves import select
from .study import basis, manifest, parallel, validate_receipt
from .terms import Clause
from .validation import checked


@dataclass(frozen=True)
class Contest:
    rounds: int = 6
    challengers: int = 7
    questions: int = 128
    size: int = 32
    seed: int = 479390
    guide: str = "fork"
    access: str = "smaller"

    def __post_init__(self):
        if min(self.rounds, self.challengers, self.questions, self.size) < 1:
            raise ValueError("empty population")


def prompts(args):
    a, n, c, plan, tasks = args
    stop(a.out)
    eligible = []
    seen = set(read(a.pool / n / "public.json.gz")["statements"])
    if a.omit:
        seen.update(Clause.read(q).tag() for q in read(a.omit / n / "public.json.gz"))
    outcome = read(a.fit / "complete.json")
    rows = outcome["systems"][n]["receipts"]
    # Sample public questions already exposed to this model, independently
    # from the cohort that supplied the proof fragments. No evaluation prompts.
    for task in tasks:
        stop(a.out)
        s = str(task["seed"])
        if checksum(a.fit / n / s / "receipt.json") != rows[s]:
            raise ValueError("changed trajectory")
        validate_receipt(a.fit, task, True)
        src = read(a.fit / n / s / "episode.json.gz")
        rng = Random(seed_of(c.seed, n, s, "observations"))
        for record in src["trace"]:
            for window in record["windows"]:
                batch = [sample[0] for pop, sample in window["batch"] if pop == "background"]
                rng.shuffle(batch)
                for item in batch:
                    tag = Clause.read(item).tag()
                    if tag not in seen:
                        seen.add(tag)
                        eligible.append(item)
                        if not a.omit:
                            break
        if len(eligible) >= 3 * c.rounds * c.questions:
            break
    count = c.rounds * c.questions
    if len(eligible) < count:
        raise ValueError("need more public training questions")
    chosen = Random(seed_of(c.seed, n, "draw")).sample(eligible, count)
    f = a.out / n / "public.json.gz"
    write(f, chosen)
    write(a.out / n / "rollout.json", dict(digest=checksum(f), count=len(chosen), plan=key(plan)))
    return n, len(chosen), len(eligible)


def sample(a):
    c = Contest(**read(a.config))
    archive = read(a.fit / "complete.json")
    plan = read(a.fit / "plan.json")
    spec = dict(
        config=asdict(c),
        training=checksum(a.fit / "complete.json"),
        pool=checksum(a.pool / "complete.json"),
        systems=a.names,
    )
    if a.omit:
        spec["omit"] = checksum(a.omit / "complete.json")
    if archive["plan"] != checksum(a.fit / "plan.json"):
        raise ValueError("wrong experiment")
    manifest(a.out, spec)
    jobs = []
    for n in a.names:
        tasks = [t for t in plan["jobs"] if t["name"] == n]
        Random(seed_of(c.seed, n, "shuffle")).shuffle(tasks)
        if not tasks or any(t["name"] != n for t in tasks):
            raise ValueError("empty input")
        jobs.append((a, n, c, spec, tasks))
    paths = [a.fit, a.pool, a.out]
    if a.omit:
        paths.append(a.omit)
    parallel(prompts, jobs, a.workers, paths)
    write(
        a.out / "complete.json",
        dict(
            plan=checksum(a.out / "plan.json"),
            systems={n: checksum(a.out / n / "rollout.json") for n in a.names},
        ),
    )


def challenge(g, items, support, ranking, old, c, rng):
    """Sample all contenders before observing a single result in this round."""

    def accepted(order):
        available = Table(g)
        found = []
        for i in order:
            q = items[i].q
            if available.direct(q) is not None:
                continue
            available.add(q)
            found.append(i)
            if len(found) == c.size:
                break
        if len(found) != c.size:
            raise ValueError("small proposal pool")
        return sorted(found, key=ranking.__getitem__)

    contest = {k: [v] for k, v in old.items()}
    for _ in range(c.challengers):
        # An exponential race gives a without-replacement sample with
        # probability proportional to the observed number of source proofs.
        noise = sorted(range(len(items)), key=lambda i: rng.expovariate(support[i]))
        contest["resample"].append(accepted(noise))
        keep = rng.randint(1, c.size - 1)
        prior = rng.sample(old["evolve"], keep)
        contest["evolve"].append(accepted([*prior, *noise]))
    return contest


def utility(rows, budget):
    n = e = t = 0
    for (path, expanded, tested, _), _ in rows:
        n += int(bool(path))
        e += expanded
        t += tested
    # Number of proofs as the primary objective. Equal totals are broken by
    # search effort. Avoid comparing machine times in a parallel experiment.
    return n, -(e * budget.tests + t * budget.expansions)


def compete(args):
    a, n, plan, meta = args
    tic = perf_counter()
    folder = a.out / n
    c = Contest(**plan["config"])
    raw = a.tape / n / "public.json.gz"
    receipt = read(a.tape / n / "rollout.json")
    if checksum(raw) != receipt["digest"] or key(meta) != receipt["plan"]:
        raise ValueError("altered training tape")
    questions = [Clause.read(row) for row in read(raw)]
    if len(questions) != c.questions * c.rounds:
        raise ValueError("different challenge size")
    sp, model, rates, info = network(a.root, a.models, n, False)
    if input_info(a.root, a.models, n) != plan["models"][n]:
        raise ValueError("wrong model")
    source = read(a.pool / "plan.json")["systems"][n]
    if (
        source["training"] != dict(initial=info["source"], rollouts=info["cycle"]["observations"])
        or source["base"] != sp.g.info["sha"]
    ):
        raise ValueError("wrong history")
    if source["examples"] == meta["training"]:
        raise ValueError("need distinct training cohorts")
    # Check the model's feature record is actually a derivative of this tape's input.
    summaries = a.features / n / "summary.json"
    if checksum(summaries) != info["source"] or read(summaries)["source"] != meta["training"]:
        raise ValueError("different feature lineage")
    records = load(a.pool, n)
    items = [Derivation.read(x["proof"]) for x in records]
    _, start, _ = select(sp, model, rates, records, "use", c.size)
    ranking = {j: i for i, j in enumerate(compact_order(items))}
    old = {k: list(start) for k in ("resample", "evolve")}
    trajectory = []
    packet = Packet(basis(a.root, n), sp.g)
    budget = Budget(expansions=9, tests=176, width=9)
    opts = Decisions(agenda=3.2, rank_cap=12, extension=0.0)
    strategy = dict(engine="stable", guide=c.guide, access=c.access)
    stats = {name: Counter() for name in old}
    for t in range(c.rounds):
        stop(a.out)
        public = questions[t * c.questions : (t + 1) * c.questions]
        plans = challenge(
            sp.g,
            items,
            [r["count"] for r in records],
            ranking,
            old,
            c,
            Random(seed_of(c.seed, n, "trial", t)),
        )
        contest = {}
        for group, alternatives in plans.items():
            tests = []
            for ids in alternatives:
                library = [items[i] for i in ids]
                rows, cost = measure(sp, model, library, public, strategy, budget, opts)
                stats[group].update(cost)
                packet.reset()
                for item in library:
                    packet.append(item, True)
                for q, ((path, e, effort, _), mask) in zip(public, rows, strict=True):
                    if path:
                        packet.append(Derivation(q, path))
                tests.append(dict(indices=ids, score=utility(rows, budget), answers=rows))
            winner = max(range(len(tests)), key=lambda i: tests[i]["score"])
            old[group] = alternatives[winner]
            contest[group] = dict(chosen=winner, tests=tests)
        trajectory.append(contest)
    check = checked(packet, folder, "challenge", True)
    double(packet, check)
    world = folder / "rounds.json.gz"
    write(world, trajectory)
    write(
        folder / "summary.json",
        dict(
            source=key(plan),
            sha=checksum(world),
            stats=stats,
            final=old,
            start=start,
            check=check,
            seconds=perf_counter() - tic,
        ),
    )
    return n, [len(set(v) - set(start)) for v in old.values()], round(perf_counter() - tic, 1)


def enroll(a):
    selected = read(a.tape / "complete.json")
    origin = read(a.tape / "plan.json")
    names = origin["systems"]
    if (
        checksum(a.tape / "plan.json") != selected["plan"]
        or checksum(a.pool / "complete.json") != origin["pool"]
    ):
        raise ValueError("wrong public inputs")
    plan = dict(
        config=origin["config"],
        tape=checksum(a.tape / "complete.json"),
        pool=origin["pool"],
        models={n: input_info(a.root, a.models, n) for n in names},
    )
    manifest(a.out, plan)
    jobs = []
    for n in names:
        if checksum(a.tape / n / "rollout.json") != selected["systems"][n]:
            raise ValueError("different ordering")
        if (a.out / n / "summary.json").exists():
            if not a.resume:
                raise ValueError("existing result")
        else:
            jobs.append((a, n, plan, origin))
    # Only the feature manifest, not the original proof trajectories, is
    # accessible to the learner, along with public goals and candidate rules.
    paths = [
        a.tape,
        a.pool,
        a.models,
        a.out,
        EXE,
        *(basis(a.root, n) for n in names),
        *(a.features / n / "summary.json" for n in names),
    ]
    parallel(compete, jobs, a.workers, paths)
    results = {}
    for n in names:
        f = a.out / n
        note = read(f / "summary.json")
        if key(plan) != note["source"] or note["sha"] != checksum(f / "rounds.json.gz"):
            raise ValueError("changed trajectory")
        if "verifier" not in note["check"]:
            raise ValueError("unverified search")
        if note["stats"]["resample"]["queries"] != note["stats"]["evolve"]["queries"]:
            raise ValueError("unmatched search")
        results[n] = checksum(f / "summary.json")
    write(a.out / "complete.json", dict(plan=checksum(a.out / "plan.json"), systems=results))


def selected_indices(folder, name, mode, pool, inputs, expected):
    archive = read(folder / "complete.json")
    config = read(folder / "plan.json")
    if (
        archive["plan"] != checksum(folder / "plan.json")
        or config["models"][name] != inputs
        or config["pool"] != checksum(pool / "complete.json")
        or config["config"]["size"] != expected
    ):
        raise ValueError("inconsistent learned library")
    src = folder / name
    if checksum(src / "summary.json") != archive["systems"][name]:
        raise ValueError("modified report")
    summary = read(src / "summary.json")
    if checksum(src / "rounds.json.gz") != summary["sha"]:
        raise ValueError("modified observations")
    hist = read(src / "rounds.json.gz")
    group, _, mark = mode.partition("_")
    current = summary["start"]
    for cycle, row in enumerate(hist, 1):
        series = row[group]
        tests = series["tests"]
        pick = max(range(len(tests)), key=lambda i: tests[i]["score"])
        if series["chosen"] != pick or tests[0]["indices"] != current:
            raise ValueError("order violation")
        for trial in tests:
            if list(utility(trial["answers"], Budget(9, 176, 9))) != trial["score"]:
                raise ValueError("incorrect contest score")
        current = tests[pick]["indices"]
        if mark == "g" + str(cycle):
            return current
    if mark or current != summary["final"][group]:
        raise ValueError("final selection")
    return current


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    modes = p.add_subparsers(dest="mode", required=True)
    for mode, fields in (
        ("sample", ("fit", "pool", "config", "out")),
        ("evolve", ("root", "features", "models", "pool", "tape", "out")),
    ):
        sub = modes.add_parser(mode)
        for n in fields:
            sub.add_argument(n, type=Path)
        sub.add_argument("--workers", type=int, default=3)
        sub.add_argument("--resume", action="store_true")
        if mode == "sample":
            sub.add_argument("names", nargs="+")
            sub.add_argument("--omit", type=Path)
    a = p.parse_args()
    if a.mode == "sample":
        sample(a)
    else:
        enroll(a)
