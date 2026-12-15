# 文档导航 / Documentation

[English overview](../README.md) · [中文概览](../README-zh.md)

文档按共享形式系统、训练/搜索后端和实验状态组织，不再按 Git 分支拆分。
详细设计目前主要使用中文，历史实验报告保留原语言与原始日期。

## 上手与复现

- [v3.1 研究计划](../v3.1/README.md) · [公开真题](../v3.1/problems.md) · [盲测与计分](../v3.1/evaluation.md) · [实验设计](../v3.1/experiments.md)（规划中）。
- [v3 独立测试与局限](../v3/RESULTS.md) · [输入一道代数题](../v3/rewrites/solve.md) · [使用本机结果](../v3/scale/archive.md)。
- [完整随机证明树](../v3/scale/README.md) · [算术改写](../v3/rewrites/README.md) · [数论归纳](../v3/fermat/README.md)。

- [训练与评估指南](training-and-evaluation.md)：安装迁移、接口矩阵、PA+、MCTS、
  HTPS 和 Scale 工作流，以及动作／完整状态编码修复后的数据迁移，命令以统一主线为准。
- [系统架构](architecture.md)：三个模块的职责、共享可信边界与搜索后端差异。
- [贡献约定](../CONTRIBUTING.md)：测试、证明可靠性、文档与发布包要求。
- [v2.1 经典 ATP 接入](../v2_1/README.md)：受限一阶片段、证书重建、传统归纳和冻结模型的同预算测试。

## 形式系统与数据

- [随机证明图生成](random-proof-graphs.md)：新默认算法、自动合一、少量实例化、全步骤语料和 v2。
- [通用 Metamath 生成器](generic-metamath-generation.md)：备用符号串算法、类型证明、
  压缩证明验证、跨形式系统采样和独立证书。

- [基础数论定义](number-theory.md)：`peano-number-theory.mm` 的定义与目标边界。
- [PA+ 分层定义](pa-plus-definitions.md)：68个保守定义、35个非逻辑目标、编译与审计。
- [PA+ 随机生成](pa-plus-random-generation.md)：定义桥、有界项、目标引导、质量配额。
- [PA+ 神经管线](pa-plus-neural-training.md)：词表、候选损失、采样与推理接线；
  其中2026-08-31的 GPU 指标属于历史记录，旧桥动作语料须重建。

## 搜索、训练与认证

- [v2.1 符号草稿纸](v21-symbolic-scratchpad.md)：A/B/C 模式、结构化反馈、连续轨迹、
  有界试探与回退、作用域隔离、执行回执审计和同预算对照。
- [完整状态监督与 RLVR](proof-training-trajectories.md)：v1/Scale 多目标证书重放、
  同状态多正例、官方证明奖励、按成本和结构抽样，以及新旧语料兼容边界。
- [V2 运行指南](../v2/README.md)：decoder-only RoPE、引理向量、显式 Agent、NTP/SFT/RLVR。
- [V2 开发目标与验收](../v2/docs/development-plan.md)：需求、数据算法、预算与验证清单。
- [引理依赖与循环计算](../v2/docs/lemma-dependencies.md)：首版声明编码和后续有界循环实验。

- [PA+ 数据与训练贯通](pa-plus-htps-training.md)：生成参数、动作审计、HTPS 监督训练、
  旧 checkpoint 微调与本地端到端验收。
- [PA+ RTX 3090 长时训练](pa-plus-rtx3090-session.md)：百万动作语料、9小时预算、检查点与本地监控。
- [HTPS 设计](htps-design.md)：forward DAG、AND/OR 超图、受保护引理边与同步回放。
- [中间引理与连续潜在推理](lemma-and-latent-reasoning.md)：动作语义、模型升级、验收边界。
- [PA+ 认证与公平评估](pa-plus-certification.md)：确定性动作编码、环境指纹、外部门槛、消融。

## 结果、路线与设计提案

- [v3 总览与运行方法](../v3/README.md)汇总 PA+ 与 Metamath 的证明实验，另有独立的 Lean 示例。[初始对照与证书指纹](../v3/results.json)
- [辅助命题生成模型的训练对照](../v3/creation/README.md)在固定架构和更新步数下比较原始、价值反馈和多样化数据。[逐题结果](../v3/creation/results/ledger.jsonl)
- 随机证明图如何生长可依次阅读[通用合一算法](../v3/generic/README.md)、[多前提规则提取](../v3/extraction/README.md)、[控制开放前提](../v3/bridges/README.md)和[辅助命题价值反馈](../v3/growth/README.md)。[最新样本统计](../v3/growth/sample_summary.json)
- 模型与求解器的分工见[启发式能力边界](../v3/boundary/README.md)和[多步推理](../v3/depth/README.md)。[引理复用](../v3/reuse/README.md) · [训练管线](../v3/pipeline/README.md) · [模型与跨轮实验](../v3/rounds/README.md)
- [v2.1 ATP 与冻结模型诊断](v21-atp-evaluation.md)：受限片段的证书通路、
  36 道自生成题的历史同预算对比；附新高层策略的数据、NTP/SFT/RLVR、
  引理库与微型联调说明，区分历史指标与尚待正式训练的新模型。
- [当前进展与研究路线](progress-and-roadmap.md)：当前工程状态、研究验收与下一步顺序。
- [定理库增长与采样改进路线](sampling-and-library-growth.md)：当前采样机制、增长边界、
  条件化合一、增量索引、跨批次引理池、混合采样与验收指标。
- [形式系统演进设计](formal-system-evolution.md)：PA+ / Equations+ / Lean 等设计比较；
  不应把文中的未来方案视为均已实现。

以下只记录历史实验，不是当前 PA+/HTPS 的推荐配置或能力证明：

- [早期 Scale 基线](scale-baseline.md)。
- [2026-08-11 百万级训练与深度实验](first-large-scale-run.md)。
- [2026-08-24 RTX 5090 训练与 MCTS 闭环](first-rtx5090-closed-loop-run.md)。

阅读结果时区分：目标触达与目标证明、动作准确率与解题率、项目内回放与外部认证、
工程 smoke 与正式多种子研究验收。数据和模型位于被 Git 忽略的 `outputs/`，不随源码发布。
