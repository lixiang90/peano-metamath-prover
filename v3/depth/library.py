"""Certify five reusable PA+ schemata before generating or searching evaluation problems."""

import argparse
from pathlib import Path
from time import perf_counter

from metamath_generator.parser import parse
from pa_prover_v21.atp import sha256, verify_bundle
from pa_prover_v21.library import source_digest
from v3.boundary.recheck import contract
from v3.research.induction import SOURCE, write_json
from .divisibility import build_rule


RULES = ("sum", "trans", "scale", "spread", "regroup")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("--metamath", required=True, type=Path)
    args = parser.parse_args()
    if not args.metamath.is_file():
        parser.error("expected a Metamath executable")
    args.out.mkdir(parents=True, exist_ok=False)
    db, rows = parse(SOURCE), []
    library = args.out / "rules.mm"
    with library.open("wb") as combined:
        for name in RULES:
            start = perf_counter()
            b, target, proof = build_rule(db, name, start + 120)
            folder = args.out / name
            folder.mkdir()
            fragment = folder / "fragment.mm"
            nodes = b.export(proof, target, fragment)
            raw = fragment.read_bytes().replace(b"\r\n", b"\n")
            contract(raw, target)
            check = verify_bundle(fragment, SOURCE, args.metamath, 120)
            if check["status"] != "passed":
                raise ValueError(f"failed to certify {name}: {check['status']}")
            # Each generated theorem owns its helper labels and proof-local dummy variables.
            unique = raw.replace(b"v21_result", target.name.encode())
            unique = unique.replace(b"v21_", f"dp_{name}_".encode()).replace(b"zzv", f"dv_{name}_".encode())
            combined.write(unique)
            rows.append({"name": name, "hypotheses": [str(h.expr) for h in target.hypotheses],
                         "conclusion": str(target.conclusion), "nodes": nodes, "elapsed": round(perf_counter()-start, 3),
                         "sha256": sha256(fragment)})
            print(name, nodes, rows[-1]["elapsed"], flush=True)
    combined_check = verify_bundle(library, SOURCE, args.metamath, 180)
    if combined_check["status"] != "passed":
        raise ValueError(f"combined library verification: {combined_check['status']}")
    write_json(args.out / "library.json", {"source": source_digest(SOURCE), "verifier": sha256(args.metamath),
               "sha256": sha256(library), "rules": rows, "verification": combined_check["status"]})


if __name__ == "__main__":
    main()
