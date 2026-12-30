# v3.3　复现、使用与换库

以下命令都从仓库根目录执行。`v3.3` 中有一个点，因此用入口脚本启动。`run.py` 把单个任务的 Python 搜索路径限制为本目录与仓库 `src`，设置哈希种子、UTF-8 和数值库单线程。不同工作进程可以并行。

## 先确定要复核哪一层

| 想做的事 | 所需材料 | 入口 |
|---|---|---|
| 验证发布包摘要、证明和统计 | 本仓库、Python、NumPy | `run.py release verify` |
| 独立求证一个公开题面 | 同上 | `run.py prove` |
| 复测发布的主要比较 | 同上 | `run.py repanel` |
| 用自己的公理库做一次小型采集和训练 | 另需 PyTorch 和本地 `.mm` | `discover.py` |
| 从头复现研究的主要阶段 | 所有原始库、指定位置的官方程序、PyTorch | `reproduce.py --part all` |

本机实验环境为 Windows、Python 3.12.5、NumPy 2.0.2、PyTorch 2.10.0+cu130、RTX 3090。训练阶段使用 CUDA，采集、合一、求证和发布版推理在 CPU 上完成。测试用 pytest 8.3.2。发布权重采用 NumPy 数组，推理不需要先安装 CUDA。

`--official` 要求本机已有 `outputs/tools/metamath/metamath.exe`。本轮使用本机的 Metamath 0.200.pre。正式采集必须通过官方核验，完整复现实验始终启用此项。普通离线重放和小型试验可以在没有该程序时进行。不要用新的输出覆盖 `v3.3/evidence` 或已有研究目录。

## 1　核查发布包

```powershell
python v3.3/run.py release verify v3.3/evidence
python -m pytest v3.3/tests -q -p no:cacheprovider
```

第一条核对[逐文件 SHA-256 清单](evidence/integrity.json)，载入所有输入和权重，检查每份附加库，独立回编所有 628 条严格证书、12 个例子，核对记录中对应摘要与计数。从各批配对结果重算搜索、选题、受控延伸与组合比较。验证器对 `README.md` 和清单本身不计算递归摘要。它可以发现误改，不能代替可信第三方签名。

直接用本机官方程序复核一份自包含证明，可运行以下 PowerShell 命令。官方程序读取整个文件并检查其中的所有证明。

```powershell
$verifier = (Resolve-Path -LiteralPath outputs/tools/metamath/metamath.exe).Path
Push-Location -LiteralPath v3.3/evidence/discoveries/pa
try {
    @("set scroll continuous","read proofs.mm","verify proof *","exit") | & $verifier
} finally {
    Pop-Location
}
```

也可以让程序一次重新检验所有库和 628 条严格证明以及 12 个示例。它在独立目录逐个调用官方程序，保存新证书与完整日志。原有证书、模型和题面只读。如果出现核验错误会立即中止，方便定位原输入。

```powershell
python v3.3/run.py release verify v3.3/evidence --official-dir outputs/v33-fresh-checks
```

只重编五份 PA+ 例子并重新搜索一次，可用以下命令。

```powershell
python v3.3/reproduce.py outputs/v33-example-check --part replay --official
```

`replay` 重新从 `formal/peano-pa-plus.mm` 提取基础系统，重编五个 PA+ 例子，再从其中一个公开题面独立搜索。没有官方程序时去掉 `--official`。

## 2　求解一个新问题

```powershell
python v3.3/run.py prove v3.3/evidence pa v3.3/evidence/examples/arithmetic/goal.json outputs/v33-neural --models v3.3/evidence/core --library v3.3/evidence/library/pa.json.gz --using large --access smaller
python v3.3/run.py prove v3.3/evidence pa v3.3/evidence/examples/arithmetic/goal.json outputs/v33-freq --models v3.3/evidence/core --library v3.3/evidence/library/pa.json.gz --using large --access smaller --guide frequency --agenda 1.4
python v3.3/run.py prove v3.3/evidence pa v3.3/evidence/examples/arithmetic/goal.json outputs/v33-symbol --library v3.3/evidence/library/pa.json.gz --using large --access smaller --guide none
```

这三个命令的题面和可用知识完全相同。重放的结果分别为模型 9 次展开、39 次试探后成功，频率法和默认符号法均在 9 次展开、34 次试探后达到上限。`report.json` 写入参数、得分和搜索状态。成功时另有 `proof.mm`，只包含实际使用的附加知识、求得的证明以及必要时完全展开的版本。未解时没有假证书。

**文本输入**使用[示例格式](evidence/examples/arithmetic/goal.json)。变量表为本地变量名到类型名的映射。表达式按该库实际记号逐词分隔，省略判断符。`premises` 是待用前提，本文本接口至多六条。`distinct` 是必须相异的变量对。解析器禁止未使用的参数、未知字段、引入新语法和私有解法数据。

```json
{
  "variables": {"v0":"term","v1":"term","v2":"var","v3":"term","v4":"var","v5":"term"},
  "goal": "= v0 v1",
  "premises": ["and = S v2 v3 = v3 S v4", "implies = v2 v4 and = v0 v5 = v5 v1"],
  "distinct": []
}
```

**也可从已封存盲题中选一题。** `--index` 从零开始，按种子递增及批内顺序编号。输出是否成功取决于题面。

```powershell
python v3.3/run.py prove v3.3/evidence trim-hol v3.3/evidence/benchmarks/fair/trim-hol.json.gz outputs/v33-trim --index 30 --models v3.3/evidence/core --library v3.3/evidence/library/trim-hol.json.gz --using large --access smaller --guide cascade --expansions 18 --tests 352
```

输入条件取 `pa hol ql set nf iset trim-pa trim-hol` 之一。模型的基础库摘要必须吻合。`use` 是早期高支持库，`historic` 是保留库，`large` 是同库比较使用的扩容库，`recursive` 是递归抽取库。求证器加载后先检查整条引理依赖链。去掉 `--library`、`--using`、`--access` 可以只用公理。普通模型排序为 `--guide fork`，默认 9 次展开和 176 次试探。`--guide none` 可完全省去 `--models`。

## 3　从公开题面独立重跑

```powershell
python v3.3/run.py repanel v3.3/evidence fair outputs/v33-blind-fair --workers 4
python v3.3/run.py repanel v3.3/evidence testOpen outputs/v33-blind-open --workers 4
python v3.3/run.py repanel v3.3/evidence stress outputs/v33-blind-stress --workers 4
```

可以加 `--official` 逐份调用官方程序，`--keep` 保留重新生成的 `answers.mm`。单独重放一个输入可用 `--systems pa`。`--arms` 接受参数文件中有对应打包库的配置名。每个新的命令使用一个空目录。目标和允许的库先由工作进程读取，求证时不读取原成绩。所有工作进程退出后，主进程才比较逐题成败和各输入的累计成本。`testOpen` 还先提交一半预算的选择，再根据求证结果重算严格获证数。

| 面板 | 默认方法 | 同一发布包在本机重跑 |
|---|---|---|
| `fair` | `s_frequency s_policy` | 4,755 和 7,311 |
| `testOpen` | `freqwide policywide` | 共 976 和 1,035，有效使用全部前提 531 和 628 |
| `stress` | `f14 f32 p14 p32` | 1,397、1,466、2,042、2,091 |

核验失败时保留新跑的 `answers.json.gz` 和检查记录。先对照每个条件的 `model.json`、`origin.json` 及数值库环境，再定位第一个不同的题面。没有保证跨机器浮点排序逐字节相同。`reach` 的题面一并发布，使用每阶段独立的待测库，不能拿 `large` 代替原来的入库策略复现其成绩。

**删前提检查**发生在开放题获证之后。重新尝试所有删去单个前提和去掉全部前提的变体，得到每个公理输入的 `removals.mm`。同一变体可能被两个方法分别证出。每次成功都包含加强后的新命题以及可以少用前提的原命题。

```powershell
python v3.3/run.py premises v3.3/evidence outputs/v33-removals --workers 4 --official
```

## 4　换公理系统，从随机初始化开始

```powershell
python v3.3/discover.py pa outputs/v33-demo --device cpu --workers 3
python v3.3/discover.py v3.3/evidence/bases/hol/axioms.mm outputs/v33-demo-noeq --exclude = --training 12 --test 4 --steps 64 --seed 628000 --official
```

第一条为独立很小的端到端试验，默认 16 条训练历史、64 次参数更新、4 批盲题。实跑 PA+ 得到 4,921 条训练证明记录和 64 题。小模型求出 31 道，默认 38，频率法 44。小样本用于检查程序，不适宜据此复刻正式训练的结论。第二条把随包附带的 HOL 公理文件当作新的 `custom` 输入，排除等号，从头生成 12 条训练历史、3,165 项证明记录，再独立求证。实际核验得到 20 条推理规则、23 条语法规则和 64 道题。模型求出 40 道，频率法 35 道。换用自己的 `.mm` 文件时同样传路径即可。

工作流依次做公理提取、随机历史、候选子集评价、分支数据、单一共享模型训练、四代知识选择、盲题、独立求证和证书导出。本入口没有运行全部正式研究的递归抽取、开放猜想及控制实验。主要产物如下。

- `bases/<输入>/axioms.mm` 与 `origin.json` 保存实际允许使用的公理、原始指纹和过滤结果。
- `model/<输入>/` 是这次从零训练的一份模型。未使用官方核验的试运行版本用 `--pilot` 显式加载。
- `knowledge.mm` 与 `book.json.gz` 展示第一个预设种子的入库结果。`example/` 若存在，保存首个可展示的盲题证明。
- `report.json` 与 `metrics.json.gz` 给出试验摘要、每种策略和逐种子成绩。`targets/public` 是求证输入，`targets/hidden` 只许生成与审计过程使用。

输入的默认判断符是 `|-`。可通过 `--judgment` 更改。仅试验基础接口时可运行 `python v3.3/run.py ingest outputs/v33-ingest pa pi`。包含文件应位于来源目录内。需要有能被当前解析器还原的有类型语法及可产生新推理的规则。大型集合论库提取后只剩 `$a` 和必要上下文。请检查导入报告的跳过条目和覆盖范围。一个很小、没有任何可连接前提的系统可能无法生成所需数量的独立问题。

## 5　完整复现研究

```powershell
python v3.3/reproduce.py outputs/v33-rebuild --part all --list
python v3.3/reproduce.py outputs/v33-rebuild --part quick --workers 3
```

`--list` 只输出命令。`quick` 用小规模 PA+ 运行采集、特征和 32 步基础模型训练。若要重跑全套，请指定另一个新目录，预留数小时计算和充足空间。代码不会自动下载、安装外部程序或改动历史研究。要限制截止时间，可把 `DEADLINE33` 设置为 UTC 的 Unix 秒数。某些外部核验在返回后才会检查下一次截止时间。

```powershell
python v3.3/reproduce.py outputs/v33-full --part all --device cuda --workers 6
```

**所需本地输入**为仓库内 `formal/peano-pa-plus.mm`、`v3/lean/dependent-pi.mm`，以及 `outputs/tools/metamath/` 内的 `metamath.exe`、`hol.mm`、`ql.mm`、`nf.mm`、`set.mm`、`iset.mm`、`miu.mm`。这些外部程序和完整数据库没有加入发布包。仅使用发布包重新证明和检查结果时，无需完整数据库。`pi` 与 `miu` 只用于接口检查。复现训练时先恢复开发阶段已见题面的公开排除摘要，列表中没有证明或成功标签。

| `--part` | 顺序与产物 |
|---|---|
| `source` | 提取判断规则与语法，恢复排除列表 |
| `initial` | 420000、430000、440000 三批随机历史，基础模型、价值比较、分支共享核心与两次独立重复 |
| `feedback` | 450000、453000 反馈与测量，额外估值、快速读出和正式核心 |
| `cold warm` | 陌生结构、历史复用、初次猜想测量 |
| `patterns later` | 自动证明片段、入库竞争、撤回、递归积累 |
| `ideas retain learn-open test-open` | 历史覆盖、猜想、知识保留、同一表示的获证反馈与新题测量 |
| `equal archive` | 同库比较、抽样重跑、闭定理生成、证明局部审计 |
| `reach demand contact context` | 陌生引理、受控延伸、接续与组合实验、全部子集复核 |
| `stress clock export` | 同系数压力试验、在线计时、检查异常、打包和盲题重放 |

每次 `--part` 只接收一个阶段，阶段共用同一输出根目录。按表中顺序运行，完整的 `all` 会依次执行。只有列明支持 `--resume` 的模块能恢复部分成果。不要把其他模型、不同源文件或不同种子的运行覆盖进来。`--device cpu` 可以用于没有 CUDA 的小规模实验。速度、计时成绩与浮点细节会变化。

`export` 所选例子是本次试验的展示坐标，发生在全部评估之后。若换平台、数据或参数，原来的展示题可能没有成功证明，届时应保留不同的测量结果，另选已验证样本导出。试验已经分阶段运行，本轮另做了命令解析、若干全流程小样本、材料重建和发布包盲题复验，未完整再跑一次 `--part all`。

## 6　制作离线复核包

```powershell
python v3.3/portable.py outputs/peano-v3.3.zip
```

压缩包包含本版本、仓库记号检查器、PA+ 和依赖函数类型测试输入、仓库许可证。不含完整外部数学数据库、官方可执行程序、旧模型或大规模中间运行。解压后在解压根目录运行本文第 1 至 3 节的离线命令即可。使用官方校验、从头训练或重跑大规模采集时，仍需准备对应的本机环境。

## 7　代码检查

```powershell
ruff check v3.3 --no-cache
ruff format v3.3 --check --line-length 105 --no-cache
python -m pytest v3.3/tests -q -p no:cacheprovider
```

测试包括类型与相异变量、符号改名不变性、合一、开放前提、知识展开、动态检索遮罩、归因符号、错误证书、数据隔离、组内预算、局部模式计数、公开输入和导出重编。`guard` 用于拦截实验代码意外读取项目内其他文件，它不提供安全隔离。所有来自外部的程序和数据库仍需由运行者信任。
