"""Collect certified one-step induction outcomes for a fixed two-variable development study."""

import argparse
import hashlib
import json
from dataclasses import asdict, dataclass, replace
from pathlib import Path
from time import perf_counter

from metamath_generator.model import Node, Theorem
from metamath_generator.parser import parse
from pa_prover_v21.atp import sha256, verify_bundle
from pa_prover_v21.kernel import N, eq
from pa_prover_v21.library import source_digest
from pa_prover_v21.search import Classical, SearchConfig, candidates
from pa_prover_v21.solver import BudgetExpired, Reconstructor
from pa_prover_v21.strategy import Session


SOURCE = Path(__file__).resolve().parents[2] / "formal/peano-pa-plus.mm"
VARIABLES = ("x0", "x1")
TRAIN_FAMILIES = ("successor_add", "associate_add", "zero_product")
SEED = 20261211


@dataclass(frozen=True)
class Case:
    id: str
    family: str
    parameter: str
    split: str
    goal: Node

    def record(self):
        return {"id": self.id, "family": self.family, "parameter": self.parameter,
                "split": self.split, "goal": str(self.goal)}


def cases(seed=SEED):
    """Fix families, side orientations and variable-name mirrors before any proof search."""
    result = []
    zero = N("0")
    one = N("S", zero)
    for mirror, names in enumerate((VARIABLES, VARIABLES[::-1])):
        a, n = map(N, names)
        for parameter, p in (("plain", a), ("succ", N("S", a)), ("double", N("+", a, a))):
            pn = N("+", p, n)
            pairs = {
                "successor_add": (N("+", N("S", p), n), N("S", pn)),
                "associate_add": (N("+", N("+", p, a), n), N("+", p, N("+", a, n))),
                "zero_product": (N("+", p, N("*", zero, n)), p),
                "unit_product": (N("+", p, N("*", one, n)), pn),
                "left_zero": (N("+", p, N("+", zero, n)), pn),
                "commute": (pn, N("+", n, p)),
                "addition_step": (N("+", p, N("S", n)), N("S", pn)),
            }
            for family, (left, right) in pairs.items():
                group = f"{family}_{parameter}"
                if hashlib.sha256(f"{seed}/{group}".encode()).digest()[0] % 2:
                    left, right = right, left
                split = "train" if family in TRAIN_FAMILIES else "test"
                result.append(Case(f"{group}_{mirror}", family, parameter, split, eq(left, right)))
    return result


def stress_cases():
    """Post-hoc paired check: append a neutral term containing the nuisance variable."""
    result = []
    for case in cases():
        if case.family not in {"unit_product", "left_zero"}:
            continue
        mirror = int(case.id.rsplit("_", 1)[1])
        parameter = N(VARIABLES[mirror])
        left, right = case.goal.args
        changed = eq(left, N("+", right, N("*", parameter, N("0"))))
        result.append(Case("suffix_" + case.id, case.family, case.parameter, "stress", changed))
    return result


def write_json(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def normalize_equality(session, config, deadline):
    """Rewrite the root equality and keep a PA proof of each side's normalization."""
    initial = session.initial
    task = initial.tasks[0]
    if task.goal.op != "=":
        raise ValueError("root normalization expects an equality")
    solver = Reconstructor(session.b, min(deadline, perf_counter() + config.closure_seconds),
                           max_nodes=config.max_nodes)
    left, right = (solver.normalize(side, task.facts) for side in task.goal.args)
    goal = eq(left.formula.args[1], right.formula.args[1])
    if goal == task.goal:
        return initial, None
    return replace(initial, tasks=(replace(task, goal=goal),)), (left, right)


def finish(session, state, target, directory, verifier, started, deadline, bridges):
    """Only a complete proof of the original target, checked before the deadline, earns credit."""
    if not state.solved:
        status = "deadline" if perf_counter() >= deadline else "open"
        return {"status": status, "open_goals": len(state.frontier)}
    directory.mkdir(parents=True, exist_ok=True)
    fragment = directory / "fragment.mm"
    proof = state.proofs[0]
    if bridges is not None:
        left, right = bridges
        proof = session.b.trans(left, session.b.trans(proof, session.b.sym(right)))
    session.b.export(proof, target, fragment)
    left = deadline - perf_counter()
    if left <= 0:
        return {"status": "deadline"}
    check = verify_bundle(fragment, SOURCE, verifier, left)
    ended = perf_counter()
    if check["status"] == "passed":
        status = "certified" if ended <= deadline else "deadline"
    elif check["status"] == "timeout":
        status = "deadline"
    else:
        status = "verification_error"
    return {"status": status, "verification": check["status"], "fragment_sha256": sha256(fragment),
            "elapsed_seconds": round(ended - started, 4)}


def observe(case, database, cfg, verifier, output, normalize_root=False):
    target = Theorem("study_" + case.id, [], N("|-", case.goal),
                     variable_types={name: "var" for name in VARIABLES})
    row = {**case.record(), "branches": {}}
    start = perf_counter()
    session = Session(database, target)
    root_dir = output / case.id / "direct"
    backend = Classical(session, cfg, start + cfg.seconds, root_dir)
    initial, bridges = session.initial, None
    try:
        if normalize_root:
            initial, bridges = normalize_equality(session, cfg, backend.deadline)
            row["normalized_goal"] = str(initial.tasks[0].goal)
        root = backend.close(initial)
    except BudgetExpired:
        return {**row, "root": {"status": "deadline"}}
    row["root"] = finish(session, root, target, root_dir, verifier, start, start + cfg.seconds, bridges)
    if row["root"]["status"] != "open":
        return row
    # Use the existing action grammar. Both parameter choices start from the same closed root.
    actions = [a for a in candidates(session, root, cfg.max_candidates)
               if a.kind == "INDUCT" and not a.generalize]
    if [a.variable for a in actions] != list(VARIABLES):
        raise ValueError(f"unexpected induction candidates for {case.id}")
    root_cost = perf_counter() - start
    for action in actions:
        branch_start = perf_counter() - root_cost
        deadline = branch_start + cfg.seconds
        directory = output / case.id / action.variable
        child = session.fork()
        backend = Classical(child, cfg, deadline, directory)
        try:
            state = backend.close(child.apply(root, action))
            outcome = finish(child, state, target, directory, verifier, branch_start, deadline, bridges)
        except BudgetExpired:
            outcome = {"status": "deadline"}
        row["branches"][action.variable] = outcome
    return row


def summarize(rows, choices):
    tally = {method: 0 for method in choices}
    families = {}
    direct = oracle = first_loses = 0
    uniform = 0.
    for row in rows:
        family = families.setdefault(row["family"], dict.fromkeys(("cases", "direct", "any", *choices), 0))
        family["cases"] += 1
        solved = row["root"]["status"] == "certified"
        winners = {v for v, result in row["branches"].items() if result["status"] == "certified"}
        direct += int(solved)
        oracle += int(solved or bool(winners))
        first_loses += int(bool(winners) and VARIABLES[0] not in winners)
        uniform += 1. if solved else len(winners) / len(VARIABLES)
        family["direct"] += int(solved)
        family["any"] += int(solved or bool(winners))
        for method, picks in choices.items():
            hit = int(solved or picks[row["id"]] in winners)
            tally[method] += hit
            family[method] += hit
    return {"cases": len(rows), "direct": direct, "any_branch_or_direct": oracle,
            "only_nonfirst_can_close": first_loses, "uniform_expected": uniform,
            "top_one_or_direct": tally, "by_family": families}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("train", "test", "stress"))
    parser.add_argument("out", type=Path, help="a new directory for the manifest, labels and certificates")
    parser.add_argument("--metamath", type=Path, required=True)
    parser.add_argument("--predictions", type=Path, help="frozen choices from ranking.py for the test split")
    parser.add_argument("--normalize-root", action="store_true", help="normalize the equality before induction and certify the original goal")
    args = parser.parse_args()
    if not args.metamath.is_file():
        parser.error("--metamath must name an installed verifier executable")
    if (args.predictions is not None) != (args.split != "train"):
        parser.error("supply --predictions for the test and stress splits only")
    cfg = SearchConfig(seconds=20, closure_seconds=3, max_nodes=600)
    plan = stress_cases() if args.split == "stress" else [c for c in cases() if c.split == args.split]
    expected = [c.record() for c in plan]
    choices = {}
    source = source_digest(SOURCE)
    verifier_hash = sha256(args.metamath)
    if args.predictions:
        prediction = json.loads(args.predictions.read_text(encoding="utf-8"))
        if (prediction["cases"] != expected or prediction["source"] != source
                or prediction["verification_executable"] != verifier_hash or prediction["config"] != asdict(cfg)):
            parser.error("predictions target a different study configuration or formal environment")
        choices = prediction["choices"]
        if not choices or any(set(p) != {c.id for c in plan} or not set(p.values()) <= set(VARIABLES)
                              for p in choices.values()):
            parser.error("incomplete or illegal frozen choices")
    args.out.mkdir(parents=True, exist_ok=False)
    manifest = {"seed": SEED, "source": source, "verification_executable": verifier_hash,
                "config": asdict(cfg), "cases": expected, "normalize_root": args.normalize_root}
    if args.predictions:
        manifest["predictions_sha256"] = sha256(args.predictions)
    write_json(args.out / "manifest.json", manifest)
    db = parse(SOURCE)
    rows = []
    with (args.out / "observations.jsonl").open("w", encoding="utf-8") as stream:
        for case in plan:
            row = observe(case, db, cfg, args.metamath, args.out, args.normalize_root)
            stream.write(json.dumps(row) + "\n")
            stream.flush()
            rows.append(row)
            print(case.id, row["root"]["status"], {k: v["status"] for k, v in row["branches"].items()}, flush=True)
    write_json(args.out / "summary.json", summarize(rows, choices))


if __name__ == "__main__":
    main()
