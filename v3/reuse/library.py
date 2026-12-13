"""A portable PA+ library. Proof dependencies remain private to verification."""
import argparse
from pathlib import Path
from shutil import copyfile
import subprocess
from tempfile import TemporaryDirectory

from metamath_generator.parser import MetamathParser, parse
from metamath_generator.token_mm import TokenDatabase
from v3.generic.transfer import read
from .assets import SOURCE, checksum, schema
from .search import Index

HERE = Path(__file__).parent


def load_library(folder=HERE):
    compact = TokenDatabase.from_file(folder/"library.mm")
    base = TokenDatabase.from_file(SOURCE)
    for name, rule in compact.assertions.items():
        if rule.kind == "$a" and base.assertions.get(name) != rule:
            raise ValueError(f"non-PA+ axiom in library: {name}")
    parser = MetamathParser()
    parser.database = parse(SOURCE)
    values = read(folder/"values.json")["lemmas"]
    lemmas = []
    for name, score in values.items():
        raw = compact.assertions[name]
        rule = schema(parser, raw, name)
        if (raw.kind != "$p" or str(rule.conclusion) != score["conclusion"]
                or [str(h.expr) for h in rule.hypotheses] != score["premises"]
                or rule.variable_types != score["types"]
                or sorted(rule.d_constraints) != list(map(tuple, score["distinct"]))):
            raise ValueError(f"unexpected lemma: {name}")
        lemmas.append(rule)
    return Index(parser.database, lemmas), values


def sample(values, rng, count):
    """Draw training lemma labels with replacement. Not used to score the two test sets."""
    return rng.choices(list(values), weights=[v["sampling_probability"] for v in values.values()], k=count)


def export(probe, audit, dest, verifier):
    fit, values = read(probe/"fit.json"), read(audit/"values.json")
    if (values["probe_hash"] != checksum(probe/"fit.json")
            or fit["verification"]["sha256"] != checksum(probe/"proofs.mm")
            or values["verification"]["sha256"] != checksum(audit/"proofs.mm")
            or list(values["lemmas"]) != fit["selected"]):
        raise ValueError("library and values do not match")
    dest.mkdir(parents=True, exist_ok=False)
    exe = str(verifier.resolve())
    with TemporaryDirectory(dir=dest) as staging:
        stage = Path(staging)
        copyfile(probe/"proofs.mm", stage/"proofs.mm")
        labels = ",".join(fit["selected"])
        script = f"set scroll continuous\nread proofs.mm\nwrite source library.mm /extract {labels}\nexit\n"
        subprocess.run([exe], cwd=stage, input=script.encode(), capture_output=True, check=True, timeout=90)
        # The official extractor can concatenate its timestamp comment and the
        # first $c. Replace the header and omit unused HTML-only declarations.
        raw = (stage/"library.mm").read_text(encoding="utf-8")
        body = raw[raw.index("$c "):].split("$( Unused variables to satisfy")[0].strip()
        header = "$( PA+ reuse experiment. The 32 exposed lemmas are listed in values.json. $)"
        (dest/"library.mm").write_text(header+"\n"+"\n".join(s.rstrip() for s in body.splitlines())+"\n",
                                        encoding="utf-8", newline="\n")
    copyfile(audit/"values.json", dest/"values.json")
    load_library(dest)
    process = subprocess.run([exe], cwd=dest, input=b"read library.mm\nverify proof *\nexit\n",
                             capture_output=True, check=True, timeout=90)
    log = process.stdout+process.stderr
    (dest/"metamath.log").write_bytes(log)
    if b"?Error" in log or b"All proofs in the database were verified" not in log:
        raise ValueError("extracted library failed verification")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for field in ("probe", "audit", "out"):
        p.add_argument(field, type=Path)
    p.add_argument("--metamath", type=Path, required=True)
    args = p.parse_args()
    export(args.probe, args.audit, args.out, args.metamath)
