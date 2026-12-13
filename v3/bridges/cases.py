"""Freeze one certified, non-copyable cut per public problem before running any solver."""

from metamath_generator.token_mm import TokenHypothesis, make_assertion
from v3.generic.trace import digest, public_key
from v3.generic.transfer import read
from v3.pipeline.freeze import statement
from v3.reuse.assets import checksum, records
from .generator import outside


def cohort(folder, arm, plan):
    rows = []
    candidates = {}
    meta = read(folder / "manifest.json")
    if meta["official"] != plan["verifier"] or checksum(folder / "rules.mm") != meta["sha256"]:
        raise ValueError("changed source")
    for s in plan["seeds"]:
        batch = folder / arm / str(s)
        info = read(batch / "run.json")
        if (
            info["source"] != meta["sha256"]
            or info["verification"] != "official"
            or info["steps"] != info["stats"]["attempts"]
            or info["steps"] != plan["steps"]
            or info["metrics"] != checksum(batch / "metrics.jsonl")
            or info["examples"] != checksum(batch / "cuts.jsonl")
            or info["sha256"] != checksum(batch / "generated.mm")
            or (info["seed"], info["arm"], info["policy"]) != (s, arm, plan["arms"][arm])
        ):
            raise ValueError(f"changed trial {batch}")
        cuts = {r["metadata"]["id"]: r for r in records(batch / "cuts.jsonl")}
        group = records(batch / "metrics.jsonl")
        if len(group) != info["judgments"] or len(cuts) != info["cuts"]:
            raise ValueError("invalid trial length")
        for r in group:
            if r["seed"] != s or (r["id"] in cuts) != r["cut"]:
                raise ValueError("misaligned audit")
            if r["typed"]:
                rows.append(r)
            if not r["novel"]:
                continue
            # Preserve the legacy choice on a duplicate question even when a
            # different graph presented an extra eligible cut earlier.
            previous = candidates.get(r["problem"])
            if previous and (not previous.get("extra") or r.get("extra")):
                continue
            e = cuts[r["id"]]
            obs = e["observation"]
            vs = obs["variable_types"]
            hs = [TokenHypothesis(v, "$f", (typ, v)) for v, typ in vs.items()]
            hs.extend(TokenHypothesis(str(i), "$e", tuple(x)) for i, x in enumerate(obs["premises"]))
            raw = make_assertion("question", "$p", tuple(obs["goal"]), hs, set(vs), obs["disjoints"])
            value = e["target"]["formula"]
            if (
                not r["typed"]
                or public_key(raw) != r["problem"]
                or e["metadata"]["problem"] != r["problem"]
                or not outside(value, [obs["goal"], *obs["premises"]], set(vs))
            ):
                raise ValueError("invalid public problem or copyable hint")
            public, names = statement(raw)
            hint = " ".join(names.get(w, w) for w in value[1:])
            key = digest((public, hint))
            candidates[r["problem"]] = {**r, "key": key, "observation": public, "hint": hint}
    return rows, list(candidates.values())


def freeze(folder, plan):
    unique = {}
    for arm in plan["arms"]:
        _, tasks = cohort(folder, arm, plan)
        for r in tasks:
            request = {k: r[k] for k in ("key", "problem", "observation", "hint")}
            if unique.setdefault(r["key"], request) != request:
                raise ValueError("problem hash collision")
    return list(unique.values())
