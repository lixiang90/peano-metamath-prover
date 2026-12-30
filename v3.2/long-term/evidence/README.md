# 证据索引

这批文件只服务于 [跨代价值研究](../README.md)。完整的 PowerShell 命令见[重放说明](../RUNBOOK.md)。

## 先看单个实例

- [一次到第二代才有贡献的使用](example/delayed.json)和[独立 Metamath 证书](example/delayed.mm.gz)。
- [主比较逐条入库](lineage.md)列出 16 个种子、两种主策略的全部发现。公式标签前八位只用于读表，原始事件中使用完整标识。列中的撤回只计四代探索内完整的两代窗口。
- [独立题上的得与失](cases.md)同时展示模型独有和短式独有的获证。每个例子保留单独可核验的证明。
- [第四代的四次陌生入库和后续用法](later/README.md)包括三个不同公式，全部观察到第六代。
- [通过额外语法排查的七项实际使用](novel/README.md)列出打乱候选后满足筛选条件的全部样本。该组先选了自生题上的撤回损失，所以不能用来估计独立问题上的获证率。

## 核对汇总与训练

- [主要成绩与成本](findings.json)由 [synopsis.py](../../discovery/synopsis.py) 从完整记录汇总。`studies` 是各实验的独立测分，`memory`、`extra_memory` 使用额外共同排除，`withdrawals` 和 `exposure` 是自生题，`attribution` 是独立题上逐一撤回的结果。区间和差值存储为比例，乘 100 得百分点。
- [实际部署权重](value/weights.npz)、[特征与训练设置](value/model.json)、[两代验证](value/held.json)和[后两代验证](value/late.json)。需要随机初始化重训时只需解压起点和训练记录。
- [采集审计](audit.json)包含观察机会、迟到贡献和全量撤回抽样。[同式与不同历史](context.json)记录公式频率和上下文对照。

## 压缩记录

[archives](archives) 下每个包都附一个同名的外部摘要文件。包内 `manifest.json` 列出每个文件的字节数和 SHA-256。研究代码按白名单重新建立压缩档，拒绝可执行文件、越界路径、重复文件和超过大小上限的包。所有同名目录均为解压后的相对路径。

| 分包 | 主要内容 |
| --- | --- |
| `basis` | PA+ 起点、推理接口和官方核验日志 |
| `training` | 55 条探索的原始事件、候选池和证明、撤回重试、其他轨迹探测、四代诊断、训练表校验以及各消融的分数和参数说明 |
| `development` | 策略冻结前的开发轨迹和公开题流，复查正式题集的排除范围 |
| `main0`、`main1`、`isolate` | 16 个种子、每种子 12 条正式探索轨迹。`pN` 是全部公开候选，`gN` 是实际求证，`suffix.mm.gz` 只含自起点新增的证明 |
| `original`、`switcher`、`shuffled` | 六代高预算、切换生成器和候选打乱三组独立轨迹 |
| `mainScores`、`origScores`、`switchScores`、`shuffleScores` | 保留抽样流、过滤后的同批目标、单独的证明图见证、各库逐题解答、分机制成绩和引用分解 |
| `cuts`、`switchCuts` | 主比较、切换生成器的库大小与探索 CPU 截断结果 |
| `timeMain`、`timeSwitch` | 在原库前缀基础上，补充包含核验开销的整代时间截断 |
| `memory` | 历史均值表、其 16 条探索及复用主面板的测分 |
| `switchMemory`、`shuffleMemory` | 固定同一张历史表，各 8 条探索和三方共同面板复算 |
| `withdrawals` | 两组主策略入库记录的逐项撤回和同代反向冗余诊断 |
| `tailLag`、`switchLag`、`shuffleLag` | 继续两代后的完整回报、切换生成器和候选打乱的两代回报。`tailLag` 还包括续跑快照和原四代摘要 |
| `mainReplay`、`switchReplay`、`shuffleReplay` | 每个被引用动作在独立题中隐藏后的重试、预测和排序表现 |
| `diagnostics` | 证明图实际搜索跟踪、忽略类型、允许代入及起点收缩后的新颖性诊断 |

同组之间的候选可能不同。成对的外部问题才是可比较分母。动作撤回时保留已获证的后代，一道题可对应多次撤回。原始题面、布尔获证和实际证明路径都可在 `solutions.jsonl.gz` 中核对。

压缩包记录所有成功路径和核验摘要，不逐批保存庞大的临时数据库。复查统计、重做有限搜索、重新编译路径、交给官方核验器是不同的检查。研究中给出的小证书是已经编译的独立实例，直接解压即可核验。
