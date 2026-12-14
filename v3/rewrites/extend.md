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
