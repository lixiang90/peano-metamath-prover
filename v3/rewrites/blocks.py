"""Propose an intermediate sum, then prove the products equivalent.

For a distributed input, select a witness from the public polynomial.
Distribute that witness once, aligning the sum by opaque monomial keys.
Every lifted action and the reversed distribution are charged. No draft
solutions or reference lengths are inspected to choose a particular witness.
"""

from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
from time import perf_counter
import argparse

from v3.generic.study import save
from v3.reuse.assets import checksum, write
from .algebra import expanded
from .critic import value
from .generate import load, question
from .normalize import Exhausted, Plan
from .projection import borrow
from .regroup import transform, distributed
from .terms import SYMBOLS, Question, advance, inverse, parts
from .witnesses import destinations, estimate, flat, proposals


def layout(t, alphabet):
    term = []
    positions = []

    def visit(s, index):
        positions.append(index)
        if s[0] == "+":
            term.append("+")
            x, y = parts(s)
            visit(x, index + 1)
            visit(y, index + 1 + len(x))
        else:
            (key,) = expanded(s)
            term.append(alphabet[key])

    visit(t, 0)
    return "".join(term), positions


@dataclass
class Bridge:
    before: list
    after: list
    left: str
    right: str
    end: str
    stage: str

    @property
    def overhead(self):
        return len(self.before) + len(self.after)

    def finish(self, q, outcome, cap):
        paid = self.overhead + outcome["expanded"]
        path = outcome["path"]
        if path is not None:
            path = self.before + path + self.after
            if q.replay(path) != self.end or len(path) > paid:
                raise ValueError("failed to lift an intermediate sum")
        if paid > cap:
            raise ValueError("overspent")
        return dict(
            path=path,
            expanded=paid,
            edges=self.overhead + outcome["edges"],
            overhead=self.overhead,
            branch=self.stage,
            destination=self.end,
            intermediate=self.left,
            subgoal=self.right,
        )


def arrange(q, end, cap):
    if (
        not flat(q)
        or q.kind != "square"
        or expanded(end) != expanded(q.start)
        or not q.done(end)
    ):
        raise ValueError("a distributed square and a matching witness are required")
    book = Plan(cap, 95)
    rhs = distributed(book, end, 0, book.actions)
    undo = list(map(inverse, reversed(book.actions)))
    book.actions.clear()
    alphabet = {m: k for m, k in zip(sorted(set(expanded(rhs))), SYMBOLS)}
    if len(alphabet) != len(set(expanded(rhs))):
        raise ValueError("too many distinct monomials")
    a, _ = layout(q.start, alphabet)
    b, _ = layout(rhs, alphabet)
    transform(book, a, b)
    before = []
    t = q.start
    for code in book.actions:
        small, position = layout(t, alphabet)
        i, law = divmod(code, 10)
        if law not in (0, 2, 3):
            raise ValueError("the outer sum changed a product")
        lifted = 10 * position[i] + law
        t = advance(t, lifted)
        before.append(lifted)
        if layout(t, alphabet)[0] != advance(small, code):
            raise ValueError("incorrect offset")
    if layout(t, alphabet)[0] != b or book.used != len(undo) + len(before):
        raise ValueError("layout failure")
    return Bridge(before, undo, t, rhs, end, "blocks")


def ranked(batch, planner, device):
    import torch
    from .rank import padded
    from .witnesses import OPTIONS

    rows = [proposals(q) for q in batch]
    x, mask = padded([v for row in rows for _, v in row], list(map(len, rows)))
    with torch.inference_mode():
        costs = planner(
            torch.from_numpy(x).to(device), torch.from_numpy(mask).to(device)
        )
        indices = costs.flatten(1).argmin(1).tolist()
    return [row[i // len(OPTIONS)][0] for row, i in zip(rows, indices, strict=True)]


def align(a, b, cap):
    p = Plan(cap, 95)
    try:
        transform(p, a, b)
        return dict(path=p.actions, expanded=p.used, edges=p.used)
    except Exhausted:
        return dict(path=None, expanded=p.used, edges=p.used)


def products(left, right, offset=0):
    """Pair the product trees under a common addition skeleton."""
    if left == right:
        return
    if left[0] == "+" and right[0] == "+":
        a, b = parts(left)
        u, v = parts(right)
        yield from products(a, u, offset + 1)
        yield from products(b, v, offset + 1 + len(a))
    else:
        if "+" in left or "+" in right or expanded(left) != expanded(right):
            raise ValueError("different monomial blocks")
        yield offset, Question("equal", left, right)


def pieces(entries, batch, cap, net, answers, method):
    """Solve local blocks successively while debiting one shared graph budget."""
    from .predict import METHODS, frontier
    from .terms import moves

    work = {}
    for i, j in entries:
        work[i] = [
            j,
            iter(products(j.left, j.right)),
            dict(path=[], expanded=0, edges=0),
            0,
            None,
        ]
    while work:
        active = []
        for i in list(work):
            job, tasks, part, offset, f = work[i]
            if f is None or not f.live:
                if f is not None:
                    r = f.result()
                    part["expanded"] += r["expanded"]
                    part["edges"] += r["edges"]
                    if r["path"] is None:
                        part["path"] = None
                    else:
                        part["path"].extend(code + 10 * offset for code in r["path"])
                remaining = cap - job.overhead - part["expanded"]
                item = next(tasks, None)
                if item is not None and remaining == 0:
                    part["path"] = None
                if item is None or part["path"] is None:
                    answers[i] = job.finish(batch[i], part, cap)
                    del work[i]
                    continue
                offset, q = item
                f = frontier(q, METHODS[method], remaining, 95)
                work[i][3:] = offset, f
            active.append(f)
        if active:
            queries = [f.query() for f in active]
            options = [list(moves(t)) for _, t in queries]
            scores, values = net.evaluate(queries, options)
            for f, opts, score, value in zip(
                active, options, scores, values, strict=True
            ):
                f.expand(opts, score, value)


def solve(batch, cap, neural=None, planner=None, device=None, local="", selection=None):
    targets = (
        [selection(q) for q in batch]
        if selection
        else (
            ranked(batch, planner, device)
            if planner is not None
            else [min(destinations(q), key=lambda end: estimate(q, end)) for q in batch]
        )
    )
    answers = [None] * len(batch)
    buckets = defaultdict(list)
    for i, (q, end) in enumerate(zip(batch, targets, strict=True)):
        try:
            job = arrange(q, end, cap)
        except Exhausted:
            answers[i] = dict(path=None, expanded=cap, edges=cap)
            continue
        available = cap - job.overhead
        if neural is None or not available or job.left == job.right:
            part = align(job.left, job.right, available)
            answers[i] = job.finish(q, part, cap)
        else:
            buckets[available].append((i, job))
    if local:
        pieces(
            [a for group in buckets.values() for a in group],
            batch,
            cap,
            neural,
            answers,
            local,
        )
        return answers
    for remaining, entries in buckets.items():
        from .predict import solve as predict

        targets = [Question("equal", j.left, j.right) for _, j in entries]
        decoded = predict(targets, ["parts"], remaining, neural)
        for (i, j), r in zip(entries, decoded, strict=True):
            answers[i] = j.finish(batch[i], r["results"]["parts"], cap)
    return answers


def run(a):
    folder = a.root / "runs" / a.name
    folder.mkdir(exist_ok=False, parents=True)
    rows = load(a.root / "data", a.split, visible=True)
    net = planner = None
    if a.weights:
        import torch
        from .network import load_policy
        from .predict import Inference
        from .rank import restore

        torch.set_num_threads(2)
        device = torch.device(a.device)
        state = torch.load(a.weights, map_location="cpu", weights_only=True)
        if "planner" in state:
            planner = restore(state["planner"], device)
        net = Inference(load_policy(a.weights, device), device)
    symbolic = {
        "symbolic",
        "mirror",
        "borrowSymbolic",
        "borrowMirror",
        "valueSymbolic",
        "valueMirror",
    }
    layout_only = {"layout", "borrowLayout", "rankedLayout", "valueLayout", "netLayout"}
    neural = {
        "neural",
        "piece",
        "pieceFirst",
        "borrow",
        "borrowLocal",
        "value",
        "valueWhole",
        "manualValue",
        "netLayout",
    }
    local = {
        "piece",
        "symbolic",
        "borrowLocal",
        "borrowSymbolic",
        "value",
        "manualValue",
        "valueSymbolic",
    }
    ranked_by_steps = {"value", "valueWhole", "netLayout"}
    ranked_by_similarity = {
        "valueLayout",
        "valueSymbolic",
        "valueMirror",
        "manualValue",
    }
    valid = neural if net else symbolic | {"layout", "borrowLayout", "valueLayout"}
    if planner:
        valid.update(["rankedLayout", "rankedNeural"])
    if not set(a.methods) <= valid:
        raise ValueError("incompatible scorers")
    ctrl = None
    if symbolic.intersection(a.methods):
        from .hand import Symbolic

        ctrl = Symbolic()
    stats = Counter()
    start = perf_counter()
    answers = []
    counts = Counter()
    for i in range(0, len(rows), a.batch):
        batch = list(map(question, rows[i : i + a.batch]))
        output = [dict(id=q.key(), results={}) for q in batch]
        scores = {}
        for name in a.methods:
            select = borrow if name.startswith("borrow") else None
            if name in ranked_by_steps | ranked_by_similarity:
                evaluator = net if name in ranked_by_steps else None
                if evaluator not in scores:
                    before = net.nodes if net else 0
                    scores[evaluator] = value(batch, evaluator)
                    counts["ranking"] += (net.nodes if net else 0) - before
                select = scores[evaluator].__getitem__
            scorer = ctrl if name in symbolic else net
            if name in layout_only:
                scorer = None
            method = "balance" if name in local else ""
            if name == "pieceFirst":
                method = "first"
            decoded = solve(
                batch,
                a.budget,
                scorer,
                planner if name.startswith("ranked") else None,
                a.device,
                method,
                select,
            )
            for row, r in zip(output, decoded, strict=True):
                row["results"][name] = r
                stats[name] += int(r["path"] is not None)
        answers.extend(output)
        print(len(answers), dict(stats), round(perf_counter() - start, 1), flush=True)
    write(folder / "predictions.jsonl", answers)
    save(
        folder / "plan.json",
        dict(
            split=a.split,
            methods=a.methods,
            budget=a.budget,
            batch=a.batch,
            limit=95,
            seconds=perf_counter() - start,
            total_network_rows=net.nodes if net else 0,
            ranking_rows=counts["ranking"],
            weights=checksum(a.weights) if a.weights else None,
            public=checksum(a.root / "data" / (a.split + ".public.jsonl")),
            predictions=checksum(folder / "predictions.jsonl"),
        ),
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("split")
    p.add_argument("name")
    p.add_argument("--weights", type=Path)
    p.add_argument("--device", default="cuda")
    p.add_argument("--methods", nargs="+", required=True)
    p.add_argument("--budget", type=int, default=96)
    p.add_argument("--batch", type=int, default=128)
    run(p.parse_args())
