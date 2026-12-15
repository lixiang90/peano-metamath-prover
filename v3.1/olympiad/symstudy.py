"""Compare independently selected checkpoints on the same diagnostic panels."""

from pathlib import Path
import argparse
import torch

from .coach import restore
from .difference import discover
from .discover import for_quotient, search
from .fit import record, sha
from .symfit import SymNet, SymTask
from .symmetry import datasets, generate, exact
from .residues import fingerprint


@torch.inference_mode()
def compare(out, weights, device="cpu"):
    torch.set_num_threads(2)
    _, dev = datasets(318600, 0)
    # Non-overlap: training x-degree <= 6, each panel has a fixed x-degree.
    seen = set()
    dev["ten"] = [
        generate(319400 + i, 512, *shape, seen)
        for i, shape in enumerate(((5, 1, 48), (5, 2, 70)))
    ]
    dev["four_terms_short"] = [generate(319402, 512, 1, 4, 7, seen, mode="short")]
    public = {"1988": for_quotient(), "2007": discover()[1]}
    results = {}
    for pt in weights:
        model = restore(SymNet, pt, device)
        name = pt.parent.name
        if name in results:
            raise ValueError("duplicate model name")
        scores = SymTask.evaluate(model, dev, device)
        cases = {k: search(v, "model", model) for k, v in public.items()}
        results[name] = dict(
            metrics=scores, cases=cases, sha=sha(pt), features=model.config.features
        )
        print(
            name,
            [v["first"] for v in scores.values()],
            [v["tested"] for v in cases.values()],
            flush=True,
        )
    exact_counts = {}
    for k, batches in dev.items():
        hits = sum(
            exact(row) == tuple(y.tolist())
            for x, ys in batches
            for row, y in zip(x, ys, strict=True)
        )
        exact_counts[k] = dict(first=hits, n=sum(len(x) for x, y in batches))
    record(
        out,
        dict(
            fingerprints={k: fingerprint(v) for k, v in dev.items()},
            exact=exact_counts,
            networks=results,
        ),
    )
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("weights", nargs="+", type=Path)
    parser.add_argument("--device", default="cpu")
    args = parser.parse_args()
    compare(args.out, args.weights, args.device)
