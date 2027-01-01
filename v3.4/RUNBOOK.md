# v3.4 命令记录

仓库根目录下运行。沿用 v3.3 的纯公理入口和推理内核，需要 Python 3.12、NumPy、pytest，训练另需 PyTorch。入口统一设置数值库单线程和显式随机种子。输出放在忽略目录。程序要求新目录，支持恢复的批次可加 `--resume` 检查已完成的摘要后继续。设置带时区的 `END34` 环境变量可在阶段之间和循环内检查停止时间。命令不会下载外部模型或数据。

```powershell
$w = 'outputs/v34-repeat'
$r = 'v3.4/run.py'
$p = 'v3.4/plans'
python $r generate "$w/produce" "$p/produce.json"
python $r certify "$w/produce-check" "$w/produce" --workers 6 --official
python $r choices "$w/decisions" "$p/choices.json" "$w/produce"
python $r train "$w/core" "$w/decisions" "$p/core.json"
python $r generate "$w/obstacles" "$p/obstacles.json" --exclude "$w/produce" --tags v3.3/evidence/exclusions/devSeen
python $r certify "$w/obstacles-check" "$w/obstacles" --workers 4 --chunk 1024 --official
python $r obstacles "$w/requests" "$p/observe.json" "$w/obstacles" "$w/core"
python -m pytest -q -p no:cacheprovider v3.4/tests
```

核验时加 `--official` 要求本机已有 `outputs/tools/metamath/metamath.exe`。省略时仍执行两种记号栈验证。批量核验对官方首次拒绝的输入保留原件和每次日志，要求同一输入额外连续三次通过。另可串行复验。下例中第二程序为本机未改动的 Metamath 0.200.pre 源码，用 Clang 以 `-m32 -O0 -fno-strict-aliasing` 编译。对照用的可执行文件不放入仓库。

```powershell
python $r recheck "$w/serial" "$w/produce-check" --other "$w/checker/metamath-32.exe" --repeats 3
```

`generate` 只从对应输入的 `$a` 图独立抽样。对单个输入可设 `--systems pa`。不同阶段的排除散列可以含其他理论的可打印题面。作用只是避免同一题跨阶段出现。每次收集隐藏的构造证明和图来源在 `hidden` 目录，求证进程只获准读 `public` 目录、相应公理、冻结权重和许可的知识库。进程内的文件访问检查用于检测实验误读，不能替代操作系统隔离。

## 构造知识和独立探测

```powershell
python $r cuts "$w/cuts" "$p/cuts.json" "$w/produce"
python $r conjectures "$w/conjectures" "$p/conjectures.json" "$w/requests"
python $r prove "$w/reproof" "$p/prove.json" "$w/conjectures" "$w/core"
$tags = 'v3.3/evidence/exclusions/devSeen'
python $r catalog "$w/pool" "$w/produce" "$w/cuts" "$w/reproof" $tags
python $r check_rules "$w/pool-check" "$w/pool" --official --workers 4
python $r check_rules "$w/reproof-check" "$w/reproof" --kind reproof --extra "$w/conjectures" --official --workers 4
python $r check_rules "$w/cuts-check" "$w/cuts" --kind catalog --official --workers 4
$banks = @("$w/requests","$w/conjectures","$w/cuts","$w/reproof")
$already = @("$w/produce","$w/obstacles")
foreach ($stage in 'probe','screen','dev') {
    python $r generate "$w/$stage" "$p/$stage.json" --exclude @already --catalog @banks --tags $tags
    python $r certify "$w/$stage-check" "$w/$stage" --workers 4 --chunk 1024 --official
    $already += "$w/$stage"
}
foreach ($stage in 'probe','dev') {
    python $r scan "$w/${stage}Extra" "$p/extra.json" "$w/$stage" "$w/pool" "$w/core"
    python $r scan "$w/${stage}Plain" "$p/plain.json" "$w/$stage" "$w/pool" "$w/core"
}
python $r scan "$w/screenExtra" "$p/extra.json" "$w/screen" "$w/pool" "$w/core"
python $r profiles "$w/signals" "$w/probeExtra" "$w/pool" "$w/core" "$w/probe"
python $r profiles "$w/signalsBare" "$w/probePlain" "$w/pool" "$w/core" "$w/probe"
python $r value "$w/value" "$p/value.json" "$w/core" "$w/signals" "$w/signalsBare"
```

## 冻结和第一次盲测

```powershell
python $r choose "$w/pick" "$p/choices-dev.json" "$w/pool" "$w/signals" "$w/core" "$w/value"
python $r choose "$w/pickBare" "$p/choices-dev.json" "$w/pool" "$w/signalsBare" "$w/core" "$w/value"
python $r develop "$w/curves" "$w/pick" "$w/devExtra" "$w/pool" "$w/dev"
python $r develop "$w/curvesBare" "$w/pickBare" "$w/devPlain" "$w/pool" "$w/dev"
python $r lock "$w/my-lock" "$w" "$p/independent.json" "$p/heldout.json"
python $r generate "$w/heldout" "$p/heldout.json" --exclude @already --catalog @banks "$w/pool" --tags $tags
python $r certify "$w/heldout-check" "$w/heldout" --workers 4 --chunk 1024 --official
python $r panel "$w/panel" "$w/heldout"
python $r evaluate "$w/score" "$w/panel" "$w/heldout" "$w/produce"
python $r cert_panel "$w/panel-check" "$w/panel" "$w/heldout" --official --workers 5
python $r physical "$w/revisit" "$w/heldout/public" "$w/panel"
python $r deeper "$w/deep" "$w/heldout/public" "$w/panel" "$w/score" --workers 7
python $r cert_panel "$w/deep-check" "$w/deep" "$w/heldout" --official --workers 5
python $r latency "$w/latency" "$w/heldout/public" "$w/score"
python $r release export "$w/first" --work $w
```

默认读取已发布的冻结库。全程使用本地重训时，从 `panel` 起对用到冻结库的命令追加 `--lock "$w/my-lock"`。训练浮点环境、计时和校验日志可能使字节摘要不同。实际检验时检查规则顺序、题面、证明和统计结果。

## 只用仓库里的发布文件

```powershell
$r = 'v3.4/run.py'
$e = 'v3.4/evidence'
python $r release verify "$e/first"
python $r bundle "$e/longer"
python $r physical outputs/v34-check-physical "$e/first/public" "$e/first/panel"
python $r deeper outputs/v34-check-depth "$e/first/public" "$e/first/panel" "$e/first/score"
python $r cert_panel outputs/v34-check-answers "$e/first/panel" "$e/first" --official
python $r cert_panel outputs/v34-check-long "$e/longer/deep" "$e/first" --official
```

`release verify` 重新执行选择、验证证明、重算直接覆盖、撤回、题对和统计。默认使用公开证据中已存的产生区覆盖标记。如果也重新生成了产生区，可加 `--training "$w/produce"` 校验其逐组题面散列并独立重算这些标记。外部核验另用 `cert_panel`。两种独立检查都不需要重新训练。

## 未带证明的猜想和历史压力测试

下列命令延续上面的变量，不需要改动已发布的清单。生成器只读取排重信息。编辑器不看原证明。原程序是否可沿用由独立步骤判定。

```powershell
$already += "$w/heldout"
$banks += "$w/pool"
python $r generate "$w/parent" "$p/parent.json" --exclude @already --catalog @banks --tags $tags
python $r certify "$w/parent-check" "$w/parent" --official --workers 4 --chunk 768
python $r mutate "$w/mutants" "$p/questions.json" "$w/parent" --exclude @already --catalog @banks --tags $tags
python $r scrub "$w/questions" "$w/parent" "$w/mutants"
python $r panel "$w/open" "$w/questions" --experiment "$p/unwitnessed.json" --generation "$p/questions.json"
python $r evaluate "$w/rescore" "$w/open" "$w/questions" "$w/produce"
python $r cert_panel "$w/open-check" "$w/open" "$w/questions" --official --workers 4
python $r physical "$w/confirm" "$w/questions/public" "$w/open" --workers 5
python $r release export "$w/unwitnessed" --work $w --source questions --observed open --score rescore --physical confirm
```

从仓库复核，下面前五行不需要重训或读取旧版存档。压力审计针对本机 v3.3 运行的 `known` 目录。可以用 `bundle` 和 `check_rules` 直接核查已经发布的压力证据和证明。

```powershell
python $r release verify "$e/unwitnessed"
python $r recurrence "$w/recurrence.json" "$e/first/score" "$e/unwitnessed/rescore"
python $r bundle "$e/pressure"
python $r check_rules "$w/pressure-old" "$e/pressure/first-stress" --kind pressure --official
python $r check_rules "$w/pressure-new" "$e/pressure/open-stress" --kind pressure --official
python $r stress "$w/open-stress" "$e/unwitnessed/public" "$e/unwitnessed/rescore" outputs/v33-dec30/known --workers 4
python $r stress "$w/first-stress" "$e/first/public" "$e/first/score" outputs/v33-dec30/known --workers 4
```

## 从未完成的推导到下一代

延续前面的 `$w`、`$already`、`$banks`，不另建专用模型。再次估值只更新共享核心上的一个读出。下面的两个开发集调用只用于研究候选来源。`ablate` 是未更新估值前的观察。

```powershell
$already += "$w/parent"
$banks = @("$w/mutants") + $banks
python $r generate "$w/ore" "$p/ore.json" --exclude @already --catalog @banks --tags $tags
python $r certify "$w/ore-check" "$w/ore" --official --workers 3 --chunk 768
python $r bridges "$w/bridge" "$p/bridges.json" "$w/ore" --workers 7
python $r cert_panel "$w/bridge-check" "$w/bridge" "$w/ore" --official --workers 4 --chunk 768
python $r distill "$w/second" "$p/distill.json" "$w/ore" "$w/bridge" "$w/produce" $tags --workers 7
python $r check_rules "$w/second-check" "$w/second" --official --workers 3 --chunk 512
$already += "$w/ore"
$banks = @("$w/second") + $banks
foreach ($stage in 'assay','sandbox') {
    python $r generate "$w/$stage" "$p/$stage.json" --exclude @already --catalog @banks --tags $tags
    python $r certify "$w/$stage-check" "$w/$stage" --official --workers 4 --chunk 768
    $already += "$w/$stage"
}
python $r scan "$w/minedProbe" "$p/measure.json" "$w/assay" "$w/second" "$w/core" --workers 7
python $r scan "$w/minedDev" "$p/measure.json" "$w/sandbox" "$w/second" "$w/core" --workers 4
python $r profiles "$w/minedSignals" "$w/minedProbe" "$w/second" "$w/core" "$w/assay"
python $r choose "$w/minedPick" "$p/ablate.json" "$w/second" "$w/minedSignals" "$w/core" "$w/value"
python $r develop "$w/minedCurves" "$w/minedPick" "$w/minedDev" "$w/second" "$w/sandbox" --limits 16 32 64 128
python $r value "$w/renew" "$p/value.json" "$w/core" "$w/signals" "$w/signalsBare" "$w/minedSignals"
python $r choose "$w/finalPicks" "$p/readmit.json" "$w/second" "$w/minedSignals" "$w/core" "$w/renew"
python $r develop "$w/readmittedDev" "$w/finalPicks" "$w/minedDev" "$w/second" "$w/sandbox" --limits 32 64 128
python $r lock "$w/my-successor" $w "$p/inheritance.json" "$p/forward.json" --ancestor "$e/frozen"
```

最后一次冻结增加了要求相异约束完全一致的 `traceable` 组。早先开发曲线中的 `ancestry` 只按题面检查，不能替代这个更严格的对照。全部正式试验使用已冻结的 `traceable`。本地复现若换用自己的第一代库，需在 `bridges`、`cert_panel` 和 `distill` 也传入对应的 `--lock`。锁定时核对实际前代和两次模型核心一致。

```powershell
$next = "$e/successor"
python $r generate "$w/forward" "$p/forward.json" --exclude @already --catalog @banks --tags $tags
python $r certify "$w/forward-check" "$w/forward" --official --workers 4 --chunk 512
python $r panel "$w/renewal" "$w/forward" --lock $next
python $r evaluate "$w/renewScore" "$w/renewal" "$w/forward" "$w/produce" --lock $next
python $r physical "$w/renewRepeat" "$w/forward/public" "$w/renewal" --workers 7 --lock $next
python $r cert_panel "$w/renewal-check" "$w/renewal" "$w/forward" --official --workers 4 --chunk 512 --lock $next
python $r stress "$w/renew-stress" "$w/forward/public" "$w/renewScore" outputs/v33-dec30/known --arms mix reserve equalGraphMix equalRecoveryMix traceable freshJoin balanced recentCount --workers 6 --lock $next
python $r release export "$w/growth" --work $w --source forward --observed renewal --score renewScore --physical renewRepeat --lock $next
python $r release verify "$e/growth" --lock $next
```

[重放实际两代知识链](evidence/chains/birth.json)只需要仓库中的文件。从根目录运行。

```powershell
python $r birth "$e/chains/birth.json"
python $r case "$w/chain-ql" ql traceable 10269 --lineage --source "$e/growth" --lock "$e/successor" --official
python $r strands "$w/line-growth" "$e/growth/public" "$e/growth/renewScore" "$e/ancestry/renew-stress" --lock "$e/successor"
python $r check_rules "$w/pressure-growth" "$e/ancestry/renew-stress" --kind pressure --official
```

## 第四次盲测与独立重算

仓库内的发布材料包括测量和去重所需数据。以下命令不需要训练语料，沿用所发布的训练题接触标签，重新计算直接覆盖、证明、独立用途和全部主表。物理重跑会逐个重建大量删减后的库，可能需要数分钟。

```powershell
$j = "$e/joint"
python $r bundle $j
python $r joint "$w/rescore4" "$j/live" "$j/joins" --flags "$j/live-score"
python $r restart "$w/restart4" "$j/joins/public" "$j/live"
python $r check_rules "$w/score-check4" "$w/rescore4" --kind pressure --official --chunk 512
python $r show_joint "$w/ql-chain" ql 79 --targets 23 2263 --official
python $r show_joint "$w/cooperation" trim-hol 30 99 --official
python $r birth "$e/chains/ql-3152.json"
```

全流程从上节生成完 `forward` 继续。预实验用 `inside_dev`，正式评估用 `live`。使用 `--training` 会从训练集重建每道题的额外接触标签。

```powershell
$already += "$w/forward"
python $r inside_dev "$w/insideDev" "$p/interior-dev.json" "$w/sandbox"
python $r inside_dev "$w/sharingDev" "$p/sharing-dev.json" "$w/sandbox"
python $r generate "$w/joins" "$p/joins.json" --exclude @already --catalog @banks --tags $tags
python $r certify "$w/joins-check" "$w/joins" --official --workers 4 --chunk 512
python $r live "$w/live" "$p/interior.json" "$w/joins"
python $r joint "$w/live-score" "$w/live" "$w/joins" --training "$w/produce"
python $r check_rules "$w/live-score-check" "$w/live-score" --kind pressure --official --chunk 512
python $r restart "$w/live-restart" "$w/joins/public" "$w/live"
python $r harden "$w/live-hard" "$w/joins/public" "$w/live" "$w/live-score" outputs/v33-dec30/known "$w/produce"
python $r check_rules "$w/live-hard-check" "$w/live-hard" --kind pressure --official
python $r latency "$w/live-latency" "$w/joins/public" "$w/live-score" --live --lock "$e/successor" --seed 9826559
```

## 第五次盲测

若只需要重算已发布的结果，运行以下命令。会分通道复算候选表示、学习筛选和探针选择，逐条检查测量和归因。

```powershell
$m = "$e/metered"
python $r release verify "$e/expense" --lock $m
python $r bundle "$e/expense-audit"
python $r bundle "$e/cost-checks"
```

从上述生成流程继续时，每个发现通道按本机 CPU 计时。在另一台机器上生成相同候选请给 `meter` 附加 `--replay "$m/prefixes"`。重放按已计时的随机块数校验目录内摘要和输出，记录新的运行耗时。重放期间不重新宣称同一 CPU 时间。对新实验做 `assemble` 时只接受重新计时、不带重放参数的发现记录。

```powershell
python $r meter "$w/funding" "$p/meter.json" "$w/produce" --workers 8 --exclude "$w/heldout" "$w/parent" "$w/forward" "$w/joins" --catalog "$w/mutants"
$names = @('graph','inherit','recovery')
$already += "$w/joins"
$banks = @("$w/funding/graph","$w/funding/inherit","$w/funding/recovery") + $banks
python $r generate "$w/cost_probe" "$p/cost_probe.json" --exclude @already --catalog @banks --tags $tags
python $r certify "$w/cost_probe-check" "$w/cost_probe" --official --chunk 512
foreach ($n in $names) {
    python $r check_rules "$w/meter-check/$n" "$w/funding/$n" --official --chunk 512
    python $r scan "$w/meter-scan/$n" "$p/cost_scan.json" "$w/cost_probe" "$w/funding/$n" "$w/core"
    python $r cert_panel "$w/scancheck5/$n" "$w/meter-scan/$n" "$w/cost_probe" --catalog "$w/funding/$n" --official --chunk 512
    python $r profiles "$w/meter-signals/$n" "$w/meter-scan/$n" "$w/funding/$n" "$w/core" "$w/cost_probe"
    python $r choose "$w/meter-picks/$n" "$p/cost_rank.json" "$w/funding/$n" "$w/meter-signals/$n" "$w/core" "$w/renew"
}
python $r assemble "$w/my-metered" $w "$p/cost_panel.json" "$p/expense.json"
$already += "$w/cost_probe"
python $r generate "$w/expense" "$p/expense.json" --exclude @already --catalog @banks --tags $tags
python $r certify "$w/expense-check" "$w/expense" --official --chunk 512
python $r panel "$w/paid" "$w/expense" --lock $m
python $r evaluate "$w/paidScore" "$w/paid" "$w/expense" "$w/produce" --lock $m
python $r physical "$w/paidRepeat" "$w/expense/public" "$w/paid" --lock $m
python $r cert_panel "$w/paid-check" "$w/paid" "$w/expense" --lock $m --official --chunk 512
python $r stress "$w/paid-stress" "$w/expense/public" "$w/paidScore" outputs/v33-dec30/known --arms graph_mix recovery_mix inherit_mix graph_learn recovery_learn inherit_learn --lock $m
python $r check_rules "$w/paid-stress-check" "$w/paid-stress" --kind pressure --official
```

在复现已发布结果时仍将 `$m` 指向已发布清单。若自行构建新库和新模型，`assemble` 的 `--ancestor` 和 `--teacher` 应对应自己的两代发现库，并改用新冻结目录。各轮的散列绑定实验输入和训练资料，重新计时不会得到与本机完全相同的收据。
