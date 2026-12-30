"""Certify each remaining useful formula in a complete delayed diagnostic.

The public certificate includes the complete dependency closure. We also
reproduce the failed withdrawal under the then-current local search budget.
"""

import argparse
import gc
import gzip
from pathlib import Path
from tempfile import TemporaryDirectory

from .chronicle import agenda_for, checked_blocks, verify
from .core import Arena, Claim, Game
from .delayed import load_events
from .horizon import materialize, label
from .prune import parse, closure
from .records import EXE, guard, check_time, read, checksum, load, write, key
from .revisit import solve_task
from .sieve import visible
from .value_story import display, short


def document(a, history, item, arm, tmp):
    n = item["name"]
    seed = item["seed"]
    folder = a.root / (a.study + "Lag") / history["name"]
    rounds = load_events(folder)
    alternatives = [
        r
        for r in load(folder / "without.jsonl.gz")
        if r["hidden"] == n and r["cited"] and not r["steps"]
    ]
    if len(alternatives) != item["needed"]:
        raise ValueError("incorrect delayed count")
    trial = max(alternatives, key=lambda x: (x["lag"], x["target"]))
    g = rounds[trial["g"] - 1]
    row = next(r for r in g["records"] if r["id"] == trial["target"])
    older = rounds[item["generation"] - 1]
    original = next(r for r in older["records"] if label(r) == n)
    if (
        n not in older["kept"]
        or n not in row["steps"]
        or original["q"] != item["statement"]
        or trial["g"] - item["generation"] != trial["lag"]
    ):
        raise ValueError("unknown discovery path")
    world = a.root / ("shuffled" if a.study == "shuffle" else "tail") / history["name"]
    path = tmp / "history.mm"
    materialize(a.initial, world, path, trial["g"] - 1)
    if checksum(path) != g["parent"]:
        raise ValueError("incorrect library for historical goal")
    lib = Arena(a.base, path, strict=False)
    goal = Claim.read(row["q"])
    if not Game(lib, goal).complete(row["steps"]):
        raise ValueError("missing proof of use")
    restricted = visible(lib, set(lib.labels) - {n})
    ag = agenda_for(restricted, agenda_for(lib).tools.maps)
    outcome = solve_task(ag, row, allow_missing=True)
    if outcome["steps"] or outcome["trials"] != trial["trials"]:
        raise ValueError("withdrawal did not reproduce")
    target = "usage." + row["id"]
    code = checked_blocks(lib, [(target, goal, row["steps"])])[target]
    base = a.initial.read_bytes()
    body, deps = parse(base, path.read_bytes() + code)
    keep = closure([target], deps)
    if n not in keep or n not in deps[target]:
        raise ValueError("new formula did not contribute")
    proof = tmp / "closure.mm"
    proof.write_bytes(base + b"".join(b for k, b in body.items() if k in keep))
    check = verify(proof)
    name = f"{arm}-{seed}-{short(n)}.mm.gz"
    dest = a.out / name
    dest.write_bytes(gzip.compress(proof.read_bytes(), compresslevel=7, mtime=0))
    lib.compile.cache_clear()
    return dict(
        arm=arm,
        seed=seed,
        rule=n,
        born=item["generation"],
        used=trial["g"],
        statement=item["statement"],
        target=row["q"],
        id=row["id"],
        kept=label(row) in g["kept"],
        needed=item["needed"],
        withdrawal=trial,
        ancestry={k: v for k, v in deps.items() if k in keep},
        source=checksum(world / "world.json"),
        credit=checksum(folder / "report.json"),
        file=name,
        compressed=checksum(dest),
        certificate=check,
    )


def collect(a):
    guard(a.base, a.initial, a.root, a.source, a.out, EXE)
    hist = read(a.root / (a.study + "Audit.json"))
    if hist["origin"] != checksum(a.initial):
        raise ValueError("wrong initial library")
    data = read(a.source)["results"][a.study]
    a.out.mkdir(exist_ok=False, parents=True)
    entries = []
    for arm in ("value", "short"):
        for item in data[arm]["details"]:
            if not (item["result"] == "new" and item["needed"]):
                continue
            check_time()
            h = hist["worlds"][arm][str(item["seed"])]
            with TemporaryDirectory(dir=a.out) as tmp:
                e = document(a, h, item, arm, Path(tmp))
                entries.append(e)
                print(e["seed"], arm, e["born"], e["used"], e["needed"], flush=True)
                gc.collect()
    write(a.out / "examples.json", {a.study: key(data), "cases": entries})
    lines = [
        "# 打乱候选后的跨代使用实例" if a.study == "shuffle" else "# 第四代新公式在后两代的使用",
        "",
        "以下列出该组所有通过语法排除且至少造成一次后两代撤回损失的入库记录。"
        "对每条取发生得最晚的一次损失，同代按题目标识打破平局。"
        "各证书包括完整起点、该证明所用到的历代发现和最后的目标。"
        "每个例子都按当时的库重做了隐藏动作后的失败搜索。",
        "",
        "保留精确类型的形式证明。语法新颖性只说明在拟合候选中未被所用检查识别，"
        "不保证独立性、不可约性或数学原创性。次数是在自生题上的损失，不能相加为外测净收益。",
        "",
        "| 策略 | 种子 | 入库 → 使用 | 自主发现 | 后续目标 | 两代内撤回损失 | 证明 |",
        "| --- | --- | --- | --- | --- | ---: | --- |",
    ]
    for c in entries:
        label_name = "短式" if c["arm"] == "short" else "长期价值"
        lines.append(
            f"| {label_name} | {c['seed']} | {c['born']} → {c['used']} | "
            f"`{display(c['statement'])}` | `{display(c['target'])}` | {c['needed']} | [核验]({c['file']}) |"
        )
    (a.out / "README.md").write_text("\n".join(lines) + "\n", encoding="utf8", newline="\n")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for k in ("base", "initial", "root", "source", "out"):
        p.add_argument(k, type=Path)
    p.add_argument("--study", choices=("shuffle", "tail"), default="shuffle")
    collect(p.parse_args())
