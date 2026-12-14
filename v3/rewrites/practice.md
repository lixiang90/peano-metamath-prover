# 大等式的配对训练

在独立的[最短步数挑战](minimum.md)之外，再取一批相同难度区间的题检验改进。这个补充实验不会改变原有模型和测试结论。

## 假设与比较

随机改写可能在互不依赖的子树之间来回切换。若在相同题目、相同证明长度和相同规则次数下，尽量先处理左边，模型预测下一条动作时是否更容易？从第十轮 selfTree 的最后一份权重出发，训练两次。

- originalOrder 学习随机顺序。
- leftOrder 尝试交换位置独立的相邻动作，把左边的子任务提前。每次修正由于分配律导致的位置变化。移动后如果会突破 95 个符号，保留原来的顺序。每次交换前检查新中间式是否在整条路径中出现过，拒绝产生环的交换。两种顺序都要通过重放。

在训练前固定 leftOrder 为实验主模型，以 originalOrder 和原第十轮为比较对象。三个模型都用 parts，只取末尾权重。另有 19 个各自独立的手写对照。每个求解器每题均有 64 次展开。关心差值和成对得失，包括负结果。与[主评测](locked.md)分开报告。

## 数据与运行

[程序](practice.py)在训练分区随机生成 16384 道大等式，两个难度层各半。开发 128 道、测试 256 道，排除人工题和之前各自分区用过的多项式指纹。独立题目隐藏路径及难度层。正式求解前固定权重摘要、验证器、题面和所有手写方法。两种训练额外混入同一份 distSelf。分桶按实际表达式长度进行，排序会改变中间表达式和分桶，故不声称每批填充量或实际抽中的样本完全一致。模型、更新数、批量、优化器、学习率和种子都相同。

```powershell
python -m v3.rewrites.practice "$r/ring" "$r/sealPractice.json" v3/rewrites/practice_data.json --workers 8
python -m v3.rewrites.audit "$r/ring" practiceDev practiceTest --reference --metamath "$r/mm64" --wsl
python -m v3.rewrites.pack "$r/ring" practiceWalk practiceWalk
python -m v3.rewrites.pack "$r/ring" practiceOrder practiceOrder
python -m v3.rewrites.train "$r/ring" practiceWalk originalOrder --extra distSelf --initial "$r/ring/models/selfTree/last.pt" --mix --keep 5000 --updates 10000 --warmup 520 --batch 320 --lr 0.00018 --seed 71270 --children
python -m v3.rewrites.train "$r/ring" practiceOrder leftOrder --extra distSelf --initial "$r/ring/models/selfTree/last.pt" --mix --keep 5000 --updates 10000 --warmup 520 --batch 320 --lr 0.00018 --seed 71270 --children
python -m v3.scale.trial "$r/ring" "$r/practice_lock.json" --freeze "$r/sealPractice.json"
python -m v3.scale.trial "$r/ring" "$r/practice_lock.json" --metamath "$r/mm64" --wsl
python -m v3.scale.score "$r/ring" "$r/practice_lock.json" "$r/practice_results.json"
```

训练配对与统计见[数据摘要](practice_data.json)。重新生成时使用空目录。首次打包发现交换相互独立的动作可以把一对抵消动作推到证明末尾，让标签要求解出题后还继续走。已在训练开始前加入上述无环检查，重新生成两个训练文件，保留相同的测试题。
