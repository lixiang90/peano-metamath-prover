"""Separate a new typed formula from an old formula with changed variable sorts.

This is a deliberately lossy diagnostic. Never send these weakened claims
to a kernel, proof search, or model. The original recorded labels remain intact.
"""

import argparse
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import product
from pathlib import Path

from .audit_results import exposed_paths
from .balance import evaluate, paired
from .contest import load_panel
from .core import Claim, head
from .delayed import load_events
from .outside_credit import eligible
from .panels import exposure
from .peers import validation
from .records import check_time, checksum, guard, read, write
from .surface import fit, undirected


@lru_cache(maxsize=32768)
def erased(q):
    simple = Claim(q.goal, q.facts, tuple((v, "any") for v, _ in q.types)).canonical()[0]
    return undirected(simple)


class Archive:
    """Index unconditional templates actually emitted by training exploration."""

    def __init__(self, items):
        self.seen = set()
        self.forms = {}
        self.patterns = defaultdict(list)
        for q in items:
            identity = undirected(q)
            self.seen.add(identity)
            k = erased(q)
            if k in self.forms:
                continue
            self.forms[k] = q
            if q.facts:
                continue
            fields = dict(q.types)
            goal = q.goal
            if not isinstance(goal, tuple):
                self.patterns[None].append((goal, fields, k))
                continue
            variants = [goal]
            if len(goal) == 3:
                variants.append((goal[0], goal[2], goal[1]))
            for pat in variants:
                signature = tuple(None if head(t) in fields else head(t) for t in pat)
                self.patterns[signature].append((pat, fields, k))

    def classify(self, q):
        typed = undirected(q)
        identity = erased(q)
        if typed in self.seen:
            return "seen", identity
        if identity in self.forms:
            return "sort_only", identity
        if q.facts:
            return "conditional", None
        sigs = [None]
        if isinstance(q.goal, tuple):
            sigs.extend(product(*[(head(t), None) for t in q.goal]))
        for sig in sigs:
            for goal, fields, k in self.patterns.get(sig, []):
                if fit(goal, q.goal, fields, {}):
                    return "instance", k
        return "new", None


def fitted(root):
    seeds = set()
    for d in ("lag0", "lag1", "lag2"):
        for f in sorted((root / d).glob("*/report.json")):
            seed = read(f)["seed"]
            if not 3500000 <= seed < 3600000 or seed in seeds:
                raise ValueError("invalid training identity")
            seeds.add(seed)
            if not validation(seed):
                for g in load_events(f.parent):
                    for r in g["pool"]:
                        yield Claim.read(r["q"])


def discoveries(root, study, archive):
    audit = root / (study + "Audit.json")
    history = read(audit)
    lag = {"main": "postAudit"}.get(study, study + "Post")
    path = root / (lag + ".json")
    credit = read(path) if path.exists() else None
    if credit and credit["audit"] != checksum(audit):
        raise ValueError("changed discovery cohort")
    results = {}
    for arm in ("short", "value"):
        counts = defaultdict(Counter)
        families = defaultdict(set)
        items = []
        for seed, trace in history["worlds"][arm].items():
            mature = (
                {r["name"]: r for r in credit["worlds"][arm][seed]["records"]} if credit else {}
            )
            for r in trace["discoveries"]:
                q = Claim.read(r["statement"])
                tag, k = archive.classify(q)
                if (tag != "seen") != r["new_formula"]:
                    raise ValueError("typed novelty discrepancy")
                obs = mature.get(r["name"])
                if credit and bool(obs) != r["full_window"]:
                    raise ValueError("partial maturity coverage")
                failed = obs["critical"] if obs else 0
                counts[tag].update(
                    admitted=1,
                    cited=int(r["citations"] > 0),
                    mature=int(bool(obs)),
                    any_needed=int(failed > 0),
                    needed=failed,
                )
                families[tag].add(erased(q))
                if tag != "seen":
                    items.append(
                        dict(
                            name=r["name"],
                            seed=int(seed),
                            generation=r["generation"],
                            statement=r["statement"],
                            classification=tag,
                            source=archive.forms[k].public() if k else None,
                            needed=failed if obs else None,
                        )
                    )
        for tag, c in counts.items():
            c["erased_families"] = len(families[tag])
        results[arm] = dict(summary=counts, unseen=items)
    return dict(audit=checksum(audit), credit=checksum(path) if credit else None, arms=results)


def restrict(root, study):
    panel = "test" if study == "main" else study
    meta, tasks = load_panel(root / (panel + "Panel"))
    prior, _ = exposure(exposed_paths(root, meta["sources"]), identity=erased)
    count = len(prior)
    selected = set()
    removed = Counter()
    for row in tasks:
        x = erased(Claim.read(row["q"]))
        if x in prior:
            removed[row["mechanism"]] += 1
        else:
            selected.add(row["id"])
            prior.add(x)
    scores = root / (study + "Scores")
    plan, outcomes, info = evaluate(scores)
    if plan["panel"] != meta["panel"]:
        raise ValueError("different held-out panel")
    stats = defaultdict(lambda: defaultdict(Counter))
    discarded = Counter()
    total = Counter()
    for s in sorted({s for s, j, m in info if m == "value"}):
        group = {m: v for (seed, j, m), v in outcomes.items() if seed == s}
        for i in eligible(group, outcomes[0, 0, "initial"]):
            z = group["short"][i]
            mode = z["mechanism"]
            total[mode] += 1
            if i not in selected:
                discarded[mode] += 1
                continue
            base = bool(z["steps"])
            new = bool(group["value"][i]["steps"])
            keys = [mode, "all"]
            if mode in ("mixed", "graph"):
                keys.append("outside")
            for k in keys:
                stats[k][s].update(
                    n=1,
                    reference=int(base),
                    won=int(new),
                    loss=int(base and not new),
                    gain=int(new and not base),
                )
    full = next(iter(read(scores / "analysis.json")["comparisons"].values()))
    if any(full[k]["value"]["n"] != n for k, n in total.items()):
        raise ValueError("incorrect original non-direct set")
    return dict(
        panel=meta["panel"],
        analysis=checksum(scores / "analysis.json"),
        prior=count,
        removed=removed,
        discarded=discarded,
        comparisons={k: paired(rows) for k, rows in stats.items()},
    )


def main(a):
    guard(a.root, a.dest.parent)
    if a.mode == "revealed":
        catalog = Archive(fitted(a.root))
        studies = {}
        for name in a.studies:
            check_time()
            data = discoveries(a.root, name, catalog)
            studies[name] = data
            for m, z in data["arms"].items():
                print(
                    name,
                    m,
                    {
                        k: [v["admitted"], v["mature"], v["any_needed"]]
                        for k, v in z["summary"].items()
                    },
                )
        write(a.dest, dict(typed=len(catalog.seen), erased=len(catalog.forms), studies=studies))
    else:
        report = {}
        for name in a.studies:
            check_time()
            r = restrict(a.root, name)
            print(
                name,
                r["discarded"],
                {k: [v["reference"], v["won"], v["n"]] for k, v in r["comparisons"].items()},
            )
            report[name] = r
        write(a.dest, report)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode", choices=("revealed", "restrict"))
    p.add_argument("root", type=Path)
    p.add_argument("dest", type=Path)
    p.add_argument("studies", nargs="+", choices=("main", "switch", "shuffle", "orig", "tail"))
    main(p.parse_args())
