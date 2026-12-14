# 用完整随机证明树训练 PA+ 证明器

[正式独立测试结果](results.md) · [辅助命题与训练证明重叠情况](intermediates.md) · [算术长证明的配对消融](../rewrites/practice.md)

[第十五轮和独立测试配置](all_data.md) · [配对实验结果](replication.md) · [无前提算术的独立结果](../rewrites/results.md)

[v3 总览](../RESULTS.md) · [本机推理和实验存档](archive.md)

[常见动作的频率能解释多少成绩](frequency.md) · [生成最终对照配置](experiment.py)

[第十四轮与变量代换训练](instances.md) · [独立评测前的选型规则](selection.md)

[简化题面再评分](abstract.md) · [费马小定理的固定素数情形](../fermat/README.md)

[第十三轮与变量代入实验](compact.md) · [检查训练重叠与子证明复用](overlap.md)

[第十二轮与 21 至 28 层的补充评测](frontier.md) · [第十一轮估计证明长度](horizon.md) · [补充测试设计](frontier_protocol.json)

[第九轮扩大训练和搜索对照](extension.md) · [第七、八轮混合训练和深度压力测试](joint.md) · [冗余条件实验](controls.md) · [无开放前提的算术题](../rewrites/README.md)

[第三到六轮实验](transfer.md) · [更长的随机证明](compose.py) · [分支处理顺序](ordering.py) · [开发集数据](transfer.json)

本轮要检验模型能否在独立题面上显著超过手写搜索，在多步和分支证明中找到有用的中间结论。[上一轮](../creation/README.md)只训练生成一个辅助式，最好的手写策略在 512 题中解出 97 题，价值反馈模型平均解出 59 题。

## 预先确定的比较

- 用 [固定种子和预算](protocol.json) 在 PA+ 和 K2 各自产生新的随机图。训练种子从 1000000 段取，开发和最终测试分别用 2000000 和 3000000 段。最终策略与超参数只根据开发结果选择。题面按忽略变量名及前提顺序的指纹跨库去重。若两个题面只差相异约束，也按重复处理。测试抽样不读取任何策略成败。
- 普通集从原始 `balanced` 生成器中等量抽取两库共 2048 题。生成证明展开本批新定理后的深度至少为 3，库中所有公开规则及自动提取规则都不能直接一步解决。另取不相交的 1024 道深度至少为 5 的题，以及 512 道深度至少为 4 并含有两个以上非假设子证明汇合的题。后两组允许来自两种生成策略。生成证明的深度只表示给定证书的深度，实际可能有短证。
- 主要指标是真正通过内核回放和官方 Metamath 验证的题数。比较全预算直接搜索、先搜索再复制、正反推、项对齐，以及与模型使用同一合一程序的无训练策略。每题上限 24 次状态展开和 16000 次规则检查或实例化。跨求解器这些操作的代价不同，另报时间、解题步数、同引擎得失和未见结构的表现。不给模型参考证明、生成标签或图的私有变量。
- 主结论看普通集的配对差，按生成种子整组重抽 10000 次，报告与各项基线的差值和 95% 区间。以超过最强受测手写策略至少 5 个百分点且区间下界大于零作为有实际意义的目标。难题集单列。最终测试一经打开，不再用它作调参依据。

## 方法

每个随机证明图都由已验证的 PA+ 公理或已有定理连接而成。把同一张图里生成的临时定理递归展开，得到只包含公开规则和题面前提位置的前序序列。模型可以学习先用什么规则、分别从哪里证明各个前提。规则之间的未知量通过有类型的合一联系起来。合一后得到的中间命题有时不会出现在题面里。所有提交的解必须从原始前提重新证明。

[随机图生成和证明树导出](generate.py) · [串行复验](verify.py)

并行生成、串行调用官方验证器，只有通过内部与外部验证的图才可以使用。试跑有一次验证进程报错和一次超时，原文件分别连续重放三次全部通过，试跑批次整体弃用。正式流程保留失败日志，若一次报错，要求同一文件的两个新进程连续通过，再次出错会中止该批。

## 前两轮开发实验

首批 256 张图、153600 次尝试，产生 64226 个判断。前 52 个种子用于训练。去掉一步深度、重复、上一轮评测题后，留下 23132 题、20805 种带规则名的证明树。其余种子留出 1024 题作为训练时的损失监控集。另用 48 个种子的 192 张图抽取 1024 道开发题。最终评测的 3584 道题来自另 640 张图，已冻结，未参与开发成绩。

| 开发集策略 | 原顺序 / 1024 | 乱序 / 1024 | 乱序普通 / 512 | 乱序深题 / 256 | 乱序分支 / 256 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 全程直接搜索 | 106 | 105 | 71 | 14 | 20 |
| 先搜再复制 | 136 | 134 | 96 | 16 | 22 |
| 首轮规则预测 | 840 | 410 | 229 | 93 | 88 |
| 第二轮乱序训练 | 838 | 837 | 450 | 180 | 207 |

[训练记录、验证器和证明指纹](early.json) · [模型](model.py) · [训练](train.py) · [合一](calculus.py) · [搜索](search.py) · [证书](certify.py)

开发集里 1016 题的前提编号恰好是参考证明按前序遍历的引用顺序。多前提题 770 道，打乱后有 620 题的公开观察发生变化。打乱后重新对变量按出现次序编号，避免旧变量名透露前提顺序。第二轮对每道训练题抽四个排列，标签中的引用位置同步变化。重复的不增加独立题数。两次训练的实际更新数不同，属于迭代开发。主要收获是同一模型对题面排列的敏感性显著降低。

首两轮都用 RTX 3090，从随机权重开始训练 5841636 个参数。编码器 4 层，解码器 3 层，隐藏宽度 256，每层 4 头。每个数学符号占一个输入位置。固定的 218 个源规则名和 8 个题面引用位置参与输出，另有起始和填充符。选损失最低的权重，分别在第 15 和第 8 轮。每次展开一个证明前缀，按条件概率选规则，合一检查后至多保留 10 个可继续分支。若规则需要选择隐藏的中间式，可先保留未知量，待其余前提确定代入。最后恢复成原有证明动作并复查。所有相异约束由符号程序和内核检查。证明用的局部变量只在证书内部声明，复核导出题面指纹。

首轮手写排序尝试按待证项长度和与前提首符号的匹配数排序，原顺序分别解出 46 和 90 道，仍有改进空间。开发集分数用于下一轮选型。

## 复现前两轮

在装有本项目和支持 CUDA 的 PyTorch 的仓库根目录运行。下列命令使用新目录。生成器可以用原命令恢复已验证的进度。

```powershell
$r = "outputs/scale-repro"
$mm = "outputs/tools/metamath/metamath.exe"
python -m v3.scale.generate "$r/warm" --start 1000000 --count 64 --metamath $mm
python -m v3.scale.generate "$r/validationGraphs" --start 2000000 --count 48 --metamath $mm
python -m v3.scale.generate "$r/testGraphs" --start 3000000 --count 160 --metamath $mm
python -m v3.scale.data "$r/data" warm "$r/warm"
python -m v3.scale.data "$r/data" validation "$r/validationGraphs" --previous warm pilot
python -m v3.scale.data "$r/data" test "$r/testGraphs" --previous warm pilot validation
python -m v3.scale.permutation $r validation shuffled
python -m v3.scale.train $r pilot1
python -m v3.scale.train $r random4 --views 4 --shuffle-dev --epochs 22 --keep 8 --warmup 360
python -m v3.scale.predict $r validation first --weights "$r/models/pilot1/best.pt" --methods greedy policy legal hybrid --batch 128
python -m v3.scale.predict $r validation hand1 --methods short match --batch 64
python -m v3.scale.predict $r shuffled perm1 --weights "$r/models/pilot1/best.pt" --methods hybrid
python -m v3.scale.predict $r validation second --weights "$r/models/random4/epoch8.pt" --methods hybrid
python -m v3.scale.predict $r shuffled perm2e8 --weights "$r/models/random4/epoch8.pt" --methods hybrid
python -m v3.scale.certify $r first hand1 perm1 second perm2e8 --metamath $mm
python -m v3.scale.baseline $r validation validation_legacy --double --metamath $mm
python -m v3.scale.baseline $r shuffled shuffled_legacy --metamath $mm
python -m v3.scale.development $r "$r/early.json" --runs validation_legacy hand1 first shuffled_legacy perm1 second perm2e8 --models pilot1 random4
```
