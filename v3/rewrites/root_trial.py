"""Train three matched specialists, select on development, and seal all arms.

Run from the repository root. The regular trial driver handles the original
controls. The block driver handles only the additional layout methods. All
use the same audit and score code.
"""

import argparse
from pathlib import Path
import subprocess
import sys

from v3.generic.study import save
from v3.generic.transfer import read
from v3.reuse.assets import checksum
from v3.scale.trial import fingerprint, freeze, jobs, load_lock, validate_plan
from .audit import approved
from .generate import load, question

HERE = Path(__file__).parent
CANDIDATES = {
    "parent": ("selfTree", None),
    "raw": ("factorWalk", "productWalk"),
    "self": ("factorSelf", "productSelf"),
    "paired": ("factorPaired", "productPaired"),
}
METHODS = ["borrowLocal", "borrow", "value", "valueWhole"]
CONTROL = {
    "hand6": ["layout", "borrowLayout", "valueLayout"],
    "hand7": [
        "symbolic",
        "borrowSymbolic",
        "valueSymbolic",
        "mirror",
        "borrowMirror",
        "valueMirror",
    ],
}
BUDGET = 96
BATCH = 128
PARAMS = dict(batch=512, seed=71278, warmup=400, lr=0.00018, updates=8000)
FILES = "blocks critic projection products roots root_trial imitate train pack recover".split()


def call(module, *args):
    command = [sys.executable, "-u", "-m", "v3.rewrites." + module, *map(str, args)]
    print(" ".join(command), flush=True)
    subprocess.run(command, check=True)


def train(root, role):
    model, pack = CANDIDATES[role]
    if pack and not (root / "models" / model / "results.json").exists():
        options = [item for k, v in PARAMS.items() for item in ("--" + k, v)]
        call(
            "train",
            root,
            pack,
            model,
            "--initial",
            root / "models/selfTree/last.pt",
            "--children",
            "--mix",
            "--keep",
            4000,
            *options,
        )


def dev(root, role):
    model, _ = CANDIDATES[role]
    run = "rootDev_" + role
    if not (root / "runs" / run / "plan.json").exists():
        call(
            "blocks",
            root,
            "limitDev",
            run,
            "--weights",
            root / "models" / model / "last.pt",
            "--methods",
            *METHODS,
            "--budget",
            BUDGET,
            "--batch",
            BATCH,
        )


def development(root):
    data = read(root / "data/limitDev.json")
    original = read(root / "models/selfTree/results.json")
    if data != read(HERE / "root_data.json")["limitDev"] or data["split"] != "dev":
        raise ValueError("different dev panel")
    qs = list(map(question, load(root / "data", "limitDev", visible=True)))
    details = {}
    for role, (model, pack) in CANDIDATES.items():
        training = read(root / "models" / model / "results.json")
        digest = checksum(root / "models" / model / "last.pt")
        if (
            digest != training["weights"]["last"]
            or training["config"] != original["config"]
        ):
            raise ValueError("wrong architecture or weights")
        if pack and (
            any(training[k] != v for k, v in PARAMS.items())
            or training["initial"] != original["weights"]["last"]
            or training["pack"] != checksum(root / "packs" / pack / "manifest.json")
            or training["extra"]
            or not training["mix"]
        ):
            raise ValueError("unmatched specialist training")
        folder = root / "runs" / ("rootDev_" + role)
        plan = read(folder / "plan.json")
        if (
            plan["weights"] != digest
            or plan["public"] != data["public"]
            or plan["methods"] != METHODS
            or plan["budget"] != BUDGET
            or plan["batch"] != BATCH
            or plan["limit"] != 95
        ):
            raise ValueError("different prediction plan")
        rows = approved(folder)
        log = read(folder / "verified.json")
        library = read(root / "library.json")
        if (
            log["library"] != library["sha256"]
            or log["verifier"] != library["verifier"]
        ):
            raise ValueError("different development checker")
        hits = dict.fromkeys(METHODS, 0)
        for q, row in zip(qs, rows, strict=True):
            if q.key() != row["id"] or set(row["results"]) != set(METHODS):
                raise ValueError("wrong question or policy")
            for method, r in row["results"].items():
                if (
                    bool(r.get("proof")) != (r["path"] is not None)
                    or not 0 <= r["expanded"] <= BUDGET
                ):
                    raise ValueError("wrong budget or success")
                if r.get("proof"):
                    if (
                        len(r["path"]) > r["expanded"]
                        or q.replay(r["path"]) != r["destination"]
                    ):
                        raise ValueError("bad projected path")
                    hits[method] += 1
        details[role] = dict(
            hits=hits, model=model, training=training, plan=plan, verified=log
        )
        print(role, hits, flush=True)
    # Ties favor the original weights, then earlier specialists and the
    # declaration order above. Every model has exactly the same four choices.
    winner, policy = max(
        ((k, m) for k in CANDIDATES for m in METHODS),
        key=lambda z: details[z[0]]["hits"][z[1]],
    )
    return dict(
        panel=data,
        training_sources={
            k: read(root / "data" / (k + ".json"))
            for k in ("productWalk", "productSelf")
        },
        models=details,
        winner=winner,
        policy=policy,
    )


def extra_sources():
    return {m: fingerprint(HERE / (m + ".py")) for m in FILES}


def design(selection):
    old = read(HERE / "frozen.json")["spec"]
    base = old["panels"]["flat"]
    weights = {k: old["weights"][k] for k in ("model", "adaptive", "expert")}
    methods = dict(base["runs"], model=["parts"])
    weights.update({k: v[0] + "/last" for k, v in CANDIDATES.items()})
    policy = selection["policy"]
    role = selection["winner"]
    methods.update({k: [policy] for k in CANDIDATES})
    weights["compare"] = weights[role]
    methods["compare"] = ["netLayout", "manualValue"]
    if policy != "borrowLocal":
        methods["compare"].append("borrowLocal")
    methods.update(CONTROL)
    return dict(
        track="rewrites",
        prefix="square",
        weights=weights,
        policy_model=role,
        panels={
            "primary": dict(
                split="limitTest", cap=BUDGET, batch=BATCH, policy=policy, runs=methods
            )
        },
        additional_code=extra_sources(),
        root_data=fingerprint(HERE / "root_data.json"),
    )


def seal(root, dest, report):
    if dest.exists() or report.exists():
        raise FileExistsError("choose fresh reports")
    sel = development(root)
    spec = design(sel)
    if any((root / "runs" / j["name"]).exists() for j in jobs(spec)):
        raise ValueError("test run already exists")
    if read(root / "data/limitTest.json") != read(HERE / "root_data.json")["limitTest"]:
        raise ValueError("different test set")
    save(report, sel)
    spec["selection_report"] = fingerprint(report)
    lock = freeze(root, spec)
    save(dest, lock)
    print("sealed", sel["winner"], sel["policy"], fingerprint(dest))


def predict(root, file, report, roles):
    lock = load_lock(root, file)
    sel = read(report)
    spec = lock["spec"]
    if spec != dict(design(sel), selection_report=fingerprint(report)):
        raise ValueError("changed block implementation or development selection")
    allowed = {*CANDIDATES, *CONTROL, "compare"}
    if roles and set(roles) - allowed:
        raise ValueError("use standard driver for the old methods")
    for j in jobs(spec):
        k = j["role"]
        if k not in (roles or allowed):
            continue
        weight = spec["weights"].get(k)
        if not (root / "runs" / j["name"] / "plan.json").exists():
            options = (
                ["--weights", root / "models" / (weight + ".pt")] if weight else []
            )
            call(
                "blocks",
                root,
                j["split"],
                j["name"],
                "--methods",
                *j["methods"],
                "--budget",
                j["cap"],
                "--batch",
                j["batch"],
                *options,
            )
        validate_plan(root, lock, j)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("stage", choices=["train", "dev", "seal", "predict"])
    p.add_argument("--lock", type=Path, default=HERE / "root_lock.json")
    p.add_argument("--report", type=Path, default=HERE / "root_dev.json")
    p.add_argument("--roles", nargs="+")
    a = p.parse_args()
    if a.stage == "seal":
        seal(a.root, a.lock, a.report)
    elif a.stage == "predict":
        predict(a.root, a.lock, a.report, a.roles)
    else:
        for key in a.roles or CANDIDATES:
            if a.stage == "train":
                train(a.root, key)
            else:
                dev(a.root, key)
