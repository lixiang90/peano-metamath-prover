"""Single public interface for learned and symbolic search, including formal replay."""

import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from time import perf_counter

from .core import Arena, Claim, Game, export, label_for
from .records import check_time, checksum, dump, guard, load, write
from .search import engine, run


def panel(path):
    rows = list(load(path))
    seen = set()
    for r in rows:
        if set(r) != {"id", "q"} or r["id"] in seen:
            raise ValueError("nonpublic or duplicated job")
        q = Claim.read(r["q"])
        if q.identity() != r["id"]:
            raise ValueError("public fingerprint mismatch")
        seen.add(r["id"])
    return [(r["id"], Claim.read(r["q"])) for r in rows]


class Model:
    def __init__(self, lib, checkpoint, device="cuda"):
        import torch
        from .network import restore
        from .features import Codec

        self.codec = Codec(lib)
        torch.set_num_threads(1)
        self.device = torch.device(device)
        self.gpu = self.device.type == "cuda"
        self.net = restore(checkpoint, self.device, self.codec.fingerprint)
        with torch.inference_mode():
            self.bank = torch.tensor(self.codec.schema, device=self.device)
            self.encoded = self.net.rule(self.bank)

    def scores(self, batch, benefit=0.0, prior=0.0):
        import torch
        from .network import prepare
        from .features import allocate, insert

        maxlen = max(len(e[0][0]) for e in batch)
        slots = max(len(e[0][1]) for e in batch)
        x = allocate(len(batch), maxlen, slots)
        for i, (entry, _) in enumerate(batch):
            insert(x, i, entry)
        with torch.inference_mode():
            b = prepare(x, self.device)
            logits, v, c = self.net(
                **{k: b[k] for k in ("x", "a", "valid", "f")}, bank=self.bank, encoded=self.encoded
            )
            out = (logits + benefit * (v.sigmoid() - c.sigmoid())).cpu().tolist()
        return [
            [z - prior * o.cost for z, o in zip(v, options)]
            for v, (_, options) in zip(out, batch, strict=True)
        ]


def guided(queries, lib, policy, a):
    out = {}
    count = Counter()
    for i in range(0, len(queries), a.batch):
        check_time(a.out)
        current = []
        for k, q in queries[i : i + a.batch]:
            iterator = engine(Game(lib, q), limit=a.limit, work=a.work, mode="policy")
            current.append((k, iterator, None))
        while current:
            todo = []
            requests = []
            for k, it, values in current:
                try:
                    game, s, options = it.send(values)
                except StopIteration as e:
                    out[k] = e.value.row()
                    continue
                e = policy.codec.features(game, s, options)
                count["decisions"] += 1
                count["elided"] += int(e[2])
                todo.append((k, it))
                requests.append((e, options))
            current = []
            if requests:
                count["network_calls"] += 1
                scores = policy.scores(requests, a.benefit, a.prior)
                current = [(k, it, v) for (k, it), v in zip(todo, scores, strict=True)]
    return out, dict(count)


def symbolic(mode, lib, q, limit, work):
    if mode == "split":
        game = Game(lib, q)
        x = run(game, limit=limit // 2, work=work // 2)
        if x.won:
            return x.row()
        y = run(game, limit=limit - x.expanded, work=work - x.work, mode="short")
        return y.row() | dict(expanded=x.expanded + y.expanded, work=x.work + y.work)
    return run(Game(lib, q), limit=limit, work=work, mode=mode).row()


def init_worker(base, extra):
    global LIB
    guard(base, *([extra] if extra else []))
    LIB = Arena(base, extra)


def worker(args):
    k, q, modes, limit, work = args
    res = {}
    for mode in modes:
        t = perf_counter()
        answer = symbolic(mode, LIB, q, limit, work)
        res[mode] = answer | {"ms": round(1000 * (perf_counter() - t), 4)}
    return k, res


def stats(data):
    return dict(
        n=len(data),
        solved=sum(x["won"] for x in data.values()),
        expanded=sum(x["expanded"] for x in data.values()),
        work=sum(x["work"] for x in data.values()),
        steps=sum(len(x["path"]) for x in data.values()),
        reasons=Counter(x["reason"] for x in data.values()),
    )


def study(a, additional=None, inputs=()):
    model_files = [(f.parent.name if f.name == "best.pt" else f.stem, f) for f in a.models]
    guard(a.base, a.queries, a.out, *a.models, *inputs, *([a.extra] if a.extra else []))
    check_time()
    a.out.mkdir(parents=True, exist_ok=False)
    lib = Arena(a.base, a.extra)
    queries = panel(a.queries)
    if a.count:
        queries = queries[: a.count]
    methods = list(a.methods)
    info = dict(
        library=lib.base,
        queries=checksum(a.queries),
        limit=a.limit,
        work=a.work,
        checks={n: checksum(f) for n, f in model_files},
        methods=methods,
        batch=a.batch,
        benefit=a.benefit,
        prior=a.prior,
        results={},
    )
    if additional is not None:
        info["controls"] = additional[0]
    write(a.out / "inputs.json", info)
    print("public panel", len(queries), "rules", len(lib.rules), flush=True)
    registry = {}
    truth = dict(queries)

    def submit(name, data, **extra):
        if set(data) != set(truth) or name in info["results"]:
            raise ValueError("incomplete or duplicate evaluation")
        for k, v in data.items():
            if v["expanded"] > a.limit or v["work"] > a.work or v["won"] != bool(v["path"]):
                raise ValueError("over budget or missing evidence")
            if v["won"]:
                q = truth[k]
                lab = label_for(q, v["path"])
                registry[lab] = (lab, q, v["path"])
                v["label"] = lab
        path = a.out / (name + ".jsonl.gz")
        dump(path, ({"id": k, **v} for k, v in data.items()))
        rec = stats(data) | extra | dict(sha=checksum(path))
        info["results"][name] = rec
        print(name, rec["solved"], rec["expanded"], extra, flush=True)
        write(a.out / "interim.json", info)

    if methods:
        answer = {name: {} for name in methods}
        tasks = [(k, q, methods, a.limit, a.work) for k, q in queries]
        with ProcessPoolExecutor(
            a.workers, initializer=init_worker, initargs=(a.base, a.extra)
        ) as pool:
            for k, r in pool.map(worker, tasks, chunksize=6):
                check_time(a.out)
                for m, v in r.items():
                    answer[m][k] = v
        for m, d in answer.items():
            submit(m, d, cpu_task_seconds=round(sum(v["ms"] for v in d.values()) / 1000, 3))
    for name, f in model_files:
        policy = Model(lib, f, a.device)
        before = perf_counter()
        data, counts = guided(queries, lib, policy, a)
        submit(name, data, search_s=round(perf_counter() - before, 3), **counts)
    if additional is not None:
        for name, policy in additional[1](lib):
            before = perf_counter()
            data, counts = guided(queries, lib, policy, a)
            submit(name, data, search_s=round(perf_counter() - before, 3), **counts)
    info["certificate"] = export(lib, a.out / "solutions.mm", registry.values())
    write(a.out / "summary.json", info)
    print("unique proofs", len(registry), flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("base", type=Path)
    p.add_argument("queries", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("--extra", type=Path)
    p.add_argument("--models", type=Path, nargs="*", default=[])
    p.add_argument("--methods", nargs="*", default=["heuristic", "short", "split"])
    p.add_argument("--limit", type=int, default=24)
    p.add_argument("--work", type=int, default=16000)
    p.add_argument("--benefit", type=float, default=0)
    p.add_argument("--prior", type=float, default=0)
    p.add_argument("--count", type=int, default=0)
    p.add_argument("--workers", type=int, default=6)
    p.add_argument("--device", default="cuda")
    p.add_argument("--batch", type=int, default=128)
    study(p.parse_args())
