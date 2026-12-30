"""Independent token-stack checker for the small export dialect.

No AST, rule indices, Metamath reader or unification from the generator is
used. Accept a single constants statement and a sequence of disjoint scopes,
one assertion per scope, without includes, comments or compressed proofs.
Reject anything outside this restricted dialect.
"""

import re
from argparse import ArgumentParser
from itertools import combinations
from pathlib import Path

from .ledger import checksum, read, stop, write


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def replay(code, rules, local, variables, apart, claim):
    proof = []
    for label in code:
        if label in local:
            proof.append(local[label])
            continue
        check(label in rules, "unknown proof step " + label)
        hypotheses, required, assertion = rules[label]
        offset = len(proof) - len(hypotheses)
        check(offset >= 0, "not enough operands")
        args = proof[offset:]
        del proof[offset:]
        env = {}

        def apply(tokens):
            return tuple(x for t in tokens for x in env.get(t, (t,)))

        for (floating, pattern), actual in zip(hypotheses, args, strict=True):
            if floating:
                check(pattern[0] == actual[0], "wrong substitution type")
                env[pattern[1]] = actual[1:]
            else:
                check(apply(pattern) == actual, "hypothesis mismatch")
        for a, b in required:
            for x in variables.intersection(env[a]):
                for y in variables.intersection(env[b]):
                    check(x != y and (x, y) in apart, "violated distinctness")
        proof.append(apply(assertion))
    check(proof == [claim], "wrong result or extra operands")


def verify(tokens):
    i = 0

    def token():
        nonlocal i
        check(i < len(tokens), "unexpected end")
        i += 1
        return tokens[i - 1]

    def expr(end="$."):
        nonlocal i
        j = i
        while token() != end:
            pass
        return tuple(tokens[j : i - 1])

    check(token() == "$c", "constants expected")
    constant_list = expr()
    constants = set(constant_list)
    check(
        len(constants) == len(constant_list) > 0 and not any("$" in s for s in constants),
        "bad constants",
    )
    names = set()
    rules = {}
    proofs = 0
    while i < len(tokens):
        check(token() == "${", "expected local scope")
        local = {}
        variables = set()
        types = set()
        apart = set()
        required = set()
        hypothesis = []
        while True:
            label = token()
            if label == "$v":
                values = expr()
                check(
                    len(set(values)) == len(values) > 0
                    and not (variables | constants).intersection(values)
                    and all("$" not in x for x in values),
                    "invalid declaration",
                )
                variables.update(values)
                continue
            if label == "$d":
                values = expr()
                check(len(set(values)) == len(values) >= 2 and set(values) <= variables, "bad $d")
                for a, b in combinations(values, 2):
                    apart.add((a, b))
                    apart.add((b, a))
                continue
            check(label not in names and re.fullmatch(r"[A-Za-z0-9_.-]+", label), "invalid label")
            names.add(label)
            op = token()
            check(op in {"$a", "$p", "$e", "$f"}, "unsupported statement")
            formula = expr("$=" if op == "$p" else "$.")
            check(formula and formula[0] in constants, "invalid formula")
            if op == "$f":
                check(len(formula) == 2 and formula[1] in variables - types, "bad floating hypothesis")
                types.add(formula[1])
            else:
                check(set(formula) <= constants | types, "undeclared or untyped")
                required.update(variables.intersection(formula))
            if op in {"$e", "$f"}:
                local[label] = formula
                hypothesis.append((op == "$f", formula))
                continue
            if op == "$p":
                replay(expr(), rules, local, variables, apart, formula)
                proofs += 1
            rules[label] = (
                tuple((f, x) for f, x in hypothesis if not f or x[1] in required),
                tuple((x, y) for x, y in apart if x < y and x in required and y in required),
                formula,
            )
            check(token() == "$}", "expected end of block")
            break
    return dict(axioms=len(rules) - proofs, proofs=proofs)


def check_file(file, receipt):
    digest = checksum(file)
    check(digest == receipt["sha"], "changed file")
    counts = verify(file.read_text("utf-8").split())
    check(
        counts["proofs"] == receipt["proofs"] and counts["axioms"] == receipt["axioms"],
        "different counts",
    )
    return counts


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("out", type=Path)
    p.add_argument("dirs", nargs="+", type=Path)
    a = p.parse_args()
    notes = []
    for root in a.dirs:
        for f in sorted(root.rglob("*.verified.json")):
            stop()
            file = f.with_suffix("").with_suffix(".mm")
            status = read(f)
            notes.append(dict(file=file.as_posix(), sha=status["sha"], **check_file(file, status)))
    check(len(notes) > 0, "no verification records")
    write(a.out, dict(files=notes))
    print(len(notes), "files", sum(n["proofs"] for n in notes), "proofs")
