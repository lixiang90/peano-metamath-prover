# 第九轮，训练题上的自我改进

[生成程序](imitate.py) · [轨迹变化](distillation.json) · [常规题与训练记录](self_training.json) · [长题](self_training_distant.json) · [完全展开](self_training_flat.json) · [人工例题](self_training_cases.json)

把第四轮的末尾权重冻结，使用 parts 方法在 81920 道长训练题上各做至多 32 次展开。求解只看题面。随后开放训练集的原始轨迹，在两条路径访问过的状态之间按合法的一步改写重新连边。用广度优先寻找捷径，并允许从任一状态一步到达其他合法见证。如果没有找到更短的路径，继续使用原路径。此过程只使用训练分区。

- 旧模型解出 65230 道，63494 道给出更短的证明。
- 允许在路径间走捷径后，69443 道证明缩短。总动作从 2704314 减为 1834170，少了 32.2%。其中 5755 道没有得到模型解，但在原路径上发现捷径。
- 加入 walk 和 broadShort 后共有 5940531 个动作。固定第七轮的初始权重、超参数、批次和更新数。训练 706.22 秒。因为从新动作集合抽样，三类题实际出现的比例也会变化。

| parts | 第七轮原路径 | 第八轮双向标签 | 第九轮缩短路径 |
| --- | ---: | ---: | ---: |
| 常规 32 次 / 1024 | 1010 | 1006 | 1012 |
| 长题 64 次 / 512 | 492 | 493 | 488 |

第九轮的 first 在完全展开题上解出 227/512，第七轮是 229/512。以上均在开发集上经过官方核验。缩短证明减少了训练语料的动作数，固定训练预算时的解题率没有稳定提高。

## 下一项对照

再让手写 stage 在训练分区 dense 的 101985 题上提供示范，保留所有未解题并复查捷径。[数据记录](cut_distillation.json)中，99800 道得到手写解，81016 道路径缩短，节省 963277 个动作。训练时另设一组带左右子树的模型，检查模型结构是否影响学习效果。

```powershell
python -m v3.rewrites.imitate $a distantTrain distSelf --weights "$a/models/broadB/last.pt" --batch 256 --workers 4 --budget 32 --method parts
python -m v3.rewrites.pack $a distSelf distSelf --workers 7
# $t 沿用第七轮的全部训练设置
python -m v3.rewrites.train $a distSelf longSelf @t
python -m v3.rewrites.teach_cut $a dense cutDense --workers 7
python -m v3.rewrites.pack $a cutDense cutDense --workers 7
```

[第七轮](paired.md)的评估命令将模型改为 longSelf，编号改成 9。
