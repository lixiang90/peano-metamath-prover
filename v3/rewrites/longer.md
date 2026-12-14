# 最短改写至少 30 或 40 步的随机等式

## 测试设计

在[上一批大等式](practice.md)中，保留随机次序的第十二轮 originalOrder 在开发题上得分最高。这次将它固定为主模型。对照包括原来的 selfTree、左到右训练的 leftOrder，以及原先的 19 种手写方法。三个网络一律使用相同的 parts 搜索，每道题上限 128 次展开。所有策略必须在 95 个符号的限制中完成，每一条成功路径都要逐步导出证明。

[生成程序](longer.py) · [题目分布](longer_data.json) · [推理前固定的权重、输入和预算](longer_lock.json)

- 在开发分区检查了更长随机游走能否产生足够多的高下界等式，只统计了下界分布。测试题的筛选不运行求解器。
- 先抽含 40 至 48 个叶子的随机加乘树。完全展开后有 4 至 56 个单项式，因子的总出现次数超过 48，在当前长度限制下无法直接写出完全展开式。随机合法游走 96 至 160 步，随机决定哪端作为题目起点。
- 按[十条规则下的必要步数](bounds.md)分层。32 个新种子各选 4 题，2 道下界 30 至 34 步，2 道至少 40 步。按完整展开多项式的分组指纹分区，并排除此前独立题组及具名算术例题。两组共 128 题。
- 参考证明可以超过求解器的 128 次上限。该上限仅用于候选求解器。即使参考路径很长也可能存在捷径，真正能够保证的是上述下界，且只限这套改写动作。
- 主要指标取全部 128 题的已验证解题数，分层单独报告。每种手写算法均可使用整份预算，按种子成组进行 10,000 次配对重抽样。

## 成绩

[逐求解器、逐种子统计](longer_results.json) · [验证日志摘要](longer_results_verification.json) · [下界与可重建的题例](longer_exhibit.json)

|步数下界|原次序 AR12|左到右 AR13|AR10|最佳手写|AR12 净增百分点与 95% 区间|AR12 成功且全部手写失败|
|---|---:|---:|---:|---:|---|---:|
|全部 128|69|62|52|5|+50.00 [42.97, 57.03]|63|
|30 至 34，64 题|46|42|44|5|+64.06 [51.56, 76.56]|41|
|至少 40，64 题|23|20|8|1|+34.38 [23.44, 46.88]|22|

AR12 比 AR10 多 17 题，差值 +13.28 个百分点，按生成种子配对重抽样的 95% 区间为 [6.25, 20.31]。与 AR13 的差异为 +5.47 个百分点，区间 [−3.13, 14.06]。这个结果支持继续训练长题，但没有证明保留随机顺序一定优于从左到右。

AR12 给出的成功证明中位数为 89 步，最难一组为 94 步。19 种手写方法合起来解出 7 道，其中难组仅 1 道。例题 ec8a5984 必须改写至少 43 步，AR12 用 67 步解出。全部参考路径及所有成功的求解路径都检查了下界，再分别由官方 Metamath 核验。这个题集故意选取无法在长度限制内完全展开的题目，擅长完全展开的算法在这里受到明显限制。

## 复现

```powershell
$a = "$r/ring"
python -m v3.rewrites.longer $a --manifest "$r/longer_data.json" --lock "$r/longer_lock.json"
python -m v3.rewrites.audit $a longerTest --reference --metamath "$r/mm64" --wsl
python -m v3.rewrites.recover $a "$r/longer_lock.json" longer_primary_hand2
python -m v3.scale.trial $a "$r/longer_lock.json" --metamath "$r/mm64" --wsl
python -m v3.scale.score $a "$r/longer_lock.json" "$r/longer_results.json"
python -m v3.rewrites.exhibits $a "$a/hardLonger" --locks "$r/longer_lock.json" --metamath "$r/mm64" --wsl
```

下一轮在[新的一批题上比较单向与两端交替训练](extend.md)。
