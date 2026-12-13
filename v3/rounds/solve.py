"""Prove public PA+ JSONL problems with one policy. No training or trial files required."""

import argparse
from pathlib import Path
from types import SimpleNamespace

import torch
from metamath_generator.parser import MetamathParser, parse
from metamath_generator.token_mm import TokenDatabase
from v3.generic.study import save
from v3.generic.trace import public_key
from v3.generic.transfer import read
from v3.pipeline.control import propose
from v3.pipeline.dataset import auxiliary_key
from v3.pipeline.freeze import statement
from v3.pipeline.measure import teacher
from v3.reuse.assets import SOURCE, checksum, records, schema, write
from v3.reuse.certify import Certificates
from v3.reuse.search import Index
from .data import public_state
from .evaluate import trial
from .model import Codec, Decisions
from .next_round import snapshot


def library(folder, parser):
    if not folder:
        data, arms = teacher()
        parser.database = data.db
        return data, arms["full"], read(Path(__file__).parent / "results/catalog.json")
    source, names = snapshot(folder)
    parser.database = parse(SOURCE)
    rules = {n: schema(parser, source.assertions[n], n) for n in names}
    data = SimpleNamespace(db=parser.database, rules=rules, includes=[], source=source)
    catalog = [{"name": n, "statement": statement(source.assertions[n])[0]} for n in names]
    return data, Index(data.db, rules.values()), catalog


@torch.inference_mode()
def solve(root, questions, dest, verifier, device="cpu", method="gate", folder=None):
    torch.set_num_threads(2)
    codec = Codec()
    path = root / "fit" / "decisions.pt"
    meta = read(path.with_name("train.json"))
    if meta["tokenizer"] != codec.tok.fingerprint() or checksum(path) != meta["weights"]:
        raise ValueError("checkpoint mismatch")
    net = Decisions(len(codec.tok))
    net.load_state_dict(torch.load(path, map_location="cpu", weights_only=True))
    net.to(device).eval()
    parser = MetamathParser()
    data, full, catalog = library(folder, parser)
    if list(data.rules) != [r["name"] for r in catalog]:
        raise ValueError("wrong retrieval catalog")
    if method == "retrieved4":
        keys = net.encode(codec.batch([codec.state(r["statement"])[0] for r in catalog], device))[0][:, 0]
    if method in {"formula", "gated_formula"}:
        from .formula import Proposer

        generator = Proposer(root, net, codec, device, full, parser)
    cert = Certificates(data)
    dest.mkdir(parents=True, exist_ok=False)
    results = []
    seen = set()
    for q in records(questions):
        obs = q["observation"]
        if obs["proved_intermediates"]:
            raise ValueError("supply root questions without uncertified intermediate facts")
        uid = auxiliary_key(obs, obs["goal"])
        if uid in seen or q.get("id", uid) != uid:
            raise ValueError("duplicate or invalid problem identifier")
        seen.add(uid)
        t = public_state(obs, parser, uid)
        option, index = "all", full
        if method == "gate":
            hint = propose(full, t)
            if hint:
                text = str(hint.args[0])
                h = net.encode(codec.batch([codec.state(obs, text)[0]], device))[0]
                if int(net.gate(h[0, 0]).argmax()):
                    option = text
        elif method == "retrieved4":
            h = net.encode(codec.batch([codec.state(obs)[0]], device))[0][:, 0]
            ranking = net.retrieve(h, keys)[0, 1:].argsort(descending=True)[:4]
            option = [catalog[i]["name"] for i in sorted(ranking.tolist())]
            index = Index(data.db, [data.rules[n] for n in option])
        elif method in {"formula", "gated_formula"}:
            prediction = generator(obs, t, "")
            if method == "formula" or prediction["try"]:
                option = prediction["formula"] or "all"
        elif method != "full":
            raise ValueError(method)
        result = trial(index, t, parser, cert, option)
        if result["expanded"] > 24 or result["work"] > 16000 or bool(result["proof"]) != result["won"]:
            raise ValueError("budget or certificate mismatch")
        results.append(dict(result, id=uid, option=option))
    verified = cert.verify(dest, verifier)
    db = TokenDatabase.from_file(dest / "proofs.mm")
    for row in results:
        if row["won"] and public_key(db.assertions["reuse_" + row["proof"]]) != row["id"]:
            raise ValueError("certificate is for a different problem")
    write(dest / "rows.jsonl", results)
    info = {
        "method": method,
        "verification": verified,
        "checkpoint": meta["weights"],
        "library": list(data.rules),
        "cases": len(results),
        "wins": sum(r["won"] for r in results),
    }
    save(dest / "scores.json", info)
    print(method, info["wins"], "/", info["cases"])
    return results


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("questions", type=Path)
    p.add_argument("dest", type=Path)
    p.add_argument("--metamath", type=Path, required=True)
    p.add_argument("--library", type=Path)
    p.add_argument("--device", default="cuda" if torch.cuda.is_available() else "cpu")
    p.add_argument(
        "--method", choices=["gate", "retrieved4", "formula", "gated_formula", "full"], default="gate"
    )
    a = p.parse_args()
    solve(a.root, a.questions, a.dest, a.metamath, a.device, a.method, a.library)
