# 从短证明到长证明

## 换一种生成方式后还有效吗

每轮先在公开输入上完成搜索，再从封存的规则序列重建 Metamath 证明，核对导出题面的指纹。表格是开发实验，最终测试题另行封存。[逐次训练和验证记录](transfer.json)

| 轮次 | 变更 | 原生成器乱序开发集 / 1024 | 长证明开发集 / 1024 |
| --- | --- | ---: | ---: |
| 2 | 四种前提排列 | 837 | 未测 |
| 3 | 按内容引用公开前提 | 811 | 未测 |
| 4 | 八种前提排列，增大模型，加强正则化 | 865 | 8 |
| 5 | 从第四轮继续训练，使用 12280 条新证明 | 770 | 291 |
| 6 | 从第四轮重启，改为先确定规则的未知参数 | 821 | 369 |

各行使用相同的 `hybrid` 搜索策略。第三轮把每个前提分别编码后再联合处理，预测引用位置时用查询向量与各前提向量的点积。保持符号名不变，交换前提会一起交换它们的预测分数。这项性质通过了测试。开发集解题数下降，后续轮次沿用第二轮的编码方法。

第四轮模型有 11444708 个参数，5 层编码器、4 层解码器、隐藏维度 320、5 个注意力头。训练与验证使用的数据量相差较大，继续训练会过拟合。按监控集交叉熵最低的轮次保留权重。第五、六轮使用相同的第四轮权重、样本、随机种子、批大小和 2832 次更新，两轮分别在第 12 和 17 个 epoch 取得最低监控损失。监控用的是长题开发集。这里的分数不能当成独立检验。

## 新题如何产生

[生成器](compose.py)抽一条有前提的公开规则，选择一个开放子目标，把一条重新命名过的规则与它做有类型的合一。抽样时保留多种可选连接，惩罚相同规则的反复出现。若当前树太浅，优先延长较深的分支。部分叶子保留为条件，其余由源规则证明。输出只声明条件和结论实际使用的变量，保留所需的相异约束。所有前提打乱，变量重新编号。程序会排除目标直接出现在条件里、一步即可证明、相异约束冲突或无法重放的例子。

[批次程序](long.py)要求每份证书同时通过内部回放和外部 Metamath 核验。开发集用 16 个新种子，两库每个种子各出 32 道题，一半证明深度 5 至 8，另一半为 9 至 12。要求至少一个规则的两个子结论分别有证明。独立评测另用 32 个种子。两批按先前题面及互相的指纹去重。给定参考证明的深度不等于最短证明深度。

模型看不到抽中的规则、证明的长度和生成程序的内部状态。证明树也可以有多种答案。第五轮只在新分布训练，长题解题数增加，原来开发集的成绩下降。下一步把两种数据混合训练。

## 如何减少回溯

[前提顺序](ordering.py)由公开规则的结构决定，优先处理能确定较多新变量的前提，再比较常量数量及共享变量数量。例如使用分离规则证明 Q，要同时证明 P 和 P → Q。先处理 P → Q 有可能直接从已知条件确定 P 的内容。程序最终把子树还原为原始规则要求的顺序，交给未修改的内核。

第五轮调过搜索优先级。在 24 次展开和 16000 次检查或实例化的预算下，长题开发集上原策略解出 291 道。把可保留的分支从 10 减至 8，更重视合法动作之间的相对概率，增加对待证子目标数量的惩罚，同时减轻对长证明的惩罚，合计提高到 390 道。该组合命名为 `finish`。各因素的贡献没有单独分离。

第六轮用同一个 `finish` 策略解出 492 道，深度 5 至 8 的 512 道中解出 270 道，深度 9 至 12 的 512 道中解出 222 道。对照原生成器乱序开发集，解出 841 道。长题中的条件有时很强，可能存在与生成路径完全不同的简单解法，后续需查看实际获证深度和所用条件。

在这批 1024 道新题上，原求解器全预算直接搜索解出 9 道，先搜再复制公开子式解出 14 道。给手写策略换上同一合一程序，允许提前检查子目标能否直接闭合、改变子目标处理顺序，较好的 `focus` 解出 29 道。这些策略均未受训。细节见[旧求解器](baseline.py)和[手写优先级](hand.py)。

## 复现

先按[前两轮实验](README.md)生成并冻结基础批次。

```powershell
python -m v3.scale.train $r pointer4 --views 4 --shuffle-dev --epochs 22 --keep 8 --warmup 360 --pointer
python -m v3.scale.train $r context8 --views 8 --shuffle-dev --epochs 16 --keep 6 10 --warmup 550 --width 320 --heads 5 --enc 5 --dec 4 --dropout 0.18 --lr 0.0005 --batch 320
python -m v3.scale.long $r longDevGraphs --start 5000000 --count 16 --metamath $mm
python -m v3.scale.long $r longTestGraphs --start 6000000 --count 32 --metamath $mm
python -m v3.scale.long $r longDevGraphs --assemble composedDev
python -m v3.scale.long $r longTestGraphs --assemble composedTest --previous warm pilot validation test composedDev
python -m v3.scale.long $r longA --start 4000000 --count 96 --size 512 --mode train --metamath $mm
python -m v3.scale.long $r longA --assemble composeSlice --take 12 --previous warm pilot validation test composedDev composedTest
$adapt = @("--sets","composeSlice","--dev","composedDev","--views","2","--epochs","24","--initial","$r/models/context8/best.pt","--width","320","--heads","5","--enc","5","--dec","4","--dropout","0.15","--lr","0.00035","--batch","224","--warmup","230","--keep","8","16")
python -m v3.scale.train $r adaptSmall @adapt
python -m v3.scale.train $r adaptOrder @adapt --major
python -m v3.scale.predict $r composedDev long6 --weights "$r/models/adaptOrder/best.pt" --methods greedy hybrid finish
python -m v3.scale.certify $r long6 --metamath $mm
python -m v3.scale.hand $r composedDev longHand
python -m v3.scale.certify $r longHand --metamath $mm
python -m v3.scale.baseline $r composedDev longLegacy --double --metamath $mm
```
