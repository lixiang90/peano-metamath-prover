# 保留重复子式，跨过中间项长度的限制

[证明算法](bridge.py) · [二十道题的全部结果](bridge_cases.json) · [二十条可重放程序与核验信息](bridge_programs.json) · [改写规则](terms.py)

公开例题中，有两道题直接把两端展开到同一形式会超过 95 个符号。观察失败路径后，加入了一种纯手写方法。它从起点选一个多次出现的和，在目标里保留这个和作为整体。生成中间式只是猜测，实际求解必须在**共享的一份预算**内，从起点证到中间式，再从中间式证到原目标。过程中没有增加公理、预置目标等式或借用假设。

## 三项式立方

令 $x=a+b$，$u=(b+c)(c+a)$。希望证明

$$
(a+b+c)^3=a^3+b^3+c^3+3(a+b)(b+c)(c+a).
$$

右边的三倍在这个语言中写成三个相同的乘积相加。程序检测到每项都有同一个 $x$，于是先证

$$
(x+c)^3=(a^3+b^3+c^3)+x(u+(u+u)).
$$

用了 150 步。再把右边的乘法分配进去并调整结合顺序，5 步到达原式。两段合计 155 步，若只给 154 步，这个算法就会失败。

## 五次幂和整除

同样令 $x=a+b$。题目要求 $a+(b+b)$ 整除 $x^5+b^5$。一般五次幂和公式的商有减号。先在多项式层面计算商，再贪心收集完整的 $x$ 的幂，可以得到只用加法与乘法的中间式

$$
x^5+b^5=(x+b)\left(a x(x^2+b^2)+b^4\right).
$$

55 步证出等式，再用一次结合律得到题面中的除数。最后用正式库中的整除引入规则提交见证。商的代数计算不受信任，只有可回放的 56 步及其 Metamath 证明能计分。

## 手写算法的适用范围

按题型选第一段构造顺序，第二段用 cut。找不到合适的中间式时，起点为乘积就用 stage，其余用 peel。这个版本在 256 次展开内解出全部 20 道例题。带神经策略的第二段也能全部解出，其中只有三道实际使用了中间式。例题参与了设计，不能据此声称模型进步。在随机题上把这个算法作为额外的手写基线 retain。

| 开发分布 | 预算 | 成功 |
| --- | ---: | ---: |
| [普通](retain.json) | 32 | 756 / 1024 |
| 普通 | 128 | 923 / 1024 |
| [完全展开](retain_flat.json) | 128 | 467 / 512 |
| [长题](retain_distant.json) | 64 | 227 / 512 |

以下命令能从已发布的程序重建 20 份正式证明，或从头重新求解。沿用[算术库](README.md)的构建和验证环境。

```powershell
$a = "$r/ring"
python -m v3.rewrites.showcase $a "$a/recheckBridge" --metamath "$r/mm64" --wsl --replay v3/rewrites/bridge_programs.json
python -m v3.rewrites.bridge $a bridgeRoute --methods route_cut --budget 256
python -m v3.rewrites.audit $a bridgeRoute --metamath "$r/mm64" --wsl
python -m v3.rewrites.hand $a dev hold32 --methods retain --budget 32
python -m v3.rewrites.audit $a hold32 --metamath "$r/mm64" --wsl
```
