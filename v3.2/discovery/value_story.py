"""After all testing, render the admitted rules and their verified dependencies."""

import argparse
from collections import Counter
import re
from pathlib import Path

from .ancestry import render
from .core import Claim
from .records import checksum, read

ARMS = {"short": "短式", "value": "长期价值"}
SOURCES = {"behavior": "行为碰撞", "mixed": "语法变异", "graph": "随机证明图"}


def display(fields):
    q = Claim.read(fields)
    statement = render(q.goal)
    if q.facts:
        statement = ", ".join(map(render, q.facts)) + " ⊢ " + statement
    extras = [render(v) + " ∈ " + t for v, t in q.types if t != "term"]
    if extras:
        statement += " 〔" + ", ".join(extras) + "〕"
    return re.sub(r"\blv3\b", "w", statement).replace("|", "¦").replace("`", "′")


def short(name):
    return name.split(".")[-1][:8]


def parents(row):
    return "、".join(short(n) for n in row["parents"]) or "—"


def rule_scores(row):
    p = row["prediction"]
    if not p:
        return "—", "—"
    val = (p[1] + p[2]) / 2
    return f"{p[0] * val:.3f}", f"{val:.3f}"


def ledger(history, post, details):
    doc = [
        "# 主比较逐项入库记录",
        "",
        "按种子、策略、当时实际选择顺序列出。所有证明都以当代之前的知识库为起点。"
        "依赖只列前代自主发现的标签前八位。`S` 表示后继。数学符号只用于展示。",
        "",
        "提案分是即时可证分和条件价值的乘积，入库分是条件价值。引用统计该定理之后所有代的首见非直接证明，"
        "重复调用只记一次。撤回列只看完整的后两代，表示隐藏该动作后未能重证的目标数。"
        "空窗表示还没看到完整的两代。外测列统计共同非直接题的成功证明中实际使用该条规则的题数。"
        "同题可引用多条规则，不能将各行简单相加。",
        "",
        "拟合列按左右交换归并。未见表示拟合的全部公开候选池中没有出现，"
        "见过表示至少作为候选出现过但没有长期标签，监督表示曾作为完整观察窗口的入库项。",
        "",
    ]
    for s in history["seeds"]:
        doc.extend([f"## 种子 {s}", ""])
        for m in ("value", "short"):
            z = history["worlds"][m][str(s)]
            returns = {r["name"]: r for r in post["worlds"][m][str(s)]["records"]}
            freq = Counter()
            for hit in details.get((s, m), []):
                freq.update(set(hit["steps"]))
            doc.extend(
                [
                    f"### {ARMS[m]}　{len(z['discoveries'])} 条",
                    "",
                    "| 代 | 标签 | 命题 | 前代依赖 | 拟合 | 提案分 | 入库分 | 引用 | 撤回 | 外测 |",
                    "| ---: | --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: |",
                ]
            )
            for r in z["discoveries"]:
                n = r["name"]
                status = "未见" if r["new_formula"] else ("见过" if r["new_label"] else "监督")
                needed = returns[n]["critical"] if n in returns else "空窗"
                a, b = rule_scores(r)
                doc.append(
                    f"| {r['generation']} | `{short(n)}` | `{display(r['statement'])}` | "
                    f"{parents(r)} | {status} | {a} | {b} | {r['citations']} | {needed} | {freq[n]} |"
                )
            doc.append("")
    return doc


def case_notes(src):
    docs = [
        "# 同一道新题，为什么一边成功而另一边失败",
        "",
        "每种机制和独有成功方向最多取一个样例。优先选择起点没能证明、依赖较深的题面。"
        "仅作事后解读。每个文件都保留共同起点、用到的自主发现和最终证明，"
        "未使用的发现已删去。证书逐个核验。另一边失败只描述这次有限搜索。",
        "",
        "撤回只隐藏最终证明直接调用的一条动作。其他已获证的规则，包括这些动作的后代，仍然可用。"
        "因此找到替代证明不代表早先的发现没有价值。命题按显示约定简写，精确变量类型与相异条件以证书为准。",
        "",
    ]
    for example in src["cases"]:
        item = example["source"]
        docs.extend(
            [
                f"## {SOURCES[item['mechanism']]} · 只有{ARMS[item['arm']]}获证",
                "",
                f"种子 `{item['seed']}` · 外部目标 `{display(item['q'])}` · "
                f"[核验过的 Metamath 证明](cases/{example['file']})",
                "",
                "| 时点 | 标签 | 命题 | 直接调用的新知识 | 动作数 |",
                "| --- | --- | --- | --- | ---: |",
            ]
        )
        for row in example["chain"]:
            age = "外测" if row["test"] else f"第 {row['generation']} 代"
            docs.append(
                f"| {age} | `{short(row['name'])}` | `{display(row['statement'])}` | "
                f"{parents(row)} | {row['steps']} |"
            )
        docs.append("")
        for z in example["alternatives"]:
            result = f"重证成功，使用 {z['steps']} 个动作" if z["alternative"] else "未能重证"
            docs.append(f"- 隐藏 `{short(z['removed'])}` 后{result}。")
        if not example["alternatives"]:
            docs.append("最终证明没有直接调用新增的动作。有限搜索的候选排序仍可能变化。")
        docs.append("")
    return docs


def run(root, dest):
    from .balance import evaluate

    history = read(root / "mainAudit.json")
    post = read(root / "postAudit.json")
    cases = read(dest / "cases" / "cases.json")
    path = root / "mainScores"
    if post["audit"] != checksum(root / "mainAudit.json") or cases["source"] != checksum(
        root / "mainDetail.json"
    ):
        raise ValueError("not the same experiment")
    plan, values, info = evaluate(path)
    if plan["panel"] != cases["panel"]:
        raise ValueError("wrong external panel")
    table = {}
    for s in history["seeds"]:
        group = {m: k for (seed, j, m), k in values.items() if seed == s and j == 4}
        direct = {i for batch in group.values() for i, r in batch.items() if r["direct"]}
        for m in ARMS:
            table[s, m] = [r for i, r in group[m].items() if i not in direct and r["steps"]]
    detail = read(root / "mainDetail.json")
    for m in ARMS:
        actual = Counter(
            n
            for (s, arm), hits in table.items()
            if arm == m
            for hit in hits
            for n in set(hit["steps"])
            if n.startswith("closed.")
        )
        listed = Counter({n: z["total"] for n, z in detail["rule_counts"][m].items()})
        if actual != listed:
            raise ValueError("incorrect rule counts")
    for name, doc in (("lineage", ledger(history, post, table)), ("cases", case_notes(cases))):
        (dest / (name + ".md")).write_text("\n".join(doc) + "\n", encoding="utf8", newline="\n")
        print(name, len(doc))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("results", type=Path)
    p.add_argument("evidence", type=Path)
    a = p.parse_args()
    run(a.results, a.evidence)
