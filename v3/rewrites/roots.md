# 满长度的展开平方题

## 测试前的约定

[原独立实验](results.md)暴露了弱项。所有单项式都展开并重排后，局部策略在 256 道平方题中只解出 29 道。之前的小规模开发另测了 128 道，和式对齐后整式搜索解出 57 道，求解仍受单项式内部排列影响。旧长度范围内按变量改名与多项式组去重并排除旧面板后，测试分区只剩 110 个可选组，因此放弃原设想的 512 题方案。旧的正式分数保留。另设如下补充实验。

[新生成器](roots.py)枚举平方根中两个或三个单项式的幂次分配，剔除已有多项式组及具名题，按固定种子随机抽取，打乱字母名、树形、因子和求和顺序。所有公开输入恰好 95 个符号，平方根没有在题面出现。每个种子含 7 个二项式平方和 1 个三项式平方。开发 12 个种子、96 道，测试 40 个种子、320 道。每道题至多 96 次局部展开，任何中间式也须满足 95 个符号的限制。[题面指纹](root_data.json)在训练前记录。每份参考解都独立通过了官方验证。

## 怎样利用剩余的自由度

从公开多项式可以算出平方根含有哪些单项式，但每项中各因子的次序和括号都可以变。新方法用[投影](projection.py)从题面中提取保存较多原结构的候选。例如需要一个包含 $a,b,c$ 的乘积，就在较大的乘积中保留这些字母各一次，删去其余叶子并压缩单子树的结点。这只是选择要证明的中间式，不能直接导出等式证明。

[推理程序](blocks.py)选择一次平方根，实际展开它的平方，再按单项式对应关系对齐和式。合计这两部分的每一步，剩余额度才可用于证明各项相等。最后把后半段反过来，整条路径回放后还要交给 Metamath。局部解法在每个乘积的两端搜索，一道题的所有乘积共用剩余额度。整体解法在对齐后的整个和式上进行原 parts 搜索。

- borrowLocal 和 borrow 分别使用局部和整体解法，按公共子树及相同因子集合的重叠程度选布局。
- value 和 valueWhole 也分别使用局部和整体解法。每个根单项式保留至多六个高相似度候选，由模型的[剩余步数预测](critic.py)选择组合。评价候选时不试做改写，不看参考解。此步骤需要额外前向计算，单列网络评分数。每个方法仍只对最终选择的一个中间式发起搜索。

## 三次等预算微调

[随机乘积题](products.py)只在训练分区取样，去重后有 64,342 题，包含独立采样树和可逆随机游走。原始标签使用双向构造中较短的路径或随机游走的逆路径，去环并跳过绕行。再用已锁定的 selfTree 给相同题面各一次 48 步搜索，保留原题，用两条已知路径中的状态缩短标签。33,752 题得到更短的证明，动作总数从 1,918,992 降到 1,682,286。第三种数据用同一条短证明，从两端交替给出监督动作，正向 857,205 步，反向 825,081 步。子乘积可以和其他题有共同结构，独立性约束设在完整题面的多项式组上。

AR14、AR15、AR16 依次用原始、缩短、两端交替三种标签。每次从第十轮相同末轮权重出发，保持网络结构和超参数，8,000 次更新、每批至多 512、峰值学习率 0.00018，预热 400 步，种子 71278。按每道证明的动作生成监督，缩短后训练池大小及遍历次数不同。

## 选型与检验

[实验程序](root_trial.py)比较第十轮原模型和这三个末轮权重，每份权重恰好试上述四种方法。按满长度开发集的**已验证题数**选出一个主方法。平手时按原模型、AR14、AR15、AR16 及上文四个方法的先后顺序。推理前封存权重、程序、验证器、公开测试题和所有对照，不在测试后更换胜者。

正式报告使用相同方法比较四份权重，另测原 parts、专门模型和见证规划器。对照包括此前的 23 种手写方法以及新设计的 9 种组合，覆盖不使用网络的相同布局选择、整式双向搜索、局部搜索和直接构造。混合神经方法不参与纯手写选优。除了最强单项，另报告重抽样时重新选择最佳手写方法的区间、比所有手写方法并集多出的题及神经消融。各组都用同一个原题证书编译器。按 40 个种子配对重抽样 10,000 次。

```powershell
$a = "$r/ring"
python -m v3.rewrites.roots $a "$r/root_data.json"
python -m v3.rewrites.audit $a rootDev limitDev limitTest --reference --metamath "$r/mm64" --wsl
python -m v3.rewrites.products $a
python -m v3.rewrites.pack $a productWalk productWalk
python -m v3.rewrites.imitate $a productWalk productSelf --weights "$a/models/selfTree/last.pt" --method parts --budget 48 --batch 384 --workers 3
python -m v3.rewrites.pack $a productSelf productSelf
python -m v3.rewrites.pack $a productSelf productPaired --paired
python -m v3.rewrites.root_trial $a train
python -m v3.rewrites.root_trial $a dev
python -m v3.rewrites.audit $a rootDev_parent rootDev_raw rootDev_self rootDev_paired --metamath "$r/mm64" --wsl
python -m v3.rewrites.root_trial $a seal --lock "$r/root_lock.json" --report "$r/root_dev.json"
python -m v3.rewrites.root_trial $a predict --lock "$r/root_lock.json" --report "$r/root_dev.json"
python -m v3.rewrites.recover $a "$r/root_lock.json" square_primary_hand2
python -m v3.scale.trial $a "$r/root_lock.json" --metamath "$r/mm64" --wsl
python -m v3.scale.score $a "$r/root_lock.json" "$r/root_results.json"
```

## 检查乘积子问题的训练重叠

[扫描程序](product_audit.py)在读取新测试解之前，先从三种实际训练标签中逐个重放动作。每一步都取当前状态和当时的目标，构成一道等式，把变量按出现顺序编号，并把交换等式两边视作等价。三套监督分别含 1,851,032、1,633,309 和 1,679,112 对不同的状态与终点。双向训练的终点随搜索而变化。

[对照程序](product_report.py)取每种权重最终选择的平方根，把题面和候选平方的和式对齐，逐项提取不相同的乘积。只要四份权重中的任意一份提出的任一乘积等式匹配三套微调训练过程中的任一对，就从共同子集中排除整道题。这一分析覆盖了计划中的全部非平凡乘积，即使搜索提前结束。它没有检查预训练的所有子树，也不排除更小片段的迁移。子集由模型选出的终点决定，只用于诊断。

```powershell
python -m v3.rewrites.product_audit $a "$a/equality_index"
python -m v3.rewrites.product_report $a "$a/equality_index" "$a/product_report.json"
```

## 测试结果

[开发记录](root_dev.json) · [锁定清单](root_lock.json) · [正式成绩及配对区间](root_results.json) · [各轮核验记录](root_results_verification.json) · [重叠诊断](product_overlap.json) · [例题及完整路径](root_exhibit.json)

固定由开发集选出的 valueWhole，四份权重只改变训练数据和训练经历。最后一列对四份权重采用同一个查重子集。

| 权重 | 开发 96 题 | 独立 320 题 | 去除匹配后 244 题 |
|---|---:|---:|---:|
| AR10，未微调 | 30 | 103 | 60 |
| AR14，原始路径 | 23 | 60 | 27 |
| AR15，缩短路径 | 44 | 155 | 102 |
| **AR16，短路径两端交替** | **47** | **141** | **88** |
| 各列最强的单个手写方法 | — | 28 | 8 |

主模型 AR16 在二项式组解出 101 / 280，在三项式组解出 40 / 40。最佳单项 similarFactor 合计解出 28 题，主模型高 35.31 个百分点，95% 区间为 [30.31, 40.31]。每次抽样重新选对照的区间为 [30.31, 39.69]。给 32 个手写方法各一次机会共解出 36 道，主模型覆盖这些题并额外解出 105 道。排除任一匹配的 76 题后，主模型仍多解出 78 道所有对照都失败的题。这个筛选使用了模型选出的候选根，不能用来取代主实验。

同一推理程序下，AR16 相对 AR10 提高 11.88 个百分点 [7.19, 16.56]，相对 AR14 提高 25.31 个百分点 [20.63, 29.69]。AR15 在测试中表现最好，AR16 相对它为 −4.38 个百分点 [−8.75, 0.00]，按约定保留 AR16 为主结果。原始路径微调出现明显退步，缩短路径有价值，本轮没有证据说明在短路径上交替方向更好。

**推理程序也很重要。** 同一批 320 题上，AR10 用原 parts 只解出 3 道，改成先选平方根的具体写法、对齐和式再做搜索，达到 103 道。另两个混合版本 manualValue、borrowLocal 分别解出 122、115 道。它们还改变了候选或搜索方式，不能把提升都归给某一项改动。AR16 共展开 27,940 次，含 3,237 次布局改写。网络共计算 108,784 行输入，其中 84,081 行用于给候选根评分，平均每题约 263 行。候选评分未折成展开次数。

例如，题目 `5b299ac1` 的答案中，平方根按前缀式 `+*d*eo+*h*lh*do` 组织，即 $d(eo)+(h(lh)+do)$。网络和程序给出 82 步证明，参考路径有 111 步，32 个手写方法都没有在预算内证明。可单独从公开动作重建该证书。

```powershell
python -m v3.rewrites.exhibits $a "$a/replayRoot" --replay v3/rewrites/root_exhibit.json --metamath "$r/mm64" --wsl
```
