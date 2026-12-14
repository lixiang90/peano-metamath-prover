"""Recheck target, proof file, PA library and verifier logs in each experiment."""

import argparse
from dataclasses import asdict
import json
from pathlib import Path
from pa_prover_v21.library import source_digest
from v3.generic.study import save
from v3.generic.transfer import read
from v3.reuse.assets import SOURCE, checksum
from .differences import discover, example, statement

HERE = Path(__file__).parent


def audit(root, names, destination):
    base = read(root / "library.json")
    if (
        checksum(root / "library.mm") != base["sha256"]
        or source_digest(SOURCE) != base["source"]
    ):
        raise ValueError("wrong PA source")
    atoms = read(HERE / "atoms.json")
    out = {}
    for name in names:
        directory = root / name
        data = read(directory / "verified.json")
        t, carry = example(data["problem"], data["degree"])
        steps = discover(t, carry)
        goal = statement(data["label"], steps[0].target, t)
        if (
            data["assertion"] != str(goal.conclusion)
            or data["modulus"] != steps[0].target.modulus
            or data["library"] != base["sha256"]
        ):
            raise ValueError("different assertion")
        if [r["plan"] for r in data["plans"]] != json.loads(
            json.dumps([asdict(s) for s in reversed(steps)])
        ):
            raise ValueError("different auxiliary chain")
        if data["lemmas"] != {k: r["proof"] for k, r in atoms["lemmas"].items()}:
            raise ValueError("wrong local lemmas")
        log = directory / "proofs.log"
        mm = directory / "proofs.mm"
        v = data["verified"]
        if (
            v["verification"] != "passed"
            or v["source"] != base["source"]
            or v["verifier"] != base["verifier"]
            or v["sha256"] != checksum(mm)
            or mm.stat().st_size != data["bytes"]
            or v["log"] != checksum(log)
            or b"All proofs in the database were verified" not in log.read_bytes()
        ):
            raise ValueError("incomplete proof or changed file")
        with mm.open("rb") as f:
            # Only one named public root. Helpers use different labels.
            start = (data["label"] + " $p ").encode()
            if (
                sum(
                    1
                    for line in f
                    if line.startswith(start)
                    and line.startswith(start + str(goal.conclusion).encode() + b" $= ")
                )
                != 1
            ):
                raise ValueError("requested public theorem missing")
        out[name] = data
        print(name, data["modulus"], data["statements"], data["bytes"], flush=True)
    save(destination, out)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("names", nargs="+")
    p.add_argument("--out", type=Path, default=HERE / "difference_results.json")
    a = p.parse_args()
    audit(a.root, a.names, a.out)
