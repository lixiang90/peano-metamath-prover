# 无开放前提的 PA+ 算术题

[输入自己的代数题并查看完整证明](solve.md) · [满长度展开平方题的独立实验](roots.md)

[至少 40 步的挑战](longer.md) · [用更长的随机游走继续训练](extend.md)

[独立实验结果与失败分析](results.md) · [有步数下界的证明](minimum.md) · [验证过的难题路径](exhibits.json) · [大等式的配对训练](practice.md)

[局部改写的步数下界](bounds.md) · [任何路径都至少要 20 步的补充挑战](minimum.md)

[独立测试锁定配置与运行方法](locked.md)

[第十、十一轮与两种缩短路径的方法](teachers.md)

[如何选择见证](witness.md) · [用中间式证明三项式立方与五次幂和整除](bridge.md) · [独立评测前的选型规则](../scale/selection.md)

[第九轮与训练路径缩短](self.md) · [九个素数的费马小定理实例](../fermat/README.md)

[第七、八轮与同搜索对照](paired.md)

[第六轮与子树表示](tree.md) · [双向搜索与局部目标](chase.md)

[按需展开与六份长证明](cut.md) · [两条路径独立改写的挑战](distant.md)

[第五轮与双向搜索](dense.md) · [选择证明方法](routing.md) · [人工例题](examples.md)

[随机证明树](../scale/README.md)主要检验能否把已知前提组合成结论。这里进一步研究没有已知前提的算术问题。等式可以在子项上改写。对于整除、偶数和平方，求解器还要恢复没有明写在题目中的见证。

## 在 PA 中证明所需的规则

[构造程序](library.py)使用结合律、交换律、左分配律、等式的对称性、传递性和函数同余性，以及三条见证引入定理。乘法交换律为本轮新增。先对 y 归纳，证明 S(x)·y = x·y + y。归纳步用加法结合律与交换律交换最后两个加数的位置。再用此引理、0·x = 0 和 PA 的乘法递推式，对 y 归纳得到 x·y = y·x。最后消去全称量词，使定理可用于任意两个项。推导由程序指定，模型后续负责组合规则。

本机的[核验记录](library.json)包含基础库与 12 条规则的校验值。库从原始 peano-pa-plus.mm 开始，不新增公理。合并生成的 Hilbert 证明后，官方 Metamath 共读入 282 条公理与 112862 条已证断言，完整核验通过。断言数包括中间步骤。每次重放求解结果也要核验整份库。

```powershell
$r = "outputs/scale-repro"
New-Item -ItemType Directory -Force $r
# Windows 主机使用 Ubuntu 子系统，直接在 Linux 上运行可省略 --wsl
wsl.exe -d Ubuntu -- sh -lc 'gcc -O2 -std=gnu11 outputs/tools/metamath/src/*.c -lm -o outputs/scale-repro/mm64'
python -m v3.rewrites.library "$r/ring" --metamath "$r/mm64" --wsl
```

若已有 v3.synthesis.rules 的输出，可追加参数 `--cache outputs/v3-synthesis/algebra` 复用相应证明。程序检查目标、相异约束和前提，并对最终文件重新运行 VERIFY PROOF *。

## 随机生成和跨集合排重

[生成器](generate.py)先在一组字母变量上随机生成二叉项。按公开定理随机选取一个起点，例如 d·w 可被 d 整除，w·w 是平方数。每一步从整棵树所有合法的[改写位置和方向](terms.py)中抽样，反转路径并删除能够一步跳过的绕路。开发和测试中的见证题要求原始见证不再是题面的一个子项。其他等价的见证仍然可能很容易找。四类结论的形式由任务预设，项、位置、改写律的组合和证明长度由采样决定。这个实验只覆盖自然数上由加法和乘法构成的正系数多项式。

按展开后多项式对变量改名不变的分组指纹划分训练、开发和测试。指纹记录每个变量在各单项式中的次数和同项因子的幂次，再对这些记录排序。换序、结合、分配、变量重命名都不会改变分组。碰撞会排除更多训练题。不同类型但被证明性质的多项式相同也分在同一侧。开发和测试内部每个分组只用一次。求解器获得的只有题面和题号。

[采样与核验结果](sampling.json)记录了 220548 道训练题、1780422 次局部动作。训练样本逐路径检查合法改写、终点和多项式指纹。开发集和独立测试集的 1024 和 4096 份参考证明都用[证书编译器](proof.py)翻译为 PA+，再用[官方程序](audit.py)完整核验。训练数据没有逐题运行外部验证器。

[预算](protocol.json)预先规定每题展开 32 个表达式，另测 128 次展开，每个中间项至多 95 个符号。一次展开允许检查当前表达式的所有单步改写。程序提交完整动作序列，只有在 Metamath 中从零个开放前提证明所给结论才得分。另行检查专用多项式算法在不限制表达式大小时能否判断题目，区分判真和在预算内产出证明。

```powershell
python -m v3.rewrites.generate "$r/ring" raw train --start 7000000 --count 256 --size 224 --workers 7
python -m v3.rewrites.generate "$r/ring" dev dev --start 7200000 --count 16 --size 16 --per-cell 128
python -m v3.rewrites.generate "$r/ring" test test --start 7400000 --count 64 --size 16 --per-cell 512
python -m v3.rewrites.audit "$r/ring" dev test --reference --metamath "$r/mm64" --wsl --manifest "$r/sampling.json"
```

## 先尽量提高纯符号解题能力

[手写搜索](hand.py) · [多项式运算](algebra.py) · [规范化](normalize.py) · [开发集逐组得分与证明摘要](heuristics.json)

| 方法 | 展开 32 次 / 1024 | 展开 128 次 / 1024 |
| --- | ---: | ---: |
| 广度优先 | 22 | 38 |
| 直接展开并排序单项式 | 16 | 187 |
| 先递归对齐上下文，剩余部分规范化 | 163 | 402 |
| 优先匹配已有子树 | 516 | 654 |
| 多项式辅助的局部对齐 | 725 | 852 |

最后一种方法在每次扩展时都可以比较两个子式表示的多项式。整除题用多项式长除，偶数题把系数减半，平方题从最高次项开始逐项求根。如果能在原树找到等价的子项，优先把它当作见证。搜索需要把原式真正改写为含有见证的目标形态。在这组题上，多项式算法能对全部题给出语义答案。单纯的规范化很容易在产生证明时超过步数或项大小的上限。局部对齐在代数上等价的子树间递归比较差异，优先减少需要改写的部分。每一次改写都要保留证据，最终回放整条证明。

搜索的一次展开可以检查全部合法邻边。直接规范化按执行的改写收费，两侧都要改写时累加。多项式辅助运算没有另计展开，因此这个对照能使用专门的代数知识。开发时发现一种可跳过的交换，交换两个相同因子没有意义。修复后已重跑表中全部方法。

```powershell
python -m v3.rewrites.hand "$r/ring" dev hand32
python -m v3.rewrites.hand "$r/ring" dev hand128 --budget 128
python -m v3.rewrites.audit "$r/ring" hand32 hand128 --metamath "$r/mm64" --wsl
python -m v3.rewrites.development "$r/ring" "$r/heuristics.json" --runs hand32 hand128
```

## 学习选择改写位置和方向

[第一、二轮训练与额外生成方法的对照](training.md) · [第三、四轮长题训练](wide.md) · [五个定理的可重放证明](examples.md)

[模型](network.py)用一个双向 Transformer 编码当前表达式和公开目标。输入含数学符号、左右子树标识、跨度、深度、树上路径的末几位、子式重复情况。每个位置预测 10 个局部改写方向，[合法性掩码](features.py)屏蔽无法在这里应用的操作。另一个输出头估计剩余步数的对数。[搜索](predict.py)可以只按模型分数选择，也可叠加手写方法的局部对齐距离。模型只能看见当前公开题面。混合方法使用了手写求解器可以计算的代数信息。

[数据打包](pack.py)在同一组训练题上分别保留原始路径、或用三种启发式找到的较短路径替换原路径。后一组替换 101088 道题，保留 119460 道题不变，共 1429212 个动作。两组都逐步检查改写位置、方向、终点和指纹。训练时要固定参数量、抽样批大小、梯度更新数和初始随机种子。开发集的参考动作只用于监控，实际解题还要经过搜索和证明重放。

```powershell
python -m v3.rewrites.pack "$r/ring" dev monitor
python -m v3.rewrites.pack "$r/ring" raw walk
python -m v3.rewrites.pack "$r/ring" raw distill --improve
```
