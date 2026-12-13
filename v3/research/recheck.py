"""Recheck the original target of each certificate from a completed live comparison."""

import argparse
import hashlib
import json
from pathlib import Path

from pa_prover_v21.atp import sha256, verify_bundle
from pa_prover_v21.library import source_digest

from .induction import SOURCE, write_json


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("live", type=Path)
    parser.add_argument("out", type=Path, help="a new directory for independent replay logs")
    parser.add_argument("--metamath", type=Path, required=True)
    args = parser.parse_args()
    manifest = json.loads((args.live / "manifest.json").read_text(encoding="utf-8"))
    targets = {c["id"]: c["goal"] for c in manifest["cases"]}
    rows = [json.loads(s) for s in (args.live / "observations.jsonl").read_text(encoding="utf-8").splitlines()]
    expected = {(case, method) for case in targets for method in manifest["methods"]}
    if (manifest["source"] != source_digest(SOURCE) or len(rows) != len(expected)
            or {(r["id"], r["method"]) for r in rows} != expected):
        parser.error("source changed or live run is incomplete")
    if not args.metamath.is_file():
        parser.error("--metamath must name an installed verifier executable")
    args.out.mkdir(parents=True, exist_ok=False)
    attempts, checked = [], {}
    for row in rows:
        if not row["certified"] and not row.get("verification"):
            continue
        case, method = row["id"], row["method"]
        fragment = args.live / case / method / "fragment.mm"
        data = fragment.read_bytes()
        if row["certified"] and hashlib.sha256(data).hexdigest() != row["fragment_sha256"]:
            raise ValueError(f"changed certificate for {case}/{method}")
        data = data.replace(b"\r\n", b"\n")
        key = hashlib.sha256(data).hexdigest()
        target = f"\nv21_result $p |- {targets[case]} $= ".encode()
        if data.count(target) != 1 or b" $a " in data or b"$[" in data:
            raise ValueError(f"unexpected target or additional axioms/includes for {case}/{method}")
        if key not in checked:
            dest = args.out / key
            dest.mkdir()
            copy = dest / "fragment.mm"
            copy.write_bytes(data)
            checked[key] = verify_bundle(copy, SOURCE, args.metamath, 30)["status"]
        attempts.append({"id": case, "method": method, "credited": row["certified"],
                         "fragment_lf_sha256": key, "replay": checked[key]})
    report = {"verifier_sha256": sha256(args.metamath), "source": manifest["source"],
              "certified_attempts": sum(r["credited"] for r in attempts),
              "unique_submitted_fragments": len(checked), "attempts": attempts}
    write_json(args.out / "summary.json", report)
    passed = sum(r["credited"] and r["replay"] == "passed" for r in attempts)
    print(f"{passed}/{report['certified_attempts']} credited proofs reconfirmed.")
    raise SystemExit(passed != report["certified_attempts"])


if __name__ == "__main__":
    main()
