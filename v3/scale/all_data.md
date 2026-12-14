# 合并八份训练集后锁定独立实验

第十五轮继续从 instancesA 的监控损失最优权重训练。把最初的随机证明、长证明、带冗余条件的题、压缩题和代换题放回同一批训练来源，避免只适应最近几轮的题型。955482 份记录，每遍 15572406 个监督动作，重复三遍，更新 8997 次。保留所有模型参数和长度预测头，共 20033509 个参数。RTX 3090 上训练耗时 838 秒。监控损失依次为 0.130486、0.129041、0.130320，使用第二遍的权重。

| 开发配置 | 乱序 / 1024 | 组合 / 1024 | 代换 / 999 | 外推 / 512 |
| --- | ---: | ---: | ---: | ---: |
| 13 单次评分 | 1012 | 998 | 781 | 446 |
| 14 单次评分 | 1018 | 998 | 958 | 452 |
| 15 单次评分 | 1018 | 1011 | 977 | 471 |
| 15 简化题面评分占 30% | 1020 | 1011 | 982 | 471 |
| 15 依据熵动态加权 | 1018 | 1010 | 983 | 471 |

按照[事先确定的选型规则](selection.md)，第十五轮固定加权的四项解题率平均最高，约 97.16%。与单次评分相差很小，还需在新题上检查额外的神经计算是否有用。[加权方法](abstract.md)不影响验算时使用的真实公式。以上全部为开发集。

[第十五轮数据与题面指纹](all_data.json) · [冗余前提](all_data_noise.json) · [全部候选的比较](selection.json) · [运行前封存的 39 项配置](frozen.json)

```powershell
python -m v3.scale.train $r replayAll --sets warm bulk composeTrain composeMore composeHard contextual composeCompact instanceMixed --online --shuffle-dev --dev extended --major --epochs 3 --keep 1 2 --warmup 330 --width 384 --heads 6 --enc 6 --dec 5 --dropout 0.15 --lr 0.000085 --batch 320 --seed 41309 --initial "$r/models/instancesA/best.pt" --horizon 0.12
python -m v3.scale.select_policy $r scale "$r/selection.json"
# experiment 读取当前代码库中已选定的 selection.json
python -m v3.scale.experiment $r scale "$r/sealScale.json"
python -m v3.scale.trial $r "$r/scale_lock.json" --freeze "$r/sealScale.json"
python -m v3.scale.trial $r "$r/scale_lock.json" --metamath $mm --workers 8
python -m v3.scale.score $r "$r/scale_lock.json" "$r/scale_results.json" --audit "$r/overlapInstances.json"
```
