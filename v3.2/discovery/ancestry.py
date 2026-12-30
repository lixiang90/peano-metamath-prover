"""Re-run all historical interventions and write a human-readable proof ledger.

Only the post-experiment display uses conventional mathematical notation.
"""

from argparse import ArgumentParser
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory

from .bundle import unpack, TRACKS
from .core import Arena, Claim
from .finite import Agenda
from .interfaces import Tools
from .prune import parse
from .records import check_time, checksum, guard, load, read, text
from .reproduce import sealed
from .revisit import solve_task


def render(t):
    if not isinstance(t, tuple):
        return {"lv0": "x", "lv1": "y", "lv2": "z"}.get(t, str(t))
    op, *args = t
    values = [render(a) for a in args]
    if op == "=" and len(args) == 2:
        return " = ".join(values)
    if op in ("+", "*") and len(args) == 2:
        return "(" + (" + " if op == "+" else " · ").join(values) + ")"
    return str(op) + "(" + ", ".join(values) + ")"


def replay(job):
    root, pos, name = job
    guard(root)
    path = root / name
    start = root / "autoBasis/relay.mm"
    line = read(path / "lineage.json")
    final = path / "shelf6/snapshot.mm"
    blocks, dependencies = parse(start.read_bytes(), final.read_bytes())
    ledger = root / f"rollback{pos}/rollback.jsonl.gz"
    meta = read(ledger.parent / "summary.json")
    if meta["archive"] != checksum(ledger) or meta["source"] != checksum(path / "lineage.json"):
        raise ValueError("wrong rollback ledger")
    rows = {e["label"]: e for e in load(ledger)}
    if rows.keys() != blocks.keys() or rows.keys() != line["retained"].keys():
        raise ValueError("incomplete retained set")

    def system(lib):
        return Agenda(Tools(Arena(root / "autoBasis", lib)))

    initial = earlier = original = system(start)
    results = []
    proofs = []
    for i, stage in enumerate(line["rounds"], 1):
        check_time()
        folder = path / f"batch{i}"
        cfg = read(folder / "summary.json")
        if cfg["library"] != original.tools.lib.base or cfg["ledger"] != checksum(
            folder / "ledger.jsonl.gz"
        ):
            raise ValueError("changed search budget or input")
        cases = {c["id"]: c for c in load(folder / "ledger.jsonl.gz")}
        for lab in stage["kept"]:
            row = rows[lab]
            key = lab.split(".", 1)[1]
            c = cases[key]
            q = Claim.read(c["q"])
            calls = Counter(dependencies[lab])
            newest = set(line["rounds"][i - 2]["kept"]) if i > 1 else set()
            info = line["retained"][lab]
            if (
                q.identity() != key
                or c["q"] != row["q"]
                or c["q"] != info["q"]
                or row["generation"] != i
                or info["generation"] != i
                or calls != row["earlier"]
                or calls != info["earlier"]
                or sorted(newest.intersection(calls)) != row["direct"]
                or row["steps"] != c["trials"][-1]["steps"]
            ):
                raise ValueError("certificate and lineage disagree")
            job = dict(
                q=c["q"],
                source=c["trials"][0]["source"],
                config={k: cfg[k] for k in ("cap", "rounds", "preference")},
            )
            current = solve_task(original, job)
            first = solve_task(initial, job, allow_missing=True) if i > 1 else current
            rollback = solve_task(earlier, job, allow_missing=True) if i > 2 else first
            if (
                list(current["steps"]) != row["steps"]
                or text(first) != text(row["first"])
                or text(rollback) != text(row["rollback"])
            ):
                raise ValueError("intervention changed")
            if i > 1:
                for mode, trial in (("first", first), ("previous", rollback)):
                    if trial["steps"]:
                        proofs.append((f"{mode}{i}." + key, q, trial["steps"]))
            results.append(
                (
                    lab,
                    i,
                    render(q.goal),
                    len(row["steps"]),
                    calls,
                    bool(first["steps"]),
                    bool(rollback["steps"]),
                )
            )
        earlier = original
        original = system(path / f"shelf{i}/snapshot.mm")
    sealed(root, f"rollback{pos}/rollback.mm", original.tools.lib, proofs, None)
    return results


def build(archive, out, workers):
    out.parent.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory(dir=out.parent) as tmp:
        root = Path(tmp) / "study"
        unpack(archive, root)
        with ProcessPoolExecutor(workers) as pool:
            groups = list(pool.map(replay, [(root, i, n) for i, n in enumerate(TRACKS)]))
    all_rows = [t for group in groups for t in group]
    late = [t for t in all_rows if t[1] > 1]
    title = [
        "# 五条固定轨迹的全部入库记录",
        "",
        "每行是一条系统实际保存的判断。标签列给出 `closed.` 之后的前八位。相同标签在不同轨迹中可有不同证明。所有依赖直接读取自最终 Metamath 证书，再与求解路径核对。依赖列只列本轨迹此前的发现，括号中的乘数为引用次数。`S` 表示后继。",
        "",
        "两次回退使用与原记录相同的目标、绑定和预算。起点列回退到 `relay`，撤一代列撤掉原求解时最近可用的一整代。第一代无需回退。未证只描述这次搜索。符号改写仅供展示。",
        "",
        f"共 {len(all_rows)} 次保留，{len(set(t[0] for t in all_rows))} 个严格题面。第一代以后 {len(late)} 条中，回到起点未能重证 {sum(not t[5] for t in late)} 条，撤一代未能重证 {sum(not t[6] for t in late)} 条。",
        "",
        f"主档案 SHA-256 为 `{checksum(archive)}`。",
    ]
    for name, group in zip(TRACKS, groups, strict=True):
        title.extend(
            [
                "",
                f"## {name}",
                "",
                "| 代 | 标签 | 公式 | 动作 | 直接依赖 | 起点 | 撤一代 |",
                "| ---: | --- | --- | ---: | --- | --- | --- |",
            ]
        )
        for lab, i, q, n, calls, first, previous in group:
            terms = (
                "、".join(k[7:15] + (f" (×{v})" if v > 1 else "") for k, v in calls.items()) or "—"
            )
            left = ("已证" if first else "未证") if i > 1 else "—"
            right = ("已证" if previous else "未证") if i > 1 else "—"
            title.append(f"| {i} | `{lab[7:15]}` | `{q}` | {n} | {terms} | {left} | {right} |")
    out.write_text("\n".join(title) + "\n", encoding="utf8", newline="\n")
    print("reproduced interventions", len(all_rows), len(late))


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("study", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("--workers", type=int, default=2)
    args = p.parse_args()
    build(args.study, args.out, args.workers)
