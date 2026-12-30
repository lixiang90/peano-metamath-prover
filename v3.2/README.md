# v3.2　从 PA+ 出发，让已证知识产生下一批发现

**2026-12-27 · 第二轮研究**　[学习定理的跨代价值](long-term/README.md) · [怎样采集反馈与训练](long-term/learning.md) · [锁定实验](long-term/protocol.md) · [重放和验证](long-term/RUNBOOK.md)

第二轮用新证明在随后几代的引用和实际撤回损失，训练一份从随机初始化开始的共享网络。它在求证前选择值得探索的猜想，在求证后排列入库次序。在 16 个探索种子的 3,784 道独立题上，长期价值策略比短式去冗余多证 277 道。按相同探索 CPU 上限截取历史库后，多证 102 道。三方共同题上比历史均值表多证 37 道，差值区间跨零。异源收益来自语法变异，随机证明图上没有增益。

[第四代新发现的后续用途](long-term/evidence/later/README.md) · [全部成绩与成本](long-term/evidence/findings.json) · [模型及证据](long-term/evidence/README.md)

下文保留第一轮研究的发现、基线和边界。

## 2026-12-21　第一轮实现与四小时实验

Metamath / PA+ · 本轮没有使用竞赛题

**核心问题**　只有公理、定义和已有证明，怎样让系统的下一次探索比上一次更有价值？

这次最有用的办法是让一条引理同时改变两件事。它使证明器多出一条合法推理规则，也使猜想生成器能认出更多“写法不同、具体表现相似”的表达式。新猜想必须独立获证，通过核验才有机会成为下一轮的知识。

已在自然数初等恒等式上看到这种积累。五条六代轨迹均重新得到加法交换律，部分轨迹进一步得到乘法交换律、分配律和乘法结合律。五条轨迹共保留 70 条记录，按严格题面去重后为 34 条。第一代之后的 45 条记录全部调用过前代发现，在原始起点和同一局部预算下重试，45 条都未能获证。这里的“新”相对于本次库和搜索预算，数学内容早已为人所知。

[研究结果和反例](RESULTS.md) · [70 条记录逐条查看](evidence/lineage.md) · [复现实验](RUNBOOK.md) · [独立 Metamath 证书](evidence/discoveries.mm) · [证据索引](evidence/README.md) · [原规划](original-plan.md)

**最能说明问题的两个对照**　在同样的入库名额下，按短式优先并去掉已有推论，两次均在 960 个新猜想中获证 630 个。换成均匀抽签，只得到 238 和 261 个。换到由旧库随机生成的 1,152 道一般证明题时，同一模型加入 12 条发现却从 949 变为 946。知识对哪种搜索有帮助，取决于新题是否真的需要它。

## 一次发现怎样发生

1. **读形式系统。** 从 [PA+ 源文件](../formal/peano-pa-plus.mm) 读取语法、类型、公理、定义与相异变量条件。移除 40 条 `statement` 元数据。留下 242 条 `$a`，其中 127 条是逻辑断言。这个起点本身没有 `$p` 解题示范。
2. **把已有证明变成工具。** 对已证规则作合一和有类型的随机连接，寻找可以重复使用的子证明。通过试用、独立探测和证明核验后，一部分子证明成为可直接调用的规则。再自动寻找能把规则应用到复合表达式和局部假设中的接口。
3. **用具体实例提出猜想。** 枚举一小批没有自由变量的项，只用已证关系的实例和临时分组建立一张不完全的表。随机生成含参数的项，在表里试若干次代入。若两种写法的记录恰好相同、已有符号化简又认不出它们相同，就提出关系猜想。未知、碰巧吻合和错误分组都可能出现。
4. **重新寻找证明。** 对公开命题先试直接匹配和短关系路径，再尝试从库中识别出的多前提规则。程序识别出一个可递归使用的接口，在这个库中它来自 PA 的归纳公理。对所有合格位置搜索，逐一证明产生的前提。有限表没有证明权限。
5. **有选择地记忆。** 在一个批次获证后，按短式优先检查。当前规则一步能解、或用刚保留的规则做短搜索就能解的命题不再占用位置。新加入的断言都有可展开的 `$p` 证明。下轮重新建表和求解。
6. **验证它到底帮了什么。** 记录证书实际调用，撤掉前代规则重做旧题，再用冻结的新猜想测知识迁移。三个检验分别回答“用过吗”“同样预算可以替代吗”“对别的题有用吗”。

### 具体例子

在 `corrected` 中，第一代保存了 `x = 0+x` 和 `S(x)+y = S(x+y)` 等规则。第二代用它们证出 `x+y = y+x` 与 `x+(y+z) = (y+x)+z`。第三代用后两条证出 `xy+y = S(x)y`。第四代有了它和第一代的 `0·x = 0`，就证出了 `xy = yx`。

第五代的 `x(y+z) = xy+xz` 走的是另一条路。它直接引用第一、二代的加法结果，没有用第四代的乘法交换律。第六代才把分配律用于另一个三元乘积恒等式。代号记录发现时间，证书中的依赖才说明实际关系。这里的公式和名称都在实验结束后用于解读。

## 模型与符号算法各自做了什么

- **神经搜索。** 一份约 80.5 万参数的 Transformer 给当前合法动作评分，同时估计成功概率和代价。新引理按内容编码后直接进入候选表，不增加专有输出词。随机初始化，以机器证明、重证和完整搜索结果训练。对照实验有多种初始化和训练方式，每次求解只加载一份权重。发布一份 [F 模型](evidence/F.npz)。
- **符号发现。** 六代主实验冻结了随机提议、结构搜索和入库算法，完全不需要加载网络。共享模型能显著改进同分布机器证明题上的选路，但目前预测不了哪些行为相似的猜想未来值得保存。把这两种能力混在一起会高估模型。
- **人提供的偏置。** 形式语言、局部搜索、同类型连接、有限代入、关系与绑定接口的识别、短式优先和计算预算都是人为设计的。程序没有读数学题模板、指定要恢复哪些恒等式、按题目分派模型或接收人类题解。第一阶段曾使用通用逻辑编译器，后来从无证明的起点自动重证了全部接口。详见[来源审计](raw-design.md)。
- **当前边界。** 固定循环的起点已经包含 93 条机器先行推得的辅助规则，并非每条轨迹都从零重新推导这些准备工作。有限表和结构搜索目前特别适合小规模等式。六代后出现大量短搜索可解的重复结构。未验证跨领域持续增长，也没有奥赛成绩。竞赛题继续作为未来冻结系统的外部检验。

## 快速核查

在仓库根目录运行以下命令，先检查完整展示证书，再对照五条轨迹的逐条回退。后者会重新搜索当时的解，并重复撤回知识的实验。

```powershell
python v3.2/run.py showcase check v3.2/evidence/discoveries.mm
python v3.2/run.py ancestry v3.2/evidence/study.zip outputs/v32-ancestry.md --workers 4
```

第一轮的 38 项测试全部通过。当时的源码和证据目录合计约 50 MB，包含一份发布权重。主包与附加包可在本机一起重放。约 4.03 GiB 的原始实验文件另外保留在 Git 忽略的 `outputs/v32-dec21`，含训练对照、未压缩证书和调试记录。没有把这些临时权重加入发布包。

## 从哪里读代码

| 问题 | 关键实现 | 试验前的约定 |
| --- | --- | --- |
| 怎么约束形式证明与数据来源 | [bootstrap](discovery/bootstrap.py)、[core](discovery/core.py)、[autologic](discovery/autologic.py)、[formation](discovery/formation.py)、[realign](discovery/realign.py) | [首轮](PROTOCOL.md)、[逻辑初始化](raw-design.md) |
| 如何从随机证明图学习 | [produce](discovery/produce.py)、[search](discovery/search.py)、[network](discovery/network.py)、[tournament](discovery/tournament.py) | [早期对照](E1-lock.md)、[压缩与泛化](E2-lock.md)、[在线学习](online-design.md)、[综合检验](integration.md) |
| 如何扩大可用规则范围 | [widening](discovery/widening.py)、[interfaces](discovery/interfaces.py)、[frame](discovery/frame.py)、[finite](discovery/finite.py) | [规则适用范围](knowledge-design.md)、[接口](interface-design.md)、[路径](paths.md) |
| 猜想从哪里来 | [mutate](discovery/mutate.py)、[behavior](discovery/behavior.py)、[cascade](discovery/cascade.py) | [语法变异](cascade-design.md)、[行为匹配](behavior.md)、[地面项补全](closure.md) |
| 如何积累与反证自己的判断 | [sieve](discovery/sieve.py)、[lineage](discovery/lineage.py)、[attribution](discovery/attribution.py)、[replication](discovery/replication.py) | [六代](loop-design.md)、[复核](replication.md)、[续跑](continuation.md)、[外推](scale-test.md)、[随机保存](random-control.md) |
| 如何独立检查 | [showcase](discovery/showcase.py)、[audit](discovery/audit.py)、[review](discovery/review.py)、[retrain](discovery/retrain.py) | [运行指南](RUNBOOK.md) |

旧版 [自我对弈构想](self-play.md) 和 [远期验收设想](experiments.md) 保留为研究背景。实验数值、失败路径、实际执行的范围及与计划的差异以 [RESULTS.md](RESULTS.md) 为准。
