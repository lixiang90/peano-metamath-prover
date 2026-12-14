# 第七轮的混合训练

前几轮的经验是先让模型学会忽略题面排列，再让它接触需要多层推理的证明树。本轮混合三批去重数据，每个训练周期共 258850 道题，2817079 个预测动作。前两批来自 v3 的随机证明图，分别为 23132 和 137535 题。另一批 98183 题来自[随机展开规则的生成器](compose.py)。所有证明都经过内部回放和外部 Metamath 核验。模型有 19884516 个参数，编码器 6 层，解码器 5 层，宽度 384，在 RTX 3090 上从头训练，12240 次参数更新用时 917.65 秒。每题在训练前只打乱一次。选取监控集交叉熵最低的第 14 个周期权重。

## 开发集

| 题面 | 题数 | 只走首选合法分支 | hybrid | finish |
| --- | ---: | ---: | ---: | ---: |
| 原始生成器，打乱前提 | 1024 | 998 | 1010 | 1013 |
| 组合证明，参考深度 5 至 8 | 512 | 460 | 334 | 481 |
| 组合证明，参考深度 9 至 12 | 512 | 452 | 460 | 449 |
| 压力测试，参考深度 13 至 16 | 256 | 72 | 73 | 120 |
| 压力测试，参考深度 17 至 20 | 256 | 22 | 20 | 39 |

[完整训练与核验摘要](joint.json) · [前一轮对照](transfer.md)

前两类题使用 24 次展开和 16000 次规则操作的预算。压力测试每题上限为 48 次展开和 32000 次规则操作，同一合一程序下的手写 focus 策略解出 13/512，lookahead 解出 12/512。以上都是开发题，允许比较不同的权重与搜索策略。逐题核验覆盖了全部表内解答。

组合证明的 930 份 finish 解答中，411 份动作序列与生成器不同，392 份的实际深度至少为 9。224 份比参考证明浅。最后一个周期的权重在这组开发题上解出 936 题，在乱序题上解出 1010 题。两个权重在不同题型上有得失，选型使用监控集损失。

压力测试的 159 份解答中，113 份实际深度至少为 13，只有 4 份达到 17。深度统计只算公开规则的组合，把引用一个库定理视为一步。它不能说明题目最少需要多少步。生成器延长证明时会主动尝试用已知定理闭合侧枝，保留一条路径继续生长，同时限制开放条件个数。训练用的组合证明没有超过 11 层。压力测试还有更长的公开公式与更多变量，不能把全部差距归因于深度。

## 第八轮的配对比较

从第七轮的同一权重继续训练 4760 次，使用相同的学习率、初始样本顺序、批大小和种子。固定组在开始训练时只置换一次。动态组在每次读入批数据时另外抽取排列，在 GPU 上同时更换变量槽位和动作引用。两组的随机数消耗和后续批次顺序会有差异。每组均选监控交叉熵最低的权重，动态组第 6 个周期，固定组第 4 个周期。最后一个固定组训练周期与下一轮的准备和部分训练重叠，不能用耗时比较效率。

| finish 解题数 | 乱序 / 1024 | 组合 / 1024 | 压力 / 512 | 其中参考深度 17 至 20 / 256 |
| --- | ---: | ---: | ---: | ---: |
| 固定排列 | 1013 | 925 | 159 | 35 |
| 动态排列 | 1015 | 936 | 165 | 33 |

[开发结果](ablation.json) · [批量置换](augment.py)

动态排列的总体收益有限。压力集上把原引擎的搜索预算提高到 48 次展开后，表现最好的复制策略仍只通过 8 题。下一轮从动态排列的权重出发，加入训练深度 8 至 16 的题和另一批普通组合题。

## 复现

先按[上一轮](transfer.md)生成基础数据和 longA 批次。生成器使用固定种子，屏蔽旧评测题后再发布新题。

```powershell
python -m v3.scale.generate "$r/bulk" --start 1001000 --count 512 --metamath $mm --workers 8
python -m v3.scale.data "$r/data" bulk "$r/bulk" --previous warm pilot validation test composedDev composedTest
python -m v3.scale.long $r longA --assemble composeTrain --previous warm pilot validation test composedDev composedTest bulk
python -m v3.scale.train $r jointA --sets warm bulk composeTrain --views 1 --shuffle-dev --dev joint --major --epochs 18 --keep 4 8 12 16 --warmup 720 --width 384 --heads 6 --enc 6 --dec 5 --dropout 0.15 --lr 0.00045 --batch 384 --seed 41301
python -m v3.scale.long $r stressV --start 5100000 --count 8 --mode stress --metamath $mm
python -m v3.scale.long $r stressT --start 6100000 --count 32 --mode stress --metamath $mm
$prior = @("warm","pilot","validation","test","composedDev","composedTest","bulk","composeTrain")
python -m v3.scale.long $r stressV --assemble stressDev --previous @prior
python -m v3.scale.long $r stressT --assemble stressTest --previous @prior stressDev
python -m v3.scale.predict $r shuffled perm7 --weights "$r/models/jointA/best.pt" --methods greedy hybrid finish
python -m v3.scale.predict $r composedDev long7 --weights "$r/models/jointA/best.pt" --methods greedy hybrid finish
python -m v3.scale.predict $r stressDev stress7 --weights "$r/models/jointA/best.pt" --methods greedy hybrid finish --cap 48 32000 --batch 128
python -m v3.scale.hand $r stressDev stressHand --cap 48 32000
python -m v3.scale.certify $r perm7 long7 stress7 stressHand --metamath $mm
python -m v3.scale.baseline $r stressDev stressLegacy --metamath $mm --double
$args8 = @("--sets","warm","bulk","composeTrain","--views","1","--shuffle-dev","--dev","joint","--major","--epochs","7","--keep","3","--warmup","260","--width","384","--heads","6","--enc","6","--dec","5","--dropout","0.15","--lr","0.00017","--batch","384","--seed","41302","--initial","$r/models/jointA/best.pt")
python -m v3.scale.train $r permuteA @args8 --online
python -m v3.scale.train $r staticA @args8
```
