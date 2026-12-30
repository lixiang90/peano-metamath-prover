"""Count fresh conjectures with a verified proof that reads every input.

The proof must survive full macro expansion. A syntactic use does not imply
logical necessity. The three families and the choice of solver are fixed
in the design file, which is read before loading any outcomes.
"""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

from .experiment import cohort
from .ledger import checksum, read, stop, write
from .lineage import LibraryCost
from .panel import validate
from .proof import Derivation, replay
from .slates import holm
from .stats import paired
from .study import basis, grammar
from .terms import Clause, alpha_shape


def complete(g, lib, q, path):
    if not path:
        return False
    flat = lib.unfold(Derivation(q, tuple(path)))
    replay(g, g.blueprints, flat)
    return all(-1 - i in flat.path for i in range(len(q.premises)))


def families(design, by_seed):
    def col(label, field):
        return np.array([by_seed[s][label][field] for s in sorted(by_seed)])

    result = {}
    for group in ("primary", "all_attempts", "generation"):
        stats = {}
        for pair in design[group]:
            x, y = pair.split("/")
            pop = col(x, "n")
            if not pop.sum() or not np.array_equal(pop, col(y, "n")):
                raise ValueError("unmatched attempts")
            stats[pair] = paired(pop, col(x, "complete"), col(y, "complete"))
        holm(stats)
        result[group] = stats
    return result


def extra_choices(row, hidden, design):
    picked = defaultdict(list)
    for mode in design.get("novel", []):
        keep = {i for i, t in enumerate(hidden) if t["meta"]["mode"] == mode}
        quota = len(keep) // design["quotient"]
        for selector, seq in row["ranking"].items():
            if sorted(seq) != list(range(len(hidden))):
                raise ValueError("bad ordering")
            for i in [j for j in seq if j in keep][:quota]:
                picked[i].append(selector)
    return picked


def transfer(design, by_seed):
    if "transfer" not in design:
        return {}
    tests = {}
    for pair in design["transfer"]:
        x, y = pair.split("/")

        def col(label, field):
            return np.array([by_seed[s]["new_" + label][field] for s in sorted(by_seed)])

        pop = col(x, "n")
        if not pop.sum() or not np.array_equal(pop, col(y, "n")):
            raise ValueError("unequal transfer budget")
        tests[pair] = paired(pop, col(x, "complete"), col(y, "complete"))
    holm(tests)
    return {"transfer": tests}


def evaluate(a):
    design = read(a.design)
    plans = read(a.panel / "plan.json")["systems"]
    registry = read(a.panel / "complete.json")
    commit = read(a.ranks / "commit.json")
    summary = read(a.summary)
    other = read(a.ranks / "summary.json.gz")
    if (
        checksum(a.panel / "plan.json") != registry["plan"]
        or commit["panel"] != registry["plan"]
        or checksum(a.ranks / "ranking.json.gz") != commit["rows"]
        or checksum(a.ranks / "commit.json") != other["rank"]
        or other["results"] != summary["run"]
        or checksum(a.source / "complete.json") != summary["run"]
        or checksum(a.panel / "complete.json") != summary["panel"]
    ):
        raise ValueError("wrong batch or solver run")
    choices = read(a.ranks / "ranking.json.gz")
    sums = defaultdict(Counter)
    systems = {n: defaultdict(Counter) for n in plans}
    by_seed = defaultdict(lambda: defaultdict(Counter))
    by_mode = defaultdict(lambda: defaultdict(Counter))
    distinct = defaultdict(set)
    prepared = {}
    seen = set()
    wins = defaultdict(list)
    for task, receipt in cohort(a.source, "search"):
        stop()
        n, s = task["name"], str(task["seed"])
        if "verifier" not in receipt["check"] or (n, s) in seen:
            raise ValueError("unverified or duplicated result")
        seen.add((n, s))
        if n not in prepared:
            if checksum(a.panel / n / "panel.json") != registry["systems"][n] or plans[n][
                "growth"
            ] != checksum(a.growth / "complete.json"):
                raise ValueError("wrong source")
            g = grammar(basis(a.root, n))
            if plans[n]["base"] != g.info["sha"]:
                raise ValueError("different axioms")
            prepared[n] = g, validate(a.panel, n, plans[n])
        g, manifest = prepared[n]
        row = choices[n]["problems"][s]
        group = task["plan"]["arms"]
        rules = a.growth / n / s / "libraries.json.gz"
        if (
            checksum(rules) != task["job"]["knowledge"]
            or row["public"] != task["job"]["public"]
            or row["public"] != manifest["files"][s]["public"]
            or group != summary["arms"]
            or task["plan"]["inputs"]["model"] != choices[n]["model"]
        ):
            raise ValueError("different commitments")
        available = read(rules)
        libs = {k: LibraryCost(g, [Derivation.read(x) for x in v]) for k, v in available.items()}
        libs["base"] = LibraryCost(g, [])
        public = read(a.panel / "public" / n / (s + ".json.gz"))
        hidden = read(a.panel / "hidden" / n / (s + ".json.gz"))["samples"]
        results = read(a.source / n / s / "answers.json.gz")["results"]
        selection = defaultdict(list)
        heldout = extra_choices(row, hidden, design)
        if "transfer" in design:
            if (
                plans[n]["config"].get("partition") != "test"
                or commit["quota"] != design["quotient"]
                or not choices[n].get("head")
                or "feedback" not in row["ranking"]
            ):
                raise ValueError("not the declared transfer experiment")
        if row["size"] != len(public) or row["quota"] != max(1, len(public) // commit["quota"]):
            raise ValueError("changed quota")
        for selector, seq in row["ranking"].items():
            if sorted(seq) != list(range(len(public))):
                raise ValueError("bad allocation")
            for i in seq[: row["quota"]]:
                selection[i].append(selector)
        for j, (raw, item) in enumerate(zip(public, hidden, strict=True)):
            q = Clause.read(raw)
            m = item["meta"]
            mode = m["mode"]
            if (
                "parent" not in item
                or m["height"] != 0
                or q.tag() != m["tag"]
                or m["direct"]
                or m["shape"] != alpha_shape(q, g.outputs)
            ):
                raise ValueError("not a novel, unwitnessed hypothesis")
            for k, observations in results.items():
                path, e, t, _ = observations[j][0]
                valid = complete(g, libs[group[k]["using"]], q, path)
                cell = dict(
                    n=1,
                    solved=int(bool(path)),
                    complete=int(valid),
                    conditional=int(valid and bool(q.premises)),
                    closed=int(valid and not q.premises),
                    newshape=int(valid and m["newshape"]),
                    expanded=e,
                    tested=t,
                )
                labels = [k]
                if k == design["method"]:
                    labels.append(mode)
                if k in design["solvers"]:
                    labels.extend(k + "_" + selector for selector in selection[j])
                    labels.extend("new_" + k + "_" + selector for selector in heldout[j])
                if valid:
                    wins[k].append([n, int(s), j, mode])
                for label in labels:
                    if valid:
                        distinct[label].add((n, m["shape"]))
                    for table in (sums, by_seed[s], systems[n], by_mode[mode]):
                        table[label].update(cell)
    if seen != {(n, str(s)) for n, config in plans.items() for s in config["seeds"]}:
        raise ValueError("missing trials")
    for table in (summary["overall"]["all"], other["total"]):
        for label, c in table.items():
            for field in ("n", "solved", "expanded", "tested"):
                if c[field] != sums[label][field]:
                    raise ValueError("score mismatch")
    for k, c in sums.items():
        c.update(distinct_shapes=len(distinct[k]))
    return dict(
        total=sums,
        systems=systems,
        by_seed=by_seed,
        by_mechanism=by_mode,
        contrasts={**families(design, by_seed), **transfer(design, by_seed)},
        wins=wins,
        design=checksum(a.design),
        run=summary["run"],
        rank=other["rank"],
        panel=summary["panel"],
    )


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    for k in ("root", "growth", "panel", "source", "ranks", "summary", "design", "out"):
        p.add_argument(k, type=Path)
    a = p.parse_args()
    report = evaluate(a)
    write(a.out, report)
    for group, rows in report["contrasts"].items():
        for k, v in rows.items():
            print(group, k, v["n"], v["won"], v["reference"], v["ci"], v["holm"])
