"""Commit a concrete selection before inference, then run only those exact jobs.

The same interface covers the two proof languages. The predictors still see
only *.public.jsonl. Scoring and any reference comparisons run separately.
"""

import argparse
from hashlib import sha256
from pathlib import Path
import subprocess
import sys

from v3.generic.study import save
from v3.generic.transfer import read
from v3.reuse.assets import checksum

HERE = Path(__file__).parent
SOURCES = {
    "scale": "abstract augment baseline calculus certify data filter frequency hand model ordering permutation predict robust search verify",
    "rewrites": "abstraction algebra audit bridge cut features generate hand library network normalize planned predict proof rank regroup subgoal terms witnesses",
}
LEGACY = ["direct", "copy", "automatic", "alignment"]


def fingerprint(path):
    """Comparable with Git contents irrespective of Windows newline settings."""
    return sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def source_state(track):
    folder = HERE.parent / track
    files = [folder / (m + ".py") for m in SOURCES[track].split()]
    files.extend([folder / "protocol.json", HERE / "trial.py", HERE / "comparison.py"])
    if track == "rewrites":
        files.extend(
            [
                folder / "distant_protocol.json",
                folder / "expanded_protocol.json",
                HERE / "model.py",
            ]
        )
    else:
        files.append(folder / "frontier_protocol.json")
    return {p.relative_to(HERE.parent).as_posix(): fingerprint(p) for p in files}


def check_name(name):
    if not name or not name.isascii() or not name.replace("_", "").isalnum():
        raise ValueError("invalid experiment identifier")
    return name


def engine(key, spec):
    if key in spec["weights"]:
        if spec["track"] == "scale" and key == "counts":
            return "frequency"
        if spec["track"] == "rewrites" and key == "adaptive":
            return "planned"
        return "predict"
    if key.startswith("hand"):
        return "hand"
    if spec["track"] == "scale":
        if key == "plain":
            return "predict"
        if key == "legacy":
            return "baseline"
    raise ValueError(f"unknown engine: {key}")


def jobs(spec):
    seen = set()
    scale = spec["track"] == "scale"
    for panel, config in spec["panels"].items():
        split = check_name(config["split"])
        blends = config.get("blends", {})
        conf = config.get("confidence", [])
        if any(k not in blends or not 0 < blends[k] < 1 for k in conf):
            raise ValueError("confidence requires two declared observations")
        if (blends and not scale) or any(
            k not in config["runs"] or k not in spec["weights"] or not 0 <= v <= 1
            for k, v in blends.items()
        ):
            raise ValueError("invalid abstraction configuration")
        for key, methods in config["runs"].items():
            name = "_".join(map(check_name, [spec["prefix"], panel, key]))
            if name in seen or not methods or len(set(methods)) != len(methods):
                raise ValueError("empty or duplicate job")
            seen.add(name)
            kind = engine(key, spec)
            if kind == "baseline" and (
                methods != LEGACY or config["cap"] != [24, 16000]
            ):
                raise ValueError("legacy controls require original budget")
            yield dict(
                panel=panel,
                split=split,
                name=name,
                role=key,
                kind=kind,
                methods=methods,
                cap=config["cap"],
                batch=config["batch"],
                blend=blends.get(key, 0),
                confidence=key in conf,
                double=bool(scale and key == "legacy" and config.get("double")),
            )


def freeze(root, spec):
    track = spec["track"]
    prior = read(
        HERE.parent
        / track
        / ("frontier_protocol.json" if track == "scale" else "distant_protocol.json")
    )
    flat = (
        read(HERE.parent / track / "expanded_protocol.json")
        if track == "rewrites"
        else None
    )
    meta = read(root / ("warm/plan.json" if track == "scale" else "library.json"))
    out = dict(
        spec=spec,
        source=source_state(track),
        weights={},
        inputs={},
        verifier=meta["verifier"],
    )
    if "selection" in spec and (
        spec["selection"] != fingerprint(HERE.parent / track / "selection.json")
        or spec["design"] != fingerprint(HERE / "experiment.py")
    ):
        raise ValueError("changed declared evaluation choice")
    if track == "rewrites":
        out["library"] = meta["sha256"]
        if out["library"] != checksum(root / "library.mm"):
            raise ValueError("changed library")
    for key, path in spec["weights"].items():
        model, step = map(check_name, path.split("/"))
        base = root / "models" / model
        training = read(base / "results.json")
        value = checksum(base / (step + ".pt"))
        if value != training["weights"][step]:
            raise ValueError("checkpoint mismatch")
        out["weights"][key] = dict(sha256=value, run=checksum(base / "results.json"))
    for job in jobs(spec):
        split = job["split"]
        if spec.get("development", False) != (
            split == "validation" or split == "dev" or split.endswith("Dev")
        ):
            raise ValueError("development and held-out data must be kept separate")
        if split in out["inputs"]:
            continue
        base = root / "data"
        desc = read(base / (split + ".json"))
        if track == "rewrites" and desc["split"] != (
            "dev" if spec.get("development") else "test"
        ):
            raise ValueError("wrong partition")
        public = base / (split + ".public.jsonl")
        with public.open("rb") as f:
            n = sum(1 for _ in f)
        if n != desc["n"] or checksum(public) != desc["public"]:
            raise ValueError(f"changed public questions {split}")
        info = dict(
            n=n, public=desc["public"], manifest=checksum(base / (split + ".json"))
        )
        if "sha256" in desc:
            info["references"] = checksum(base / (split + ".jsonl"))
            if info["references"] != desc["sha256"]:
                raise ValueError(f"changed reference {split}")
        out["inputs"][split] = info
    for key, cfg in spec["panels"].items():
        policy = cfg["policy"]
        if (
            policy not in cfg["runs"][spec["policy_model"]]
            or spec["policy_model"] not in out["weights"]
        ):
            raise ValueError(f"missing policy for {key}")
        if not (cfg["runs"].keys() - spec["weights"].keys()):
            raise ValueError("no control")
        if "legacy_from" in cfg:
            other = spec["panels"][cfg["legacy_from"]]
            if (
                other["split"] != cfg["split"]
                or cfg["cap"] != [48, 32000]
                or not other.get("double")
                or other["runs"].get("legacy") != LEGACY
            ):
                raise ValueError("wrong doubled comparison")
        if (
            flat
            and cfg["split"] == flat["test"]
            and (
                out["inputs"][cfg["split"]]["public"] != flat["test_public"]
                or cfg["cap"] != flat["expansions"]
                or flat["limit"] != 95
                or out["inputs"][cfg["split"]]["n"] != 4 * flat["test_per_kind"]
            )
        ):
            raise ValueError("changed polynomial challenge")
        if cfg["split"] == prior["held_out"]:
            if (
                out["inputs"][cfg["split"]]["public"] != prior["held_out_public"]
                or cfg["cap"] != prior["budget"]
            ):
                raise ValueError("changed challenge")
            first = prior.get("prior", prior.get("frozen_prior"))
            if not any(
                k in out["weights"]
                and first.get("sha256", first.get("weights"))
                == out["weights"][k]["sha256"]
                and first.get("method", first.get("strategy")) in methods
                for k, methods in cfg["runs"].items()
            ):
                raise ValueError("missing frozen prior")
    return out


def load_lock(root, file):
    lock = read(file)
    if lock != freeze(root, lock["spec"]):
        raise ValueError("lock no longer describes this experiment")
    return lock


def expected_caps(job):
    caps = {m: job["cap"] for m in job["methods"]}
    if job["double"]:
        caps.update({m + "2": [48, 32000] for m in job["methods"]})
    return caps


def validate_plan(root, lock, job):
    folder = root / "runs" / job["name"]
    plan = read(folder / "plan.json")
    spec = lock["spec"]
    weight = lock["weights"].get(job["role"], {}).get("sha256")
    if (
        plan["split"] != job["split"]
        or plan["public"] != lock["inputs"][job["split"]]["public"]
        or plan.get("weights") != weight
        or plan.get("strip", False)
        or plan.get("blend", 0) != job["blend"]
        or plan.get("confidence", False) != job["confidence"]
    ):
        raise ValueError("different split, public bytes, weights or filtering")
    if (
        job["kind"] in ("predict", "planned", "frequency")
        and plan["batch"] != job["batch"]
    ):
        raise ValueError("unexpected inference batch")
    if spec["track"] == "scale":
        if plan["caps"] != expected_caps(job):
            raise ValueError("wrong search limits")
    elif (
        plan["methods"] != job["methods"]
        or plan["budget"] != job["cap"]
        or plan["limit"] != 95
    ):
        raise ValueError("wrong rewrite limits")
    if job["kind"] != "baseline" and plan["predictions"] != checksum(
        folder / "predictions.jsonl"
    ):
        raise ValueError("modified prediction file")
    return plan


def driver(root, job, spec, exe, workers):
    module = f"v3.{spec['track']}.{job['kind']}"
    prefix = [sys.executable, "-u", "-m", module, str(root), job["split"], job["name"]]
    if job["kind"] == "baseline":
        return (
            prefix
            + ["--workers", str(workers), "--metamath", str(exe)]
            + (["--double"] if job["double"] else [])
        )
    command = prefix + ["--methods", *job["methods"]]
    if spec["track"] == "scale":
        command += ["--cap", *map(str, job["cap"])]
        if job["blend"]:
            command += ["--blend", str(job["blend"])]
        if job["confidence"]:
            command += ["--confidence"]
    else:
        command += ["--budget", str(job["cap"])]
    if job["kind"] == "hand":
        command += ["--workers", str(workers)]
    else:
        command += ["--batch", str(job["batch"])]
        if job["role"] in spec["weights"]:
            command += [
                "--weights",
                str(root / "models" / (spec["weights"][job["role"]] + ".pt")),
            ]
    return command


def verified(root, job, track):
    where = root / "runs" / job["name"]
    return all(
        (where / k / "verified.json").exists()
        for k in (("pa", "k2") if track == "scale" else ("",))
    )


def run(root, file, roles, panels, workers, exe, wsl, phase):
    lock = load_lock(root, file)
    spec = lock["spec"]
    track = spec["track"]
    todo = [
        j
        for j in jobs(spec)
        if (not roles or j["role"] in roles) and (not panels or j["panel"] in panels)
    ]
    if (
        not todo
        or (roles and set(roles) - {j["role"] for j in todo})
        or (panels and set(panels) - {j["panel"] for j in todo})
    ):
        raise ValueError("no requested jobs or misspelled name")
    if phase != "predict" or any(j["kind"] == "baseline" for j in todo):
        if not exe or checksum(exe) != lock["verifier"]:
            raise ValueError("wrong or missing Metamath binary")
    for job in todo:
        folder = root / "runs" / job["name"]
        done = verified(root, job, track)
        print("job", job["name"], "verified" if done else phase, flush=True)
        if (
            phase != "verify"
            and not done
            and (job["kind"] == "baseline" or not (folder / "plan.json").exists())
        ):
            subprocess.run(driver(root, job, spec, exe, workers), check=True)
        validate_plan(root, lock, job)
        if phase != "predict" and not done and job["kind"] != "baseline":
            mod = "scale.certify" if track == "scale" else "rewrites.audit"
            args = [
                sys.executable,
                "-u",
                "-m",
                "v3." + mod,
                str(root),
                job["name"],
                "--metamath",
                str(exe),
            ]
            if track == "rewrites":
                args += ["--workers", str(workers)]
                if wsl:
                    args += ["--wsl"]
            subprocess.run(args, check=True)
        if phase != "predict" and not verified(root, job, track):
            raise ValueError(f"verification missing {job['name']}")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("lock", type=Path)
    p.add_argument(
        "--freeze", type=Path, help="seal a JSON spec, without making predictions"
    )
    p.add_argument("--roles", nargs="+")
    p.add_argument("--panels", nargs="+")
    p.add_argument("--workers", type=int, default=7)
    p.add_argument("--metamath", type=Path)
    p.add_argument("--wsl", action="store_true")
    p.add_argument("--phase", choices=["predict", "verify", "both"], default="both")
    a = p.parse_args()
    if a.freeze:
        spec = read(a.freeze)
        spec = spec.get("spec", spec)
        lock = freeze(a.root, spec)
        if a.lock.exists() or any(
            (a.root / "runs" / j["name"]).exists() for j in jobs(spec)
        ):
            p.error("choose a new lock file and run names")
        save(a.lock, lock)
        print(a.lock, fingerprint(a.lock), len(list(jobs(spec))))
    else:
        run(a.root, a.lock, a.roles, a.panels, a.workers, a.metamath, a.wsl, a.phase)
