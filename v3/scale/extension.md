# 把证明树训练到 16 层

[第七、八轮对照](joint.md) · [训练记录和逐策略结果](extension.json) · [搜索代码](search.py)

第九轮在第八轮动态排列模型上继续训练。补充 261738 个组合证明和 65536 个较深的证明。合计 586124 个去重问题，每个周期 8424232 次动作监督。每个批次随机置换前提和变量，训练 10 个周期，共 18420 次更新，耗时 1585.13 秒。每个周期在 2560 个监控问题上计算交叉熵，用其最低点选中第 9 个周期。模型大小维持 19884516 个参数。监控题含压力开发集，最终测试另留。

## 开发集解题数

| 选择下一步的策略 | 乱序 / 1024 | 组合 / 1024 | 压力 / 512 |
| --- | ---: | ---: | ---: |
| 第八轮动态排列 finish | 1015 | 936 | 165 |
| 第九轮 greedy，只走首选 | 1007 | 1002 | 448 |
| finish，按累计代价和未结子目标回溯 | 1015 | 974 | 464 |
| guided，剪枝且直接用完全匹配的前提 | 1016 | 981 | 485 |
| tight，更窄的候选范围 | 1014 | 970 | 482 |
| first，只对偏离首选的动作收费 | 1008 | 1004 | 460 |
| follow，偏离收费并直接匹配前提 | 1008 | 1004 | 460 |
| margin，插值两种代价 | 1014 | 995 | 468 |

每个方法独立运行，首两组每题 24 次展开，压力组 48 次。表内所有成功解答都通过了 Metamath。第九轮改变了数据量、深度、训练步数和监控集，只能归因于这一整套改动。固定搜索策略 finish，压力开发集从 165 题提高到 464 题。第九轮训练第 2 个周期时已解出 415 题。

压力组使用 guided 时，参考证明 13 到 16 层的题目解出 253/256，17 到 20 层的解出 232/256。按实际提交证明的深度统计，436 份达到 13 层，145 份达到 17 层，最深 20 层。337 份的动作与生成器不同，483 份含至少一个经证明的中间命题。不同的动作也可能只是等效规则的替换，深度是按公开库计数，没有排除短证。

组合组有些证明几乎用尽了 24 次展开，过早回溯会挤走其他步骤。greedy 在这一组的总规则操作数为 43272，follow 为 416384，只多解了两题。压力组保留回溯则多解了几十题。接下来还需要解决[使用冗余前提时的退化](controls.md)。

## 复现

先按[前两轮](joint.md)得到基础训练集与权重。这里的 `$r` 是本地实验根目录，`$mm` 指向官方 Metamath。

```powershell
python -m v3.scale.long $r longB --start 4100000 --count 256 --size 512 --mode train --workers 7 --metamath $mm
python -m v3.scale.long $r longC --start 4200000 --count 128 --size 256 --mode hard --workers 6 --metamath $mm
$old = @("warm","pilot","validation","test","composedDev","composedTest","bulk","composeTrain","stressDev","stressTest")
python -m v3.scale.long $r longB --assemble composeMore --previous @old
python -m v3.scale.long $r longC --assemble composeHard --previous @old composeMore
python -m v3.scale.train $r extendedA --sets warm bulk composeTrain composeMore composeHard --online --shuffle-dev --dev extended --major --epochs 10 --keep 2 4 6 8 --warmup 900 --width 384 --heads 6 --enc 6 --dec 5 --dropout 0.14 --lr 0.000285 --batch 320 --seed 41303 --initial "$r/models/permuteA/best.pt"
$w = "$r/models/extendedA/best.pt"
python -m v3.scale.predict $r shuffled perm9 --weights $w --methods greedy finish guided tight
python -m v3.scale.predict $r composedDev long9 --weights $w --methods greedy finish guided tight --batch 128
python -m v3.scale.predict $r stressDev stress9 --weights $w --methods greedy finish guided tight --cap 48 32000 --batch 96
python -m v3.scale.predict $r shuffled pm9m --weights $w --methods first follow margin
python -m v3.scale.predict $r composedDev lo9m --weights $w --methods first follow margin
python -m v3.scale.predict $r stressDev st9m --weights $w --methods first follow margin --cap 48 32000 --batch 128
python -m v3.scale.certify $r perm9 long9 stress9 pm9m lo9m st9m --metamath $mm
python -m v3.scale.development $r "$r/extension.json" --runs perm9 long9 stress9 pm9m lo9m st9m --models extendedA
```
