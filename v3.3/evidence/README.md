# v3.3　证书、公开题面与测量数据

这里保留独立检查结论所需的较小材料。约 30 MiB。所有 `.json.gz` 都是 gzip 压缩的 UTF-8 JSON。数字表可直接打开 [search.csv](results/search.csv) 与 [effects.csv](results/effects.csv)。[复现命令](../RUNBOOK.md)和[研究报告](../RESULTS.md)在上一级。

## 读一条证明

每个示例目录含 `goal.json` 公开题面、`sample.mm` 原公理下的证书、`sample.verified.json` 官方检查记录、`trace.json` 逐步记录。后两者不作为盲测输入。记录中的 `origin` 说明测量坐标及搜索上限，`lemmas` 列出被调用的库条目，`target` 是求得的证明，`expansion` 是在原规则上展开的证明。`parent` 和 `second` 在有猜想父语句时才出现。例子按可读性或诊断价值事后挑选，不是随机样本。

| 主题 | 公开题面 | 记录 | 证书 |
|---|---|---|---|
| 初始共享分支模型 | [题](examples/practice/goal.json) | [记录](examples/practice/trace.json) | [MM](examples/practice/sample.mm) |
| 两条机器引理的后代 | [题](examples/joint/goal.json) | [记录](examples/joint/trace.json) | [MM](examples/joint/sample.mm) |
| 独立问题的双条撤回 | [题](examples/independent/goal.json) | [记录](examples/independent/trace.json) · [掩码](examples/independent/masks.json) | [MM](examples/independent/sample.mm) |
| 后继与相等的传递 | [题](examples/arithmetic/goal.json) | [记录](examples/arithmetic/trace.json) | [MM](examples/arithmetic/sample.mm) |
| 有重复结构的较长程序 | [题](examples/long/goal.json) | [记录](examples/long/trace.json) | [MM](examples/long/sample.mm) |
| 抽象子项 | [题](examples/abstraction/goal.json) | [记录](examples/abstraction/trace.json) | [MM](examples/abstraction/sample.mm) |
| 去掉前提 | [题](examples/deletion/goal.json) | [记录](examples/deletion/trace.json) | [MM](examples/deletion/sample.mm) |
| 同类型子树收缩 | [题](examples/contract/goal.json) | [记录](examples/contract/trace.json) | [MM](examples/contract/sample.mm) |
| 递归使用前几代引理 | [题](examples/recursive/goal.json) | [记录](examples/recursive/trace.json) | [MM](examples/recursive/sample.mm) |
| 去掉 `=` 后的 HOL | [题](examples/trim/goal.json) | [记录](examples/trim/trace.json) | [MM](examples/trim/sample.mm) |
| 两个历史陈述的共同概括 | [题](examples/common/goal.json) | [记录](examples/common/trace.json) | [MM](examples/common/sample.mm) |
| 未见三步局部组合 | [题](examples/newTriple/goal.json) | [记录](examples/newTriple/trace.json) | [MM](examples/newTriple/sample.mm) |

## 全部严格获证的开放猜想

[总索引](discoveries/catalog.json)保留筛选和验证依据。下列每个 `proofs.mm` 是可独立载入的完整数据库。每个 `theorems.json.gz` 包含对应标签、读得懂的陈述、类型化程序、候选来源、选择和新颖性信息。`无前提` 指没有开放逻辑前提，仍可有参数、类型和相异变量约束。`未见` 指完整原始规则序列未出现在指定的机器训练档案。

| 输入 | 严格获证 | 无前提 | 一半预算选中 | 未见序列 | 明细 |
|---|---:|---:|---:|---:|---|
| [PA+](discoveries/pa/proofs.mm) | 60 | 9 | 41 | 60 | [JSON](discoveries/pa/theorems.json.gz) |
| [PA+ 去掉 `=`](discoveries/trim-pa/proofs.mm) | 60 | 7 | 46 | 57 | [JSON](discoveries/trim-pa/theorems.json.gz) |
| [HOL](discoveries/hol/proofs.mm) | 25 | 2 | 22 | 23 | [JSON](discoveries/hol/theorems.json.gz) |
| [HOL 去掉 `=`](discoveries/trim-hol/proofs.mm) | 72 | 5 | 69 | 61 | [JSON](discoveries/trim-hol/theorems.json.gz) |
| [QL](discoveries/ql/proofs.mm) | 30 | 0 | 29 | 28 | [JSON](discoveries/ql/theorems.json.gz) |
| [NF](discoveries/nf/proofs.mm) | 61 | 9 | 44 | 51 | [JSON](discoveries/nf/theorems.json.gz) |
| [set.mm](discoveries/set/proofs.mm) | 97 | 42 | 72 | 88 | [JSON](discoveries/set/theorems.json.gz) |
| [iset.mm](discoveries/iset/proofs.mm) | 223 | 40 | 105 | 209 | [JSON](discoveries/iset/theorems.json.gz) |
| 合计 | 628 | 114 | 428 | 577 | |

## 发布材料的范围

- [inputs.json](inputs.json)列出各输入的规则数、跳过项、网络参数和库容量。`bases` 与 `trim` 下每个输入只含提取后的声明及其来源摘要。所用的本地原库仍是数学知识的来源，不能把定义称作模型的发明。
- `core/<输入>` 下的 `weights.npz`、`model.json`、`rates.json.gz`、`empirical.json` 是正式求证版本及其经验统计。`openHeads` 是同一表示上的获证预测输出。后续估值试验的临时拟合不是部署用的模型。`library/<输入>.json.gz` 保存四份已证明的可用库，见[使用说明](../RUNBOOK.md)。
- `benchmarks/fair`、`benchmarks/stress`、`benchmarks/testOpen`、`benchmarks/reach` 含按输入排列的公开盲题。`batches.json` 给出每个种子及其题数，不含解法。`exclusions` 是复现实验时需要恢复的开发用题面和形状摘要。用户无须向项目提供任何外部题目。
- [integrity.json](integrity.json)为逐文件哈希，`README.md` 和清单本身除外。受检文件保持原始字节，不要让编辑器修改证书换行。运行 `python v3.3/run.py release verify v3.3/evidence` 做本地复核。

## 怎样查原始统计

| 文件 | 单位和含义 |
|---|---|
| [search.csv](results/search.csv) | 一个实验、题目子集、输入和方法一行。`all` 为汇总，不能与其组成部分相加。列 `uses` 和 `two` 记录使用新规则的题数 |
| [effects.csv](results/effects.csv) | 搜索预设配对。`success` 和 `baseline` 为获证数。`pp low high` 单位均为百分点。`better worse` 按种子计，`p_adjusted` 为本组 Holm 校正 |
| [主盲测](results/fairSummary.json.gz) · [压力试验](results/stressSummary.json.gz) | `field_order` 指定每道题 `results` 的列顺序。`samples` 按输入和种子记录逐题成败及分层。`arms` 为求解器设置 |
| [选题](results/openStrict.json.gz) · [早期筛选](results/strict.json.gz) | `complete` 是所有前提都在展开后使用，`solved` 是有证书。`new_` 只算两类留出变换。`by_seed` 保留统计单位 |
| [分支训练](results/training.json.gz) · [随机初始化复验](results/replication.json) | 每个输入的训练规模、历史和入库摘要，以及更换初始化的结果 |
| [原始价值试验](results/testGame.json.gz) · [自反馈](results/cycleEval.json.gz) | 子集干预和未来问题。前者 `panel` 的 0.0 与 1.0 分别是针对独立背景和候选后代的估值 |
| [组合](results/contact.json.gz) · [上下文](results/context.json.gz) · [延伸](results/demand.json.gz) | 每批获证数、学习信号、预设比较和置信区间。`demand` 的 `endpoints.0` 为两种距离合计 |
| [子集复核](results/crosscheck.json.gz) | `masks` 的位表示可见候选，`wins` 按同一顺序给出每组的 11 个获证数。`first` 为训练，`second` 为评估。`additive60` 除以 60 得到真实单条收益平局时均匀抽取的期望 |
| [撤回](results/withdraw.json) · [闭定理](results/closed.json) | 对已选实例做加入和撤回控制，以及按生成方式统计的闭定理产出和重证 |
| [程序覆盖](results/programs.json) · [局部计数](results/locality.json) · [两步](results/pairs.json) · [三步](results/triples.json) | 已见程序、未见局部结构与有限枚举的覆盖率 |
| [重复计时](results/serialFair.json.gz) · [初始计时](results/serialShelf.json.gz) | 固定机器、批次和交错次序下的在线重跑，含预热与实际运行参数 |
| [面板复核](results/audits.json) · [历史复核](results/archive.json) · [抽查](results/reruns.json) · [异常](results/exceptions.json) | 证书数、输入一致性、重复检查记录。首次失败后有 1 份原始临时文件已丢失，详见研究报告 |
| [删前提复查](results/premises.json.gz) | 独立增量实验，保留每个删前提变体的两次搜索、证明程序及每种输入的官方摘要 |
| [同库重跑](results/fairReplay.json) · [开放题重跑](results/testOpenReplay.json) · [压力重跑](results/stressReplay.json) | 由发布包重新求证得到的汇总、证明摘要和各输入成本 |

`results` 下的 `*Lineage.json.gz` 追踪引理展开前后的计数。`*Novel.json` 为先跑完搜索再排除已知陈述实例的诊断，不能用作预先删题的分母。不同实验中的 `base` 依照对应 `arms` 解释，例如压力试验所有方法均有扩容库。

在项目根目录用 Python 读取配对数据。

```python
import gzip
import json
from pathlib import Path

folder = Path("v3.3/evidence/results")
with gzip.open(folder / "fairSummary.json.gz", "rt", encoding="utf8") as handle:
    result = json.load(handle)
print(result["contrasts"]["all"]["s_policy/s_frequency"])
print(result["systems"]["all"]["pa"]["s_policy"])
```
