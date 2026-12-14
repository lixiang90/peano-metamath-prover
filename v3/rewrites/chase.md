# 让等式的两端协作

[原双向实验](dense.md) · [长题设计](distant.md) · [原模型的长题成绩](distant_prior.json) · [常规开发题](chase_near.json) · [长开发题](chase_far.json)

第四轮模型只学过从一个起点向固定目标改写。之前的双向搜索让左右队列各自以另一端的起点为目标，两边用尽预算也可能错过彼此。这次在每次调用网络时，临时把另一端队首的表达式设为目标。一个新邻居只要在对面的历史记录里出现过，就可以拼接两段动作。左右合用 32 次或 64 次展开。任何一端中间项都不能超过 95 个符号。

下表固定 broadB 最后一步的权重。除等式外，三种见证题都只使用正向搜索。输出路径交给官方 Metamath 核验。

| 搜索方法 | 常规 / 1024 | 长题 / 512 | 长题中两头随机走的等式 / 64 |
| --- | ---: | ---: | ---: |
| first，始终向前 | 1006 | 446 | 34 |
| chase，更新目标，交替两端 | 999 | 458 | 49 |
| balance，更新目标，相差超过 6 个符号就先改较长端 | 1009 | 464 | 51 |
| larger，更新目标，总是先改较长端 | 1009 | 461 | 49 |
| orient，一开始选较长端一直改 | 1006 | 449 | 37 |
| shrink，沿用 balance 的方向，但固定目标 | 998 | 436 | 30 |
| moving，手写距离也更新目标，见证用 peel | 782 | 236 | 23 |

长题的提升主要来自两条路径独立打乱的等式。单独改变展开方向甚至会退步。纯符号方法中 cut 和 left 在长开发题上都能证明 250 道。以上方法都不知道参考证明的分叉点。

## 再把大题拆成小题

[局部目标](subgoal.py)用公开多项式检测对应的两棵子树是否已经代数等价。对于 `a + b = a + c`，可以把 `b = c` 单独交给网络。平方或偶数若已形如两个等价子式相乘或相加，可以任选一侧改到另一侧的形状。整除则尝试把已有因子改成题目要求的除数。若原式有一步可以结束，优先允许这一步。所有位置都映射回原树，合法动作与项长限制按原树计算，拆分本身不领取新的预算。使用了多项式信息的 parts 是混合系统。

[同一权重的常规题](tree.json)和[长题](tree_distant.json)上，parts 分别证明 1006 和 472 道。和 balance 相比，常规题净少 3 道，长题净多 8 道。

## 复现

沿用[准备数据与规则库](README.md)中的 `$r`，令 `$a = "$r/ring"`。

```powershell
$w = "$a/models/broadB/last.pt"
$m = @("first","chase","balance","larger","orient","shrink")
$h = @("align","two","blend","peel","cut","factor","stage","regroup","abstract")
python -m v3.rewrites.predict $a distantDev distant4 --weights $w --methods greedy first deeper third --budget 64 --batch 128
python -m v3.rewrites.predict $a distantDev distant5 --weights "$a/models/denseA/last.pt" --methods greedy first deeper --budget 64 --batch 128
python -m v3.rewrites.hand $a distantDev distantHand --methods @h --budget 64
python -m v3.rewrites.hand $a distantDev handPairFar --methods moving left --budget 64
python -m v3.rewrites.hand $a dev handPairNear --methods moving
python -m v3.rewrites.predict $a distantDev meetFar4 --weights $w --methods @m --budget 64 --batch 128
python -m v3.rewrites.predict $a dev meetNear4 --weights $w --methods @m
python -m v3.rewrites.predict $a distantDev subFar4 --weights $w --methods balance witness parts --budget 64 --batch 128
python -m v3.rewrites.predict $a dev subNear4 --weights $w --methods balance witness parts
python -m v3.rewrites.audit $a distant4 distant5 distantHand handPairFar handPairNear meetFar4 meetNear4 subFar4 subNear4 --metamath "$r/mm64" --wsl --workers 7
python -m v3.rewrites.development $a "$a/distant_prior.json" --runs distant4 distant5 distantHand --split distantDev
python -m v3.rewrites.development $a "$a/chase_far.json" --runs meetFar4 handPairFar --split distantDev
python -m v3.rewrites.development $a "$a/chase_near.json" --runs meetNear4 handPairNear
```
