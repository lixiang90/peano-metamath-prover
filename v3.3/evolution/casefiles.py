"""Save compact, self-contained machine decision traces and certified examples.

Examples are post hoc illustrations only. The source branch, raw query ID
and all references stay in the file. Rebuilding needs no network or model.
"""

from argparse import ArgumentParser
from pathlib import Path

from .decks import restore
from .ledger import checksum, key, read, stop, write
from .lineage import LibraryCost
from .narrow import verify
from .proof import Derivation, Packet, replay
from .slates import joint_counts
from .study import basis, grammar
from .synthesis import action_count
from .terms import Clause
from .validation import checked


def slice_library(g, library, result):
    n = len(g.blueprints)
    useful = set()

    def visit(entry, limit):
        for step in entry.path:
            if step < n:
                continue
            k = step - n
            if k >= limit:
                raise ValueError("forward reference")
            if k in useful:
                continue
            useful.add(k)
            visit(library[k], k)

    visit(result, len(library))
    indices = sorted(useful)

    def rewrite(item):
        path = tuple(i if i < n else n + indices.index(i - n) for i in item.path)
        return Derivation(item.q, path)

    return [rewrite(library[i]) for i in indices], rewrite(result), indices


def describe(g, item):
    n = len(g.blueprints)

    def name(step):
        if step < 0:
            return "hyp." + str(-1 - step)
        if step < n:
            return g.blueprints[step].label
        return "record." + str(step - n)

    return dict(
        raw=item.public(),
        display=g.show(item.q),
        steps=[name(i) for i in item.path],
        types=[g.sorts[k] for k in item.q.sorts],
        dv=item.q.dv,
        calls=action_count(item.path),
    )


def document(g, n, library, answer, origin, parent=None, second=None):
    small, target, indices = slice_library(g, library, answer)
    calc = LibraryCost(g, small)
    flat = calc.unfold(target)
    replay(g, g.blueprints, flat)
    meta = dict(
        system=n,
        axioms=g.info["sha"],
        origin=origin,
        kept=indices,
        lemmas=[describe(g, x) for x in small],
        target=describe(g, target),
        expansion=describe(g, flat),
        primitive_depth=calc.compute(target).depth,
    )
    if parent:
        meta["parent"] = describe(g, parent)
    if second:
        meta["second"] = describe(g, second)
    return meta


def from_search(root, growth, panel, search, n, s, index, arm):
    g = grammar(basis(root, n))
    stamp = str(s)
    data = read(panel / "public" / n / (stamp + ".json.gz"))
    source = read(panel / "hidden" / n / (stamp + ".json.gz"))["samples"][index]
    groups = read(search / n / stamp / "answers.json.gz")["results"]
    meta = read(search / n / stamp / "receipt.json")
    if meta["files"]["answers.json.gz"] != checksum(search / n / stamp / "answers.json.gz"):
        raise ValueError("changed search")
    spec = next(t for t in read(search / "plan.json")["jobs"] if t["name"] == n and t["seed"] == s)
    if not (
        checksum(growth / n / stamp / "libraries.json.gz") == spec["job"]["knowledge"]
        and checksum(panel / "public" / n / (stamp + ".json.gz")) == spec["job"]["public"]
    ):
        raise ValueError("bad commitments")
    method = spec["plan"]["arms"][arm]["using"]
    history = read(growth / n / stamp / "libraries.json.gz").get(method, [])
    if method != "base" and not history:
        raise ValueError("missing library")
    library = [Derivation.read(x) for x in history]
    query = Clause.read(data[index])
    if query.tag() != source["meta"]["tag"]:
        raise ValueError("different problem")
    response, mask = groups[arm][index]
    if not response[0]:
        raise ValueError("unsolved")
    target = Derivation(query, tuple(response[0]))
    origin = dict(
        archive=search.name,
        seed=s,
        item=index,
        arm=arm,
        settings=spec["plan"]["arms"][arm],
        mask=mask,
        details=source["meta"],
        limits=spec["plan"]["budget"],
        alternatives={k: list(row[index][0][1:]) for k, row in groups.items()},
        sha=meta["check"]["sha"],
    )
    parent = Derivation.read(source["parent"]) if "parent" in source else None
    second = None
    if "second_label" in source:
        parents = panel / n / "parents.json.gz"
        if checksum(parents) != read(panel / n / "panel.json")["source"]:
            raise ValueError("bad source")
        record = read(parents)[str(source["meta"]["edit"]["right"])]
        if record["label"] != source["second_label"]:
            raise ValueError("different second source")
        second = Derivation.read(record["proof"])
    return document(g, n, library, target, origin, parent, second)


def paired_cases(root, source, n, method="mixed_joint"):
    data = read(root / "testScores" / (n + ".json.gz"))
    g = grammar(basis(root, n))
    label = method.replace("mixed_", "")
    total = 0
    for task in read(source / "plan.json")["jobs"]:
        if task["name"] != n:
            continue
        stop()
        s = task["seed"]
        run = source / n / str(s)
        doc = read(run / "episode.json.gz")
        if read(run / "receipt.json")["sha"] != checksum(run / "episode.json.gz"):
            raise ValueError("changed measurements")
        for turn, rows in zip(restore(doc["trace"]), doc["outcomes"], strict=True):
            additions = [turn["pool"][j] for j in turn["chosen"]]
            for w, batch in zip(turn["windows"], rows, strict=True):
                history = turn["history"] + w["common"]
                off = len(g.blueprints) + len(history)
                for j, ((pop, witness), outcome) in enumerate(zip(w["batch"], batch, strict=True)):
                    coef = (
                        "0.5"
                        if method.startswith("mixed_")
                        else ("0.0" if pop == "background" else "1.0")
                    )
                    mask = data["scores"][coef]["choice"][label][total]
                    if not joint_counts(outcome, mask, off)["strong"]:
                        continue
                    selected = [i for i in range(4) if mask & (1 << i)]
                    checks = [0, 1 << selected[0], 1 << selected[1], mask]
                    outcomes = [outcome["responses"][m] for m in checks]
                    target = Derivation(witness.q, tuple(outcome["paths"][outcomes[-1][0]]))
                    origin = dict(
                        archive=source.name,
                        seed=s,
                        step=turn["generation"],
                        arm=method,
                        population=pop,
                        lag=w["lag"],
                        item=j,
                        selected=selected,
                        prior=len(history),
                        config=doc["config"],
                        observations=[
                            dict(mask=m, solved=a >= 0, expanded=b, tested=c)
                            for m, (a, b, c) in zip(checks, outcomes, strict=True)
                        ],
                    )
                    example = document(g, n, history + additions, target, origin)
                    origin["joint_labels"] = [
                        "record." + str(example["kept"].index(len(history) + j)) for j in selected
                    ]
                    yield example
            total += 1


def rebuild(root, case):
    n = case["system"]
    inputs = basis(root, n)
    g = grammar(inputs)
    if g.info["sha"] != case["axioms"]:
        raise ValueError("different axioms")

    def recover(info):
        x = Derivation.read(info["raw"])
        if key(describe(g, x)) != key(info):
            raise ValueError("altered human-readable statement")
        return x

    pack = Packet(inputs, g)
    prior = [recover(x) for x in case["lemmas"]]
    for item in prior:
        pack.append(item, True)
    answer = recover(case["target"])
    pack.append(answer)
    pack.reset()
    flat = recover(case["expansion"])
    if flat != LibraryCost(g, prior).unfold(answer):
        raise ValueError("wrong expansion")
    pack.append(flat)
    if "parent" in case:
        pack.append(recover(case["parent"]))
    if "second" in case:
        pack.append(recover(case["second"]))
    return pack


def emit(root, folder, case, official=True):
    packet = rebuild(root, case)
    receipt = checked(packet, folder, "sample", official, keep=True)
    check = verify((folder / "sample.mm").read_text("utf8").split())
    if check["proofs"] != receipt["proofs"]:
        raise ValueError("independent check failed")
    return receipt


def run(a):
    if a.command == "replay":
        info = read(a.case)
    elif a.command == "search":
        info = from_search(a.root, a.growth, a.panel, a.search, a.name, a.seed, a.index, a.arm)
    elif a.command == "pair":

        def match(x):
            src = x["origin"]
            return (
                src["seed"] == a.seed
                and src["step"] == a.step
                and src["lag"] == a.lag
                and src["item"] == a.index
            )

        info = next(x for x in paired_cases(a.root, a.root / "test", a.name, a.method) if match(x))
    receipt = emit(a.root, a.out, info, a.official)
    if "certificate" in info and info["certificate"] != receipt["sha"]:
        raise ValueError("different certificate")
    info["certificate"] = receipt["sha"]
    write(a.out / "trace.json", info)
    print(info["target"]["display"], info["primitive_depth"], receipt["sha"])


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    modes = p.add_subparsers(dest="command", required=True)
    for name in ("pair", "search", "replay"):
        b = modes.add_parser(name)
        b.add_argument("root", type=Path)
        b.add_argument("out", type=Path)
        b.add_argument("--official", action="store_true")
        if name == "replay":
            b.add_argument("case", type=Path)
        else:
            b.add_argument("name")
            b.add_argument("seed", type=int)
            b.add_argument("index", type=int)
        if name == "search":
            for n in ("growth", "panel", "search"):
                b.add_argument(n, type=Path)
            b.add_argument("arm")
        if name == "pair":
            b.add_argument("step", type=int)
            b.add_argument("lag", type=int)
            b.add_argument("--method", default="mixed_joint")
    run(p.parse_args())
