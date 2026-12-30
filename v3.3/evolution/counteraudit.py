"""Reassemble the conditional-demand trials and measure room for interaction.

The reported hindsight selectors see test outcomes. They are diagnostics,
never eligible policies. The additive reference averages tied choices.
"""

from argparse import ArgumentParser
from collections import Counter
from pathlib import Path
from random import Random

from . import contact, context, demand
from .crossed import subset
from .demand import COUPLES, DUOS, MASKS
from .experiment import input_info, network
from .fragments import load
from .ledger import checksum, key, read, seed_of, stop, write
from .proof import Derivation, Packet
from .reach import sources
from .reconstruct import double
from .study import basis, parallel

STUDIES = ("demand", "contact", "context")


def diagnostic(counts):
    if len(counts) != len(MASKS):
        raise ValueError("invalid number of interventions")
    best = max(counts[5:])
    singles = counts[1:5]
    additive = [singles[i] + singles[j] for i, j in COUPLES]
    ties = [counts[5 + j] for j, s in enumerate(additive) if s == max(additive)]
    delta = [v + counts[0] - s for s, v in zip(additive, counts[5:], strict=True)]
    # Sixtieths give exact means over all possible tie sizes from one to six.
    return Counter(
        groups=1,
        positive=sum(v > 0 for v in delta),
        negative=sum(v < 0 for v in delta),
        oracle=best,
        additive60=sum(ties) * (60 // len(ties)),
        best_tie=max(ties),
        worst_tie=min(ties),
        always_better=int(best > max(ties)),
        sometimes_better=int(best > min(ties)),
    )


def summarize(data):
    total = Counter()
    for name, table in data.items():
        for record in table:
            counts = record["wins"]
            if not all(0 <= v <= record["n"] for v in counts):
                raise ValueError("invalid outcome")
            total.update(diagnostic(counts))
            total["n"] += record["n"]
            total["trials"] += len(MASKS) * record["n"]
            for label, choice in record.get("policy", {}).items():
                if choice not in DUOS and not (label == "empty" and choice == 0):
                    raise ValueError("wrong number of admissions")
                total["policy_" + label] += counts[MASKS.index(choice)]
    return dict(total)


def rebuild(base, g, old, candidates, games, receipt, seen, budget, policy=None):
    records = []
    packet = Packet(base, g)
    if len(candidates) != 4 * len(games):
        raise ValueError("wrong cohort size")
    if policy is not None and len(games) != len(policy):
        raise ValueError("wrong policy")
    for i, trial in enumerate(games):
        stop()
        packet.reset()
        targets = []
        for record in trial["origins"]:
            item = Derivation.read(record["proof"])
            tag = item.q.tag()
            if tag in seen:
                raise ValueError("repeated goal across blocks")
            seen.add(tag)
            if packet.append(item) != record["label"]:
                raise ValueError("incorrect origin")
            targets.append(item.q)
        packet.reset()
        for item in old + candidates[4 * i : 4 * i + 4]:
            packet.append(item, True)
        wins = [0] * len(MASKS)
        for q, attempts in zip(targets, trial["answers"], strict=True):
            used = {}
            for column, (mask, (answer, label)) in enumerate(zip(MASKS, attempts, strict=True)):
                path, e, t, reason = answer
                if (
                    not 0 <= e <= budget["expansions"]
                    or not 0 <= t <= budget["tests"]
                    or bool(path) != (reason in ("solved", "assumption"))
                ):
                    raise ValueError("unfair cost or status")
                recorded = None
                if path:
                    offset = len(g.blueprints) + len(old)
                    if any(step >= offset and not (mask & (1 << (step - offset))) for step in path):
                        raise ValueError("withheld candidate still visible")
                    p = tuple(path)
                    if p not in used:
                        used[p] = packet.append(Derivation(q, p))
                    recorded = used[p]
                    wins[column] += 1
                if recorded != label:
                    raise ValueError("incorrect proof label")
        result = dict(n=len(targets), wins=wins)
        if policy is not None:
            result["policy"] = policy[i]
        records.append(result)
    return records, double(packet, receipt)


def one(args):
    a, name = args
    r = a.root
    sp, model, rates, _ = network(r, r / "finalCore", name, False)
    base = basis(r, name)
    _, location = next(subset(r / "retGrowth", name, "growth"))
    common = [Derivation.read(v) for v in read(location / "libraries.json.gz")["historic"]]
    novel = [
        Derivation.read(v["proof"])
        for v in sources(r / "outlandV", name, "log.json", ("admitted.json.gz", "archived"))
    ]
    parts = [Derivation.read(v["proof"]) for v in load(r / "fragments", name)]
    seed = read(r / "contact/plan.json")["config"]["seed"]
    Random(seed_of(seed, name, "split")).shuffle(parts)
    if len({q.q.tag() for q in parts}) != 1536 or len({q.q.tag() for q in novel}) != 384:
        raise ValueError("overlapping candidate groups")
    batches = {
        "demand": (common, novel[:192], novel[192:]),
        "contact": ([], parts[:384], parts[384:768]),
        "context": ([], parts[768:1152], parts[1152:]),
    }
    seen = set()
    training = {}
    output = {}
    for tag in STUDIES:
        prior, a_group, b_group = batches[tag]
        folder = r / tag / name
        cfg = read(folder.parent / "plan.json")
        parameters = cfg["config"]
        pre = read(folder / "commit.json")
        post = read(folder / "result.json")
        if (
            pre["design"] != key(cfg)
            or input_info(r, r / "finalCore", name) != cfg["inputs"][name]
            or pre["decisions"] != checksum(folder / "book.json")
            or checksum(folder / "commit.json") != post["commit"]
        ):
            raise ValueError("inconsistent inputs")
        if tag == "demand":
            learning, future = "learning", "evaluation"
            expected = (pre["learning"], post["evaluation"])
            verify = (pre["training"], post["check"])
        else:
            learning, future = "learn", "future"
            expected = (pre["early"]["archive"], post["late"]["archive"])
            verify = (pre["early"]["check"], post["late"]["check"])
        files = [folder / (k + ".json.gz") for k in (learning, future)]
        if tuple(map(checksum, files)) != expected:
            raise ValueError("different trial")
        training[tag] = games = read(files[0])
        early, count1 = rebuild(base, sp.g, prior, a_group, games, verify[0], seen, parameters["budget"])
        machine = demand.Extension(sp.g, parameters)
        if tag == "demand":
            book = demand.select(sp, model, rates, prior, a_group, b_group, games, parameters, name)
        elif tag == "contact":
            book = contact.choices(sp, model, machine, a_group, b_group, games, name)
        else:
            book = context.train(
                sp, model, parts[:384] + a_group, b_group, training["contact"] + games, machine, name
            )
        if book["orders"] != read(folder / "book.json")["orders"]:
            raise ValueError("changed predictions")
        late, count2 = rebuild(
            base,
            sp.g,
            prior,
            b_group,
            read(files[1]),
            verify[1],
            seen,
            parameters["budget"],
            book["orders"],
        )
        output[tag] = dict(first=early, second=late, proofs=count1 + count2)
    write(a.out / (name + ".json.gz"), output)
    write(a.out / name / "public.json.gz", dict(statements=sorted(seen)))
    return name, len(seen), sum(x["proofs"] for x in output.values())


def run(a):
    names = list(read(a.root / "context/plan.json")["inputs"])
    parallel(
        one,
        [(a, n) for n in names],
        a.workers,
        [
            a.out,
            *(basis(a.root, n) for n in names),
            *(a.root / f for f in (*STUDIES, "finalCore", "fragments", "outlandV", "retGrowth")),
        ],
    )
    joined = {name: read(a.out / (name + ".json.gz")) for name in names}
    result = {}
    for t in STUDIES:
        row = {"proofs": sum(v[t]["proofs"] for v in joined.values())}
        for block in ("first", "second"):
            data = {n: v[t][block] for n, v in joined.items()}
            row[block] = dict(records=data, totals=summarize(data))
        observed = row["second"]["totals"]
        obj = read(a.root / t / "summary.json.gz")
        totals = (obj["endpoints"]["0"] if t == "demand" else obj)["totals"]
        for k, v in observed.items():
            if k.startswith("policy_") or k in ("n", "oracle"):
                if v != totals[k.removeprefix("policy_")]:
                    raise ValueError("result mismatch")
        print(t, row["proofs"], observed)
        result[t] = row
    write(a.out / "crosscheck.json.gz", dict(studies=result, masks=MASKS))


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("--workers", type=int, default=4)
    run(p.parse_args())
