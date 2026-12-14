# 算术独立评测的锁定配置

[开发集选型](selection.json) · [输入、求解器、检查点和代码指纹](frozen.json) · [比较协议](../scale/selection.md) · [实现](../scale/experiment.py)

在读取独立测试的任何预测前，按开发题的两组解题率等权平均选择第十轮 selfTree 末尾权重，固定 parts。两组平均 97.998%。第六轮 treeA 的 first 只作为完全展开题的补充专家。组合方法 mixed10 使用 selfTree 和 rankA，各题开始前作一次选择。第一个基准上的第十轮主模型不会因为其他面板的结果被替换。

每种手写算法独立享有全部展开上限，普通和长题各有 19 个手写对照，完全展开和加大预算另有 4 个终点选择对照。普通题用 32 次，长题用 64 次，完全展开及普通题复测用 128 次。按种子配对，完全展开另用[该组约定的种子](expanded_protocol.json)。不同预算的同一题不重复计为独立测试。

```powershell
$a = "$r/ring"
python -m v3.scale.select_policy $a rewrites v3/rewrites/selection.json
python -m v3.rewrites.planned $a bundle mixed10 --combine selfTree/last rankA/best
python -m v3.scale.experiment $a rewrites "$r/sealRing.json"
python -m v3.scale.trial $a "$a/local_frozen.json" --freeze "$r/sealRing.json"
python -m v3.scale.trial $a "$a/local_frozen.json" --metamath "$r/mm64" --wsl --workers 6
python -m v3.scale.score $a "$a/local_frozen.json" "$a/results.json"
```

以上命令用于已有相同开发记录的新实验目录。归档检查点和本机环境相同时，也可直接在干净的 runs 目录下使用发布的 frozen.json 运行后两步。自行重新训练会得到不同的字节指纹，需要在自己的工作副本中重新登记权重和生成锁定文件。
