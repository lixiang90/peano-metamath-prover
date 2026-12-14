# 模型选规则时，能否暂时把子式视为一个整体

[观察处理](abstract.py) · [解码时合并评分](predict.py) · [第十三轮固定权重的开发集记录](abstract_prior.json) · [代换题构造](compact.md)

把中间量 $a$ 换成一个含有好几个运算符的表达式，原证明通常还能照用。模型却可能去展开新出现的运算符。可以给网络补充一份简化读法。例如在目标和前提内，若 $x,y$ 都只出现在 $x+y$ 中，就把所有 $x+y$ 同时写成一个新的项变量 $t$。回到原题，每一条候选规则都仍须对完整表达式合一。证明中不会留下 $t$。

程序只看当前公开题面的语法树。取目标内至少三个符号、内部变量都不在外部单独出现的子树。按 `(符号数 - 1) × (出现数 - 0.75)` 选一个。整个目标只有在前提也出现过时才允许入选。若有相异约束，只在所有内部变量都与外部变量相异时保留约束。重新编号，保持前提顺序。网络输入本身不编码相异约束，实际合法性由合一程序检查。

开发集 999 道代换题全部满足筛选条件，其中 980 道简化后与原题完全相同。组合题只有 81/1024 道可简化，乱序题为 140/1024，最深的外推题有 65/512。两次神经评分共享同一证明前缀，直接加权平均未归一化分数和剩余长度的对数。没有使用父题编号、参考证明或分区标签。相同展开预算下，混合选项需要额外的网络计算。

| 简化读法权重 | 乱序 / 1024 | 组合 / 1024 | 代换 / 999 | 外推 / 512 |
| --- | ---: | ---: | ---: | ---: |
| 0 | 1012 | 998 | 781 | 446 |
| 0.3 | 1014 | 997 | 897 | 447 |
| 0.6 | 1005 | 993 | 968 | 439 |
| 1 | 958 | 978 | 971 | 432 |

同一第十三轮 compactTree，策略 reserve10，所有成功均经过正式验证。难点在于原题中反复出现的子式也可能是证明本身需要拆开的对象。这种方法尤其适合[刻意代换的题](instance.py)，应另外测试在这些表达式上训练能否有同样效果。

```powershell
$w = "$r/models/compactTree/best.pt"
foreach ($n in 10,6,3) {
    $b = $n/10
    $tag = "A${n}n13"
    python -m v3.scale.predict $r shuffled "pm$tag" --weights $w --methods reserve10 --blend $b
    python -m v3.scale.predict $r composedDev "lo$tag" --weights $w --methods reserve10 --batch 128 --blend $b
    python -m v3.scale.predict $r instanceDev "ig$tag" --weights $w --methods reserve10 --batch 128 --blend $b
    python -m v3.scale.predict $r frontierDev "far$tag" --weights $w --methods reserve10 --batch 96 --cap 64 48000 --blend $b
    python -m v3.scale.certify $r "pm$tag" "lo$tag" "ig$tag" "far$tag" --metamath $mm
}
```
