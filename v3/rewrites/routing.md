# 先选用哪一种证明方法

[随机改写开发集](routing.json) · [完全展开开发集](routing_expanded.json) · [基础模型](wide.md)

在重排容易完成的情况下，直接按结合律和交换律重组项往往更省搜索。困难在于执行前判断预算够不够。用 raw、broad、dense 三组的 494565 道训练题运行手写的 regroup，按 4 至 128 次的不同预算分箱，连同失败档共 17 类。额外训练一个 756369 参数的小模型，由公开的表达式、目标和长度特征预测这些档位。训练 7000 次更新，耗时 184.52 秒。

遇到新题，模型先估计重排在预算内完成的概率。超过或等于阈值就重排，其他时候用第四轮模型的 first 策略。每个阈值都独立从头选择一次，选错不补跑。layout 只根据是否完全展开、展开长度以及预算选方法。没有使用题组名称或分布标签。

| 重排阈值 | 随机改写 32 次 / 1024 | 随机改写 128 次 / 1024 | 完全展开 128 次 / 512 |
| --- | ---: | ---: | ---: |
| 0.999 | 1007 | 1020 | 440 |
| 0.99 | 1007 | 1019 | 454 |
| 0.95 | 1005 | 1019 | 467 |
| 0.80 | 994 | 1016 | 478 |
| 0.50 | 971 | 1008 | 482 |
| layout | 1007 | 1017 | 456 |

所有成功程序经过 Metamath 核验。完全展开题直接重排能解出 487 题，优于表中全部方案。原始随机改写题在 32 次预算下直接使用第四轮模型解出 1006 题。解法选择器显著改变了分布转移的表现，单一阈值尚未在所有组别都优于两种单独策略。

## 复现

沿用[长题训练](wide.md)和[完全展开验证题](README.md)的目录。

```powershell
python -m v3.rewrites.route_data $a chooser --workers 8
python -m v3.rewrites.router $a chooser costA
$m = @("--weights","$a/models/broadB/last.pt","--router","$a/models/costA/last.pt","--policy","first","--batch","192")
python -m v3.rewrites.routed $a dev route32A --budget 32 @m
python -m v3.rewrites.routed $a flatDev flatRouteA --budget 128 @m
python -m v3.rewrites.routed $a dev route128A --budget 128 @m
python -m v3.rewrites.audit $a route32A flatRouteA route128A --metamath "$r/mm64" --wsl
python -m v3.rewrites.development $a "$a/routing.json" --runs route32A route128A
python -m v3.rewrites.development $a "$a/routing_expanded.json" --split flatDev --runs flatRouteA
```
