"""Import proof-carrying generic PA batches with disjoint label namespaces."""
from hashlib import sha256
import json
from pathlib import Path

from metamath_generator.model import Hypothesis, Node, Theorem
from metamath_generator.parser import MetamathParser, parse
from metamath_generator.token_mm import TokenDatabase
from v3.generic.study import MODES
from v3.generic.trace import public_key
from v3.generic.transfer import goals, read


SOURCE = Path("formal/peano-pa-plus.mm")
NAME = SOURCE.stem
BASE = Path("outputs/v3-generic-dec12")
OLD = BASE/"grid-linux"/NAME
HOLD = BASE/"holdout"/NAME
ROOT = Path("outputs/v3-reuse")
SEEDS = (101, 211, 307, 401, 503)
FRESH = (1283, 1543, 1979)
MARK = "$( Generic token sampler: generated proofs follow. $)"


def checksum(p):
    return sha256(p.read_bytes()).hexdigest()


def schema(parser, raw, name):
    # Limit the parser's view to PA syntax and the exact mandatory variable types.
    known = parser.database.variable_types
    old = known.copy()
    known.update(raw.variable_types)
    try:
        target = Theorem(name, [Hypothesis(h.label, parser.parse_expression(h.expression)) for h in raw.essential],
                         parser.parse_expression(raw.expression), d_constraints=set(raw.disjoints),
                         variable_types=raw.variable_types,
                         floating=tuple(Hypothesis(h.label, Node(h.expression[0], (Node(h.expression[1]),)))
                                        for h in raw.floating))
    finally:
        known.clear()
        known.update(old)
    if [h.kind for h in raw.hypotheses] != sorted((h.kind for h in raw.hypotheses), reverse=True):
        raise ValueError("expected generated $f declarations before local $e")
    return target


def write(path, items):
    with path.open("w", encoding="utf-8", newline="\n") as f:
        for r in items:
            f.write(json.dumps(r, separators=(",", ":"))+"\n")


def records(path):
    with path.open(encoding="utf-8") as f:
        return [json.loads(line) for line in f]


class Materials:
    def __init__(self):
        self.db = parse(SOURCE)
        self.source = TokenDatabase.from_file(SOURCE)
        self.source_hash = sha256(" ".join(self.source.source_tokens).encode()).hexdigest()
        self.parser = MetamathParser()
        self.parser.database = self.db
        self.rules = {}
        self.profiles = {}
        self.includes = []
        self.excluded = set()
        self.old = []
        for seed in SEEDS:
            for mode in MODES:
                self.excluded.update(r["problem"] for r in records(OLD/mode/str(seed)/"audit.jsonl"))
            self.old.extend(self.load(OLD/"compare"/str(seed), f"d{seed}", self.old))
        self.old.sort()
        self.original_keys = {self.profiles[n]["problem"]: n for n in self.old}
        prior = read(BASE/"reuse"/NAME/"compare.json")
        if set(prior) != self.original_keys.keys():
            raise ValueError("different donor bank")
        self.prior = prior
        self.probes = goals(HOLD, 80, self.excluded, MODES, 809, self.source_hash)
        if [public_key(t) for t in self.probes] != read(BASE/"reuse"/NAME/"targets.json")[:80]:
            raise ValueError("probe split changed")
        self.probes = {public_key(a): schema(self.parser, a, public_key(a)) for a in self.probes}

    def load(self, folder, tag, existing):
        info = read(folder/"run.json")
        if (info["source_hash"] != self.source_hash or info["verification"] != "official"
                or checksum(folder/"generated.mm") != info["sha256"]):
            raise ValueError(f"untrusted library {folder}")
        prefix = f"rl-{tag}-"
        body = (folder/"generated.mm").read_text(encoding="utf-8").split(MARK)[1].replace("ug-", prefix)
        self.includes.append(body)
        parsed = TokenDatabase.from_text(self.source.isolated_source()+body)
        used = {self.profiles[n]["problem"] for n in existing}
        names = []
        for row in records(folder/"audit.jsonl"):
            self.excluded.add(row["problem"])
            if row["direct"] != "excluded" or row["problem"] in used:
                continue
            key = row["id"].replace("ug-", prefix)
            raw = parsed.assertions[key]
            if public_key(raw) != row["problem"]:
                raise ValueError("renaming changed a lemma")
            used.add(row["problem"])
            self.rules[key] = schema(self.parser, raw, key)
            self.profiles[key] = row
            names.append(key)
        return names

    def fresh(self, limit=80, *, folder="fresh", seeds_in=FRESH, exclude=()):
        seen = set(self.excluded) | set(self.probes) | set(exclude)
        targets, seeds = {}, {}
        for seed in seeds_in:
            batch = goals(ROOT/folder/NAME, limit, seen, MODES, seed, self.source_hash)
            if len(batch) != limit:
                raise ValueError(f"not enough distinct problems for {seed}")
            for a in batch:
                key = public_key(a)
                targets[key] = schema(self.parser, a, key)
                seeds[key] = seed
        return targets, seeds

    def one_step(self, k):
        # Reconstruct the earlier one-step coverage order without looking at test hits.
        uncovered = set(range(80))
        selected = []
        short = sorted(self.prior, key=lambda key: (self.prior[key]["tokens"], key))
        while len(selected) < k:
            available = [x for x in short if x not in selected]
            key = max(available, key=lambda x: len(set(self.prior[x]["hits"]) & uncovered))
            uncovered -= set(self.prior[key]["hits"])
            selected.append(key)
        return [self.original_keys[key] for key in selected]
