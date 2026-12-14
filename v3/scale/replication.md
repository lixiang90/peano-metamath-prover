# 配对训练和随机种子检查

以下两组补充实验提前确定，只读取开发题的预测。它们不参加[最终选型](selection.md)，不修改任何已预留的测试求解器。所有结果按正式核验的题数报告。

## 只改变是否实施变量代换

直接比较第十三至十四轮混入了多训练几轮的作用。在[配对实验](matched.py)中，从 compactTree/best 的同一份权重和新的 AdamW 状态出发。按 instanceMixed 每一行的 parent 找回它的原题。必须是同一个库、同一前提数量、同一条证明动作序列。原题可能已经被上游模型见过，这是继续复习原题与学习新实例的对照。

每组分 23 个长度桶，共 124821 题，2348404 个有效动作。每一对按较长的输入一起填充，故每边均有 15451168 个输入位置和 3306816 个预测位置。两边的实际非填充输入长度本来就不同。原题共 11495378 个，代换题 13494432 个。每组跑一个周期，批量 320，403 次更新，前 75 步预热，峰值学习率 0.000125，长度损失系数 0.12。每个种子的两组数据共享批次顺序、输入形状和前提置换，通过核对每个批次的形状和打乱后的完整标签字节检查。使用 41901、41902、41903 三个种子，不根据开发集选择检查点。

[评测](matched_eval.py)同时比较乱序、组合、代换和外推题。全部采用最后一步单视图 reserve10。关心的主要差别是 instanceDev 的解题率，并同时关注原始题目有没有退步。不同种子复用同一份题，不能将其视作三倍大的独立测试集。

```powershell
python -m v3.scale.matched $r prepare
python -m v3.scale.matched $r train
python -m v3.scale.matched_eval $r "$r/matched_report.json" --metamath $mm
```

## 更换选中方案最后一轮训练的随机种子

[复跑脚本](repeat.py)从最终选中的主模型读取训练参数、上一轮初始权重和训练来源。为两类任务各用两个不同的随机种子，证明树用 41321、41322，算术改写用 71261、71262。训练结束必须与原配置的架构、训练集、步数、批量和学习率逐项比对。证明树仍取监控损失最低的权重，使用原选定的题面读法。算术仍取最后一步和 parts。沿用各自选型时的开发分区，完整报告两次复跑，不用这些权重替换已选模型。

复跑只改变最后一阶段的随机源。训练数据和上游神经权重没有重新生成，也不估计在任意其他形式系统上的波动。

```powershell
python -m v3.scale.repeat $r scale train
python -m v3.scale.repeat $r scale verify --metamath $mm --report "$r/scale_repeated.json"
python -m v3.scale.repeat "$r/ring" rewrites train
python -m v3.scale.repeat "$r/ring" rewrites verify --metamath "$r/mm64" --wsl --report "$r/ring/repeated.json"
```
