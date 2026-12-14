"""Solve a fresh natural-number identity from infix input, with PA+ replay.

Examples of goals are "(x+y)^2=x^2+y^2+2*(x*y)", "x | x*y+x*z",
"even(x*y+y*x)" and "square(x*x+2*(x*y)+y*y)". Positive coefficients are
repeated addition. Constants as standalone terms and subtraction are outside
this search language. A failed search says nothing about falsity.
"""

import argparse
import ast
from pathlib import Path
import re
from string import ascii_lowercase

from v3.generic.study import save
from v3.generic.transfer import read
from v3.reuse.assets import checksum, write

from .algebra import combine, witness
from .audit import approved, audit
from .generate import public
from .hand import search
from .proof import goal
from .terms import LAWS, SYMBOLS, Question, advance, pretty

HERE = Path(__file__).parent
LIMIT = 95
PROFILES = {
    "standard": ("frozen.json", "model", "parts", "moving", 64),
    "long": ("extend_lock.json", "paired", "parts", "moving", 128),
    "square": ("root_lock.json", "paired", "valueWhole", "similarFactor", 96),
}


def positive(n):
    if (
        not isinstance(n, ast.Constant)
        or type(n.value) is not int
        or not 1 <= n.value <= 48
    ):
        raise ValueError("use an integer between 1 and 48 for a power or coefficient")
    return n.value


def parse_goal(text):
    """Read a small ASCII grammar. No user expression is ever evaluated."""
    if len(text) > 1024 or not re.fullmatch(r"[a-z0-9 +*^()=|]+", text):
        raise ValueError("expected lowercase variables and arithmetic operators")
    names = {}
    keep = set(re.findall("[a-z]", re.sub(r"^(square|even)", "", text.strip()))) <= set(
        SYMBOLS
    )

    def expr(t):
        if isinstance(t, ast.Name) and len(t.id) == 1 and t.id in ascii_lowercase:
            if t.id not in names:
                if len(names) >= len(SYMBOLS):
                    raise ValueError("too many variables")
                names[t.id] = t.id if keep else SYMBOLS[len(names)]
            return names[t.id]
        if not isinstance(t, ast.BinOp):
            raise ValueError("expected a variable or binary expression")
        if isinstance(t.op, ast.Pow):
            term = combine("*", [expr(t.left)] * positive(t.right))
        elif isinstance(t.op, ast.Mult) and isinstance(t.left, ast.Constant):
            term = combine("+", [expr(t.right)] * positive(t.left))
        elif isinstance(t.op, (ast.Mult, ast.Add)):
            term = (
                ("*" if isinstance(t.op, ast.Mult) else "+")
                + expr(t.left)
                + expr(t.right)
            )
        else:
            raise ValueError("unsupported operator")
        if len(term) > LIMIT:
            raise ValueError("expanded term exceeds 95 tokens")
        return term

    def part(s):
        try:
            tree = ast.parse(s.strip().replace("^", "**"), mode="eval")
        except (SyntaxError, RecursionError):
            raise ValueError("malformed expression") from None
        return expr(tree.body)

    s = text.strip()
    if s.count("=") == 1 and "|" not in s:
        a, b = s.split("=")
        q = Question("equal", part(a), part(b))
    elif s.count("|") == 1 and "=" not in s:
        a, b = s.split("|")
        divisor = part(a)
        q = Question("divides", part(b), divisor)
    elif m := re.fullmatch(r"(even|square) *\((.+)\)", s):
        q = Question(m[1], part(m[2]))
    else:
        raise ValueError("use lhs=rhs, divisor|term, even(term), or square(term)")
    return q, names


def trace(q, names, path):
    back = str.maketrans({v: k for k, v in names.items()})
    term = q.start
    rows = [dict(term=pretty(term).translate(back))]
    for a in path:
        term = advance(term, a)
        rows.append(
            dict(law=LAWS[a % 10], preorder=a // 10, term=pretty(term).translate(back))
        )
    if not q.done(term):
        raise ValueError("incomplete proof")
    return rows


def configuration(q, profile, budget):
    from .witnesses import flat

    if profile not in PROFILES:
        raise ValueError("unknown solver profile")
    manifest, role, neural, control, cap = PROFILES[profile]
    if budget is not None:
        if type(budget) is not int or not 1 <= budget <= 4096:
            raise ValueError("use a budget from 1 to 4096")
        cap = budget
    if profile == "long" and q.kind != "equal":
        raise ValueError("use the long profile only for equations")
    try:
        terms = witness(q)
        if profile == "square" and (
            q.kind != "square" or not flat(q) or not 1 <= len(terms) <= 3
        ):
            raise ValueError("use a distributed square with up to three root terms")
    except (ValueError, OverflowError) as e:
        raise ValueError(f"outside this polynomial search domain ({e})") from None
    lock = read(HERE / manifest)
    if profile != "standard":
        spec = lock["spec"]
        if (
            spec["policy_model"] != role
            or spec["panels"]["primary"]["policy"] != neural
        ):
            raise ValueError("profile does not match the locked experiment")
    return lock, role, neural, control, cap


def solve_one(q, method, control, budget, model):
    if q.done(q.start):
        return {
            "id": q.key(),
            "results": {
                k: dict(path=[], expanded=0, edges=0) for k in (method, control)
            },
        }, 0
    ranking = 0
    if method == "valueWhole":
        from .blocks import solve
        from .critic import value

        before = model.nodes
        choice = value([q], model)
        ranking = model.nodes - before
        (answer,) = solve([q], budget, model, selection=choice.__getitem__)
        row = {"id": q.key(), "results": {method: answer}}
    else:
        from .predict import solve as predict

        row = predict([q], [method], budget, model)[0]
    row["results"][control] = search(q, control, budget, LIMIT)
    return row, ranking


def run(root, text, name, budget, device, exe, wsl, profile="standard"):
    import torch
    from .network import load_policy
    from .predict import Inference

    if not re.fullmatch("[a-zA-Z0-9]{1,36}", name):
        raise ValueError("use a short alphanumeric run name")
    q, names = parse_goal(text)
    lock, role, method, control, budget = configuration(q, profile, budget)
    key = "demo_" + name
    folder = root / "runs" / key
    panel = root / "data" / (key + ".public.jsonl")
    manifest = root / "data" / (key + ".json")
    if folder.exists() or panel.exists() or manifest.exists():
        raise FileExistsError("choose a new run name")
    w = root / "models" / (lock["spec"]["weights"][role] + ".pt")
    if checksum(w) != lock["weights"][role]["sha256"]:
        raise ValueError(f"expected the sealed {profile} checkpoint")
    if checksum(exe) != lock["verifier"]:
        raise ValueError("use the verifier recorded for the PA+ library")
    if checksum(root / "library.mm") != lock["library"]:
        raise ValueError("use the sealed PA+ library")
    print("PA+", goal(q), flush=True)
    print("symbols", {x: "rw_" + y for x, y in names.items()}, flush=True)
    torch.set_num_threads(2)
    device = torch.device(device)
    model = Inference(load_policy(w, device), device)
    row, ranking = solve_one(q, method, control, budget, model)
    folder.mkdir(parents=True, exist_ok=False)
    panel.parent.mkdir(parents=True, exist_ok=True)
    write(panel, [public(q)])
    save(manifest, dict(n=1, split="illustrations", public=checksum(panel)))
    write(folder / "predictions.jsonl", [row])
    save(
        folder / "plan.json",
        dict(
            split=key,
            budget=budget,
            methods=[method, control],
            profile=profile,
            ranking_rows=ranking,
            limit=LIMIT,
            weights=checksum(w),
            public=checksum(panel),
            predictions=checksum(folder / "predictions.jsonl"),
            calls=model.calls,
            nodes=model.nodes,
        ),
    )
    audit(root, key, exe, wsl)
    (verified,) = approved(folder)
    out = dict(
        question=text,
        profile=profile,
        ranking_rows=ranking,
        network_rows=model.nodes,
        variables=names,
        assertion=str(goal(q)),
        budget=budget,
        results={},
    )
    for method, v in verified["results"].items():
        checked = dict(expanded=v["expanded"], edges=v["edges"], proof=v.get("proof"))
        if checked["proof"]:
            steps = trace(q, names, v["path"])
            checked["steps"] = steps
            print(method, "verified", len(steps) - 1, "rewrites", checked["proof"])
            for i, step in enumerate(steps):
                print(f"{i:3d}", step.get("law", "start"), step["term"])
        else:
            print(method, "unsolved at budget", budget)
        out["results"][method] = checked
    save(folder / "explanation.json", out)
    print(folder / "explanation.json", folder / "proofs.mm", flush=True)
    return out


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("name")
    p.add_argument("goal")
    p.add_argument("--metamath", required=True, type=Path)
    p.add_argument("--wsl", action="store_true")
    p.add_argument("--budget", type=int, help="override the profile expansion limit")
    p.add_argument("--profile", choices=PROFILES, default="standard")
    p.add_argument("--device", choices=("cpu", "cuda"), default="cuda")
    a = p.parse_args()
    try:
        run(a.root, a.goal, a.name, a.budget, a.device, a.metamath, a.wsl, a.profile)
    except (ValueError, FileExistsError, FileNotFoundError) as e:
        p.error(str(e))
