# 增加展开题，尝试双向搜索

[第四轮](wide.md) · [路由策略](routing.md) · [随机改写](dense.json) · [完全展开](dense_flat.json) · [人工例题](dense_cases.json)

## 第五轮训练

在第四轮最后一个检查点上继续训练。保留 walk 和 broadShort，加入 dense 分区的 101985 道完全展开的题，总共有 9416044 个逐步动作。模型为 2301707 个参数，批大小 576，训练 20000 次更新，用时 730.87 秒。最小监控交叉熵出现在第 18000 步，和此前的对比一样，以下取训练末尾的权重。

| first 策略 | 随机改写 16 次 / 1024 | 随机改写 32 次 / 1024 | 完全展开 128 次 / 512 |
| --- | ---: | ---: | ---: |
| 第四轮 | 930 | 1006 | 204 |
| 第五轮 | 896 | 991 | 262 |

完全展开题上新增 58 个净成功，仍然比按目标重排少 225 题。原来的分布有退步。训练同时增加了更新次数，不能分离额外训练和新数据的影响。所有记录的成功均经过 Metamath 验证。

## 双向搜索

[实现](predict.py)中，第二个队列从目标向出发点反向搜索，两个队列共用一个展开上限。遇到两边都生成过的表达式，拼接正向路径和倒转的反向路径。见证类题目用公开的多项式求一个具体目标，正向队列仍可提交其他合法见证。目标过长时仍只使用正向搜索。

用第四轮模型固定 32 次总预算，正向 first 的 1006 题仍然更好。交替使用两端时 meet 解出 947 题，加入符号对齐的 bridge、cross 都是 922 题，每三步反搜一次的 third 为 991 题。反向队列的额外开销没有得到充分补偿。未将不同策略的成功取并集充当成绩。

## 复现

沿用[第四轮](wide.md)的数据包。手工例子上的检查点和各配置详见[完整记录](dense_cases.json)。

```powershell
python -m v3.rewrites.train $a dense denseA --extra broadShort walk --initial "$a/models/broadB/last.pt" --mix --keep 4000 8000 12000 16000 --updates 20000 --warmup 750 --batch 576 --lr 0.00034 --seed 71251
$w = "$a/models/denseA/last.pt"
python -m v3.rewrites.predict $a dev wide5 --weights $w --methods greedy neural first deeper guide joint
python -m v3.rewrites.predict $a dev quick5 --weights $w --methods greedy first guide --budget 16
python -m v3.rewrites.predict $a named classic5 --weights $w --methods greedy first deeper joint guide --budget 256
python -m v3.rewrites.predict $a flatDev flat5 --weights $w --methods greedy first --budget 128 --batch 128
$bi = @("meet","bridge","cross","third","meetDeep")
python -m v3.rewrites.predict $a dev bidDev4 --weights "$a/models/broadB/last.pt" --methods @bi
python -m v3.rewrites.predict $a named bidCases3e --weights "$a/models/broadA/step8000.pt" --methods @bi --budget 256
python -m v3.rewrites.predict $a named bidCases4 --weights "$a/models/broadB/last.pt" --methods @bi --budget 256
python -m v3.rewrites.predict $a named bidCases5 --weights $w --methods @bi --budget 256
python -m v3.rewrites.audit $a wide5 quick5 classic5 flat5 bidDev4 bidCases3e bidCases4 bidCases5 --metamath "$r/mm64" --wsl
python -m v3.rewrites.development $a "$a/dense.json" --runs wide5 quick5 bidDev4 --models denseA
python -m v3.rewrites.development $a "$a/dense_flat.json" --runs flat5 --split flatDev
python -m v3.rewrites.cases $a "$a/dense_cases.json" classic5 bidCases3e bidCases4 bidCases5
```
