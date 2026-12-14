# 证明需要多少步

[第十轮](controls.md) · [第十一轮汇总](horizon.json) · [冗余信息对照](horizon_noise.json) · [加强手写搜索](heuristic_extra.json)

第十轮的回溯对困难的长证明有帮助。可是在展开次数即将用尽的题目上，回头重试就可能没法写完证明。第十一轮先在根节点估计还需要多少步，再决定是否允许较多回溯。

冻结第十轮的 19884516 个参数，在每个解码位置用一个新加的 148993 参数小网络预测剩余动作数的对数。标签来自训练树，所以估计的是一条示范路径的长度，可能有更短的解。训练 4410 次更新，用时 151.93 秒。按监控集的回归损失取第 3 周期，此时第一步平均绝对误差 2.01 步，所有位置平均误差 1.63 步。逐个比较了前后权重中的 148 个原有张量，值全部相同。

## 每道题只选一次

若初始估计加一个固定余量已达到允许展开数，选 pair，每次保留两个合法候选，沿第一选择走到底。其余题选 pivot，保留三个，按归一化概率和未完成任务数回溯。两种方法都直接使用与已知前提完全相同的子目标，统一执行预算剪枝。

| 策略 | 乱序 / 1024 | 组合 / 1024 | 压力 / 512 | 无条件事实 / 1024 | 额外推论 / 1024 |
| --- | ---: | ---: | ---: | ---: | ---: |
| pair | 1007 | 1008 | 470 | 1008 | 1001 |
| pivot | 1015 | 1000 | 488 | 1016 | 1013 |
| 余量 4 | 1015 | 1009 | 488 | 1016 | 1013 |
| 余量 7 | 1015 | 1009 | 488 | 1016 | 1013 |
| 余量 10 | 1015 | 1010 | 488 | 1016 | 1013 |

所有解答均通过正式核验。组合题上余量 10 选择了 936 次 pair，压力题上只有 3 次。在这些开发集上，收益集中在 24 次预算内的长证明上，胜过固定 pair 只有两题。固定策略在多次推理中偶尔相差一题，单题变化不宜过度解读。

## 进一步加强对照

原题面里有按证明遍历顺序列出前提的倾向。新增的 order 搜索给用到新前提的分支加分，并优待按顺序引用。验证集 1024 题解出 244 题，打乱后 245 题，组合题 38/1024，压力题 17/512。还比较了子式支持度、最难子目标代价等规则。改进包括剩余预算剪枝，单独的前提次序并不能解释这些成绩。保留原有方法和所有新对照，方便按题组比较最强结果。

## 复现

沿用[第十轮](controls.md)的实验目录和变量。压力题的正式预算为 48 次展开和 32000 次检查或实例化，其余为 24 和 16000。

```powershell
python -m v3.scale.train $r costTree --sets warm composeTrain composeHard contextual --online --shuffle-dev --dev extended --major --epochs 5 --keep 2 4 --warmup 300 --width 384 --heads 6 --enc 6 --dec 5 --dropout 0.15 --lr 0.0008 --batch 384 --seed 41305 --initial "$r/models/contextA/best.pt" --freeze --horizon 1
$w = "$r/models/costTree/best.pt"
$methods = @("pivot","pair","reserve4","reserve7","reserve10")
python -m v3.scale.predict $r shuffled pm11 --weights $w --methods @methods
python -m v3.scale.predict $r composedDev lo11 --weights $w --methods @methods --batch 128
python -m v3.scale.predict $r stressDev st11 --weights $w --methods @methods --cap 48 32000 --batch 96
python -m v3.scale.predict $r sideDev sd11 --weights $w --methods @methods
python -m v3.scale.predict $r noiseDev ns11 --weights $w --methods @methods
python -m v3.scale.certify $r pm11 lo11 st11 sd11 ns11 --metamath $mm
python -m v3.scale.development $r "$r/horizon.json" --runs pm11 lo11 st11 --models costTree
python -m v3.scale.robust $r "$r/horizon_noise.json" pm11 ns11 sd11
$methods = @("order","support","hardest")
python -m v3.scale.hand $r validation basePlus --methods @methods --workers 8
python -m v3.scale.hand $r shuffled permPlus --methods @methods --workers 8
python -m v3.scale.hand $r composedDev longPlus --methods @methods --workers 8
python -m v3.scale.hand $r stressDev stressPlus --methods @methods --workers 8 --cap 48 32000
python -m v3.scale.certify $r basePlus permPlus longPlus stressPlus --metamath $mm
python -m v3.scale.development $r "$r/heuristic_extra.json" --runs basePlus permPlus longPlus stressPlus --models contextA
```
