# 常见的证明步骤能解释多少成绩

[规则计数与训练来源](frequency_training.json) · [训练与预测](frequency.py) · [开发集结果](frequency.json)

作为额外对照，用与第十五轮相同的八批数据做一次计数。共 955482 个问题、15572406 个证明动作。沿用模型的子证明顺序、合法性检查、按估计长度在 pair 和 pivot 之间选择一次的 reserve10、搜索上限和核验程序。试图去掉神经网络，只靠常见动作预测下一步。

- 第一条规则看前提数、目标开头的符号、目标前八个符号、前提首符号的无序列表。所有变量替换为类型。平均示范长度用于决定搜索策略。
- 后续动作看上一步、待证命题在父规则中的位置、前两步动作和它们的组合。每个前提引用都归成同一类，推理时将其概率均摊给当前前提。前提恰好匹配时沿用搜索器的直接关闭规则。
- 每一个更细的上下文保留至少三次出现的项，用 20 个伪观测向上一级频率平滑。在 PA+ 和 K2 分别保留 95363、100627 个上下文。表占约 40 MB。不会存储或检索一条完整证明。

| 开发题 | 频率表 | 第十四轮单视图网络 |
| --- | ---: | ---: |
| 乱序 / 1024 | 156 | 1018 |
| 组合 / 1024 | 11 | 998 |
| 代换 / 999 | 9 | 958 |
| 外推 / 512 | 16 | 452 |

[神经对照](instances.md)在第十三轮权重上继续训练过，有更多次数据遍历。频率表从训练中学习，和未训练基线分开统计。这组实验只说明这种局部频率表不足以解释高分。它没有编码变量的对应关系、完整前提或更长的解码历史，不能由此排除更强的检索法，也不能据此声称模型理解了抽象数学。

```powershell
python -m v3.scale.frequency $r fit countsA
$w = "$r/models/countsA/last.pt"
python -m v3.scale.frequency $r shuffled pmFreq --weights $w
python -m v3.scale.frequency $r composedDev loFreq --weights $w --batch 128
python -m v3.scale.frequency $r instanceDev igFreq --weights $w --batch 128
python -m v3.scale.frequency $r frontierDev farFreq --weights $w --batch 96 --cap 64 48000
python -m v3.scale.certify $r pmFreq loFreq igFreq farFreq --metamath $mm
python -m v3.scale.development $r "$r/frequency.json" --runs pmFreq loFreq igFreq farFreq
```
