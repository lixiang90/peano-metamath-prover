# 第六轮，让运算符读取自己的两个操作数

[模型](network.py) · [常规开发题](tree.json) · [完全展开](tree_flat.json) · [长题](tree_distant.json) · [人工例题](tree_cases.json)

一个加号可能要交换左右两项，也可能要把两个乘积的公因子提出来。网络需要比较它的两个操作数。前缀记号下，左孩子就在运算符之后，右孩子则需要跨过整棵左子树。原来的注意力可以自行学习寻找这些位置。现在用子树长度直接定位，在第 1、3、5 层注意力前，拼接有序的左右子树表示，经过小型前馈网络再加回运算符位置。新分支最后一层初始化为零，起点与第四轮完全一致。

第五、六轮用同一组 9416044 个动作、同一初始化来源和随机种子，批大小 576，各更新 20000 次，比较最后一步。新增分支也增加了参数和开销，这里只对齐更新数。

| 模型 | 参数 | 秒 | 常规 16 次 / 1024 | 常规 32 次 / 1024 | 完全展开 128 次 / 512 | 长题 64 次 / 512 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 第五轮 first | 2301707 | 730.87 | 896 | 991 | 262 | 427 |
| 第六轮 first | 2635211 | 925.21 | 913 | 993 | 297 | 448 |

完全展开改善 35 道，距离手写 stage 的 493 道还有明显差距。第六轮用[双向和局部目标](chase.md)中的 balance 能证明 994 道常规题和 463 道长题，改用 parts 则是 996 和 473。第四轮 parts 在这两组上已有 1006 和 472。对长题而言，改进搜索对第四轮模型也很有效。以上都是开发集结果。

## 复现

沿用[第五轮](dense.md)的变量和训练包，再准备[长题](distant.md)和[第四轮对照](chase.md)。

```powershell
python -m v3.rewrites.train $a dense treeA --extra broadShort walk --initial "$a/models/broadB/last.pt" --mix --keep 4000 8000 12000 16000 --updates 20000 --warmup 750 --batch 576 --lr 0.00034 --seed 71251 --children
$w = "$a/models/treeA/last.pt"
python -m v3.rewrites.predict $a dev wide6 --weights $w --methods greedy first balance witness parts
python -m v3.rewrites.predict $a dev quick6 --weights $w --methods greedy first guide --budget 16
python -m v3.rewrites.predict $a named classic6 --weights $w --methods greedy first deeper joint guide --budget 256
python -m v3.rewrites.predict $a flatDev flat6 --weights $w --methods greedy first --budget 128 --batch 128
python -m v3.rewrites.predict $a distantDev distant6 --weights $w --methods greedy first balance witness parts --budget 64 --batch 128
python -m v3.rewrites.audit $a wide6 quick6 classic6 flat6 distant6 --metamath "$r/mm64" --wsl --workers 7
python -m v3.rewrites.development $a "$a/tree.json" --runs wide6 quick6 subNear4 --models treeA
python -m v3.rewrites.development $a "$a/tree_flat.json" --runs flat6 --split flatDev
python -m v3.rewrites.development $a "$a/tree_distant.json" --runs distant6 subFar4 --split distantDev
python -m v3.rewrites.cases $a "$a/tree_cases.json" classic6
```
