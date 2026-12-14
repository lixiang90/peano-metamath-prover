# 第七、八轮，长题训练和目标变化

[常规开发题](paired_training.json) · [长题](paired_training_distant.json) · [完全展开](paired_training_flat.json) · [手工例题](paired_training_cases.json) · [反向路径生成](pack.py)

[搜索时让两端协作](chase.md)有明显收益。训练时也让目标变化，会有更大帮助吗？

用第四轮 broadB 的末尾权重初始化，在 walk、broadShort 之外加入 81920 道[长题](distant.md)。第七轮保留原有动作，第八轮对等式从两端向中间推进。两端长度相差超过 6 个符号时改较长的一边，其他时候交替。每个反向标签都必须恢复上一个表达式。等式的 677524 个动作里有 214062 个因此反向，其他题型不变。两个模型都是 2301707 个参数，6810675 个动作，512 × 20000 次抽样，同一初始化、种子和学习率计划。训练分别用时 882.51 和 725.70 秒。以下均比较最后一步。

| 训练 | first 常规 16 / 1024 | first 常规 32 / 1024 | parts 常规 32 / 1024 | first 长题 64 / 512 | parts 长题 64 / 512 | first 展开 128 / 512 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 第四轮 | 930 | 1006 | 1006 | 446 | 472 | 204 |
| 第七轮 | 936 | 1011 | 1010 | 477 | 492 | 229 |
| 第八轮 | 945 | 1006 | 1006 | 462 | 493 | 208 |

第七轮比第四轮多见到长题，也多训练了 20000 次，因此两者的差异同时包含这两个因素。第八轮的反向标注让 first 在小预算的常规题上多解 9 题，长题少解 15 题。parts 在长题上只多解 1 题。目前缺少跨训练种子的证据。

## 搜索程序完全相同的对照

[常规](paired_controls.json) · [长题](paired_controls_distant.json) · [展开](paired_controls_flat.json) · [手工例题](paired_controls_cases.json)

在同一个动作生成器、优先队列、相遇检测和终止检查下，把网络评分替换成[手写评分](hand.py)。常规题上 sameFirst、sameBalance、sameParts 各解出 342、391、388 题，长题为 22、27、39 题。说明这个搜索程序自身不足以解释高分。手写评分在自己的原生程序中更强，例如 moving 在常规题解出 782 题，cut 和 left 在长题解出 250 题。主评估保留这些强对照。

## 复现

沿用[长题数据准备](distant.md)和[第四轮的模型](wide.md)，每个测试文件的参数、权重及证明指纹见上方链接。

```powershell
python -m v3.rewrites.pack $a distantTrain distantPair --paired --workers 7
$t = @("--extra","broadShort","walk","--initial","$a/models/broadB/last.pt","--mix","--keep","5000","10000","15000","--updates","20000","--warmup","760","--batch","512","--lr","0.00035","--seed","71252")
python -m v3.rewrites.train $a distant longWalk @t
python -m v3.rewrites.train $a distantPair longPair @t
$nets = @{7="longWalk";8="longPair"}
foreach ($i in 7,8) {
    $w = "$a/models/$($nets[$i])/last.pt"
    python -m v3.rewrites.predict $a dev "wide$i" --weights $w --methods greedy first balance parts
    python -m v3.rewrites.predict $a dev "quick$i" --weights $w --methods greedy first guide --budget 16
    python -m v3.rewrites.predict $a named "classic$i" --weights $w --methods greedy first deeper joint guide --budget 256
    python -m v3.rewrites.predict $a flatDev "flat$i" --weights $w --methods greedy first --budget 128 --batch 128
    python -m v3.rewrites.predict $a distantDev "distant$i" --weights $w --methods greedy first balance parts --budget 64 --batch 128
    python -m v3.rewrites.audit $a "wide$i" "quick$i" "classic$i" "flat$i" "distant$i" --metamath "$r/mm64" --wsl --workers 7
}
$labels = @("sameFirst","sameBalance","sameParts")
python -m v3.rewrites.hand $a dev pairedHands --methods @labels
python -m v3.rewrites.hand $a distantDev pairedDistant --methods @labels --budget 64
python -m v3.rewrites.hand $a flatDev pairedFlat --methods sameParts --budget 128
python -m v3.rewrites.hand $a named pairedCases --methods @labels --budget 256
python -m v3.rewrites.audit $a pairedHands pairedDistant pairedFlat pairedCases --metamath "$r/mm64" --wsl --workers 5
```
