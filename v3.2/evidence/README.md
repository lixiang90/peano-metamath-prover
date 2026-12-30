# v3.2 证据索引

[实验记录](../RESULTS.md) · [命令和复现范围](../RUNBOOK.md) · [全部固定轨迹的公式与逐条回退结果](lineage.md)

## 直接可读

- [证明动作数](actions.json) 比较新旧库都能解决的题。`after` 把已证定理调用算成一次动作，`unfolded` 对新规则按证明依赖递归计数。两者均不等于 CPU 耗时。
- [discoveries.mm](discoveries.mm) 是自包含的 PA+ 证明文件，含六个代表性定理及所需依赖，共 88 个 `$p`，未添加公理。配套的 [证明依赖与生成位置](discoveries.json)、[官方日志](discoveries.log)、[校验信息](discoveries.verified.json) 可以独立核对。标签在所有实验完成后选作阅读入口。
- [逻辑层重建](logic.json) 比较九个文件。六代的公共起点为 `autoBasis/relay.mm`，其哈希前缀 `bddd4805ea3f6d2e`。里面包含 93 条机器先行知识。原始零证明起点为 `core/base.mm`，哈希前缀 `e8359b7f73fd226a`。
- [F.npz](F.npz) 是唯一发布权重。[参数信息](F.json) 中的 `sha256` 指这个 NPZ 文件，`source.sha256` 指实验工作区的 PyTorch 文件，`source.hash` 指参数名和张量内容。文件封装不同，张量相同。
- [重新训练](retrain.json)、[独立推理](inference.json)、[主包重放](review.json)、[追加实验重放](controls-replay.json) 分开记录，避免把训练可重复、结论可推导和分布外有效混为一谈。解包和重放请按 [运行指南](../RUNBOOK.md) 操作。

## 数据包

| 文件 | 内容与限制 |
| --- | --- |
| [study.zip](study.zip) · [清单摘要](study.json) | 735 份内容文件，另有逐文件清单。包括关键知识库、训练参数来源、求解记录、证明签发日志、五条主轨迹和原版续跑。排除了冗余的未压缩大证明与部分早期临时样本。 |
| [control.zip](control.zip) · [清单摘要](control.json) | 241 份内容文件，另有逐文件清单。与主包合用，保存同名额随机入库、跨生成器、子树替换、扩大长度及补符号中间项的记录和独立后继测试。 |
| [training.zip](training.zip) · [训练参数与数据指纹](training.json) | 只含五个机器生成的决策表和元数据。`compactMix` 26,000 行、`mixedDev` 2,048 行、`E1Data` 与 `E2Data` 各 6,500 行、`intMix` 24,000 行。行数是训练状态数，跨表有重放，不能当成独立定理数。 |

## 主包里的目录

| 路径 | 含义 |
| --- | --- |
| `core`、`base`、`autoBasis` | 零证明库、早期逻辑接口、用自动搜索证明重新对齐的库 |
| `generations`、`repeatedA`、`repeatedB`、`corrected`、`freshClosure` | 五次固定六代。`lineage.json` 记录每代保存的结论、调用与深度 |
| `batchN/ledger.jsonl.gz`、`batchN/selected.jsonl.gz` | 全部送求解的不同提案和候选结构证明。`selected` 还要过筛选，最终入库看 `shelfN/summary.json` 的 `kept` |
| `rollback0` 到 `rollback4` | 顺序对应上面五条轨迹。针对已经保存的历史发现，分别重跑共同起点和撤销紧邻一代的反事实 |
| `surveyCheck.json`、`jointCheck.json`、`scaleCheck.json` | 三库初测、五库共测、至少四个参数的外推。前两者共用提案流 |
| `gBCheck.json`、`gCCheck.json`、`gDCheck.json`、`gRCheck.json` | 早期四次换库在独立后继提案上的比较。`withdrawB`、`withdrawC` 记录撤单条规则 |
| `blindF`、`applyA`、`applyB`、`applyPrior`、`applyCheck.json` | 综合面板、小库和大库与条件频率的逐题结果。A 为 24 条库，B 为 115 条库 |
| `testcheck.json`、`blindTest1check.json`、`blindTest2check.json`、`syntaxCheck.json` | 早期重证、证明压缩两批保留题、纯语法提案的汇总 |
| `prospectCheck.json`、`order.json`、`ratings.json`、`rankingsCheck.json`、`rankNewCheck.json` | 预先锁定的选题试验，以及五条轨迹的事后排序回测 |
| `K1`、`E1`、`E2`、`F` 与 `approve*.json` | 所选模型的谱系和开发集验收。单次初训 6,000 步，所选 K1 为第 500 步 |

## 附加包里的目录

- `lotteryA`、`lotteryB` 和 `pairedCheck.json` 对应两次同名额抽签及共同的 960 题。主包中的 `joint` 是另外一批 960 题。
- `outside0` 到 `outside2` 是公共起点出题的随机证明图，`outsidePanel`、`otherA`、`otherB` 和 `outsideCheck.json` 记录普通搜索跨生成器的 1,152 题。它们区别于主包 `blindF` 的 1,152 题。
- `substitution` 是单次子树替换的事后分析。只有给整题带来严格压缩的替换才输出额外证明。
- `wider`、`bridge` 是与主包 `continuation` 配对的两条三代支路。`renewCheck.json` 是 768 道后继检验。

## 如何理解“验证过”

`.verified.json` 内有证书、官方程序和日志的 SHA-256。分块验证时还记录前缀和分块。重放程序由题面和动作重新发射字节，核对哈希、证明数、目标、变量条件及证明合法性。若想摆脱对本地日志的信任，可用独立 Metamath 验证器再查自包含证书或重建文件。哈希用于发现改动，本地日志没有外部可信时间戳，也不证明实验设计无偏。
