# 第十四轮，训练证明器识别代换后的题

[新题清单](instance_training.json) · [训练与求解结果](instances.json) · [干扰前提](instances_noise.json) · [训练重叠检查](overlap_instances.json)

[前一轮](compact.md)发现，在组合证明中把一个变量处处换成同一个子式，就能让模型丢掉约两成的题。用两种方式缓解这个问题。

1. 在训练时加入代换。通过 [Metamath 语法](instance.py)生成合适类型的子式，替换变量并检查相异约束，用原证明程序重放。四个来源各尝试 32768 道，最后新增 124821 道，其中 PA+ 63225 道，K2 61596 道。训练内部可以重复用同一个证明想法。评测的代换题要求有新的目标形状。
2. 在预测时加入[简化读法](abstract.md)。对符合条件的题，分别用原式和压缩子树的题面预测下一步。固定混合使用 0.7 和 0.3 的权重。动态混合在每个证明前缀给两份读法以 $\exp(-2H)$ 成比例的权重，$H$ 是各自的策略熵。应用规则时始终回到完整题面。这样会增加神经计算。

从第十三轮的最佳权重开始，保留 20033509 个参数和长度损失，随机打乱前提。每轮 556209 个样本，10326170 个预测位置，6 轮共 10518 次更新，RTX 3090 用时 1133 秒。第一轮以后继续训练，训练交叉熵从 0.08777 降到 0.06740，监控集却从 0.13662 升到 0.14206。因此沿用原有规则选第一轮。

| 同一搜索策略 reserve10 | 乱序 / 1024 | 组合 / 1024 | 代换 / 999 | 外推 / 512 |
| --- | ---: | ---: | ---: | ---: |
| 十三轮，原式 | 1012 | 998 | 781 | 446 |
| 十三轮，固定混合 | 1014 | 997 | 897 | 447 |
| 十三轮，动态混合 | 1013 | 996 | 962 | 445 |
| 十四轮，原式 | 1018 | 998 | 958 | 452 |
| 十四轮，固定混合 | 1018 | 998 | 969 | 451 |
| 十四轮，动态混合 | 1015 | 996 | 974 | 448 |

第十三轮另见[动态混合记录](abstract_confidence.json)。上表全部是开发题，成功均有正式证书。在 999 道代换题上，仅改训练就净增 177 道。已有模型单用简化读法也能大幅挽回损失。联合使用时动态混合对代换帮助最大，但在其余三组均有小幅损失。代换题与组合题成对，不能将两者相加当作独立样本。这里未设相同继续训练步数但不含代换的反事实对照，净增量包含继续训练的影响。

## 复现

沿用[生成及训练配置](compact.md)，四个分区来自训练池。独立题的代换在抽取训练代换前完成。

```powershell
python -m v3.scale.instance $r instanceMixed --metamath $mm
python -m v3.scale.train $r instancesA --sets warm composeTrain composeHard contextual composeCompact instanceMixed --online --shuffle-dev --dev extended --major --epochs 6 --keep 2 4 --warmup 470 --width 384 --heads 6 --enc 6 --dec 5 --dropout 0.15 --lr 0.000125 --batch 320 --seed 41308 --initial "$r/models/compactTree/best.pt" --horizon 0.12
$w = "$r/models/instancesA/best.pt"
python -m v3.scale.predict $r instanceDev ig14 --weights $w --methods pivot pair reserve10 --batch 128
python -m v3.scale.predict $r instanceDev igA3n14 --weights $w --methods reserve10 --batch 128 --blend 0.3
python -m v3.scale.predict $r instanceDev igC5n14 --weights $w --methods reserve10 --batch 128 --blend 0.5 --confidence
python -m v3.scale.certify $r ig14 igA3n14 igC5n14 --metamath $mm
```

另三组把 instanceDev 换为 shuffled、composedDev 和 frontierDev，运行名依次换用 pm、lo、far 前缀，批量分别为 192、128、96。仅 frontierDev 另加 `--cap 64 48000`。按[预定规则](selection.md)在第十五轮结束后统一选型。
