"""Training views. Stable IDs, traces and timing never enter the model input."""
import json
from collections import Counter
from hashlib import sha256
from random import Random

from metamath_generator.token_mm import TokenAssertion, TokenHypothesis, make_assertion
from v3.generic.trace import public_key
from v3.generic.transfer import read
from v3.reuse.assets import records
from .freeze import HERE, statement


def cheaper(a, b, fraction):
    return (a["expanded"] <= b["expanded"] and a["work"] < b["work"]
            and a["work"] <= (1-fraction)*b["work"])


def preferences(arms, labels, fraction):
    """Slot 0 leaves the auxiliary archive closed. All comparisons are budget-relative."""
    base = arms["base"]
    positive, costly = [], []
    for i, label in enumerate(labels, 1):
        row = arms[label]
        if row["won"] and label in row["used"] and (not base["won"] or cheaper(row, base, fraction)):
            positive.append(i)
        elif not row["won"] or (base["won"] and cheaper(base, row, fraction)):
            costly.append(i)
    if positive:
        return {"prefer": positive, "over": [0, *costly]}, "save" if base["won"] else "rescue"
    if base["won"] and costly:
        return {"prefer": [0], "over": costly}, "skip"
    return None, "ambiguous" if base["won"] else "unresolved"


def have_grade(trial, full, fraction):
    finish = trial.get("finish")
    if not finish or not finish["won"] or not trial["consumed"]:
        return "reference"
    total = {k: trial["prepare"][k]+finish[k] for k in ("work", "expanded")}
    if not full["won"]:
        return "rescue"
    return "save" if cheaper(total, full, fraction) else "reference"


def spans(obs, formula):
    """All exact token spans in the visible sequences (sequence, start, end)."""
    words = formula.split()
    visible = [obs["goal"], *obs["premises"], *obs["proved_intermediates"]]
    matches = []
    for j, seq in enumerate(visible):
        tokens = seq.split()
        for i in range(len(tokens)-len(words)+1):
            if tokens[i:i+len(words)] == words:
                matches.append([j, i, i+len(words)])
    return matches


def auxiliary_key(obs, formula):
    """A published action can itself be a held-out problem, even if the root is new."""
    types = obs["variable_types"]
    hs = [TokenHypothesis(v, "$f", (t, v)) for v, t in types.items()]
    context = obs["premises"]+obs["proved_intermediates"]
    hs.extend(TokenHypothesis(str(i), "$e", ("|-", *s.split())) for i, s in enumerate(context))
    claim = make_assertion("aux", "$p", ("|-", *formula.split()), hs, set(types), obs["disjoints"])
    return public_key(claim)


def gate(full, visible):
    """0 = search with the frozen library. 1 = first prove the public proposal."""
    if not visible:
        return None
    solved = visible.get("finish", {}).get("won", False)
    if solved == full["won"] or (solved and not visible["consumed"]):
        return None
    return int(solved)


def arithmetic():
    """Only the existing train partition of the independently certified arithmetic track."""
    folder = HERE.parent/"synthesis"/"data"
    manifest = read(folder/"curriculum.json")
    for name in ("train.jsonl", "diagnostics.jsonl"):
        content = (folder/name).read_bytes().replace(b"\r\n", b"\n")
        if sha256(content).hexdigest() != manifest["sha256"][name]:
            raise ValueError("arithmetic input differs from its certified release")
    audit = {r["id"]: r for r in records(folder/"diagnostics.jsonl")}
    previous = {}
    for row in records(folder/"train.jsonl"):
        obs, meta = row["observation"], row["metadata"]
        record = audit[meta["id"]]
        if (record["split"] != "train" or not record["all_needed"] or record["shortcut"] != "miss"
                or record["extra64"] or record["same_term_count"] or not meta["proof"]):
            raise ValueError("arithmetic sample failed the recorded controls")
        def judgment(s):
            return ("|-", *s.split())
        hyps = [TokenHypothesis(v, "$f", (t, v)) for v, t in obs["variable_types"].items()]
        hyps += [TokenHypothesis(str(i), "$e", judgment(s)) for i, s in enumerate(obs["premises"])]
        raw = TokenAssertion(meta["id"], "$p", judgment(obs["goal"]), tuple(hyps), frozenset())
        public, names = statement(raw)
        def rename(s):
            return " ".join(names.get(t, t) for t in s.split())
        earlier = previous.setdefault(meta["id"], [])
        if earlier != obs["proved_intermediates"]:
            raise ValueError("noncausal HAVE history")
        public["proved_intermediates"] = [rename(s) for s in earlier]
        earlier.append(row["target"]["formula"])
        yield {"task": "have", "observation": public, "target": {"op": "HAVE", "formula": rename(earlier[-1])},
               "metadata": {"id": public_key(raw), "origin": "arithmetic", "source_id": meta["id"],
                            "evidence": "term_deletion", "step": len(earlier)-1, "method": record["technique"],
                            "proof": meta["proof"], "weight": meta["weight"]}}


def weight_questions(rows):
    """For fresh decisions, share each question's mass over its supervised actions."""
    counts = Counter(r["metadata"]["id"] for r in rows)
    for row in rows:
        row["metadata"]["weight"] = 1/counts[row["metadata"]["id"]]


def tokens(row, catalog, tokenizer, rng):
    """Encode candidates separately. Slot 0 is a dedicated no-retrieval output."""
    def encode(obs):
        allowed = {"goal", "premises", "variable_types", "disjoints", "proved_intermediates"}
        if set(obs) != allowed:
            raise ValueError("unexpected observation field")
        text = json.dumps(obs, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
        return tokenizer.encode(text, bos=True, eos=True)
    inputs = {"state": encode(row["observation"])}
    if row["task"] == "retrieve":
        order = list(range(1, len(catalog)+1))
        rng.shuffle(order)
        local = {idx: i for i, idx in enumerate([0, *order])}
        inputs["candidates"] = [encode(catalog[i-1]["statement"]) for i in order]
        target = {name: sorted(local[i] for i in row["target"][name]) for name in ("prefer", "over")}
    elif row["task"] == "have":
        target = tokenizer.encode("HAVE "+row["target"]["formula"], eos=True)
    elif row["task"] == "gate":
        if not spans(row["observation"], row["proposal"]):
            raise ValueError("proposal is not public")
        inputs["proposal"] = tokenizer.encode(row["proposal"], bos=True, eos=True)
        target = row["target"]["choose"]
    else:
        raise ValueError("unknown task")
    example = {"task": row["task"], "inputs": inputs, "target": target, "weight": row["metadata"]["weight"]}
    if row["task"] == "have":
        example["copy_spans"] = row["target"]["spans"]
    return example


def epoch(release, tokenizer, seed, *, warmup=False):
    manifest = read(release/"manifest.json")
    if tokenizer.fingerprint() != manifest["tokenizer"]["hash"]:
        raise ValueError("tokenizer changed")
    rng = Random(seed)
    for file in ("catalog.json", "warmup.jsonl" if warmup else "train.jsonl"):
        if sha256((release/file).read_bytes().replace(b"\r\n", b"\n")).hexdigest() != manifest["sha256"][file]:
            raise ValueError("candidate catalog or training records changed")
    catalog = read(release/"catalog.json")
    rows = records(release/("warmup.jsonl" if warmup else "train.jsonl"))
    rng.shuffle(rows)
    for row in rows:
        yield tokens(row, catalog, tokenizer, rng)
