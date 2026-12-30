# v3.2 运行与复核指南

从仓库根目录启动。以下各段是 PowerShell 示例。入口 [run.py](run.py) 只给子进程设置仓库导入路径、UTF-8、`PYTHONHASHSEED=0` 和线程数。大多数实验要求输出目录尚不存在。重复执行时换一个新路径即可。以下命令不用下载模型、题库或训练数据。

本机环境为 Windows、Python 3.12.5、NumPy 2.0.2、PyTorch 2.10.0+cu130、RTX 3090。纯符号发现不使用 GPU。重新执行官方核验或逐代发现需要 Metamath 命令行验证器，实验版本为 `0.200.pre 17-Aug-2026`，本机路径为 `outputs/tools/metamath/metamath.exe`。它没有随研究包发布。已有验证器在其他位置时指定 `--exe`。逐题评测与重训可传 `--device cpu`，运行时间、浮点舍入和选择路径可能不同。

## 1　最快检查一份自包含的数学证书

```powershell
python v3.2/run.py showcase check v3.2/evidence/discoveries.mm
```

这个命令比对仓库原始 PA+、证书和依赖元数据。也可以只拿 [discoveries.mm](evidence/discoveries.mm) 交给另一个 Metamath 程序。进入其所在目录，依次输入下面命令。

```text
SET SCROLL CONTINUOUS
READ discoveries.mm
VERIFY PROOF *
EXIT
```

应得到 242 个 `$a` 和 88 个 `$p`，所有证明通过。若使用本仓库的自动脚本，先复制到工作目录，避免新运行的日志覆盖研究证据。

```powershell
$mm = (Resolve-Path 'outputs/tools/metamath/metamath.exe').Path
$work = 'outputs/v32-example'
New-Item -ItemType Directory -Path $work
Copy-Item -LiteralPath 'v3.2/evidence/discoveries.mm' -Destination "$work/discoveries.mm"
python v3.2/run.py official "$work/discoveries.mm" --exe $mm
```

## 2　复核原始记录与实验结果

```powershell
$work = 'outputs/v32-example'
python v3.2/run.py review v3.2/evidence/study.zip "$work/review.json" --workers 4
python v3.2/run.py control check v3.2/evidence/study.zip v3.2/evidence/control.zip "$work/control.json"
python v3.2/run.py ancestry v3.2/evidence/study.zip "$work/lineage.md" --workers 4
python v3.2/run.py accounting v3.2/evidence/study.zip v3.2/evidence/control.zip "$work/actions.json"
python -m pytest -q -p no:cacheprovider v3.2/tests
```

主包的 14 组核对包括随机初始化、模型谱系、两个库的模型评测、四组旧库与新库比较、五条六代路径、三代续跑和三个迁移面板。它从公开目标与动作记录重建 61 份证明文件，连同签发时验证过的完整字节哈希核对，并用 `TokenDatabase` 重新验证。共 23,268 个输出证明实例，去重范围仅限各自文件。附加包检查后来的随机入库、跨生成器和饱和试验。

`ancestry` 会实际重跑每条历史发现、退回起点和撤一代的实验，再和证书正文与逐题记录比对。结果应与[逐条目录](evidence/lineage.md) 相同。

`accounting` 读取两个包中已核验的路径，统计同题证明动作数及递归展开新增引理的等效长度。见[动作账本](evidence/actions.json)。

前三条档案核验命令使用临时目录，不会再次启动官方程序。它们检查上次官方日志及证书哈希，并独立重建证明。要亲自运行官方验证器，可以将主包解开并保留要检查的证明文件。下面只重建一组，避免大量磁盘开销。

```powershell
$x = "$work/study"
python v3.2/run.py bundle unpack v3.2/evidence/study.zip $x
python v3.2/run.py reproduce $x corrected --keep "$work/rebuilt"
python v3.2/run.py official "$work/rebuilt/corrected/batch1/found.mm" --exe $mm
```

若较大文件的官方核验器在 Windows 上遇到分配或运行错误，`shards` 会在核对共同前缀后将同批、互不依赖的新增证明按完整作用域分块，逐块附上同一个前缀，验证再核对无损重组。示例如下。

```powershell
python v3.2/run.py shards "$x/autoBasis/relay.mm" "$work/rebuilt/corrected/batch1/found.mm" --max-bytes 3900000 --exe $mm
```

可以直接在 `$x` 查阅逐代 `lineage.json`、每代的 `batch*/ledger.jsonl.gz`、`shelf*/summary.json`、公开题面、逐题求解和 `*Check.json`。所用目录对照见[证据索引](evidence/README.md)。所有 `.jsonl.gz` 为 gzip 压缩的一行一条 JSON。

## 3　从随机初始化训练唯一的发布模型

```powershell
python v3.2/run.py retrain run v3.2/evidence/training.zip "$work/fresh" --device cuda
Get-Content -LiteralPath "$work/fresh/replication.json" -Encoding utf8 -TotalCount 14
```

训练包只含五张机器生成的数组表和元数据。脚本按固定的随机种子重新构建网络，执行初训、两次已接受的经验更新及一次整合训练。用 `replication.json` 的 `initial_matches` 和 `parameters_match` 检查是否与原实验逐参数相同。相同本机环境已复现。随机初始化或不同软件栈的数值结果不保证逐位一致。

临时权重在命令结束时释放。要保存新训练的最后一份 `best.pt`，在命令末尾加 `--keep`。已经发布的 [F.npz](evidence/F.npz) 为 FP32 数组，加载不需要 pickle。复现所选训练谱系不会重跑候选模型淘汰或训练表的全部上游生成过程。

## 4　在独立合成面板上再跑一次推理

完成第 2 节的解包后，以下命令使用同一个大库与公开题面，独立运行两种启发式和发布模型。

```powershell
python v3.2/run.py evaluate "$x/autoBasis" "$x/blindF/questions.jsonl.gz" "$work/inference" --extra "$x/autoBasis/sB-snapshot.mm" --models v3.2/evidence/F.npz --methods heuristic short --workers 3
python v3.2/run.py shards "$x/autoBasis/sB-snapshot.mm" "$work/inference/solutions.mm" --max-bytes 3200000 --exe $mm
Get-Content -LiteralPath "$work/inference/summary.json"
```

应得到 `heuristic` 700、`short` 731、`F` 1,011，共 1,152 道。推理阶段没有读取参考解。原主实验另有父模型 `E2`，故本段重跑的合并证书和原始 `applyB` 文件包含的证明集合不同。比较逐题路径和获证数。纯符号记录含实测毫秒数，重跑后整份压缩文件哈希会变化。

## 5　让系统再发现一次

从与正式六代实验相同的机器证明起点运行。`plan` 只输出指令和参数。`run` 会实际生成、搜索、核验、筛选和审计，每一代都必须完成官方核验，未验证的结果不能流入下一代。运行成本随硬件不同。

```powershell
python v3.2/run.py lineage plan "$x/autoBasis" "$x/autoBasis/relay.mm" "$work/repeat" --seed 3356000 --extend 6 --exe $mm
python v3.2/run.py lineage run "$x/autoBasis" "$x/autoBasis/relay.mm" "$work/repeat" --seed 3356000 --extend 6 --workers 3 --exe $mm
Get-Content -LiteralPath "$work/repeat/lineage.json" -Encoding utf8 -Tail 14
Get-FileHash -Algorithm SHA256 -LiteralPath "$work/repeat/shelf6/snapshot.mm","$x/corrected/shelf6/snapshot.mm"
```

先做小试可换一个新目录，加 `--generations 1 --graphs 1 --samples 3000 --limit 16`。这个设置很容易得不到新规则，不能和正式六代的数字比较。原规模参数为 6 代、3 个种子、每种子 25,000 个随机表达式和 96 个不同猜想上限。改动只控制预算和通用算法，不要传入预期的定理名称。

| 实验 | 起点 | 额外参数 |
| --- | --- | --- |
| generations、repeatedA、repeatedB | `autoBasis/relay.mm` | `--seed` 依次为 `3356000`、`3357000`、`3358000`，无补全 |
| corrected、freshClosure | 同上 | `--extend 6`，起始种子 `3356000`、`3360000` |
| lotteryA | 同上 | `--seed 3356000 --extend 6 --quotas 5 2 2 1 1 1` |
| lotteryB | 同上 | `--seed 3360000 --extend 6 --quotas 5 2 2 2 1 3` |
| continuation | `corrected/shelf6/snapshot.mm` | `--seed 3361000 --generations 3 --extend 6` |
| wider | 同上 | 续跑参数再加 `--width 11` |
| bridge | 同上 | 续跑参数再加 `--width 11 --bridges 30000` |

`--quotas` 启用均匀随机入库对照，名额用尽后不继续补样。每个目录内有原始题面与轨迹、正式证书、筛选淘汰原因、累积库和跨代依赖。若要限时，可以给进程设置 `DEADLINE32` 环境变量，值为 Unix 秒时间戳。脚本会在检查点中断，已经写出的未完成目录不作为合格结果。

## 6　复查系统最初的规则从哪里来

先按第 2 节解开主包。运行以下命令会直接从仓库的 `formal/peano-pa-plus.mm` 生成无既有证明的 PA+ 起点，执行六次通用逻辑搜索，每一步均调用官方验证器。在此之后读取原来逻辑接口的声明，机械地用新逻辑库对齐，并接上已冻结的 93 条机器先行知识。最后比较九个文件的 SHA-256。

```powershell
python v3.2/run.py foundation $x "$work/foundation" --exe $mm
python v3.2/run.py lineage run "$work/foundation/autoBasis" "$work/foundation/autoBasis/relay1-relay.mm" "$work/smokeRounds" --generations 1 --seed 3400000 --graphs 1 --samples 3000 --limit 16 --extend 6 --workers 1 --exe $mm
```

首条命令应显示 `byte-identical layers 9`。第二条实测提交 16 个不同题面，12 个得到结构证明，其中 4 个保存。该运行只验证先行知识可在重新推导的起点上完整成立，没有从头重复探索出这 93 条知识或调整过的先行算法。

如果只需零证明层，以下是更短的入口。`--allow-empty` 只对没有 `$p` 的源库使用。

```powershell
python v3.2/run.py bootstrap "$work/raw" --raw
python v3.2/run.py official "$work/raw/base.mm" --allow-empty --exe $mm
```

## 7　亲自生成一份新训练表

下面的例子取新种子和 `relay`，从随机证明图到重证压缩再到多选项决策。无需加载任何权重。这个小样本只用于检查管线，不能用来计算正式研究成绩。

```powershell
$base = "$x/autoBasis"
$lib = "$base/relay.mm"
python v3.2/run.py produce $base "$work/graph" --extra $lib --mode closed --graphs 2 --attempts 1500 --unknown 0 --seed 3401000 --workers 2
python v3.2/run.py shards $lib "$work/graph/generated.mm" --exe $mm
python v3.2/run.py shorten $base "$work/short" "$work/graph" --extra $lib
python v3.2/run.py shards $lib "$work/short/generated.mm" --exe $mm
python v3.2/run.py lessons $base "$work/table" --graphs "$work/short" --extra $lib --points 5 --workers 2 --seed 3401100
```

实测生成 361 份证明，293 个合格训练根。103 个证明得到压缩，原始总长度 2,012 个动作，压缩后 1,675 个动作。输出 858 个状态。`table.npz` 以数组记录题面、合法动作、候选特征与监督。`table.json` 保留来源指纹。`closed`、`frontier` 和 `reference` 调整随机合一的连接方式及开放前提，不编码数学题型。可在 [graph.py](discovery/graph.py) 和 [produce.py](discovery/produce.py) 查看抽样细节。

## 8　重新运行后继价值检验

以下例子从共同起点重新生成提案流，对各方先排重和过滤直接解，然后从公开目标求解、签发证明，并重新做配对比较。此处需要第 2 节展开的各代证书前缀。大文件检查较慢，`shards` 的阈值可调，程序不会改写任何定理或跳过失败题。

```powershell
$base = "$x/autoBasis"
$lib = "$base/relay.mm"
$names = @("generations","repeatedA","repeatedB","corrected","freshClosure")
$tracks = $names | ForEach-Object { Join-Path $x $_ }
python v3.2/run.py replication draw $base $lib v3.2/replication.md "$work/stream" --seed 3359000 --workers 4
python v3.2/run.py replication filter $base $lib "$work/stream" "$work/joint" --dirs $tracks
python v3.2/run.py replication solve $base $lib "$work/joint" "$work/solutions" --dirs $tracks --workers 4
python v3.2/run.py shards $lib "$work/solutions/initial.mm" --exe $mm
foreach ($name in $names) {
    python v3.2/run.py shards "$x/$name/shelf6/snapshot.mm" "$work/solutions/$name.mm" --exe $mm
}
python v3.2/run.py replication report $base $lib "$work/joint" "$work/solutions" "$work/jointCheck.json" --dirs $tracks
```

预期从 960 个猜想中获证 145、566、624、632、632、632 个。只看去重后的公开判断，初始题源及后续评估都不会把参考解交给求解器。来自同一随机猜想的多个尝试只记一次。

## 9　复现范围与磁盘

`review` 和 `control check` 验证档案记录的核心结果。`retrain run` 从已有数组表重训，`foundation` 重证逻辑初始化，`lineage run` 重跑固定的发现过程。没有一个命令声称能重放研究者在全部探索中的选择。上游早期探索提供算法、训练表来源、部分种子和汇总，未把每个临时目录打包。正式输出放在仓库外层的 `outputs` 下，勿把大量未压缩的中间证明加入源码。解包、分块校验和重训使用临时空间，留出至少几百 MB 会比较方便。
