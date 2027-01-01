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
