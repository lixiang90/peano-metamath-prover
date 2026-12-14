# 模型是否默认每条已知条件都有用

## 第十轮的结论

把训练题改成前提有时用得上、有时用不上的样子，模型就学会了跳过大部分干扰。第九轮对第一个对照只解出 665 题，对第二个对照只解出 652 题。第十轮用同一套 guided 搜索解出 1016 和 1013 题，接近干净题面上的 1015 题。所有解答均已通过官方 Metamath 核验。

[逐项对照](context_results.json) · [混合训练和深题成绩](context_long.json) · [训练样本改造](context.py)

先在第九轮的 586124 道题里随机抽 18 万道。给部分题目加入至多两条原证明无需使用的条件，模拟推理环境中积累的额外事实。去重后新增 146233 道题，其中 91330 道加了原前提的推论，54903 道加了无条件定理。原始证明仍能直接回放。公开对照集的新增前提另有正式证明。训练材料会排除所有已预留的题面指纹。

在第九轮权重上继续训练 8432 次。每周期 333084 道题，5082176 个预测动作。8 个周期共耗时 804.36 秒。监控集交叉熵最低的权重在第 6 个周期保存，监控集不含额外前提的两组对照题。延长训练和调整样本组成同时发生，这次测量不能拆分两者的贡献。

| 模型与搜索 | 乱序 / 1024 | 无条件事实 / 1024 | 原前提的推论 / 1024 | 组合 / 1024 | 压力 / 512 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 第九轮 guided | 1016 | 665 | 652 | 981 | 485 |
| 第十轮第 2 周期 guided | 1012 | 1012 | 1011 | 未测 | 478 |
| 第十轮 guided | 1015 | 1016 | 1013 | 991 | 484 |
| 第十轮 follow | 1008 | 1008 | 1000 | 1009 | 470 |
| 第十轮 pair | 1008 | 1008 | 1000 | 1008 | 470 |
| 第十轮 pivot | 1015 | 1016 | 1013 | 1000 | 488 |

各列沿用[第九轮](extension.md)预算，未做题面过滤。pivot 保留最多三个合法动作，降低未结子目标的惩罚。它在压力组用 191294 次规则操作得到 488 份证明，其中 146 份实际深度达到 17 层。guided 在相同问题上用 652984 次规则操作得到 484 份证明。两者展开数分别为 15310 和 15429。pair 最多保留两个候选，优先走完首选路径。适合的回溯强度仍取决于题目需要的步数。

## 对照设计

同一批 1024 道开发题可以改写为三个版本。[生成程序](controls.py)只读取公开题面，保留原目标、变量类型和相异约束，打乱所有条件并重新编号。后两版各增加至多两条条件。八个条件槽已满时保持条件集合不变。

- 原始对照使用先前的乱序开发集。
- 第一种冗余条件是公开库中无前提、无相异约束的定理实例。989 题增加两条，27 题增加一条，8 题未增加。
- 第二种使用[公开规则的合一](consequence.py)，从至少一条原有前提和其他已知事实推出一个新结论，排除能直接当成无前提定理实例的结论。837 题增加两条，72 题增加一条，115 题未增加。它们有时也提供了解题捷径。

所有新增条件都附带通过官方 Metamath 验证的证明。[审计程序](robust.py)逐项确认没有引入新假设、新变量或更强的相异约束。它还会把新增的结论接回原题，核对新题指纹。因而这些条件不会改变题目的可证性。新旧题共享原始命题，不能把它们合并报告为独立观测。

## 第八轮动态排列模型的开发结果

| 公开输入 | 原搜索 finish | 调整搜索 guided | 隐藏可直接证明的条件后 finish | 隐藏后 guided |
| --- | ---: | ---: | ---: | ---: |
| 原始乱序 | 1015 | 未测 | 1014 | 1014 |
| 加入无条件定理实例 | 568 | 651 | 1014 | 1013 |
| 加入已知前提的推论 | 505 | 685 | 505 | 685 |

[核验与题面记录](context_early.json) · [搜索策略](search.py) · [过滤器](filter.py)

所有列每题上限 24 次展开、16000 次规则检查或实例化。过滤只影响神经网络的输入，合一仍可使用全部前提。候选事实的合一检查和成功实例化计入预算。程序重新分配前提槽位，回放前恢复原引用。guided 对完全确定且与已有条件相等的子目标直接引用前提，丢弃剩余展开次数不足以闭合的分支，并调整代价。原模型在无用条件存在时的退化很明显。接下来要向训练中加入未使用的前提。

## 复现

先按[第七和八轮](joint.md)得到权重和两类原始题面。评测前可用 `python -m v3.scale.controls $r creation history` 导出上一轮的 645 道公开挑战题。它们全部被排除在新训练题外。

```powershell
python -m v3.scale.controls $r validation noiseDev --metamath $mm
python -m v3.scale.controls $r validation sideDev --metamath $mm --derived
python -m v3.scale.controls $r test noiseTest --metamath $mm
python -m v3.scale.controls $r test sideTest --metamath $mm --derived
python -m v3.scale.permutation $r test shuffledTest
$w = "$r/models/permuteA/best.pt"
python -m v3.scale.predict $r shuffled perm8a --weights $w --methods finish
python -m v3.scale.predict $r noiseDev noise8a --weights $w --methods finish guided
python -m v3.scale.predict $r sideDev side8a --weights $w --methods finish guided
python -m v3.scale.predict $r shuffled strip8a --weights $w --methods finish guided --strip
python -m v3.scale.predict $r noiseDev dilute8a --weights $w --methods finish guided --strip
python -m v3.scale.predict $r sideDev sidestrip8a --weights $w --methods finish guided --strip
$runs = @("perm8a","noise8a","side8a","strip8a","dilute8a","sidestrip8a")
python -m v3.scale.certify $r @runs --metamath $mm
python -m v3.scale.robust $r "$r/context_early.json" @runs
```

完成[第九轮](extension.md)并保留上述两个对照集后，可训练第十轮。

```powershell
python -m v3.scale.context $r contextual --workers 9
python -m v3.scale.train $r contextA --sets warm composeTrain composeHard contextual --online --shuffle-dev --dev extended --major --epochs 8 --keep 2 4 6 --warmup 450 --width 384 --heads 6 --enc 6 --dec 5 --dropout 0.15 --lr 0.000185 --batch 320 --seed 41304 --initial "$r/models/extendedA/best.pt"
$w = "$r/models/contextA/best.pt"
$methods = @("guided","follow","pivot","pair","prefer")
python -m v3.scale.predict $r shuffled pm10 --weights $w --methods @methods
python -m v3.scale.predict $r composedDev lo10 --weights $w --methods @methods --batch 128
python -m v3.scale.predict $r stressDev st10 --weights $w --methods @methods --batch 96 --cap 48 32000
python -m v3.scale.predict $r sideDev sd10 --weights $w --methods @methods
python -m v3.scale.predict $r noiseDev ns10 --weights $w --methods @methods
python -m v3.scale.certify $r pm10 lo10 st10 sd10 ns10 --metamath $mm
python -m v3.scale.robust $r "$r/context_results.json" pm10 ns10 sd10
python -m v3.scale.development $r "$r/context_long.json" --runs pm10 lo10 st10 --models contextA
```
