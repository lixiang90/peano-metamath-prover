# 保存权重和复查实验

[导出工具](archive.py)将本机实验材料放进标准 ZIP。每个压缩包有一份同名的 JSON 文件，列出了各个成员和完整压缩包的 SHA-256。工具会对照已锁定的题目、模型与证书指纹，再从头解压读一遍校验。训练分片、验证器可执行文件和检查点均不随 Git 提交。

## 使用本机结果

本次实验的输出在 `outputs/v3-scale-1214` 下，压缩包在其中的 `delivery` 目录。已有工作目录可直接用于[单题推理](../rewrites/solve.md)。如果从副本恢复，将需要的 ZIP 解压到同一个**新目录**。建议先校验，再按用途解压。

| 文件 | 用途 |
|---|---|
| models.zip | 已锁定的权重、对应训练记录、公共规则库与公开题面。可单独用于推理，不含测试答案 |
| evidence.zip | 证明树、改写、必要步数、长等式四套锁定实验的参考答案、逐题求解输出、证书与验证日志 |
| square.zip | 满长度平方题的参考答案和逐次搜索证据 |
| longer.zip | 至少 30 或 40 步的长等式的逐题记录和证明 |
| extended.zip | 单向与双向续训的新测试组及其证明 |
| effort.zip | 加大至 512 次展开后的诊断结果，与 extended.zip 共用同一份题目和参考路径 |
| examples.zip | 选例重验、辅助命题干预、归纳实例及单题演示的独立数据库 |

每个 `.mm` 都保留完整的公共前缀，便于任选其一交给官方验证器。解压会比压缩包大很多，主实验的 evidence.zip 解压约需 30 GB。检查点只应从可信来源读取。需要复制实验时一并保留配套的 Git 版本及对应的官方 Metamath 程序。在这里，模型预测、重新做统计和官方验证是三件独立的事。

```powershell
$r = "outputs/v3-scale-1214"
python -m v3.scale.archive $r verify "$r/delivery/models.zip"
python -m v3.scale.archive $r verify "$r/delivery/evidence.zip"
```

恢复检查中，从 models.zip 单独恢复到新目录，解出了 `x | x*y+x*z`，CPU 推理和官方验证都已通过。共恢复 73 个文件，包括 14 个已锁定的模型文件。推理不需要另一个包中的参考路径。

## 从逐题记录重新统计

在仓库根目录运行。使用恢复副本时，先将 `$r` 改成解压目录。下列命令检查证明文件、结果记录、题面和运行计划是否仍与已核验的文件一致，再重算置信区间。它们无需显卡，也不再次调用外部验证器。平方、长等式和续训三组依次需要 square.zip、longer.zip 和 extended.zip。要重跑最后的预算比较，还需要 effort.zip。

```powershell
python -m v3.scale.score $r v3/scale/frozen.json "$r/new_tree_scores.json" --audit "$r/overlapInstances.json"
python -m v3.scale.score "$r/ring" v3/rewrites/frozen.json "$r/new_rewrite_scores.json"
python -m v3.scale.score "$r/ring" v3/rewrites/minimum_lock.json "$r/new_minimum_scores.json"
python -m v3.scale.score "$r/ring" v3/rewrites/practice_lock.json "$r/new_practice_scores.json"
python -m v3.scale.score "$r/ring" v3/rewrites/root_lock.json "$r/new_square_scores.json"
python -m v3.scale.score "$r/ring" v3/rewrites/longer_lock.json "$r/new_longer_scores.json"
python -m v3.scale.score "$r/ring" v3/rewrites/extend_lock.json "$r/new_extended_scores.json"
python -m v3.scale.score "$r/ring" v3/rewrites/effort_lock.json "$r/new_effort_scores.json"
python -m v3.rewrites.effort "$r/ring" "$r/new_budget_comparison.json"
```

也可以不用权重和测试数据，从 Git 中的规则调用序列[重建六个证明树实例](intermediates.md)，或用公开路径[重建算术难题](../rewrites/minimum.md)。单独核验某个数据库时，在项目的 `formal/` 目录中启动官方 Metamath，以绝对路径读取对应的 `proofs.mm` 或 `exhibits.mm`，执行 `VERIFY PROOF *`。大文件需使用容量足够的 64 位程序。

## 从完整工作目录重新打包

为避免覆盖已核验过的材料，文件名必须是新的。以下命令按本次已锁定的八套实验读取文件，适用于保留原工作目录的机器。

```powershell
python -m v3.scale.archive $r models "$r/export/models.zip"
python -m v3.scale.archive $r evidence "$r/export/evidence.zip" --locks scale/frozen rewrites/frozen rewrites/minimum_lock rewrites/practice_lock
python -m v3.scale.archive $r evidence "$r/export/square.zip" --locks rewrites/root_lock
python -m v3.scale.archive $r evidence "$r/export/longer.zip" --locks rewrites/longer_lock
python -m v3.scale.archive $r evidence "$r/export/extended.zip" --locks rewrites/extend_lock
python -m v3.scale.archive $r evidence "$r/export/effort.zip" --locks rewrites/effort_lock
python -m v3.scale.archive $r examples "$r/export/examples.zip"
```

## 核对本次交付

[七个压缩包及清单的 SHA-256](artifacts.json)记录本次实际生成文件的校验值。这些值只适用于本次打包。重新训练或重新打包时，日志时间、文件时间戳等都可能不同。七个压缩包共 2,441,058,684 字节，包含 1,081 个互不重名的文件，解压合计 51,042,625,102 字节。打包后逐项重读验证，并与八套锁定配置和实例清单对照。这些数字只含上表中的文件。

下面的命令在项目根目录执行，检查压缩包和各自的清单。只复制了部分压缩包时，可以对选中的那一行单独比较指纹。

```powershell
$record = Get-Content v3/scale/artifacts.json -Raw | ConvertFrom-Json
foreach ($row in $record.PSObject.Properties) {
    $zip = Join-Path "$r/delivery" $row.Name
    $json = [System.IO.Path]::ChangeExtension($zip, "json")
    if ((Get-FileHash -LiteralPath $zip -Algorithm SHA256).Hash -ne $row.Value.sha256) { throw $zip }
    if ((Get-FileHash -LiteralPath $json -Algorithm SHA256).Hash -ne $row.Value.manifest_sha256) { throw $json }
    Write-Output $row.Name
}
```
