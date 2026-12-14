"""Isolate the effect of global substitution by continuing from the same parent.

Only the question tokens and their padding mask may differ. Both sides share
the ordered action sequence, padding dimensions, batch membership, permutation
of premises, learning rates, optimizer settings and initial weights. No early
stopping or reference-dependent evaluation.
"""

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import math
from pathlib import Path
from time import perf_counter
from types import SimpleNamespace

import numpy as np
import torch

from v3.bridges.search import setup
from v3.generic.study import save
from v3.generic.transfer import read
from v3.reuse.assets import checksum
from .augment import Reshuffle
from .instance import stream
from .model import BOS, Codec, load_policy
from .ordering import binding_order, rearrange
from .train import run

HERE = Path(__file__).parent
SEEDS = (41901, 41902, 41903)
ARMS = ("parent", "substituted")
PARENT = "compactTree/best"
BATCH = 320
LR = 0.000125
WARM = 75
PANELS = {
    "pm": "shuffled",
    "lo": "composedDev",
    "ig": "instanceDev",
    "far": "frontierDev",
}


def paired_data(folder):
    proof_set = read(HERE / "overlap_instances.json")["training"]
    control = read(HERE / "instance_training.json")
    sources = dict(control["sources"], instanceMixed=control["sha256"])
    for name, digest in sources.items():
        if (
            proof_set[name]["sha256"] != digest
            or checksum(folder / (name + ".jsonl")) != digest
        ):
            raise ValueError("unregistered training input")
    pairs = {}
    for q in stream(folder, "instanceMixed"):
        if q["parent"] in pairs:
            raise ValueError("more than one substitution per original question")
        pairs[q["parent"]] = q
    if len(pairs) != control["n"]:
        raise ValueError("incomplete substitution list")
    for name in control["sources"]:
        for q in stream(folder, name):
            if q["id"] not in pairs:
                continue
            other = pairs.pop(q["id"])
            if (
                other["family"] != q["family"]
                or other["steps"] != q["steps"]
                or len(other["observation"]["premises"])
                != len(q["observation"]["premises"])
                or other["key"] == q["key"]
            ):
                raise ValueError("unpaired targets or unchanged question")
            yield q, other
    if pairs:
        raise ValueError("unknown training parent")


def joint_packs(rows):
    buckets = defaultdict(list)
    for x, v, y in rows:
        n = (max(len(x), len(v)) + 31) // 32 * 32
        m = (len(y) + 15) // 16 * 16
        buckets[n, m].append((x, v, y))
    for k, ((n, m), rows) in enumerate(sorted(buckets.items())):
        left = np.zeros((len(rows), n, 4), dtype=np.int32)
        right = np.zeros_like(left)
        answers = np.zeros((len(rows), m + 1), dtype=np.int32)
        answers[:, 0] = BOS
        for j, (x, v, y) in enumerate(rows):
            left[j, : len(x)] = x
            right[j, : len(v)] = v
            answers[j, 1 : 1 + len(y)] = y
        yield k, left, right, answers


def prepare(root):
    started = perf_counter()
    path = root / "matched"
    path.mkdir(exist_ok=False)
    orders = {}
    stats = Counter()
    codec = Codec(root / "warm")
    for family in ("pa", "k2"):
        _, _, index = setup(root / "warm" / family, "expanded")
        orders[family] = {
            r.name: binding_order(r) for rs in index.rules.values() for r in rs
        }

    def rows():
        for a, b in paired_data(root / "data"):
            a["steps"] = rearrange(a["steps"], orders[a["family"]])
            x, v, y = codec.state(a), codec.state(b), codec.program(a)
            stats.update(rows=1, parent=len(x), substituted=len(v), actions=len(y))
            yield x, v, y

    # Store all tensors as arrays, never as pickled Python objects.
    compressed = {}
    for k, x, v, y in joint_packs(rows()):
        compressed[f"parent{k}"] = x
        compressed[f"substituted{k}"] = v
        compressed[f"labels{k}"] = y
        stats["buckets"] += 1
        stats["updates"] += math.ceil(len(x) / BATCH)
        stats["target_positions"] += len(x) * (y.shape[1] - 1)
        stats["input_positions"] += len(x) * x.shape[1]
    dest = path / "pairs.npz"
    np.savez(dest, **compressed)
    control = read(HERE / "instance_training.json")
    if stats["rows"] != control["n"] or stats["actions"] != control["length"]:
        raise ValueError("wrong pairing length")
    info = dict(
        training=control["sources"],
        instances=control["sha256"],
        sha256=checksum(dest),
        stats=stats,
        seconds=round(perf_counter() - started, 2),
    )
    save(path / "pairs.json", info)
    print(info, flush=True)


class LoggedShuffle:
    """Hash the actual labels in order after online premise permutation."""

    def __init__(self, symbols, device):
        self.permute = Reshuffle(symbols, device)
        self.order = sha256()

    def __call__(self, x, y):
        state, labels = self.permute(x, y)
        self.order.update(str(tuple(state.shape)).encode("ascii"))
        self.order.update(labels.cpu().numpy().tobytes())
        return state, labels


def model_name(arm, seed):
    return arm + str(seed)


def train_one(root, codec, pack, source, arm, seed):
    device = torch.device("cuda")
    dest = root / "models" / model_name(arm, seed)
    dest.mkdir(exist_ok=False)
    init = root / "models" / (PARENT + ".pt")
    expected = read(HERE / "compact.json")["models"]["compactTree"]["weights"]["best"]
    if checksum(init) != expected:
        raise ValueError("wrong shared parent")
    net = load_policy(init, codec, device)
    packs = [
        (
            torch.from_numpy(pack[f"{arm}{k}"]).to(device),
            torch.from_numpy(pack[f"labels{k}"]).to(device),
        )
        for k in range(source["stats"]["buckets"])
    ]
    opt = torch.optim.AdamW(
        net.parameters(), lr=LR, weight_decay=0.025, betas=(0.9, 0.96), fused=True
    )
    shuffle = LoggedShuffle(codec.symbols, device)
    settings = SimpleNamespace(freeze=False, horizon=0.12, lr=LR)
    tic = perf_counter()
    torch.manual_seed(seed)
    stats = run(
        net,
        packs,
        BATCH,
        opt,
        args=settings,
        total=source["stats"]["updates"],
        warm=WARM,
        augment=shuffle,
    )
    sec = perf_counter() - tic
    if (
        stats["tokens"] != source["stats"]["actions"]
        or stats["examples"] != source["stats"]["rows"]
    ):
        raise ValueError("unpaired token budget")
    cp = dest / "last.pt"
    torch.save(net.export(codec), cp)
    result = dict(
        arm=arm,
        seed=seed,
        torch=torch.__version__,
        device=torch.cuda.get_device_name(),
        batch=BATCH,
        lr=LR,
        warmup=WARM,
        steps=source["stats"]["updates"],
        data=source["sha256"],
        initial=expected,
        params=sum(p.numel() for p in net.parameters()),
        permuted_targets=shuffle.order.hexdigest(),
        weights=dict(last=checksum(cp)),
        train=stats,
        seconds=round(sec, 2),
    )
    save(dest / "results.json", result)
    print(arm, seed, stats, result["permuted_targets"], round(sec, 2), flush=True)
    return result["permuted_targets"]


def train(root, seeds):
    torch.set_num_threads(2)
    torch.set_float32_matmul_precision("high")
    data = root / "matched"
    source = read(data / "pairs.json")
    if checksum(data / "pairs.npz") != source["sha256"]:
        raise ValueError("changed paired tensors")
    codec = Codec(root / "warm")
    with np.load(data / "pairs.npz", allow_pickle=False) as pack:
        for seed in seeds:
            hashes = []
            for arm in ARMS:
                hashes.append(train_one(root, codec, pack, source, arm, seed))
                torch.cuda.empty_cache()
            if len(set(hashes)) != 1:
                raise ValueError("different training schedules")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("action", choices=["prepare", "train"])
    p.add_argument("--seeds", nargs="+", type=int, default=SEEDS, choices=SEEDS)
    a = p.parse_args()
    if a.action == "prepare":
        prepare(a.root)
    else:
        train(a.root, a.seeds)
