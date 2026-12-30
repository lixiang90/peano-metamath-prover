"""Global deduplication, shape diversity and blind reproof of closed discoveries."""

from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from math import exp, log
from pathlib import Path
from time import perf_counter

from .ledger import EXE, checksum, key, read, stop, write
from .proof import Derivation, Packet
from .search import Budget, Solver
from .study import basis, grammar, parallel
from .synthesis import height
from .terms import alpha_shape
from .validation import checked


def profile(c):
    n = sum(c.values())
    if n == 0:
        return dict(n=0, distinct=0)
    m = c.most_common(10)
    return dict(
        n=n,
        distinct=len(c),
        effective=exp(sum(v / n * log(n / v) for v in c.values())),
        top=m[0][1] / n,
        top10=sum(x[1] for x in m) / n,
    )


def pattern(path, rules):
    # Preserve action recurrence, rule arities and proof-tree shape, drop IDs.
    vars = {}
    return key(
        tuple(
            (vars.setdefault(i, len(vars)), len(rules[i].premises)) if i >= 0 else (-1, 0) for i in path
        )
    )


def job(job):
    a, name = job
    start = perf_counter()
    base = basis(a.root, name)
    directory = a.out / name
    g = grammar(base)
    rules = [v.statement for v in g.blueprints]
    source = a.source / name
    packet = Packet(base, g)
    solves = Solver(g)
    bank = {}
    global_shapes = set()
    tags = set()
    results = {}
    published = {}
    folders = sorted(q.parent for q in source.glob("*/closed.json"))
    if not folders:
        raise ValueError("no trials")
    method_names = list(read(folders[0] / "closed.json")["stats"])
    for folder in folders:
        report = read(folder / "closed.json")
        if (
            "verifier" not in report["check"]
            or report["system"] != name
            or report["seed"] != int(folder.name)
        ):
            raise ValueError("unverified generation")
        witness = Packet(base, g)
        for method in method_names:
            for row in read(folder / (method + ".json.gz")):
                witness.append(Derivation.read(row))
        if sha256(b"".join(witness.parts)).hexdigest() != report["check"]["sha"]:
            raise ValueError("proof packet changed")
    for method in method_names:
        stop(a.out)
        counts = Counter()
        group = []
        symbols = Counter()
        ideas = Counter()
        paths = Counter()
        heads = Counter()
        used = set()
        samples = set()
        for folder in folders:
            stop(a.out)
            valid = read(folder / "closed.json")["stats"][method]
            data = read(folder / (method + ".json.gz"))
            if len(data) != valid.get("long", 0):
                raise ValueError("missing candidate")
            block = Counter(draws=valid["events"]["draws"], written=len(data))
            for row in data:
                item = Derivation.read(row)
                q = item.q
                if q.premises or any(j < 0 or j >= len(rules) for j in item.path):
                    raise ValueError("unavailable facts")
                tag = q.tag()
                form = alpha_shape(q, g.outputs)
                tags.add(tag)
                global_shapes.add(form)
                if item.q.exact() not in bank:
                    result = solves.solve(q, Budget(9, 176, 9))
                    if result.path:
                        packet.append(Derivation(q, result.path))
                    bank[item.q.exact()] = result.public()
                answer = bank[item.q.exact()]
                block["reproved"] += int(bool(answer[0]))
                if tag in samples:
                    continue
                samples.add(tag)
                symbols[form] += 1
                used.update(i for i in item.path if i >= 0)
                paths[key(item.path)] += 1
                ideas[pattern(item.path, rules)] += 1
                heads[item.path[0]] += 1
                block.update(
                    unique=1,
                    success=int(bool(answer[0])),
                    length=len(item.path),
                    height=height(item.path, rules),
                    words=q.words(),
                    expanded=answer[1],
                    tested=answer[2],
                )
            counts.update(block)
            group.append(block)
        results[method] = dict(
            totals=counts,
            by_seed=group,
            shapes=profile(symbols),
            templates=profile(ideas),
            traces=profile(paths),
            conclusions=profile(heads),
            rules=len(used),
        )
        published[method] = samples
    overlap = {m: {k: len(published[m] & s) for k, s in published.items()} for m in method_names}
    check = checked(packet, directory, "rediscovery", True)
    for other in a.exclude:
        for f in (other / name).glob("*/*.json.gz"):
            for row in read(f):
                item = Derivation.read(row)
                tags.add(item.q.tag())
                global_shapes.add(alpha_shape(item.q, g.outputs))
    write(directory / "public.json.gz", dict(statements=sorted(tags), shapes=sorted(global_shapes)))
    write(directory / "reproofs.json.gz", bank)
    write(
        directory / "report.json",
        dict(
            results=results,
            overlap=overlap,
            check=check,
            seeds=[int(f.name) for f in folders],
            source=checksum(a.source / "summary.json"),
            outcomes=checksum(directory / "reproofs.json.gz"),
        ),
    )
    return name, packet.n, round(perf_counter() - start, 1)


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    for k in ("root", "source", "out"):
        p.add_argument(k, type=Path)
    p.add_argument("--workers", type=int, default=4)
    p.add_argument("--exclude", type=Path, nargs="*", default=[])
    a = p.parse_args()
    names = list(read(a.source / "summary.json"))
    parallel(
        job,
        [(a, n) for n in names],
        a.workers,
        [a.out, a.source, *a.exclude, EXE, *(basis(a.root, n) for n in names)],
    )
    records = {n: read(a.out / n / "report.json") for n in names}
    totals = {}
    for n, r in records.items():
        for m, one in r["results"].items():
            totals.setdefault(m, Counter()).update(one["totals"])
    write(a.out / "census.json", dict(totals=totals, systems=records))
    for method, t in totals.items():
        print(method, dict(t))
