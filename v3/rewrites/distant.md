# 完全展开超过项长上限时

[采样器](distant.py) · [预留的题面、预算和对照](distant_protocol.json) · [分区与证书](distant_data.json)

所有题的完全分配形式至少有 97 个符号，任何求解器的每个中间表达式最多 95 个符号。仍可计算多项式作为提示，但需提交实际的局部改写序列。每道题的已知证明至少 24 步，允许 64 次展开。题型包括等式、整除、偶数和平方数。

- large 从规模更大的表达式随机走 24 到 40 步。在移除部分绕路后仍要求至少 24 步。
- fork 从一个未公开的中间式向两边走。等式的左右端由两条不同路径产生。整除题分别改写原来的积和除数。平方及偶数题先独立改变原始见证的两份副本，再对组合后的整体改写。连接或倒转这些路径得到一个参考证明，再去除循环。求解时看不到见证、分叉点或生成路径。

训练 81920 题，共 2704314 个逐步核对的动作。开发 512 题，测试 1024 题。训练、开发和测试仍按多项式分组，额外剔除已有同分区测试集和人工例题的组。全部开发和测试参考程序经官方 Metamath 核验。参考深度不代表最短证明。题面不含新的运算符或负例。这个补充测试用于考察长证明和分布变化，原定主指标不变。

```powershell
python -m v3.rewrites.distant $a distantDev dev --start 8200000 --count 16 --size 5 --workers 8 --per-cell 64
python -m v3.rewrites.distant $a distantTest test --start 9200000 --count 32 --size 5 --workers 8 --per-cell 128
python -m v3.rewrites.distant $a distantTrain train --start 7900000 --count 160 --size 64 --workers 8
python -m v3.rewrites.audit $a distantDev distantTest --reference --metamath "$r/mm64" --wsl --workers 7
python -m v3.rewrites.audit $a --manifest "$a/distant_data.json" --panels distantTrain distantDev distantTest
python -m v3.rewrites.pack $a distantTrain distant --workers 7
```
