"""Freeze public predictions first, then verify paired search on the original theorem."""

import argparse
from collections import Counter, defaultdict
from pathlib import Path
from random import Random
from statistics import mean
from time import perf_counter_ns

import torch
from metamath_generator.parser import MetamathParser
from metamath_generator.token_mm import TokenDatabase
from v3.generic.study import save
from v3.generic.trace import public_key
from v3.generic.transfer import read
from v3.pipeline.control import propose
from v3.pipeline.freeze import statement
from v3.pipeline.measure import search, teacher, try_have
from v3.reuse.assets import checksum, schema, write
from v3.reuse.certify import Certificates
from v3.reuse.search import Index
from .data import examples, panels, public_state
from .model import Codec, Decisions


def header_policy(rows):
    """Train-only frequency table for a public formula-head control."""

    def head(obs, formula):
        first = formula.split()[0]
        return obs["variable_types"].get(first, first)

    def features(obs, proposal):
        g, p = head(obs, obs["goal"]), head(obs, proposal)
        return [(g, p), (g,), ()]

    table = defaultdict(Counter)
    for row in rows:
        if row["task"] == "gate":
            for key in features(row["observation"], row["proposal"]):
                table[key][row["target"]["choose"]] += 1

    def use(obs, proposal):
        if not proposal:
            return False
        for key in features(obs, proposal):
            counts = table[key]
            if sum(counts.values()) >= 4:
                return counts[1] > counts[0]
        return False

    return use


def parse_hint(parser, target, text):
    known = parser.database.variable_types
    original = known.copy()
    known.update(target.variable_types)
    try:
        return parser.parse_expression(["|-", *text.split()])
    finally:
        known.clear()
        known.update(original)


@torch.inference_mode()
def predict(root, questions, model, codec, parser, index, device, generator=None, extension=None):
    rows, bank, _ = examples(root)
    by_head = header_policy(rows)
    keys = model.encode(codec.batch([codec.state(r["statement"])[0] for r in bank], device))[0][:, 0]
    if extension:
        extra = [codec.state(s)[0] for s in extension["statements"]]
        keys2 = torch.cat([keys, model.encode(codec.batch(extra, device))[0][:, 0]]) if extra else keys
    popular = Counter(i for r in rows if r["task"] == "retrieve" for i in r["target"]["prefer"] if i)
    order = [i for i, _ in popular.most_common()]
    rng = Random(501)
    plans = []
    for source, row in questions:
        obs, uid = row["observation"], row["id"]
        target = public_state(obs, parser, uid)
        hint = propose(index, target)
        visible = str(hint.args[0]) if hint else ""
        start = perf_counter_ns()
        batch = codec.batch([codec.state(obs, visible)[0], codec.state(obs)[0]], device)
        h = model.encode(batch)[0][:, 0]
        scores = model.retrieve(h[1:2], keys)[0].cpu()
        action = int(model.gate(h[0]).argmax().item())
        elapsed = round((perf_counter_ns() - start) / 1000)
        ranked = [int(i) + 1 for i in scores[1:].argsort(descending=True)]
        best = int(scores.argmax())
        options = {
            "empty": [],
            "full": "all",
            "visible": visible or "all",
            "gate": visible if action and visible else "all",
            "head": visible if by_head(obs, visible) else "all",
            "uniform1": [rng.randint(1, len(bank))],
            "frequent1": order[:1],
            "retrieved1": [best] if best else [],
            "frequent4": sorted(order[:4]),
            "retrieved4": sorted(ranked[:4]),
        }
        if extension:
            options["grown"] = extension["chosen"]
            options["random_growth"] = extension["random"]
            scores2 = model.retrieve(h[1:2], keys2)[0, 1:].cpu()
            options["grown_retrieved4"] = sorted(int(i) + 1 for i in scores2.argsort(descending=True)[:4])
        proposal = None
        if generator is not None:
            proposal = generator(obs, target, visible)
            options["formula"] = proposal["formula"] or "all"
            options["gated_formula"] = (
                proposal["formula"] if proposal["try"] and proposal["formula"] else "all"
            )
            options["gated_copy"] = proposal["span"] if proposal["try_span"] else "all"
        plans.append(
            {"id": uid, "source": source, "options": options, "model_us": elapsed, "proposal": proposal}
        )
    return plans


def register_extension(root, data, parser):
    """Expose a frozen K2 and one equal-size random promotion to separate arms."""
    from .next_round import snapshot
    from .promote import candidates

    folder = root / "promote"
    _, old = snapshot(folder / "k1")
    db, new = snapshot(folder / "k2")
    report = read(folder / "results.json")
    if list(data.rules) != old or new != old + report["accepted"]:
        raise ValueError("wrong library")
    _, pool = candidates(root, report["tested"])
    added = new[len(old) :]
    controls = Random(5069).sample(sorted(set(pool) - set(added)), len(added))
    for name in added + controls:
        raw, scope, entry = pool[name]
        if name in added and public_key(db.assertions[name]) != entry["problem"]:
            raise ValueError("promoted lemma differs from verified snapshot")
        data.rules[name] = schema(parser, raw, name)
        data.includes.append(scope)
    return {
        "labels": list(data.rules),
        "chosen": list(range(1, len(new) + 1)),
        "random": list(range(1, len(old) + 1)) + list(range(len(new) + 1, len(data.rules) + 1)),
        "statements": [statement(db.assertions[k])[0] for k in added],
    }


def trial(index, target, parser, cert, option):
    if isinstance(option, str) and option != "all":
        hint = parse_hint(parser, target, option)
        out = try_have(index, cert, target, hint, 24, 16000)
        result = out.get("finish", {})
        steps = [out["prepare"], result]
        return {
            "won": bool(result.get("won")),
            "proof": result.get("proof"),
            "consumed": out.get("consumed", False),
            "work": sum(r.get("work", 0) for r in steps),
            "expanded": sum(r.get("expanded", 0) for r in steps),
        }
    return search(index, target, cert, 24, 16000)


def summarize(rows, baseline):
    data = defaultdict(dict)
    for r in rows:
        data[r["arm"]][r["id"]] = r
    reference = data[baseline]
    result = {}
    for arm, subset in data.items():
        if subset.keys() != reference.keys():
            raise ValueError("unpaired comparison")
        result[arm] = {
            "cases": len(subset),
            "wins": sum(r["won"] for r in subset.values()),
            "gains": sum(r["won"] and not reference[k]["won"] for k, r in subset.items()),
            "losses": sum(not r["won"] and reference[k]["won"] for k, r in subset.items()),
            "mean_work": round(mean(r["work"] for r in subset.values()), 2),
            "mean_expanded": round(mean(r["expanded"] for r in subset.values()), 2),
            "mean_search_ms": round(mean(r["us"] for r in subset.values()) / 1000, 3),
        }
    return result


def run(root, dest, split, device, decode=False):
    torch.set_num_threads(2)
    dest.mkdir(parents=True, exist_ok=False)
    codec = Codec()
    config = read(root / "fit" / "train.json")
    weights = root / "fit" / "decisions.pt"
    if checksum(weights) != config["weights"] or codec.tok.fingerprint() != config["tokenizer"]:
        raise ValueError("changed checkpoint or vocabulary")
    model = Decisions(len(codec.tok))
    model.load_state_dict(torch.load(weights, map_location="cpu", weights_only=True))
    model.to(device).eval()
    data, arms = teacher()
    parser = MetamathParser()
    parser.database = data.db
    gen = None
    if decode:
        from .formula import Proposer

        gen = Proposer(root, model, codec, device, arms["full"], parser)
    extension = register_extension(root, data, parser) if split == "test" else None
    if extension:
        save(dest / "libraries.json", extension)
    save(
        dest / "protocol.json",
        {
            "split": split,
            "primary": "gate",
            "baseline": "full",
            "simple_control": "head",
            "paired_metric": "certified wins",
            "expansions": 24,
            "work": 16000,
            "other_arms": "exploratory",
            "decisions": checksum(weights),
            "decoder": checksum(root / "decoder" / "formula.pt") if gen else None,
        },
    )
    plans = predict(root, panels(root, split), model, codec, parser, arms["full"], device, gen, extension)
    write(dest / "predictions.jsonl", plans)
    return plans, data, arms, parser


def evaluate(root, dest, split, verifier, device, decode=False):
    plans, data, arms, parser = run(root, dest, split, device, decode)
    score(root, dest, split, verifier, plans, data, arms, parser, panels(root, split), decode)


def score(root, dest, split, verifier, plans, data, arms, parser, questions, decode=False):
    cert = Certificates(data)
    indices, rows = {}, []
    labels = list(data.rules)
    rng = Random(66)
    for i, ((source, row), p) in enumerate(zip(questions, plans, strict=True), 1):
        target = public_state(row["observation"], parser, row["id"])
        if p["id"] != row["id"]:
            raise ValueError("unpaired question")
        cache = {}
        order = list(p["options"])
        rng.shuffle(order)
        for arm in order:
            option = p["options"][arm]
            choice = tuple(option) if isinstance(option, list) else option
            if choice not in cache:
                index = arms["full"]
                if isinstance(choice, tuple):
                    if choice not in indices:
                        indices[choice] = Index(data.db, [data.rules[labels[j - 1]] for j in choice])
                    index = indices[choice]
                start = perf_counter_ns()
                result = trial(index, target, parser, cert, option)
                result["us"] = round((perf_counter_ns() - start) / 1000)
                cache[choice] = result
            rows.append(dict(cache[choice], id=row["id"], source=source, arm=arm))
        if i % 32 == 0:
            print(split, i, flush=True)
    verified = cert.verify(dest, verifier)
    proofs = TokenDatabase.from_file(dest / "proofs.mm")
    for r in rows:
        if r["work"] > 16000 or r["expanded"] > 24 or bool(r["proof"]) != r["won"]:
            raise ValueError("invalid outcome or budget")
        if r["won"] and public_key(proofs.assertions["reuse_" + r["proof"]]) != r["id"]:
            raise ValueError("original scope changed")
    write(dest / "rows.jsonl", rows)
    summary = {
        "split": split,
        "checkpoint": checksum(root / "fit" / "decisions.pt"),
        "predictions": checksum(dest / "predictions.jsonl"),
        "rows": checksum(dest / "rows.jsonl"),
        "verification": verified,
        "against_full": summarize(rows, "full"),
        "mean_network_ms": round(mean(p["model_us"] for p in plans) / 1000, 3),
        "by_source": {
            s: summarize([r for r in rows if r["source"] == s], "full")
            for s in dict.fromkeys(r["source"] for r in rows)
        },
    }
    if decode:
        summary["decoder"] = checksum(root / "decoder" / "formula.pt")
    save(dest / "scores.json", summary)
    print({arm: v["wins"] for arm, v in summary["against_full"].items()})


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("dest", type=Path)
    p.add_argument("--metamath", type=Path, required=True)
    p.add_argument("--split", choices=["validation", "test"], default="validation")
    p.add_argument("--device", default="cuda" if torch.cuda.is_available() else "cpu")
    p.add_argument("--decode", action="store_true")
    a = p.parse_args()
    evaluate(a.root, a.dest, a.split, a.metamath, a.device, a.decode)
