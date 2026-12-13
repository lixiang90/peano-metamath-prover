"""Learn to copy a public subformula or decode a typed PA+ prefix formula."""

import argparse
from collections import Counter
from hashlib import sha256
from pathlib import Path
from random import Random
from time import perf_counter_ns

import torch
from torch.nn import functional as F
from torch.nn.utils.rnn import pad_sequence

from metamath_generator.token_mm import TokenAssertion, TokenHypothesis
from v3.generic.study import save
from v3.generic.trace import public_key
from v3.generic.transfer import read
from v3.pipeline.dataset import auxiliary_key, spans
from v3.pipeline.freeze import statement
from v3.reuse.assets import checksum, records
from v3.reuse.search import Indexed
from .data import examples, panels
from .model import Codec, Decisions, SEED


def extra(root, existing):
    """Use only cuts actually in the official arithmetic bundle, as weak supervision."""
    folder = root / "algebra"
    manifest = read(folder / "results.json")
    batches = sorted((folder / "new").iterdir())
    with (folder / "proofs.mm").open("rb") as verified:
        digest = sha256()
        for block in iter(lambda: verified.read(1 << 20), b""):
            digest.update(block)
        if manifest["verification"] != "passed" or digest.hexdigest() != manifest["certificate"]:
            raise ValueError("unverified rule extension")
        tail = b"".join(
            (b / "generated.mm").read_bytes().replace(b"ug-", f"testnew{b.name}-".encode()) for b in batches
        )
        verified.seek(-len(tail), 2)
        if not tail or verified.read() != tail:
            raise ValueError("arithmetic fragments differ from verified bundle")
    seen = {r["metadata"]["id"] for r in existing}
    blocked = {r["id"] for role in ("validation", "test") for _, r in panels(root, role)}
    shapes = Counter()
    for batch in batches:
        fragment = (batch / "generated.mm").read_text(encoding="utf8")
        new = {
            r["id"] for r in records(batch / "audit.jsonl") if any(n.startswith("round_") for n in r["rules"])
        }
        for r in records(batch / "cuts.jsonl"):
            m = r["metadata"]
            if m["id"] not in new or m["problem"] in seen | blocked or shapes[m["shape"]] >= 4:
                continue
            raw = r["observation"]
            hs = [TokenHypothesis(k, "$f", (v, k)) for k, v in raw["variable_types"].items()]
            hs.extend(TokenHypothesis(str(i), "$e", tuple(h)) for i, h in enumerate(raw["premises"]))
            rule = TokenAssertion(
                "source", "$p", tuple(raw["goal"]), tuple(hs), frozenset(map(tuple, raw["disjoints"]))
            )
            if public_key(rule) != m["problem"]:
                raise ValueError("wrong training problem")
            obs, names = statement(rule)
            words = r["target"]["formula"]
            if f"{m['certificate']} $p {' '.join(words)} $=" not in fragment:
                raise ValueError("missing arithmetic cut")
            text = " ".join(names.get(t, t) for t in words[1:])
            if auxiliary_key(obs, text) in blocked:
                continue
            shapes[m["shape"]] += 1
            seen.add(m["problem"])
            yield {
                "task": "have",
                "observation": obs,
                "target": {"formula": text, "spans": spans(obs, text)},
                "metadata": {"id": m["problem"], "evidence": "extension", "weight": 0.25},
            }


def tensorize(r, codec):
    x, offsets = codec.state(r["observation"])
    y = codec.target(r["target"]["formula"])
    pairs = [(offsets[j][0] + i, offsets[j][0] + k - 1) for j, i, k in r["target"]["spans"]]
    w = r["metadata"]["weight"] * (0.2 if r["metadata"]["evidence"] == "reference" else 1.0)
    return x, y, pairs, w


def fit(root, dest, device, epochs=26):
    dest.mkdir(parents=True, exist_ok=False)
    torch.set_num_threads(3)
    torch.manual_seed(SEED)
    codec = Codec()
    model = Decisions(len(codec.tok))
    weights = root / "fit" / "decisions.pt"
    model.load_state_dict(torch.load(weights, weights_only=True, map_location="cpu"))
    model.requires_grad_(False).eval()
    model.attach_decoder(len(codec.tok))
    model.to(device)
    rows, _, _ = examples(root)
    additions = list(extra(root, rows))
    pool = [tensorize(r, codec) for r in rows + additions if r["task"] == "have"]
    opt = torch.optim.AdamW([p for p in model.parameters() if p.requires_grad], lr=0.0016)
    schedule = torch.optim.lr_scheduler.CosineAnnealingLR(opt, epochs, eta_min=0.00015)
    rng = Random(SEED)
    history = []
    for epoch in range(epochs):
        rng.shuffle(pool)
        totals = []
        for offset in range(0, len(pool), 32):
            xs, ys, locations, weights_q = zip(*pool[offset : offset + 32])
            batch = codec.batch(xs, device)
            target = pad_sequence(ys, batch_first=True, padding_value=-100).to(device)
            memory, mask = model.encode(batch)
            logits = model.generate(memory, mask, target[:, :-1].clamp_min(0))
            token = F.cross_entropy(logits.transpose(1, 2), target[:, 1:], reduction="none")
            sequence = token.sum(1) / (target[:, 1:] != -100).sum(1)
            labels = torch.tensor([int(bool(s)) for s in locations], device=device)
            mode = F.cross_entropy(model.copy(memory[:, 0]), labels, reduction="none")
            boundaries = torch.full((len(xs), 2, batch.shape[1]), False, dtype=torch.bool)
            for j, pairs in enumerate(locations):
                for i, k in pairs:
                    boundaries[j, 0, i] = boundaries[j, 1, k] = True
            scores = model.span(memory).transpose(1, 2).masked_fill(mask[:, None, :], -1e5)
            span = (
                -scores.log_softmax(-1).masked_fill(~boundaries.to(device), -1e5).logsumexp(-1).mean(1)
                * labels
            )
            w = torch.tensor(weights_q, device=device)
            loss = ((sequence + 0.45 * mode + 0.5 * span) * w).sum() / w.sum()
            opt.zero_grad(set_to_none=True)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            opt.step()
            totals.append(loss.detach())
        schedule.step()
        history.append(float(torch.stack(totals).mean()))
        if epoch % 5 == 0:
            print(epoch + 1, history[-1], flush=True)
    head = {
        k: v.cpu()
        for k, v in model.state_dict().items()
        if k.split(".")[0] in {"decoder", "out", "copy", "span"}
    }
    torch.save(head, dest / "formula.pt")
    save(
        dest / "train.json",
        {
            "counts": len(pool),
            "extra": len(additions),
            "epochs": epochs,
            "loss": history,
            "parameters": sum(t.numel() for t in head.values()),
            "decisions": checksum(weights),
            "weights": checksum(dest / "formula.pt"),
        },
    )


def grammar(index, types):
    table = {}
    for word, (typ, children) in {**index.syntax, **{k: (t, ()) for k, t in types.items()}}.items():
        if typ in index.operators:
            typ, children = index.operators[typ]
        if typ not in {"var", "term", "wff"}:
            continue
        table.setdefault(typ, {})[word] = children
        if typ == "var":
            table.setdefault("term", {})[word] = ()
    return table


class Proposer:
    def __init__(self, root, model, codec, device, index, parser):
        self.model, self.codec, self.device = model, codec, device
        self.index, self.parser = index, parser
        file = root / "decoder" / "formula.pt"
        manifest = read(file.with_name("train.json"))
        if (
            checksum(file) != manifest["weights"]
            or checksum(root / "fit" / "decisions.pt") != manifest["decisions"]
        ):
            raise ValueError("incompatible generator checkpoint")
        model.attach_decoder(len(codec.tok))
        head = torch.load(file, map_location="cpu", weights_only=True)
        if any(k.split(".")[0] not in {"decoder", "out", "copy", "span"} for k in head):
            raise ValueError("unexpected encoder weights")
        model.load_state_dict({**model.state_dict(), **head})
        model.to(device).eval()

    def decode(self, obs, memory, mask):
        allowed = grammar(self.index, obs["variable_types"])
        ids, result, stack = [self.codec.tok.bos_id], [], ["wff"]
        while stack and len(result) < 64:
            typ = stack.pop()
            choices = [
                w
                for w, children in allowed.get(typ, {}).items()
                if all(t in allowed for t in children) and len(children) + len(stack) + len(result) < 64
            ]
            if not choices:
                return ""
            logits = self.model.generate(memory, mask, torch.tensor([ids], device=self.device))[0, -1]
            idx = int(logits[[self.codec.ids[w] for w in choices]].argmax())
            word = choices[idx]
            stack.extend(reversed(allowed[typ][word]))
            ids.append(self.codec.ids[word])
            result.append(word)
        return " ".join(result) if not stack else ""

    @torch.inference_mode()
    def __call__(self, obs, target, visible):
        start = perf_counter_ns()
        x, offsets = self.codec.state(obs)
        memory, mask = self.model.encode(self.codec.batch([x], self.device))
        score = self.model.span(memory)[0].cpu()
        valid = Indexed(self.index, target)
        excluded = {obs["goal"], *obs["premises"]}
        choices = {}
        for j, formula in enumerate([target.conclusion, *(h.expr for h in target.hypotheses)]):
            for i, node in enumerate(formula.args[0].walk()):
                text = str(node)
                if text not in excluded and valid.accepts(node, "wff"):
                    pos = offsets[j][0] + i
                    value = float(score[pos, 0] + score[pos + len(text.split()) - 1, 1])
                    choices[text] = max(choices.get(text, -1e6), value)
        copied = max(choices, key=choices.get) if choices else ""
        use_copy = bool(copied) and bool(self.model.copy(memory[:, 0]).argmax())
        generated = "" if use_copy else self.decode(obs, memory, mask)
        formula = copied if use_copy else generated
        if not formula or formula in excluded:
            formula = copied

        def accept(text):
            if not text:
                return False
            h = self.model.encode(self.codec.batch([self.codec.state(obs, text)[0]], self.device))[0]
            return bool(self.model.gate(h[:, 0]).argmax())

        return {
            "formula": formula,
            "span": copied,
            "decoded": generated,
            "try": accept(formula),
            "try_span": accept(copied),
            "us": round((perf_counter_ns() - start) / 1000),
        }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("dest", type=Path)
    p.add_argument("--device", default="cuda" if torch.cuda.is_available() else "cpu")
    a = p.parse_args()
    fit(a.root, a.dest, a.device)
