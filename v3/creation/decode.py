"""Typed batched beam search. Only public PA+ states are used as inputs."""

import argparse
from pathlib import Path
import torch

from v3.bridges.search import setup as library
from v3.generic.study import save
from v3.generic.transfer import read
from v3.pipeline.dataset import spans
from v3.reuse.assets import checksum, write
from v3.rounds.formula import grammar
from v3.rounds.model import Codec
from .data import FAMILIES, PLAN as P, HERE, load_panel
from .train import setup


def tables(index, codec, states, device):
    kinds = {"wff": 0, "term": 1, "var": 2}
    grammars = [grammar(index, o["variable_types"]) for o in states]
    words = sorted({w for g in grammars for opts in g.values() for w in opts})
    at = {w: i for i, w in enumerate(words)}
    # Index syntax and variable roles are public. Illegal results stay masked.
    legal = torch.zeros((len(states), 3, len(words)), dtype=torch.bool)
    arity = torch.zeros(len(states), len(words), dtype=torch.long)
    children = torch.zeros(len(states), len(words), P["decoder_limit"] + 1, dtype=torch.long)
    for i, g in enumerate(grammars):
        for t, opts in g.items():
            for w, types in opts.items():
                if not all(u in g for u in types):
                    continue
                j = at[w]
                legal[i, kinds[t], j] = True
                arity[i, j] = len(types)
                for pos, u in enumerate(types):
                    children[i, j, pos] = kinds[u]
    token = torch.tensor([codec.ids[w] for w in words])
    return words, tuple(x.to(device) for x in (legal, arity, children, token))


def take(logits, prefix, k):
    score, pos = logits.flatten(1).topk(k, dim=1)
    parent = pos // logits.size(2)
    word = pos % logits.size(2)
    trace = prefix.gather(1, parent[:, :, None].expand(-1, -1, prefix.size(2)))
    return score, parent, word, torch.cat([trace, word[:, :, None]], -1)


@torch.inference_mode()
def beam(model, codec, memory, mask, tab, device):
    b = memory.size(0)
    k = P["decoder_beams"]
    limit = P["decoder_limit"]
    legal, arity, children, token = tab
    memory = memory.repeat_interleave(k, 0)
    mask = mask.repeat_interleave(k, 0)
    rows = torch.arange(b, device=device)[:, None]
    slots = torch.arange(limit + 1, device=device)
    stack = torch.zeros((b, k, limit + 1), dtype=torch.long, device=device)
    count = torch.ones((b, k), dtype=torch.long, device=device)
    scores = torch.full((b, k), -torch.inf, device=device)
    scores[:, 0] = 0.0
    prefix = torch.empty((b, k, 0), dtype=torch.long, device=device)
    bos = torch.full((b, k, 1), codec.tok.bos_id, dtype=torch.long, device=device)
    finals = []
    for length in range(1, limit + 1):
        ids = torch.cat([bos, token[prefix]], dim=2).reshape(b * k, length)
        z = model.generate(memory, mask, ids)[:, -1, :].reshape(b, k, -1)
        logp = z.log_softmax(-1).index_select(-1, token)
        allowed = legal[rows, stack[:, :, 0]]
        pending = count[:, :, None] - 1 + arity[:, None, :]
        values = (scores[:, :, None] + logp).masked_fill(~allowed, -torch.inf)
        # Keep up to k completed expressions per length and k live prefixes.
        done, _, _, sequence = take(values.masked_fill(pending != 0, -torch.inf), prefix, k)
        finals.append((done / (length**0.7), sequence))
        if length == limit:
            break
        active = values.masked_fill((pending <= 0) | (pending + length > limit), -torch.inf)
        scores, parent, word, prefix = take(active, prefix, k)
        child_count = arity[rows, word]
        # Replace the next nonterminal with the chosen operator's argument types.
        old = stack[rows, parent]
        offset = slots - child_count[:, :, None] + 1
        stack = torch.where(
            slots < child_count[:, :, None], children[rows, word], old.gather(2, offset.clamp(0, limit))
        )
        count = count[rows, parent] - 1 + child_count
    return finals


def proposals(states, words, finals):
    scores = torch.cat([s for s, _ in finals], 1)
    all_seq = torch.cat(
        [torch.nn.functional.pad(seq, (0, len(finals) - seq.size(2))) for _, seq in finals], 1
    )
    order = scores.argsort(dim=1, descending=True, stable=True)
    scores = scores.gather(1, order).cpu()
    complete = all_seq.gather(1, order[:, :, None].expand(-1, -1, all_seq.size(-1))).cpu()
    lengths = (order.cpu() // P["decoder_beams"]) + 1
    output = []
    for i, obs in enumerate(states):
        choices = []
        for j, score in enumerate(scores[i].tolist()):
            if score == -float("inf"):
                break
            text = " ".join(words[w] for w in complete[i, j, : int(lengths[i, j])].tolist())
            if not spans(obs, text) and text not in choices:
                choices.append(text)
            if len(choices) == P["predictions"]:
                break
        output.append(choices)
    return output


@torch.inference_mode()
def predict(root, split, device, chunk=48):
    torch.set_num_threads(2)
    models = root / "models"
    manifest = read(models / "manifest.json")
    codec = Codec()
    if (
        manifest["plan"] != checksum(HERE / "plan.json")
        or manifest["tokenizer"] != codec.tok.fingerprint()
        or manifest["train"] != read(root / "freeze/manifest.json")["train"]
    ):
        raise ValueError("incompatible model or split")
    dest = root / ("predictions-" + split)
    dest.mkdir()
    idx = library(root / "graphs" / "pa", "expanded")[2]  # PA+ grammar is shared by both libraries.
    rows = [q for f in FAMILIES for q in load_panel(root, f, split)]
    if len({q["id"] for q in rows}) != len(rows):
        raise ValueError("duplicate test")
    model = setup(codec, models / "encoder.pt", P["seeds"][0], device).eval()
    batches = []
    for i in range(0, len(rows), chunk):
        states = [q["observation"] for q in rows[i : i + chunk]]
        batch = codec.batch([codec.state(o)[0] for o in states], device)
        words, tab = tables(idx, codec, states, device)
        batches.append((states, words, model.encode(batch), tab))
    outputs = [{"id": q["id"], "choices": {}} for q in rows]
    for name, run in manifest["runs"].items():
        path = models / (name + ".pt")
        if checksum(path) != run["sha256"]:
            raise ValueError("changed head")
        head = torch.load(path, map_location="cpu", weights_only=True)
        if set(head) != {k for k, t in model.named_parameters() if t.requires_grad}:
            raise ValueError("decoder weights only")
        model.load_state_dict({**model.state_dict(), **head})
        all_options = []
        for states, words, (memory, mask), tab in batches:
            results = beam(model, codec, memory, mask, tab, device)
            all_options.extend(proposals(states, words, results))
        for row, opts in zip(outputs, all_options, strict=True):
            row["choices"][name] = opts
        print(name, len(outputs), sum(bool(t) for t in all_options), "proposals", flush=True)
    write(dest / "choices.jsonl", outputs)
    save(
        dest / "manifest.json",
        {
            "models": checksum(models / "manifest.json"),
            "choices": checksum(dest / "choices.jsonl"),
            "split": split,
            "n": len(outputs),
        },
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("split", choices=["main", "hard"])
    p.add_argument("--device", default="cuda" if torch.cuda.is_available() else "cpu")
    a = p.parse_args()
    predict(a.root, a.split, a.device)
