# 只拆出当前需要的项

[代码](cut.py) · [随机改写开发集](cut_dev.json) · [完全展开开发集](cut_flat.json) · [全部例题](cut_cases.json) · [六份可重放的证明](cut_programs.json)

把多项式两端都展开成标准形，常常会超过 95 个符号。新手写方法先看目标等号右边的两个加数各自包含哪些单项式，再用分配律从左边只拆出需要的一份。例如要把 $u(v+w)$ 中的 $uv$ 拆出来，如果别的因子在两边完全相同，就保留这个公共部分。再把两个更小的等式分别证明。如果两个加数里已有共同因子，也可以先把它提出来。见证类题目的右边由公开题面求得。

不同策略决定先拆哪一边、重复项从哪一边取以及优先提取哪个因子。每次生成的改写都计费，最后还要逐步检查整个表达式长度，所有证明都交给官方 Metamath。单项式运算用来规划，不直接算作已证明。这种规划需要额外的 CPU 运算，等展开预算不保证耗时相同。

| 策略 | 随机改写 32 次 / 1024 | 完全展开 128 次 / 512 | 人工例题 256 次 / 20 |
| --- | ---: | ---: | ---: |
| cut | 744 | 465 | 14 |
| peel | 771 | 467 | 16 |
| left | 769 | 467 | 16 |
| factor | 610 | 489 | 15 |
| stage | 658 | 493 | 17 |

这些是开发成绩。人工例题曾用于分析失败和调整算法。五种配置合起来能完成其中的 18 题，单个方法最好的结果是 17 题。所有测试应单独报告固定策略，不能用逐题挑选成功结果的方式提高分数。

## 新的算术证明

设 $x=a+b$，$y=a+2b$，变量均为自然数。下表每一项都来自手写求解。之前[第三轮模型与对齐搜索](examples.md)用 38 次改写证明了五次幂差，新的手写配置同样可以完成，因此它不能作为神经网络独占的成功案例。

| 结论 | 方法 | 改写次数 |
| --- | --- | ---: |
| $x^4+4b^4=(y^2+b^2)(a^2+b^2)$，苏菲·热尔曼恒等式的自然数版本 | peel | 114 |
| $x^6=b^6+a(x^5+b(x^4+b(x^3+b(x^2+b(x+b)))))$ | factor | 34 |
| $x^4=a^4+2ab(2(a^2+b^2)+3ab)+b^4$ | peel | 130 |
| 上一行的右端是完全平方数，需找出见证 | factor | 68 |
| $x^4+x^2b^2+b^4=(x^2+xb+b^2)(a^2+ab+b^2)$ | left | 54 |
| $x^5=b^5+a(x^4+x^3b+x^2b^2+xb^3+b^4)$ | factor | 56 |

## 重放和比较

先得到[证明过的算术规则库](README.md)和[例题](wide.md)。并行编译只共享同一题同一路径的证书，逐题按原始顺序写入，最后核验完整文件。

```powershell
$a = "$r/ring"
python -m v3.rewrites.showcase $a "$r/replay-cuts" --replay v3/rewrites/cut_programs.json --metamath "$r/mm64" --wsl
$m = @("cut","peel","left","factor","stage")
python -m v3.rewrites.hand $a named cutCases --methods @m --budget 256
python -m v3.rewrites.hand $a dev cutDev --methods @m --budget 32
python -m v3.rewrites.hand $a flatDev cutFlat --methods @m --budget 128
python -m v3.rewrites.audit $a cutCases cutDev cutFlat --metamath "$r/mm64" --wsl --workers 7
python -m v3.rewrites.cases $a "$a/cut_cases.json" cutCases
python -m v3.rewrites.development $a "$a/cut_dev.json" --runs cutDev
python -m v3.rewrites.development $a "$a/cut_flat.json" --split flatDev --runs cutFlat
```
