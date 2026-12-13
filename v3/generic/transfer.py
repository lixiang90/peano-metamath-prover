"""Check reuse on independent problems via a single typed application of a generated lemma."""

import argparse
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json
from math import comb
from pathlib import Path
from random import Random
import subprocess

from metamath_generator.generic import MatchBudget, SamplingFailure, match_tokens
from metamath_generator.token_mm import TokenDatabase
from .joins import JoinGenerator
from .study import save
from .trace import may_fit, public_key


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def bank(folder):
    run = read(folder/"run.json")
    raw = folder/"generated.mm"
    if run["verification"] != "official" or sha256(raw.read_bytes()).hexdigest() != run["sha256"]:
        raise ValueError("expected an officially checked, unmodified sample")
    db = TokenDatabase.from_file(raw)
    for line in (folder/"audit.jsonl").read_text(encoding="utf-8").splitlines():
        row = json.loads(line)
        rule = db.assertions[row["id"]]
        if public_key(rule) != row["problem"]:
            raise ValueError("wrong theorem fingerprint")
        yield row, rule


def goals(pool, limit, used, modes, seed, source_hash):
    """Round robin over generators, removing donor duplicates and earlier holdout items."""
    rng = Random(seed)
    buckets = []
    for mode in modes:
        if read(pool/mode/str(seed)/"run.json")["source_hash"] != source_hash:
            raise ValueError("probe/test source does not match library source")
        bucket = [(row, a) for row, a in bank(pool/mode/str(seed))
                  if row["direct"] == "excluded" and row["depth"] >= 3]
        rng.shuffle(bucket)
        buckets.append(bucket)
    result = []
    while any(buckets) and len(result) < limit:
        for b in buckets:
            while b and len(result) < limit:
                row, a = b.pop()
                if row["problem"] not in used:
                    used.add(row["problem"])
                    result.append(a)
                    break
    return result


def attempt(g, rule, target, limit=1000):
    """One proof-generating application. No extra premises or stronger $d are permitted."""
    vs = set(rule.variable_types)
    premises = {h.expression for h in target.essential}
    if (len(rule.essential) < len(premises) or not may_fit(rule.expression, target.expression, vs)
            or bool(premises) != bool(rule.essential)):
        return None
    inputs = [(h.expression, [p for p in sorted(premises) if may_fit(h.expression, p, vs)])
              for h in rule.essential]
    if any(not options for _, options in inputs):
        return None
    plan = [(rule.expression, [target.expression]), *sorted(inputs, key=lambda i: len(i[1]))]
    # Earlier probe or test cases must not prime the witness cache.
    g.typed.clear()
    rng, budget = Random(0), MatchBudget(limit)
    stack = [(0, {}, frozenset())]
    while stack:
        i, subst, covered = stack.pop()
        if i == len(plan):
            renaming = (len(set(subst.values())) == len(subst)
                        and all(len(w) == 1 and w[0] in target.variable_types for w in subst.values()))
            if covered != premises or renaming:
                continue
            witnesses = g._witnesses(rule, subst, budget)
            if witnesses is None or any(w.hypotheses for w in witnesses.values()):
                continue
            try:
                proof = g._construct(rule, witnesses, {})
            except SamplingFailure:
                continue
            if (proof.expression == target.expression and set(proof.hypotheses) == premises
                    and proof.disjoints <= target.disjoints):
                return proof
            continue
        pattern, candidates = plan[i]
        for p in candidates:
            seen = covered | {p} if i else covered
            if len(premises-seen) > len(plan)-i-1:
                continue
            for new in match_tokens(pattern, p, vs, subst, budget, rng):
                stack.append((i+1, new, seen))
    return None


def certificate(target, name, proof):
    names = {h.expression: f"{name}-h{i}" for i, h in enumerate(target.essential)}
    lines = ["${", *(f"$d {x} {y} $." for x, y in sorted(target.disjoints))]
    lines.extend(f"{k} $e {' '.join(h)} $." for h, k in names.items())
    labels = [names[p] if isinstance(p, tuple) else p for p in proof.proof]
    lines.extend([f"{name} $p {' '.join(target.expression)} $= {' '.join(labels)} $.", "$}"])
    return "\n".join(lines)


def evaluate(records, capacity, nprobe):
    n = len(records)
    test = {k: set(r["hits"]) - set(range(nprobe)) for k, r in records.items()}
    probe = {k: set(r["hits"]) & set(range(nprobe)) for k, r in records.items()}
    all_hits = set().union(*test.values())
    counts = Counter(t for h in test.values() for t in h)
    random_mean = sum(1-comb(n-c, capacity)/comb(n, capacity) for c in counts.values())
    def size(keys):
        return len(set().union(*(test[k] for k in keys)))
    short = sorted(records, key=lambda k: (records[k]["tokens"], k))
    # The evaluation hits are never read to order the archive.
    uncovered = set(range(nprobe))
    picked = []
    while len(picked) < capacity:
        available = [k for k in short if k not in picked]
        best = max(available, key=lambda k: len(probe[k] & uncovered))
        if not (probe[best] & uncovered):
            picked.extend(available[:capacity-len(picked)])
            break
        picked.append(best)
        uncovered -= probe[best]
    return {"bank": n, "all_hits": len(all_hits), "useful_lemmas": sum(bool(h) for h in test.values()),
            "capacity": capacity, "uniform_expected": round(random_mean, 2), "short": size(short[:capacity]),
            "probe_then_short": size(picked), "probe_covered": nprobe-len(uncovered),
            "timeouts": sum(r["timeouts"] for r in records.values())}


def run(job):
    source, donor, holdout, dest, config, seeds, limit, verifier, requested = job
    dest.mkdir(parents=True)
    modes = config["modes"]
    candidates = defaultdict(dict)
    used = set()
    db = TokenDatabase.from_file(source)
    source_hash = sha256(" ".join(db.source_tokens).encode()).hexdigest()
    g = JoinGenerator(db)
    for mode in modes:
        for seed in config["seeds"]:
            path = donor/mode/str(seed)
            if read(path/"run.json")["source_hash"] != source_hash:
                raise ValueError("donors have a different source")
            for row, rule in bank(path):
                key = row["problem"]
                used.add(key)
                if row["direct"] == "excluded":
                    candidates[mode].setdefault(key, (seed, row, rule))
    probe = goals(holdout, limit, used, modes, seeds[0], source_hash)
    test = goals(holdout, limit, used, modes, seeds[1], source_hash)
    targets = probe+test
    capacity = min(requested, *(len(candidates[m]) for m in modes))
    result = {"probe": len(probe), "test": len(test), "strategies": {}}
    save(dest/"targets.json", [public_key(t) for t in targets])
    for mode in modes:
        records, fragments = {}, defaultdict(list)
        for key, (seed, row, rule) in candidates[mode].items():
            hits, timeouts = [], 0
            for i, target in enumerate(targets):
                try:
                    proof = attempt(g, rule, target)
                except SamplingFailure as e:
                    if str(e) != "search_budget":
                        raise
                    timeouts += 1
                    continue
                if proof is None:
                    continue
                hits.append(i)
                name = f"{rule.label}-reuse-{i}"
                fragments[seed].append(certificate(target, name, proof))
            records[key] = {"seed": seed, "id": rule.label, "hits": hits,
                            "timeouts": timeouts, "tokens": row["tokens"]}
        save(dest/(mode+".json"), records)
        report = evaluate(records, capacity, len(probe))
        report["certificates"] = sum(map(len, fragments.values()))
        report["checked"] = {}
        for seed, extra in fragments.items():
            folder = dest/mode/str(seed)
            folder.mkdir(parents=True)
            src = (donor/mode/str(seed)/"generated.mm").read_text(encoding="utf-8").rstrip()
            if not src.endswith("$}"):
                raise ValueError("donor scope not closed")
            file = folder/"reuse.mm"
            file.write_text(src[:-2]+"\n".join(extra)+"\n$}\n", encoding="utf-8", newline="\n")
            p = subprocess.run([str(verifier.resolve())], cwd=folder, capture_output=True,
                               input=b"read reuse.mm\nverify proof *\nexit\n", timeout=120)
            output = p.stdout+p.stderr
            (folder/"metamath.log").write_bytes(output)
            if p.returncode or b"?Error" in output or b"All proofs in the database were verified" not in output:
                raise ValueError(f"failed verification at {folder}")
            report["checked"][seed] = sha256(file.read_bytes()).hexdigest()
        result["strategies"][mode] = report
    save(dest/"reuse.json", result)
    return source.stem, result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("donor", type=Path)
    p.add_argument("holdout", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("sources", type=Path, nargs="+")
    p.add_argument("--metamath", type=Path, required=True)
    p.add_argument("--limit", type=int, default=80)
    p.add_argument("--capacity", type=int, default=32)
    args = p.parse_args()
    cfg, hold = (read(d/"manifest.json") for d in (args.donor, args.holdout))
    if (len(hold["seeds"]) != 2 or set(cfg["seeds"]) & set(hold["seeds"])
            or sorted(s.stem for s in args.sources) != sorted(cfg["sources"])
            or any(hold[k] != cfg[k] for k in ("sources", "head", "config", "modes", "verifier"))
            or sha256(args.metamath.read_bytes()).hexdigest() != cfg["verifier"]
            or min(args.limit, args.capacity) < 1):
        p.error("need independent probe/test seeds, same rules, settings and verifier, and positive limits")
    args.out.mkdir(parents=True, exist_ok=False)
    jobs = [(s, args.donor/s.stem, args.holdout/s.stem, args.out/s.stem, cfg, hold["seeds"],
             args.limit, args.metamath, args.capacity) for s in args.sources]
    with ProcessPoolExecutor(max_workers=min(6, len(jobs))) as pool:
        result = {}
        for name, report in pool.map(run, jobs):
            result[name] = report
            print(name, report["test"], [r["all_hits"] for r in report["strategies"].values()], flush=True)
    save(args.out/"reuse.json", result)


if __name__ == "__main__":
    main()
