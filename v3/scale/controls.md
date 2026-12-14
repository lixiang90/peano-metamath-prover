# 模型是否默认每条已知条件都有用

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
