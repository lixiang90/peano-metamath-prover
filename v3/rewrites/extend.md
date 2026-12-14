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

### 增加预算的结果

[同预算结果](effort_results.json) · [逐文件核验](effort_results_verification.json) · [跨预算比较](effort_comparison.json) · [检查与复算代码](effort.py)

| 分组 | AR18 128 次 | AR18 512 次 | 最佳手写 512 次 | 19 种手写各 512 次的并集 |
|---|---:|---:|---:|---:|
| 全部 128 题 | 79 | 124 | 43 | 77 |
| 下界至少 40 的 64 题 | 25 | 60 | 20 | 31 |
| 下界 30 至 34 的 64 题 | 54 | 64 | 31 | 46 |

- AR18 保持 128 次时，比 512 次的最佳单项 moving 多 36 道，差值 +28.13 个百分点 [16.41, 39.84]。对比 19 种手写各 512 次的并集，模型单独解出 21 道，手写单独解出 19 道，差值 +1.56 个百分点 [−9.38, 11.72]。无法区分二者的总体成功率。
- 同样增加到 512 次，AR18 覆盖原来解出的 79 道并增加 45 道。相对 512 次的最佳手写单项高 63.28 个百分点 [55.47, 70.31]，相对并集高 36.72 个百分点 [29.69, 43.75]。19 种手写各用一份预算，并集里没有 AR18 漏掉的题。手写 abstract 出现 5 次中间式越过 95 符号限制，按事先约定算失败。即使这些都给分，并集也只增加到 78。
- 在至少 40 步的子集中，AR18 新解出 35 道。与同样 512 次的最强单项 abstract 相差 +62.50 个百分点 [50.00, 75.00]。所有对照并集仍漏掉模型解出的 29 道。这一组成功路径的中位数是 144.5 步，最长 498 步。路径长不能当作必要步数。
- 追加预算在这里的效果明显大于最近两轮续训。对后续训练，更直接的目标是将较高预算下成功的路径缩短，用训练分区内的此类证明监督小预算搜索。以上 128 道题及其结果继续留作测试，不可作为这种训练的输入。

下面在完成前一节的 128 次评测后运行。四倍预算配置可由 `python -m v3.rewrites.effort $a "$r/effort_lock.json" --seal` 在首次推理前生成，亦可直接使用 Git 中的同名文件。

```powershell
$l = "v3/rewrites/effort_lock.json"
python -m v3.rewrites.recover $a $l effort_primary_hand2
python -m v3.scale.trial $a $l --metamath "$r/mm64" --wsl
python -m v3.scale.score $a $l "$r/effort_results.json"
python -m v3.rewrites.effort $a "$r/effort_comparison.json"
```

### 最后四题卡在哪里

[逐题结果和验证器摘要](retries.json) · [原路径与缩短路径](retry_proofs.json)

将 512 次时 AR18 没有解出的四道题全部取出。从单独解压的 models.zip 中按编号读取公开题面，用[单题入口](solve.md)的 long 配置，为每题分别重新分配 2,048 次展开给 AR18 和 moving。结果仅用于诊断。题目是按 AR18 的失败筛选出来的，这组胜率不能用来比较两种方法的总体能力。

| 题目 ID 前缀 | 必要步数下界 | AR18 展开次数 / 证明步数 | moving 展开次数 / 证明步数 |
|---|---:|---:|---:|
| fc374e6b | 41 | 1,742 / 1,742 | 1,626 / 112 |
| d8a71e46 | 40 | 未解 | 543 / 98 |
| 8b4802cc | 42 | 992 / 992 | 未解 |
| 21e544d2 | 40 | 未解 | 未解 |

模型给出的两条长路径都没有重复状态。只允许在各自走过的状态之间加一条合法改写边，再用[现有路径缩短程序](imitate.py)做广度优先搜索，分别得到 1,585 和 668 步。这一步使用额外计算，未计入任何求解分数，也没有查询参考解。第一题有手写方法给出的 112 步证明，说明即使把原路线上的捷径都找出来，仍可能错过更好的路线。对下一轮训练，更有价值的做法是在训练题上从多个方向获取不同路径，再让网络学习哪些中间式能更快地接通两端。

四条原始证明和两条缩短证明可在同一数据库中重放。下列命令只需要公共库、Git 中的动作和验证器。

```powershell
python -m v3.rewrites.exhibits $a "$a/replayRetries" --replay v3/rewrites/retry_proofs.json --metamath "$r/mm64" --wsl
```
