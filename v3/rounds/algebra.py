"""Compose eight higher-level PA+ rules, then replay raw token generation with and without them."""

import argparse
from collections import Counter
from pathlib import Path
from shutil import copyfileobj
import subprocess

from metamath_generator.generic import GenericConfig
from metamath_generator.parser import parse
from metamath_generator.token_mm import TokenDatabase, TokenHypothesis, make_assertion
from pa_prover_v21.kernel import N, eq
from pa_prover_v21.library import source_digest
from v3.boundary.equations import instantiate
from v3.depth.certificates import Certificates, declarations
from v3.depth.divisibility import div, theorem
from v3.depth.panel import add, mul
from v3.depth.search import Step
from v3.generic.joins import JoinGenerator
from v3.generic.study import inspect, save
from v3.generic.transfer import read
from v3.reuse.assets import MARK, SOURCE, checksum
from v3.synthesis.rules import schemas

ARITHMETIC = {"+", "*", "0", "S", "even", "square", "divides", "arithterm", "natdiff", "inteq"}


def extend(db):
    catalog = schemas(db)
    types = dict.fromkeys(("ra", "rb", "rc", "rd", "re"), "term")
    a, b, c, d, e = map(N, types)
    cert = Certificates(db, types)
    cert.rules.update(catalog)
    cert.rules["refl"] = db.logical_assertions["eq-refl"]
    added = {}

    def hyp(i, expr):
        return Step(expr, "hyp", (i,))

    def apply(rule, args, *parents):
        schema = cert.rules[rule]
        env = dict(zip(sorted(schema.variable_types), args, strict=True))
        return Step(instantiate(schema.conclusion.args[0], env), rule, args, parents)

    def register(name, proof):
        facts = {}

        def visit(p):
            if p.rule == "hyp":
                if facts.setdefault(p.args[0], p.goal) != p.goal:
                    raise ValueError("inconsistent hypothesis")
            for parent in p.parents:
                visit(parent)

        visit(proof)
        public = [facts[i] for i in range(len(facts))]
        used = {v.op for f in [*public, proof.goal] for v in f.walk()}
        target = theorem("round_" + name, public, proof.goal, {v: t for v, t in types.items() if v in used})
        key = cert.submit(target, proof)
        cert.fragments[key] = cert.fragments[key].replace(f"depth_{target.name}_{key}", target.name)
        cert.rules[name] = added[name] = target

    def refl(x):
        return apply("refl", (x,))

    # From a | b, infer a | b*c, and then closure under linear combinations.
    divides_product = apply("multiple", (b, mul(b, c), c), refl(mul(b, c)))
    register("product", apply("trans", (a, b, mul(b, c)), hyp(0, div(a, b)), divides_product))
    product = apply("product", (a, c, d), hyp(1, div(a, c)))
    register("linear", apply("sum", (a, b, mul(c, d)), hyp(0, div(a, b)), product))
    diff = apply("open_natdiff", (a, b, c), hyp(0, N("natdiff", a, b, c)))
    total = apply("sum", (d, b, c), hyp(1, div(d, b)), hyp(2, div(d, c)))
    register(
        "diff_div", apply("replace_value", (d, add(b, c), a), total, apply("flip", (a, add(b, c)), diff))
    )
    progress = apply("open_arithterm", (a, b, c, d), hyp(0, N("arithterm", a, b, c, d)))
    linear = apply("linear", (e, a, b, c), hyp(1, div(e, a)), hyp(2, div(e, b)))
    register(
        "progress_div",
        apply(
            "replace_value",
            (e, add(a, mul(b, c)), d),
            linear,
            apply("flip", (d, add(a, mul(b, c))), progress),
        ),
    )
    second = apply("open_natdiff", (b, d, e), hyp(1, N("natdiff", b, d, e)))
    change = apply("add_eq", (b, add(d, e), c, c), second, refl(c))
    joined = apply("chain", (a, add(b, c), add(add(d, e), c)), diff, change)
    normalized = apply(
        "chain", (a, add(add(d, e), c), add(d, add(e, c))), joined, apply("add_assoc", (d, e, c))
    )
    register("diff_chain", apply("fold_natdiff", (a, d, add(e, c)), normalized))
    equal = apply("add_eq", (b, b, c, b), refl(b), hyp(1, eq(c, b)))
    register("diff_double", apply("double", (b, a), apply("chain", (a, add(b, c), add(b, b)), diff, equal)))
    u = mul(b, c)
    change = apply("add_eq", (a, u, u, u), hyp(1, eq(a, u)), refl(u))
    register(
        "progress_double",
        apply("double", (u, d), apply("chain", (d, add(a, u), add(u, u)), progress, change)),
    )
    pair = apply("open_inteq", (a, b, c, d), hyp(0, N("inteq", a, b, c, d)))
    left = apply("add_assoc", (e, a, d))
    shift = apply("add_eq", (e, e, add(a, d), add(c, b)), refl(e), pair)
    right = apply("flip", (add(add(e, c), b), add(e, add(c, b))), apply("add_assoc", (e, c, b)))
    link = apply("chain", (left.goal.args[0], left.goal.args[1], shift.goal.args[1]), left, shift)
    register(
        "pair_shift",
        apply(
            "fold_inteq",
            (add(e, a), b, add(e, c), d),
            apply("chain", (link.goal.args[0], link.goal.args[1], right.goal.args[1]), link, right),
        ),
    )
    block = "${\n" + declarations(types) + "".join(cert.fragments.values()) + "$}\n"
    return catalog, added, block


def expose(source, rules):
    # Interfaces only. Every application will be verified against the real
    # ordered $p proofs, with no extra $a in the exported database.
    for rule in rules:
        h = [TokenHypothesis("f_" + v, "$f", ("term", v)) for v in sorted(rule.variable_types)]
        h.extend(
            TokenHypothesis("h" + str(i), "$e", tuple(str(p.expr).split()))
            for i, p in enumerate(rule.hypotheses)
        )
        if rule.name in source.assertions or rule.d_constraints:
            raise ValueError("unsupported arithmetic interface")
        source.assertions[rule.name] = make_assertion(
            rule.name, "$p", tuple(str(rule.conclusion).split()), h, set(rule.variable_types), ()
        )


def build(folder, dest, exe, attempts=600):
    manifest = read(folder / "library.json")
    original, added, body = extend(parse(SOURCE))
    if (
        manifest["verification"] != "passed"
        or manifest["source"] != source_digest(SOURCE)
        or manifest["sha256"] != checksum(folder / "rules.mm")
        or manifest["rules"] != list(original)
    ):
        raise ValueError("invalid arithmetic library")
    dest.mkdir(parents=True, exist_ok=False)
    (dest / "extension.mm").write_text(body, encoding="utf8", newline="\n")
    names = {r.name for r in added.values()}
    table = {}
    with (dest / "proofs.mm").open("wb") as out, (folder / "rules.mm").open("rb") as prefix:
        out.write(f"$[ {SOURCE.name} $]\n".encode())
        copyfileobj(prefix, out)
        out.write(body.encode())
        for mode, rules in (("source", {}), ("old", original), ("new", original | added)):
            stats, used = Counter(), Counter()
            for seed in (5189, 5197, 5209):
                db = TokenDatabase.from_file(SOURCE)
                expose(db, rules.values())
                sampler = JoinGenerator(db, GenericConfig(seed=seed))
                sampler.generate(attempts)
                directory = dest / mode / str(seed)
                paths = sampler.export(directory, "|-")
                rows, cuts = inspect(sampler, "|-", directory)
                tail = paths["metamath"].read_text(encoding="utf8").split(MARK)[1].rstrip()
                if not tail.endswith("$}"):
                    raise ValueError("unclosed batch")
                tail = tail[:-2] + "\n".join(cuts) + "\n$}\n"
                # The files are fragments of the one checked, shared proof database.
                paths["metamath"].write_text(tail, encoding="utf8", newline="\n")
                out.write(tail.replace("ug-", f"test{mode}{seed}-").encode())
                for row in rows:
                    stats["judgments"] += 1
                    stats["cuts"] += row["cut"]
                    stats["new_rule_in_proof"] += bool(names.intersection(row["rules"]))
                    stats["cuts_using_new"] += row["cut"] and bool(names.intersection(row["rules"]))
                    stats["arithmetic_cut"] += row["cut"] and any(
                        t in ARITHMETIC for t in sampler.assertions[row["id"]].expression
                    )
                    used.update(names.intersection(row["rules"]))
            table[mode] = {"attempts": attempts * 3, **stats, "usage": dict(sorted(used.items()))}
            print(mode, table[mode], flush=True)
    path = dest / "proofs.mm"
    script = f'set scroll continuous\nread "{path.resolve().as_posix()}"\nverify proof *\nexit\n'
    result = subprocess.run(
        [str(exe.resolve())],
        cwd=SOURCE.resolve().parent,
        input=script.encode(),
        capture_output=True,
        timeout=240,
    )
    log = result.stdout + result.stderr
    (dest / "official.log").write_bytes(log)
    if result.returncode or b"All proofs in the database were verified" not in log or b"?Error" in log:
        raise ValueError("official arithmetic verification failed")
    save(
        dest / "results.json",
        {
            "before": len(original),
            "after": len(original) + len(added),
            "source": manifest["source"],
            "old": manifest["sha256"],
            "extension": checksum(dest / "extension.mm"),
            "certificate": checksum(path),
            "verification": "passed",
            "verifier": checksum(exe),
            "batches": table,
        },
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("rules", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("--metamath", type=Path, required=True)
    args = p.parse_args()
    build(args.rules, args.out, args.metamath)
