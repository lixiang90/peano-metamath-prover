# v3.4　自主发现可以解决多个独立问题的中间知识

**同一条机器引理，能否让几道彼此独立的题从无解变成获证？** 本轮把它转化为可以反复检验的实验。撤掉引理重跑，只留这条再重跑，再给旧库更多计算。每次获证都展开回原公理。

先读 [六小时研究总结](RESULTS.md)，或用本机浏览器打开 [离线证据索引](atlas.html)。索引覆盖第六至十一轮的 499 条候选、749 份分轮记录，展示实际应用、两道题、四种干预和导出证书的命令。GitHub 上请下载 HTML 后打开。

这轮有两条相互区别的结论。共享模型的搜索排序确实有效。系统也能自动发现可跨题复用的规则，但严格检查后，能够超出旧库搜索能力的多题知识依然很少。

## 如何读这项研究

- [研究约定](protocol.md)与[开发记录](development.md)说明数据边界、随机图、共享学习和证明核验。[v3.3 总结](../v3.3/RESULTS.md)是起点。
- [五组入门例子](examples.md)解释如何从机器推理看懂引理。[跨轮审计](persistence-results.md)解释八次复用为什么也可能是假象。
- [运行与复核](RUNBOOK.md)包含生成、学习、重算和证书导出。[全部阶段入口](run.py)使用同一组 Metamath 规则接口。

| 轮次 | 要回答的问题 | 方案 | 结果 |
|---|---|---|---|
| 1 | 从随机证明和失败状态抽出的知识能否增解 | [开发](development.md) | [独立测试](independent-results.md) |
| 2 | 没有附带答案的猜想还能解决吗 | [猜想](unwitnessed.md) | [结果](unwitnessed-results.md) |
| 3 | 可以从前代知识中继续产生新知识吗 | [继承](inheritance.md) | [结果](growth.md) |
| 4 | 能否在证明中途灵活调用、联合使用 | [推理](interior.md) | [结果](joint.md) |
| 5 | 同等发现用时下，哪种来源更值得投资 | [计时](meter.md) | [结果](meter-results.md) |
| 6 | 能否预测另一种生成器会用到什么 | [估值](prospective.md) | [结果](prospective-results.md) |
| 7 | 用成功的引理生长下一代是否有效 | [谱系](offspring.md) | [结果](offspring-results.md) |
| 8 | 如何保护旧库原本能解的题 | [延迟查阅](reserve.md) | [结果](reserve-results.md) |
| 9 | 保留所有前代后还剩多少增量 | [分层](cumulative.md) | [结果](cumulative-results.md) |
| 10 | 要求每个实际调用都保留数学内容有何影响 | [学习标签](quality.md) | [结果](quality-results.md) |
| 11 | 在同一份紧凑知识库里平衡两项目标 | [联合选择](balance.md) | [结果](balance-results.md) |

清单、约束和压缩证据放在 [evidence](evidence/)。大规模训练图、原始暂存文件和训练检查点留在本机忽略目录。各轮采用不同问题流和背景，不能直接比较原始得分。
