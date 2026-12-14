# 长改写上的两组等预算训练

[第一、二轮](training.md) · [训练、求解和核验摘要](wide.json) · [换生成器的结果](flat.json) · [可读的案例](examples.md)

第三、四轮都从第一轮最后一步出发，保留原来的 220548 道题。再从训练分区加入 172032 道长题，每个参考解有 12 到 22 步。第三轮使用新题的原始路径。第四轮尝试用较短路径替换新题的解，成功替换 83012 道，长题的监督动作由 2827302 减到 2325939。旧题的监督不变。两组都是 2301707 个参数，继续更新 16000 次，峰值学习率 0.00035，批大小 640，使用相同种子和动态变量改名，保留尾批。两次用时分别为 565.01 和 568.40 秒。

## 开发集

下面从每次实验结束时取权重，固定 first 搜索，保持预算内的所有候选回溯。16 次展开是额外的小预算诊断，32 次是原定的主要预算。全部结果已经过官方 Metamath 核验。

| 训练题 | 16 次 / 1024 | 32 次 / 1024 | 完全展开题，128 次 / 512 |
| --- | ---: | ---: | ---: |
| 第 1 轮，短题原始路径 | 883 | 988 | 183 |
| 第 2 轮，短题缩短示范 | 884 | 984 | 204 |
| 第 3 轮，增补长题原始路径 | 913 | 994 | 202 |
| 第 4 轮，增补长题缩短示范 | 930 | 1006 | 204 |

在 32 次预算下，第三、四轮如果只取最高分且未访问的邻居，分别通过 997 和 1004 题。因训练步数也增加了，比较第一轮和第三轮不能单独判断更多数据的贡献。比较第三和第四轮更能反映缩短长示范的价值，尤其是在 16 次展开的条件下。每组只有一个训练种子。

进一步加强手写算法后，按布局切换的组合解出 729/1024 题，子式抽象解出 507/1024 题。在完全展开的题面上，子式抽象解出 477/512 题，直接重排仍以 487/512 题占优。下一步同时训练一个解法选择器，并为完全展开的题补充监督。

## 复现

```powershell
$a = "$r/ring"
python -m v3.rewrites.generate $a broad train --train-panel wide --start 7500000 --count 192 --size 224 --workers 9 --previous raw
python -m v3.rewrites.pack $a broad broadWalk --workers 8
python -m v3.rewrites.pack $a broad broadShort --improve --workers 9
$s = @("--extra","walk","--initial","$a/models/walkA/best.pt","--mix","--keep","4000","8000","12000","--updates","16000","--warmup","600","--batch","640","--lr","0.00035","--seed","71250")
python -m v3.rewrites.train $a broadWalk broadA @s
python -m v3.rewrites.train $a broadShort broadB @s
python -m v3.rewrites.curriculum $a dense --start 7800000 --count 160 --size 160 --workers 9
python -m v3.rewrites.pack $a dense dense --workers 8
python -m v3.rewrites.examples $a named
foreach ($m in "broadA","broadB") {
    $w = "$a/models/$m/last.pt"
    python -m v3.rewrites.predict $a dev "dev-$m" --weights $w --methods greedy neural first deeper guide joint
    python -m v3.rewrites.predict $a dev "quick-$m" --weights $w --methods greedy first guide --budget 16
    python -m v3.rewrites.predict $a flatDev "flat-$m" --weights $w --methods greedy first --budget 128 --batch 128
    python -m v3.rewrites.predict $a named "named-$m" --weights $w --methods greedy first deeper joint guide --budget 256
    python -m v3.rewrites.audit $a "dev-$m" "quick-$m" "flat-$m" "named-$m" --metamath "$r/mm64" --wsl
}
```
