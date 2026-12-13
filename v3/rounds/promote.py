"""Promote proved training intermediates using a separate calibration panel."""

import argparse
from collections import defaultdict
from dataclasses import replace
from pathlib import Path

from metamath_generator.parser import MetamathParser
from metamath_generator.token_mm import TokenDatabase
from v3.generic.study import save
from v3.generic.trace import public_key
from v3.generic.transfer import read
from v3.pipeline.measure import search, teacher
from v3.reuse.assets import checksum, records, schema, write
from v3.reuse.certify import Certificates
from v3.reuse.credit import utility
from v3.reuse.search import Index
from .data import panels, public_state


def candidates(root, count=48):
    directory = root / "measured" / "train"
    source = directory / "proofs.mm"
    manifest = read(root / "measured" / "manifest.json")["train"]
    if (
        manifest["verification"]["status"] != "passed"
        or checksum(source) != manifest["verification"]["sha256"]
        or checksum(directory / "trials.jsonl") != manifest["trials"]
    ):
        raise ValueError("training proof provenance mismatch")
    text = source.read_text(encoding="utf8")
    proofs = TokenDatabase.from_file(source).assertions
    blocked = {r["id"] for split in ("validation", "test") for _, r in panels(root, split)}
    blocked.update(q["id"] for q in records(root / "frozen" / "calibration.jsonl"))
    blocked.update(public_key(r) for k, r in proofs.items() if not k.startswith("reuse_"))
    groups = defaultdict(list)
    for row in records(directory / "trials.jsonl"):
        hint = row.get("have", {})
        if not hint.get("consumed"):
            continue
        origin = "reuse_" + hint["prepare"]["proof"]
        raw = proofs[origin]
        key = public_key(raw)
        if key in blocked:
            continue
        blocked.add(key)
        name = "rl-r2-" + key[:12]
        pos = text.index(origin + " $p ")
        scope = text[text.rindex("${", 0, pos) : text.index("$}", pos) + 2].replace(origin, name)
        if "reuse_" in scope or "$a " in scope or scope.count("$p ") != 1:
            raise ValueError("only training lemmas with dependencies in the old library can be promoted")
        # Erase authoring labels. The new lemma is a separate, scoped $p.
        size = len(raw.expression) + sum(len(h.expression) for h in raw.essential)
        signature = hint["prepare"]["path"][0], len(raw.essential)
        priority = (size, row["arms"]["full"]["won"], name)
        groups[signature].append(
            (
                priority,
                name,
                replace(raw, label=name),
                scope,
                {"problem": key, "parent": row["id"], "certificate": origin, "size": size},
            )
        )
    for g in groups.values():
        g.sort(key=lambda v: v[0], reverse=True)
    available = sum(map(len, groups.values()))
    chosen = {}
    while len(chosen) < min(count, available):
        for key in sorted(groups, key=lambda k: (k[1], k[0])):
            if groups[key] and len(chosen) < count:
                _, name, raw, scope, info = groups[key].pop()
                chosen[name] = raw, scope, info
    return available, chosen


def compare(before, after):
    return {
        "gains": sum(not a["won"] and b["won"] for a, b in zip(before, after, strict=True)),
        "losses": sum(a["won"] and not b["won"] for a, b in zip(before, after, strict=True)),
        "delta": round(sum(utility(b) - utility(a) for a, b in zip(before, after, strict=True)), 6),
        "wins": sum(r["won"] for r in after),
    }


def register(root, dest, verifier, count=48, capacity=6):
    dest.mkdir(parents=True, exist_ok=True)
    if any(dest.iterdir()):
        raise FileExistsError(dest)
    available, pool = candidates(root, count)
    data, arms = teacher()
    active = list(data.rules)
    core = list(data.includes)
    parser = MetamathParser()
    parser.database = data.db
    panel = records(root / "frozen" / "calibration.jsonl")
    tasks = [public_state(r["observation"], parser, r["id"]) for r in panel]
    for name, (raw, scope, _) in pool.items():
        data.rules[name] = schema(parser, raw, name)
        data.includes.append(scope)
    cert, logs = Certificates(data), []

    def assess(names):
        index = Index(data.db, [data.rules[n] for n in active + names])
        scores = [dict(search(index, t, cert, 24, 16000), id=t.name) for t in tasks]
        logs.append({"add": names, "outcomes": scores})
        return scores

    old = assess([])
    credit = {}
    for i, name in enumerate(pool, 1):
        trial = assess([name])
        credit[name] = {**pool[name][2], **compare(old, trial), "uses": sum(name in r["used"] for r in trial)}
        if i % 8 == 0:
            print("calibrated", i, "of", len(pool), flush=True)
    order = sorted(pool, key=lambda n: (credit[n]["losses"] - credit[n]["gains"], -credit[n]["delta"], n))
    accepted, current = [], old
    for name in order:
        row = credit[name]
        if row["uses"] == 0 or row["delta"] <= 0 or row["losses"] or len(accepted) >= capacity:
            continue
        # Retest in the presence of every earlier promotion.
        trial = assess(accepted + [name])
        effect = compare(current, trial)
        row["joint"] = effect
        if effect["delta"] > 0 and effect["losses"] == 0 and any(name in r["used"] for r in trial):
            accepted.append(name)
            current = trial
    checked = cert.verify(dest, verifier)
    write(dest / "calibration.jsonl", logs)
    for version, names in (("k1", []), ("k2", accepted)):
        folder = dest / version
        folder.mkdir()
        data.includes = core + [pool[name][1] for name in names]
        validation = Certificates(data).verify(folder, verifier)
        visible = active + names
        db = TokenDatabase.from_file(folder / "proofs.mm")
        if any(n not in db.assertions or db.assertions[n].kind != "$p" for n in visible):
            raise ValueError("missing library proof")
        save(folder / "manifest.json", {"visible": visible, "check": validation})
    report = {
        "eligible": available,
        "tested": len(pool),
        "old": len(active),
        "new": len(active) + len(accepted),
        "calibration_size": len(tasks),
        "old_wins": sum(i["won"] for i in old),
        "effect": compare(old, current),
        "accepted": accepted,
        "credit": credit,
        "certificates": checked,
        "training": checksum(root / "measured" / "train" / "proofs.mm"),
        "snapshots": {k: checksum(dest / k / "proofs.mm") for k in ("k1", "k2")},
    }
    save(dest / "results.json", report)
    print(report["effect"], accepted)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("dest", type=Path)
    p.add_argument("--metamath", type=Path, required=True)
    a = p.parse_args()
    register(a.root, a.dest, a.metamath)
