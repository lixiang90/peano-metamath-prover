"""Reproducible forward sampling and a theory-agnostic proof-cut audit."""

import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict
from hashlib import sha256
import json
from pathlib import Path
import subprocess
from time import perf_counter

from metamath_generator.generic import GenericConfig, GenericGenerator
from metamath_generator.token_mm import TokenDatabase
from .joins import JoinGenerator
from .trace import Direct, hidden_bindings, profile, public_key, trace


MODES = ("original", "pair", "joint", "compare")


def save(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False)+"\n", encoding="utf-8")


def select_cut(g, item, parents, direct):
    """A direct $e producer with a complete subproof in the current proof's scope."""
    a = item.assertion
    premises = [h.expression for h in a.essential]
    for p in parents:
        if (not isinstance(p.tree, tuple) or not p.tree[1] or p.expr in [a.expression, *premises]
                or (set(p.expr) & g.variables) - set(a.variable_types)):
            continue
        if direct.check(p.expr, premises) == "excluded":
            return p
    return None


def emit_cut(g, item, part):
    a = item.assertion
    label = a.label+"-cut"
    renamed = {h.label: f"{label}-h{i}" for i, h in enumerate(a.essential)}
    lines = ["${"]
    lines.extend(f"$d {x} {y} $." for x, y in sorted(item.proof_disjoints))
    lines.extend(f"{renamed[h.label]} $e {' '.join(h.expression)} $." for h in a.essential)
    proof = [renamed.get(p, p) for p in item.proof[part.start:part.end]]
    lines += [f"{label} $p {' '.join(part.expr)} $= {' '.join(proof)} $.", "$}"]
    return "\n".join(lines)


def inspect(g, head, folder, *, refine_cut=None):
    templates, rows, fragments, examples = {}, [], [], []
    direct = Direct(g.database, head)
    for item in g.generated:
        a = item.assertion
        tree, parts, bindings = trace(g, a, item.proof, templates)
        templates[a.label] = tree
        if a.expression[0] != head:
            continue
        hypotheses = [h.expression for h in a.essential]
        result = direct.check(a.expression, hypotheses)
        features = profile(tree)
        part = None
        if result == "excluded" and features["depth"] >= 3:
            part = select_cut(g, item, parts, direct)
        if refine_cut is not None and features["depth"] >= 3:
            part = refine_cut(item, parts, part)
        hidden = hidden_bindings(a, g.assertions[item.rule], bindings)
        construct = any(not ((set(bindings[v]) & g.variables) - set(a.variable_types)) for v in hidden)
        row = {**features, "id": a.label, "problem": public_key(a), "direct": result,
               "premises": len(hypotheses), "cut": part is not None, "hidden": construct,
               "multi": item.matched_premises >= 2, "reuse": item.rule in templates,
               "tokens": len(a.expression)+sum(map(len, hypotheses))}
        rows.append(row)
        if part is None:
            continue
        fragments.append(emit_cut(g, item, part))
        examples.append({"observation": {"goal": a.expression, "premises": hypotheses,
                                         "variable_types": a.variable_types, "disjoints": sorted(a.disjoints)},
                         "target": {"op": "HAVE", "formula": part.expr},
                         "metadata": {"id": a.label, "certificate": a.label+"-cut",
                                      "shape": row["shape"], "rule": item.rule, "problem": row["problem"]}})
    for name, records in (("audit", rows), ("cuts", examples)):
        with (folder/(name+".jsonl")).open("w", encoding="utf-8", newline="\n") as f:
            for r in records:
                f.write(json.dumps(r, separators=(",", ":"))+"\n")
    return rows, fragments


def check(folder, g, head, fragments, verifier):
    paths = g.export(folder, typecode=head)
    file = paths["metamath"]
    original = file.read_text(encoding="utf-8").rstrip()
    if not original.endswith("$}"):
        raise ValueError("unexpected exporter scope")
    file.write_text(original[:-2]+"\n".join(fragments)+"\n$}\n", encoding="utf-8", newline="\n")
    replay = TokenDatabase.from_file(file)
    if replay.verified_proofs != len(g.generated)+len(fragments)+g.database.verified_proofs:
        raise ValueError("proof count mismatch")
    status = "internal"
    if verifier:
        p = subprocess.run([str(verifier.resolve())], cwd=folder,
                           input=b"read generated.mm\nverify proof *\nexit\n", capture_output=True, timeout=120)
        output = p.stdout + p.stderr
        (folder/"metamath.log").write_bytes(output)
        if p.returncode or b"?Error" in output or (b"All proofs in the database were verified" not in output
                            and (len(g.generated) or g.database.verified_proofs)):
            raise ValueError(f"Metamath failed in {folder}")
        status = "official" if replay.verified_proofs else "empty"
    return {"verification": status, "sha256": sha256(file.read_bytes()).hexdigest()}


def run(job):
    source, folder, mode, cfg, steps, head, verifier = job
    db = TokenDatabase.from_file(source)
    start = perf_counter()
    if mode == "original":
        g = GenericGenerator(db, cfg)
    else:
        g = JoinGenerator(db, cfg, cover=mode in {"compare", "focus"}, joint=mode not in {"rigid", "pair"},
                          rigid=mode == "rigid", focus=mode == "focus")
    g.generate(steps)
    elapsed = perf_counter()-start
    folder.mkdir(parents=True)
    rows, fragments = inspect(g, head, folder)
    measured = perf_counter()-start
    verified = check(folder, g, head, fragments, verifier)
    info = {"source": source.name, "source_hash": sha256(" ".join(db.source_tokens).encode()).hexdigest(),
            "rules": len(db.assertions), "seed": cfg.seed, "mode": mode, "steps": steps,
            "all_generated": len(g.generated), "generation_s": round(elapsed, 4),
            "with_audit_s": round(measured, 4), "stats": dict(g.stats), **verified}
    save(folder/"run.json", info)
    return len(rows), len(fragments), info


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("sources", type=Path, nargs="+")
    parser.add_argument("--metamath", type=Path)
    parser.add_argument("--head", default="|-", help="filter for measurement only")
    parser.add_argument("--steps", type=int, default=500)
    parser.add_argument("--seeds", type=int, nargs="+", default=[101, 211, 307, 401, 503])
    parser.add_argument("--modes", nargs="+", choices=(*MODES, "rigid", "focus"), default=MODES)
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()
    if args.steps <= 0 or args.workers <= 0:
        parser.error("positive steps and workers required")
    for names in ([s.stem for s in args.sources], args.seeds, args.modes):
        if len(set(names)) != len(names):
            parser.error("duplicate database stem, seed or mode")
    args.out.mkdir(parents=True, exist_ok=False)
    jobs = [(s, args.out/s.stem/mode/str(seed), mode, GenericConfig(seed=seed), args.steps,
             args.head, args.metamath) for seed in args.seeds for s in args.sources for mode in args.modes]
    save(args.out/"manifest.json", {"head": args.head, "steps": args.steps, "seeds": args.seeds,
         "sources": [s.stem for s in args.sources], "modes": args.modes, "workers": args.workers,
         "verifier": sha256(args.metamath.read_bytes()).hexdigest() if args.metamath else None,
         "config": {k: v for k, v in asdict(GenericConfig()).items() if k != "seed"}})
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        for i, (n, c, report) in enumerate(pool.map(run, jobs), 1):
            print(i, "/", len(jobs), report["source"], report["mode"], n, c, flush=True)


if __name__ == "__main__":
    main()
