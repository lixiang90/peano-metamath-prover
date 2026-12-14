# 用新生成的长等式继续训练

[上一批难题](longer.md)里，原次序训练的 AR12 在最难的 64 题上只解出 23 道。本轮保持无前提等式的形式系统、十条改写、长度限制、输入格式和推理预算，重新选取训练和独立测试组。上一批解题记录只用于提出实验问题，没有转入训练。

[生成程序](extend.py) · [训练和新测试分布](extend_data.json) · [受控训练](extend_trial.py)

## 训练前的选择

- 在训练分区生成 96 至 160 步的随机游走，每道题的证明长度下界至少 25 步。64 个种子各生成 128 题，去掉一个重复的多项式组，最后有 8,191 题，1,051,796 个动作。
- 从 AR12 相同末轮权重继续训练两个模型。AR17 保持起点到终点的次序。AR18 从两端走，两边式子长度接近时交替选择，否则选择较长的一端。两者使用同一份路径，每一步各训练一次，目标和动作方向可以不同。另混入相同的 16,384 道原有大等式，以减少对旧任务的遗忘。
- 两个模型分别在 RTX 3090 上训练 4,000 次更新，批量上限 320，学习率峰值 0.00012，预热 300 步，种子 71288。直接采用末轮。两组张量按实际输入长度分桶，因此不要求每个批次都逐行相同。
- 预定 **两端交替的 AR18** 为主模型。另跑 AR17 和起始模型 AR12。每份权重只用 parts 和 128 次展开，保留 19 个手写策略。整组 128 题为主，分层作为辅助诊断，按 32 个独立生成种子配对重抽样 10,000 次。
- 新测试排除旧题多项式组，沿用 30 至 34 步与至少 40 步的两个下界层，各取 64 题。题面和参考解在训练前生成并通过官方验证。三组权重和所有对照在任何新测试预测前再次锁定。

## 复现

```powershell
$a = "$r/ring"
python -m v3.rewrites.extend $a --out "$r/extend_data.json"
python -m v3.rewrites.audit $a extendedTest --reference --metamath "$r/mm64" --wsl
python -m v3.rewrites.pack $a extendedWalk extendedWalk
python -m v3.rewrites.pack $a extendedWalk extendedPaired --paired
python -m v3.rewrites.extend_trial $a one
python -m v3.rewrites.extend_trial $a paired
python -m v3.rewrites.extend_trial $a seal --lock "$r/extend_lock.json" --report "$r/extend_training.json"
python -m v3.rewrites.recover $a "$r/extend_lock.json" extended_primary_hand2
python -m v3.scale.trial $a "$r/extend_lock.json" --metamath "$r/mm64" --wsl
python -m v3.scale.score $a "$r/extend_lock.json" "$r/extend_results.json"
```

## 独立测试结果

[训练记录](extend_training.json) · [预测前的锁定文件](extend_lock.json) · [全部配对统计](extend_results.json) · [各组验证结果](extend_results_verification.json) · [困难实例与完整动作](extend_exhibit.json)

| 方法 | 总计 128 | 下界 30 至 34，64 题 | 下界至少 40，64 题 |
|---|---:|---:|---:|
| AR12，续训前 | 74 | 50 | 24 |
| AR17，单向 | 80 | 54 | 26 |
| **AR18，两端交替** | **79** | **54** | **25** |
| 最强单个手写 moving | 8 | 8 | 0 |
| 19 个手写方法的并集 | 10 | 10 | 0 |

AR18 比最佳手写策略多 71 题，差值为 +55.47 个百分点，95% 配对区间 [46.09, 64.06]。19 种手写方法共解出的 10 道均被 AR18 覆盖。整组成功证明的中位长度为 81 步，在下界至少 40 的子集为 93 步。这些题特意选择在长度限制下难以完全展开的等式，结论只适用于规定的规则和分布。

**续训带来的净增益仍不确定。** 相比 AR12，AR18 新解出 17 道，同时丢掉 12 道，差值 +3.91 个百分点 [−3.91, 11.72]。与 AR17 相比，AR18 独自解出 12 道，丢掉 13 道，差值 −0.78 个百分点 [−9.38, 7.81]。两个区间都包含零。测试前指定了 AR18，所以不按测试分数切换到 AR17。三份权重在同一题上的成败有差异，但不能把它们各跑一遍的并集当成一次搜索的成绩。

在例题 `f7b55146` 上，按十条改写规则计算的下界为 46 步。AR18 在 128 次展开中使用 124 次，给出一条 124 步证明，参考路径有 152 步。可从 Git 中保存的公开动作独立重放。

```powershell
python -m v3.rewrites.exhibits $a "$a/replayExtended" --replay v3/rewrites/extend_exhibit.json --metamath "$r/mm64" --wsl
```

## 追加搜索预算的诊断计划

前面的分数保持不变。看到 128 次展开的结果后，在[同一批题上](effort_lock.json)让所有 19 个手写策略分别得到 512 次展开。先把 AR18 的 128 次结果与这些对照的最佳单项、并集比较，再让 AR18 也得到 512 次展开。全程不更换权重、改写规则、策略和长度限制。重新验证每一条成功证明，分开报告全部题和至少 40 步组。这个比较会复用已知测试题，只研究搜索上限的影响。
