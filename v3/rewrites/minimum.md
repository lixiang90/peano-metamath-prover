# 有改写长度下界的补充挑战

[取样清单](minimum_data.json) · [参考路径的验证](minimum_reference.json) · [求解前锁定的配置](minimum_lock.json) · [下界推导](bounds.md)

在原始算术配置已经锁定后，增加一组独立的难题。额外取样规则先在开发分区检查了产率，未按任何算法的成功或失败选题。这组不改变主测试，不用来选择权重。主模型仍为 selfTree 的 parts，手写对照仍为主测试的 19 个方法，每题分别比较 64 次与 128 次展开。

从随机生成的 26 到 38 个叶子的二叉树开始，叶子从 5 到 16 个字母的随机集合中抽取，每棵树的加号概率在 0.05 到 0.20 之间均匀取值。要求有 4 到 80 个展开单项式，完全展开超过 95 个符号。每次随机走 40 到 64 步，随机确定哪一端作起点。只保留归入独立测试分区的多项式组，再排除原有测试和人工例题的多项式组。

32 个新种子，每个种子分别抽取 4 道下界在 14 到 17 之间的题，4 道下界至少为 20 的题。这里使用[基础下界](bounds.py)，没有枚举第一步。14 到 17 指计算出来的下界所在的区间，实际最短证明仍可能更长。总共 256 道无开放前提的等式，全部参考解已通过官方 Metamath 验证。最高的计算下界为 29 步。这里的“步”仅限这十种单点改写。两档预算的题相同。

```powershell
$a = "$r/ring"
python -m v3.rewrites.minimum $a "$r/sealMinimum.json" "$r/minimum_data.json" --workers 4
python -m v3.rewrites.audit $a minimumTest --reference --metamath "$r/mm64" --wsl --workers 6
python -m v3.scale.trial $a "$a/length_lock.json" --freeze "$r/sealMinimum.json"
python -m v3.scale.trial $a "$a/length_lock.json" --metamath "$r/mm64" --wsl --workers 6
python -m v3.scale.score $a "$a/length_lock.json" "$a/length_results.json"
```

要生成原始面板的下界分布，可另运行 `python -m v3.rewrites.hardness $a dev distantDev flatDev test distantTest flatTest --workers 4 --out "$r/bounds_data.json"`。所有证明搜索程序都不接收这些统计量。
