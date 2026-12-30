# 重放跨代价值实验

在仓库根目录运行。所有命令只在本地读写。用空的新目录做重放，原始证据保持不变。开发时环境为 Windows、Python 3.12、PyTorch 2.10.0+cu130、RTX 3090。解释器要能导入 NumPy 和仓库根目录的源代码，重新拟合还需要 PyTorch。正式证书核验沿用仓库的 `outputs/tools/metamath/metamath.exe`。本次训练包中没有可执行文件。入口 [run.py](../run.py) 会设置模块路径、哈希种子和单线程 BLAS。

## 五分钟内可以检查什么

`check` 校验每个压缩包、文件清单和内容摘要。`certificates` 会解压到临时目录，用仓库的独立记号核验器与官方 Metamath 重新检查随附的证明。先检查初始示例，再检查正式比较中的代表性证明。对应的 `.mm.gz` 也可以直接解压后给官方 Metamath 阅读。

```powershell
$e = "v3.2/long-term/evidence"
$p = "outputs/v32-value-review"
python v3.2/run.py evidence_pack check $e
python v3.2/run.py audit_results certificates $e
python v3.2/run.py evidence_pack unpack $e $p basis training main0
python v3.2/run.py reproduce_value $p
```

最后一条命令从入库、未入库、真实引用、移除后重试以及同组探测记录重建四张学习表，核对每一份清单和字节摘要，再复算发布模型的近期与远期验证结果。临时特征和优化器不会留存。加 `--fit` 会在本机从随机初始化复跑主训练并严格对比模型摘要。不同软硬件组合可能产生浮点差异，逐字节检查会明确报错。若要在 CPU 上做新实验，见下文的 `--device cpu` 选项。

```powershell
python v3.2/run.py reproduce_value $p --fit
python v3.2/run.py recheck_pair $p --workers 2
```

第二条重跑事先固定的第一个种子，短式与共享价值各四代。对比候选顺序、网络输出、搜索计数、求证记录、去冗余决策、所有留存证明与终态库。跳过机器相关的计时字段。它需要官方核验器。两条命令可以分开执行。

## 直接核对正式成绩

先解压完整档案到另一个新目录。统计复查不需要 GPU。它从曝光记录重算已见公式，包括未送证的候选池、左右交换和外部题之间的去重。然后按逐题记录复算所有策略的共同非直接分母、逐种子获益与丢失、区间和符号翻转检验。`balance` 可以单独更换参照组，请只在新的解压副本上运行，因为它会写入该目录内的 `analysis.json`。

```powershell
$a = "outputs/v32-value-all"
python v3.2/run.py evidence_pack unpack $e $a
python v3.2/run.py audit_results paired $a main orig switch shuffle
python v3.2/run.py audit_results supplements $a
python v3.2/run.py synopsis $a "$e/findings.json" --check
python v3.2/run.py elapsed check $a main
python v3.2/run.py elapsed check $a switch
python v3.2/run.py continuation fork $a "v3.2/long-term/plans/tail.json" "$a/tail" --check
python v3.2/run.py truncation score "$a/mainScores" "$a/cuts"
python v3.2/run.py truncation score "$a/switchScores" "$a/switchCuts"
python v3.2/run.py postcredit "$a/mainAudit.json" "$a/postLag" "$a/review-post.json"
```

`main` 是 16 个种子的主比较。`orig` 是四对高预算六代比较。`switch` 把探索生成器直接换成新机制。`shuffle` 是观察到候选重叠后追加的随机打乱候选对诊断。它们的面板与轨迹不合并。压缩包中的逐题记录包含全部成功、失败、一步解状态、重试次数及成功证明路径。`supplements` 会从逐题记录和所有撤回配对重算历史表与外部回报，`synopsis --check` 复算汇总表，`elapsed check` 重建包含核验开销的整代截断，`continuation fork --check` 核对原始前缀。统计复查从这些路径重计，没有重新执行全部搜索。

## 从事件重新拟合

以下示例从 `basis training` 压缩包还原的 55 条轨迹重新做监督，单独用新输出目录。每次启动只训一个共享网络。主模型不依赖下列诊断模型。

```powershell
$b = "$p/autoBasis"
$i = "$b/relay.mm"
$o = "outputs/v32-value-new"
python v3.2/run.py time_data $b $i "$o/train" --events "$p/lag0" "$p/lag1" "$p/lag2" --peers "$p/peers0" "$p/peers1" "$p/peers2" --require-peers
python v3.2/run.py forecaster "$o/train" "$o/models/value" --updates 280 --rate 0.0014 --contrast 0.23
python v3.2/run.py forecast_report "$o/train" "$o/models/value" "$o/held.json"
python v3.2/run.py longer "$o/train" "$o/models/value" "$p/beyond" "$o/late.json"
python v3.2/run.py context_audit "$o/train" "$o/models/value" "$o/context.json"
```

- `forecaster` 允许 `--device cpu`。打乱标签的正式对照用同样的命令加 `--control permutation`，输出目录换成 `$o/models/scramble`。它只在对照分支单独加载，从不与主模型合并。
- 结构隔离诊断给 `time_data` 加 `--disjoint`。四代窗口诊断运行 `python v3.2/run.py further "$o/train" "$p/lagFour" "$o/four"`，对产生的目录使用同一训练和评估命令。近、远期结果分别放在每个模型的 `held.json` 和 `late.json`。
- 采集和拟合按整条轨迹分开。生成过程随机，固定种子用于重放。若更改了基础证明库、种子、特征或训练输出，不应与旧快照混用。

## 从基础库重新探索

[计划目录](plans)给出各次实验输入。`legacy.json` 的每行是上一轮 [lineage](../discovery/lineage.py) 的参数，包括不同时期实际采用的每代名额向量。下面的命令逐行调用，成本明显高于还原事件。`first` 和 `batch_a` 分别多提供 4 和 36 条轨迹。它们都不使用模型。

```powershell
$plans = "v3.2/long-term/plans"
$worlds = @()
foreach ($item in (Get-Content "$plans/legacy.json" -Raw | ConvertFrom-Json)) {
    $dest = "$o/$($item.name)"
    $opts = @()
    foreach ($field in $item.PSObject.Properties) {
        if ($field.Name -ne "name") {
            $opts += "--$($field.Name)"
            $opts += @($field.Value)
        }
    }
    python v3.2/run.py lineage run $b $i $dest @opts
    if ($LASTEXITCODE) { throw "lineage stopped" }
    $worlds += $dest
}
foreach ($name in @("first","batch_a")) {
    python v3.2/run.py horizon $b $i "$plans/$name.json" "$o/$name" --workers 3
    if ($LASTEXITCODE) { throw "horizon stopped" }
}
$worlds += @(0..3 | ForEach-Object { "$o/first/train$_" })
$second = @(0..19 | ForEach-Object { "$o/batch_a/x" + $_.ToString("00") })
$third = @(20..35 | ForEach-Object { "$o/batch_a/x" + $_.ToString("00") })
foreach ($j in 0..2) {
    $entries = switch ($j) { 0 { $worlds } 1 { $second } 2 { $third } }
    python v3.2/run.py delayed $b $i "$o/lag$j" @entries --workers 3 --horizon 2 --controls 1
    if ($LASTEXITCODE) { throw "delayed replay stopped" }
    python v3.2/run.py peers $b $i "$o/peers$j" @entries --workers 3 --probes 20 --horizon 2
    if ($LASTEXITCODE) { throw "peer replay stopped" }
}
```

用新生成的三批事件和三批探针替换上面拟合命令里的输入。若要补充四代观察，按各世界的起始种子 `(seed // 100) % 5 == 4` 划分留出与拟合，分别运行 `delayed` 并传入 `--horizon 4 --controls 0`，输出分别为 `beyond` 与 `lagFour`。计算正式分数用不到四代观察。

## 冻结策略运行比较

准备好新的 `value` 和 `scramble` 两个目录之后使用下面的命令。不同分支各加载规定的一份模型或完全不加载模型。若只重跑主策略和短式对照，使用 `pair.json` 即可。整套运行需要多个小时，按机器可用内存调节工作进程。守护条件读取环境变量 `DEADLINE32` 中的 Unix 秒数。中断后对支持的命令使用 `--resume` 续跑，不改输入与种子。

```powershell
python v3.2/run.py forecaster "$o/train" "$o/models/scramble" --updates 280 --rate 0.0014 --contrast 0.23 --control permutation
foreach ($name in @("main0","main1","isolate","original","switcher","shuffled")) {
    python v3.2/run.py horizon $b $i "$plans/$name.json" "$o/$name" --weights "$o/models" --workers 3
    if ($LASTEXITCODE) { throw "exploration stopped" }
}
```

正式比较的主目录为 `main0 main1 isolate`。用已公开、已封存的原题面重新测一遍是最直接的复查。先确认新轨迹的候选与原轨迹一致。改变政策或种子时必须重新抽题和排除曝光，不能声称新实验沿用了原来的隔离条件。

```powershell
python v3.2/run.py contest $b $i "$a/testPanel" "$o/mainScores" "$o/main0" "$o/main1" "$o/isolate" --paired --wide-arm wide --workers 3
python v3.2/run.py balance "$o/mainScores"
python v3.2/run.py trajectory_audit $i "$o/mainAudit.json" "$o/main0" "$o/main1" "$o/isolate" --events "$p/lag0" "$p/lag1" "$p/lag2"
python v3.2/run.py transfer_audit "$a/testPanel" "$o/mainScores" "$o/mainAudit.json" "$o/mainDetail.json" --events "$p/lag0" "$p/lag1" "$p/lag2"
python v3.2/run.py truncation run $b $i "$a/testPanel" "$o/mainScores" "$o/cuts" --workers 3
python v3.2/run.py truncation score "$o/mainScores" "$o/cuts"
python v3.2/run.py casebook $b $i "$a/testPanel" "$o/mainScores" "$o/mainAudit.json" "$o/mainDetail.json" "$o/cases"
```

成本截断使用实测 CPU 秒，受环境影响。原始结果和所有截断点已随档案保留。`casebook` 对每种机制下实际出现的独有成功方向各取一个样例，优先起点未证、依赖较深者。逐项撤回它直接使用的新动作，并提取能单独核验的依赖闭包。

## 重新抽独立题

以下命令示范主实验完整的按题面隔离过程。`testStream`、`testPanel` 和输出根目录使用新名字。若要对新探索做研究，首先更新种子，使其与先前所有训练、开发和评测问题隔离。开发和校准的公开池也加入排除集合。`witnesses.jsonl.gz` 只在独立核验中使用，`contest` 不接收这个文件。

```powershell
python v3.2/run.py panels draw $b $i "$o/testStream" --seed 3800000 --groups 16 --pool 460 --samples 22000 --variables 4 --width 13 --cost 21 --workers 3 --shuffle-pairs
$prior = @("$p/lag0","$p/lag1","$p/lag2","$a/dev0","$a/dev1","$a/limits_check","$a/devPanel","$a/hard0","$a/hard1","$a/hard2","$a/hardPanel","$a/streamDev","$a/devProblems","$a/hardQuestions","$o/main0","$o/main1","$o/isolate")
python v3.2/run.py panels filter "$o/testStream" "$o/testPanel" --take 80 --exclude @prior
python v3.2/run.py panels witness $b $i "$o/testStream" "$o/testPanel"
```

高预算六代、语法变异和打乱候选对诊断的起始种子及分组数分别是 `3830000 / 4`、`3860000 / 8`、`3803000 / 8`。其余抽题参数不变。将已经用过的正式面板和本次参评的探索轨迹加入排除集合。修改题流名字并使用对应的 `original`、`switcher`、`shuffled` 轨迹。只比较两种策略的诊断不传 `--wide-arm wide`。

```powershell
python -m pytest -q -p no:cacheprovider v3.2/tests
```

## 独立的查表对照和撤回复查

下列命令延续上面的变量。`$a` 为全量解压副本，`$o` 为有主模型、轨迹和结果的新实验。两个根目录都要保留 `models/value`。`$a` 中的历史均值只用于对照和复算。命令不需要历史专用权重。

```powershell
python v3.2/run.py lookup "$o/train" "$o/models/memory"
python v3.2/run.py horizon $b $i "$plans/memory.json" "$o/memory" --weights "$o/models" --workers 3
python v3.2/run.py trajectory_audit $i "$o/memoryAudit.json" "$o/memory" --events "$p/lag0" "$p/lag1" "$p/lag2"
python v3.2/run.py contest $b $i "$a/testPanel" "$o/memoryScores" "$o/memory" --paired --no-origin --workers 3
python v3.2/run.py memory_report $a
```

最后一条复核已封存的实验。`memory_report` 默认在同一根目录下读取 `testPanel`、`mainScores`、`memoryScores`、两份轨迹审计以及均值模型。重做新实验时把前面重抽的 `testPanel` 放在 `$o` 中并将最后一条的 `$a` 换成 `$o`。它会从正式分母中再删除所有查表组曾经见过和能一步完成的目标。查表组不参与定义原主分母。

```powershell
$pair = @()
foreach ($root in @("$o/main0","$o/main1")) {
    $pair += @(Get-ChildItem -Directory $root | Where-Object { $_.Name -match '_(short|value)$' } | ForEach-Object { $_.FullName })
}
python v3.2/run.py delayed $b $i "$o/postLag" @pair --workers 3 --horizon 2 --controls 0
python v3.2/run.py postcredit "$o/mainAudit.json" "$o/postLag" "$o/postAudit.json"
python v3.2/run.py backward_check $b $i "$o/backward.json" "$o/main0" "$o/main1"
python v3.2/run.py continuation fork $o "$plans/tail.json" "$o/tail"
python v3.2/run.py horizon $b $i "$plans/tail.json" "$o/tail" --weights "$o/models" --resume --workers 3
python v3.2/run.py continuation fork $o "$plans/tail.json" "$o/tail" --check
```

`fork` 要求两种策略的每个种子都出现一次，只允许把代数增加二。它把已验证的候选与求证记录复制到新目录。`horizon --resume` 从初始库逐代重新编译并核对既有四代快照，再运行第五、六代。`--check` 核对完整前缀及父级文件摘要。以下在新实验中重新计算三个两代观察窗口。对已有的 `switchAudit.json` 和 `shuffleAudit.json`，同一台机器可以直接用已有文件。

```powershell
foreach ($kind in @("tail","switch","shuffle")) {
    $fold = @{tail="tail"; switch="switcher"; shuffle="shuffled"}[$kind]
    $worlds = @(Get-ChildItem -Directory "$o/$fold" | ForEach-Object { $_.FullName })
    python v3.2/run.py trajectory_audit $i "$o/${kind}Audit.json" "$o/$fold" --events "$p/lag0" "$p/lag1" "$p/lag2"
    python v3.2/run.py delayed $b $i "$o/${kind}Lag" @worlds --workers 3 --horizon 2 --controls 0
    python v3.2/run.py postcredit "$o/${kind}Audit.json" "$o/${kind}Lag" "$o/${kind}Post.json"
    python v3.2/run.py continuation inspect $o $kind
}
```

`tail` 还要核对原来已经成熟的每一项回报没有变化。按代次和是否出现在拟合候选池统计机会、引用、撤回损失和子定理数。只有完整观察窗口才能计算回报。每条记录的标签都能在相应的 `*Lag` 目录中追到隐藏动作及替代证明。

## 在外部新题上重测每条定理的用途

`external_forecast predict` 用入库前的信息重建评分。短式组的真实过程没有接触这些预测。对价值组，重建的全池预测逐一和原始决策记录对照。`outside_credit` 需要官方核验器和完整的外部成绩。它对已见的每条实际调用单独隐藏一个动作，重新在同一道独立题上求证。每个不同的替代证明都要编译、核验。两个命令可以独立运行。只核对统计时，使用解压副本跳过头两条，直接执行 `compare`。

```powershell
foreach ($kind in @("main","switch","shuffle")) {
    python v3.2/run.py external_forecast predict $a $kind $b $i
    python v3.2/run.py outside_credit $b $i $a $kind --workers 3 --resume
    python v3.2/run.py external_forecast compare $a $kind
}
```

使用 `--resume` 时已有的完整结果会被逐项校验并复用。要从零搜索，使用没有相应 `*Replay` 目录的新解压副本，解压时在 `unpack` 末尾显式列出需要的包。`predict` 与 `compare` 会在副本中写入评分及分析文件。模型分数和短式的同代排序只在同一策略、同一轨迹、同一代和同一批独立问题上比较。对被撤回动作的既有后代保留其证明资格。该操作只改变搜索时可调用的规则。

## 两个附加机制的历史表与成本对照

要在原始归档上只复核计算，推荐上文的 `audit_results supplements`。若有完整的新实验根目录 `$o`，其中同名的探索轨迹、历史表、`*Panel`、`*Scores` 和 `*Audit.json` 已生成，以下重跑表的探索和测分。新实验应重新排除已见目标。

```powershell
foreach ($kind in @("switch","shuffle")) {
    $name = "${kind}Memory"
    python v3.2/run.py horizon $b $i "$plans/$name.json" "$o/$name" --weights "$o/models" --workers 3
    python v3.2/run.py trajectory_audit $i "$o/${name}Audit.json" "$o/$name" --events "$p/lag0" "$p/lag1" "$p/lag2"
    python v3.2/run.py contest $b $i "$o/${kind}Panel" "$o/${name}Scores" "$o/$name" --paired --no-origin --workers 3
    python v3.2/run.py memory_report $o --study $kind
}
python v3.2/run.py truncation run $b $i "$o/switchPanel" "$o/switchScores" "$o/switchCuts" --workers 3
python v3.2/run.py truncation score "$o/switchScores" "$o/switchCuts"
foreach ($kind in @("main","switch")) {
    python v3.2/run.py elapsed run $o $kind $b $i
    python v3.2/run.py elapsed score $o $kind
}
```

`elapsed run` 需要原来的逐题证明和两种前缀截断。只有种子、策略、问题分组和库摘要全部相同才会复用已求解的记录。已发布时间受当次并发负载影响，新实验应按自己的实测历时解释。

## 从归档重建陌生知识和证明图诊断

下列命令读取全量解压根目录 `$a`。新输出文件用不同的文件名，不改原来的观测。对每个通过三层语法排除且有未来撤回损失的入库项，`novel_examples` 自动选一个实际使用例，核对撤回后仍然失败，重新编译证明依赖并交给官方核验器。两个输出目录必须尚不存在。

```powershell
$b = "$a/autoBasis"
$i = "$b/relay.mm"
python v3.2/run.py familiarity restrict $a "$a/review-erased.json" main orig switch shuffle
python v3.2/run.py familiarity revealed $a "$a/review-novelty.json" main orig switch shuffle tail
python v3.2/run.py contractions $b $i $a "$a/review-novelty.json" "$a/review-shrunk.json"
python v3.2/run.py novel_examples $b $i $a "$a/review-shrunk.json" "$a/review-shuffle" --study shuffle
python v3.2/run.py novel_examples $b $i $a "$a/review-shrunk.json" "$a/review-tail" --study tail
python v3.2/run.py graph_trace $b $i $a "$a/review-graph.json"
```

`familiarity restrict` 使用原来的全部暴露范围，忽略变量类型重新排除。`revealed` 只比较拟合候选与探索中的入库记录。`orig` 只计算语法新颖性，缺少两代撤回观察，不应把空缺解释成零回报。`tail` 以第六代为截止，只有前四代入库获得完整的后两代观察。`graph_trace` 重新执行主面板的图题搜索，检查搜索路径和工作量与原结果是否一致。
