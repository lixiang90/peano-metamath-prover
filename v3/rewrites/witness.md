# 先确定见证的具体写法，再开始改写

[训练标签](witness_data.json) · [训练曲线](witness_training.json) · [完全展开的开发集](witness_flat.json) · [普通开发集](witness_long.json)

以证明一个表达式是平方为例。多项式求根能告诉我们平方根是什么，但 $(a+b)c$ 和 $c(b+a)$ 这两种写法到原式的距离可能相差很多。任务要求在预算内用交换、结合、分配等局部等式给出一条完整路径。对一个候选平方根写法，目标就是产生形如 $w\times w$ 的式子。要证明偶数，只要把终点换成 $w+w$，整除换成 $d\times w$。等式的终点由题面给出。

## 学习代价

[候选生成](witnesses.py)从公开的多项式求出商、根或一半的系数，按变量在原式中出现的先后、频次等排列因子及加数。每个不同终点分别尝试 stage、factor、peel 三种构造顺序。[生成标签](witness_data.py)只在训练分区离线运行，成功代价是展开次数，超过 192 次或失败记为 200。共 75183 题、497305 种终点、1491915 种方案。多项式同组的题都进入同一侧，其中 3653 题专用于选训练检查点。

[打分器](rank.py)共有 79875 个参数。它使用 62 项公开特征，包括重合子树、变量顺序差异、叶深和公因子位置，另输入相对于本题候选平均值的偏差。本机 RTX 3090 训练 7000 步，用时 23.56 秒。按内部留出组的总代价选第 5500 步，默认写法代价 184216，学习选择为 160806，离线遍历全部方案取最优为 151837。上线时冻结选择，每道题只执行一个方案，无失败重试。

## 开发集

完全展开的题共 512 道，预算 128。成功均由官方 Metamath 验证。总展开包括失败题。

| 方法 | 成功 | 总展开 |
| --- | ---: | ---: |
| 固定写法和 stage | 493 | 31492 |
| 手写相似度和 stage | 498 | 28868 |
| 手写相似度和 factor | 497 | 28793 |
| 手写相似度和 peel | 488 | 29346 |
| 学习选择写法和顺序 | 501 | 27802 |

净增 3 题，仍需独立测试。学习方法在四类中只有平方题未满分，117/128。这里使用了精确的多项式算法，网络从候选中选择写法，并未从零猜出商或平方根。特征提取及代数运算未计入搜索展开。

[组合策略](planned.py)在起点已完全展开且预算至少为 48 和起点长度两者的较大值时使用选择器。其余题交给神经策略 parts。在有 128 次预算的普通开发集，使用第七轮动作模型时 87 道交给选择器，937 道交给 parts，合计 1018/1024。该方法单列，与每步神经改写分开报告。

```powershell
$a = "$r/ring"
python -m v3.rewrites.witness_data $a dense planCosts --workers 8
python -m v3.rewrites.rank $a planCosts rankA
python -m v3.rewrites.planned $a bundle mixed7 --combine longWalk/last rankA/best
python -m v3.rewrites.planned $a flatDev plannedFlat7 --weights "$a/models/mixed7/last.pt" --budget 128 --batch 128
python -m v3.rewrites.hand $a flatDev layoutFlat --methods layoutStage similar --budget 128
python -m v3.rewrites.hand $a flatDev layoutMore --methods similarFactor similarPeel --budget 128
python -m v3.rewrites.audit $a plannedFlat7 layoutFlat layoutMore --metamath "$r/mm64" --wsl
```
