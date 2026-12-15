"""Check an exact final assertion and its external verification record.

Only the closed, compressed format emitted by this directory is admitted.
The official executable is still required for independent proof checking.
"""

from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import re


def check_claim(data, label, target, public, constraints):
    if not re.fullmatch(r"o31_[a-zA-Z0-9_]+", label):
        raise ValueError("bad claim label")
    text = data.decode("ascii").replace("\r\n", "\n")
    prefix = "$[ peano-pa-plus.mm $]\n"
    if not text.startswith(prefix):
        raise ValueError("unexpected source")
    text = text[len(prefix) :]
    if any(s in text for s in ("$a", "$e", "$[", "$(", "?", "$c")):
        raise ValueError("extra assumptions, axioms or includes")
    block = re.compile(
        r"\$\{\n((?:\$(?:v|d) [^\n]*\$\.\n|[^\n$]+ \$f [^\n]+\$\.\n)*)"
        r"\$\{\n(o31_\w+) \$p \|- ([^\n$]+) \$= \( [^$]*?\)[A-Z\s]+\$\.\n\$\}\n\$\}\n"
    )
    end = 0
    last = None
    for m in block.finditer(text):
        if m.start() != end:
            raise ValueError("unexpected proof layout")
        end = m.end()
        last = m
    if last is None or end != len(text) or last[2] != label or last[3] != str(target):
        raise ValueError("wrong final assertion")
    dv = set()
    for statement in last[1].splitlines():
        if statement.startswith("$d "):
            names = statement.split()[1:-1]
            dv.update(combinations(sorted(set(names) & set(public)), 2))
    if dv != {tuple(sorted(pair)) for pair in constraints}:
        raise ValueError("different public distinct-variable conditions")
    return sha256(data).hexdigest()


def audited(folder, label, goal, public, constraints):
    folder = Path(folder)
    data = (folder / "proofs.mm").read_bytes()
    digest = check_claim(data, label, goal, public, constraints)
    verification = json.loads(
        (folder / "proofs.verified.json").read_text(encoding="utf-8")
    )
    if (
        verification["verification"] != "passed"
        or verification["last_label"] != label
        or verification["last_statement"] != str(goal)
        or verification["hashes"]["proofs.mm"] != digest
        or verification["count"] != data.count(b"$p")
    ):
        raise ValueError("verification record does not match")
    log = (folder / "proofs.log").read_bytes()
    if (
        sha256(log).hexdigest() != verification["log"]
        or b"All proofs in the database were verified" not in log
    ):
        raise ValueError("missing success record")
    return verification
