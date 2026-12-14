# 短证明会不会提高解题率

[核验结果](training.json) · [题面改变后的结果](transfer.json) · [数据与证明语言](README.md)

## 两组配对训练

取相同的 220548 道训练题。一组保留随机路径，另一组用[三个手写搜索器](pack.py)能找到的较短路径替换其中 101088 道。两次都在 RTX 3090 上从相同初始化训练 16000 次，参数量 2301707，初始随机种子 71249，最大学习率 0.0007，预热 900 步，批大小 768。保留各长度桶的尾批，所以实际动作数略有不同。每批随机置换变量名。两组耗时 518.98 秒和 534.37 秒，机器还在同时做其他实验。

每题至多展开 32 个表达式。在同一组 1024 道开发题上，直接对比第 16000 步，所有答卷都通过了 Metamath。

| 搜索策略 | 随机路径 | 短证明 |
| --- | ---: | ---: |
| greedy，选概率最高的未访问邻居 | 987 | 981 |
| neural，按归一化的累计负对数概率回溯 | 588 | 890 |
| deeper，额外考虑剩余步数 | 976 | 979 |
| first，只对偏离当前首选的动作收费 | 988 | 984 |
| joint，结合符号对齐 | 963 | 967 |
| guide，降低对齐权重，加入剩余步数 | 975 | 987 |

在 first 策略下，随机路径训练的模型通过的 988 题中有 986 道解法与生成器不同，749 道更短。短证明对 neural 搜索有明显帮助。将首选动作的代价降到零后，两组结果相近。短证明的监控损失在 11000 步最小，该权重配合 first 解出 975 题。只比较随机路径上的动作准确率会低估模型找到其他证明的能力，随机路径组预测参考动作的准确率只有 36.06%。

## 更强的手写对照

[双向搜索及混合距离](hand.py) · [按目标顺序直接重排](regroup.py)

| 纯手写方法 | 32 次 / 1024 | 128 次 / 1024 |
| --- | ---: | ---: |
| 之前表现最好的局部对齐 | 725 | 852 |
| 双向对齐，两端展开都收费 | 655 | 848 |
| 局部对齐与树差异加权 | 729 | 842 |
| 按子树和子多项式出现次数比较 | 599 | 698 |
| 直接变形到目标的操作数顺序 | 388 | 578 |

直接重排根据两边子式的多项式是否相同决定在哪里递归。如果需要展开，就对两侧应用分配律。对于相加或相乘的多项，先找目标左端需要的操作数。用结合律逐层把它移到左端，保留其余操作数构成的树。每次旋转、交换和分配都要计费，两个方向的变形都会记入同一预算。中间项超过 95 个符号视为失败。

## 刻意消除随机漫步留下的结构

[预设的额外评测](expanded_protocol.json) · [生成器](expansion.py)

将非负多项式完全展开，独立重新排列单项式和因子并随机加括号。这个生成过程不走随机改写路径。仍然以整个多项式为分组单位划分训练、开发和测试，额外排除原开发和原测试的分组。选题后再用规范化生成参考证明，不限步数。开发集 512 份参考证明全部通过官方核验，最长达 1005 次原子改写，不能据此断言最短证明也需要这么多步。

最初尝试仅用最多 40 个叶子的项抽每类 512 道测试题，平方题很快耗尽独立分组，未用于求解评测。正式额外面板采用 10 至 47 个叶子、4 到 14 个单项式。平方题的平方根由两项或三项组成。每类另有 128 道开发题和 256 道测试题，按种子分批。以下均为开发题，每题最多 128 次展开。

| 方法 | 原开发集 / 1024 | 完全展开 / 512 |
| --- | ---: | ---: |
| 双向搜索 | 848 | 86 |
| 递归对齐后规范化 | 402 | 203 |
| 按目标顺序直接重排 | 578 | 487 |
| 原始路径 first | 1010 | 183 |
| 短证明 first | 未测 | 204 |

完全展开会消除许多局部线索。专用重排在这一组显著占优。原来的随机漫步分数不能直接外推到换过生成器的代数题。后续要让系统在看到题面后选择求解方法。

## 复现

先用[基础步骤](README.md)生成数据与监控张量。Windows 上使用在 WSL 下编译的 64 位 Metamath。

```powershell
$a = "$r/ring"
python -m v3.rewrites.train $a walk walkA --mix --keep 4000 8000 12000
python -m v3.rewrites.train $a distill shortA --mix --keep 4000 8000 12000
$methods = @("greedy","neural","deeper","hybrid","joint","strong","first","relax","near","blend","guide")
python -m v3.rewrites.predict $a dev walk16k --weights "$a/models/walkA/best.pt" --methods @methods
python -m v3.rewrites.predict $a dev short16k --weights "$a/models/shortA/last.pt" --methods @methods
python -m v3.rewrites.predict $a dev walk128 --weights "$a/models/walkA/best.pt" --methods greedy first deeper joint --budget 128
python -m v3.rewrites.hand $a dev plus32 --methods two blend counts
python -m v3.rewrites.hand $a dev plus128 --methods two blend counts --budget 128
python -m v3.rewrites.hand $a dev ac32 --methods regroup
python -m v3.rewrites.hand $a dev ac128 --methods regroup --budget 128
python -m v3.rewrites.audit $a walk16k short16k walk128 plus32 plus128 ac32 ac128 --metamath "$r/mm64" --wsl
python -m v3.rewrites.expansion $a flatDev dev --start 7600000 --count 128
python -m v3.rewrites.expansion $a flatTest test --start 7700000 --count 256
python -m v3.rewrites.audit $a flatDev flatTest --reference --metamath "$r/mm64" --wsl
python -m v3.rewrites.hand $a flatDev flatHand --methods context canonical align two blend match --budget 128
python -m v3.rewrites.hand $a flatDev flatAc --methods regroup --budget 128
python -m v3.rewrites.predict $a flatDev flatWalk --weights "$a/models/walkA/best.pt" --methods greedy first deeper --budget 128 --batch 128
python -m v3.rewrites.predict $a flatDev flatShort --weights "$a/models/shortA/last.pt" --methods greedy first --budget 128 --batch 128
python -m v3.rewrites.audit $a flatWalk flatShort flatHand flatAc --metamath "$r/mm64" --wsl
python -m v3.rewrites.development $a "$r/transfer.json" --split flatDev --runs flatWalk flatShort flatHand flatAc
```
