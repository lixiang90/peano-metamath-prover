# 输入一道自己的题

[求解入口](solve.py)在 PA+ 内验证每一道解出的题。默认使用与[独立算术测试](results.md)相同的第十轮 selfTree 权重、parts 和手写 moving，每个方法单独获得一份展开预算。可用 CPU，也可用 CUDA。运行前需要锁定的训练权重、公共算术库及对应的官方 Metamath 验证器。仓库中保留了[默认模型](frozen.json)、[长等式模型](extend_lock.json)和[平方题模型](root_lock.json)的校验值。

本次实验的工作目录是 `outputs/v3-scale-1214`。也可以将[本机推理包](../scale/archive.md)解压到新目录，将下方的 `$r` 改成解压目录，`$mm` 设为原验证器的路径。验证器本身没有打包。以下是从项目根目录执行的 PowerShell 命令。

```powershell
$r = "outputs/v3-scale-1214"
$a = "$r/ring"
$mm = "$r/mm64"
python -m v3.rewrites.solve $a first "(x+y)^2=x^2+y^2+2*(x*y)" --metamath $mm --wsl
python -m v3.rewrites.solve $a second "x | x*y+x*z" --metamath $mm --wsl --device cpu
python -m v3.rewrites.solve $a third "even(x*y+y*x)" --metamath $mm --wsl
python -m v3.rewrites.solve $a fourth "square(a*a+2*(a*b)+b*b)" --metamath $mm --wsl
```

字母代表任意自然数，最多 16 个变量。幂表示连乘，正整数系数在项的左边表示重复相加，例如 `2*(x*y)` 表示两份乘积的和。允许嵌套括号。没有减法、独立常数或任意函数。每个展开后的项至多 95 个符号。竖线左边是除数。见证限定在正系数多项式语言内。超出语言范围或搜索失败均不能用来否定命题。

每次选择一个新运行名，如上文的 first。结果写在 `$a/runs/demo_first`，其中 `explanation.json` 展示每一步变换、使用的法则和从 0 起算的前序位置。`proofs.mm` 包含完整证明库，`proofs.log` 为官方验证器的全库检查日志。只有出现证明标签才算该方法成功。库验证本身即使在两者都没有找到解时也可以通过。

## 选择模型和推理方法

| 选项 | 模型与策略 | 手写对照 | 默认展开上限 |
|---|---|---|---:|
| `--profile standard` | AR10 的 parts，适用全部输入类型 | moving | 64 |
| `--profile long` | AR18 的 parts，只接受等式 | moving | 128 |
| `--profile square` | AR16 的 valueWhole，先选乘积排列，再搜索 | similarFactor | 96 |

默认采用 standard。显式给出的 `--budget` 优先。square 需要完全分配展开的平方，平方根含一到三个单项式。评分候选根的网络输入行数保存在 `ranking_rows`，计入 `network_rows`，没有折算成展开次数。

下面两道题已用单题入口在本机 CUDA 上重跑，模型直接从中缀题面开始，不读取参考路径。例题来自已公布的测试，所以不重复计分。

### 最少 46 次改写的等式

[验证过的 124 步解](extend_exhibit.json)使用了 124 次展开，moving 耗尽了 128 次预算。

```powershell
$q = "(((g*((f*(((p*((h*(p*j))*(((a*((((d*m)*(a*d))*g)*o))*d)*(c*(g*((d*p)+(b*n)))))))*(((b*(h+i))*f)*g))*n))*e))*((b*((k*o)*((i*((f*((f*e)+((m*o)*e)))*l))*((((m*(e*(p*j)))*p)*c)*(k*f)))))*d))*k)=(((((((e*f)+((o*m)*e))*f)*((j*e)*(p*(p*m))))*(l*c))*(f*(b*k)))*(((((g*(i+h))*b)*((e*n)*(g*f)))*(((k*d)*p)*((((((c*d)*j)*h)*p)*f)*((((o*(a*(m*d)))*(d*(a*g)))*((p*d)+(b*n)))*g))))*((i*o)*k)))"
python -m v3.rewrites.solve $a retryLong $q --metamath $mm --wsl --profile long
```

### 展开成九个单项式的平方

[82 步证明](root_exhibit.json)使用了 82 次展开，similarFactor 在 96 次展开内没有完成。这道题额外计算了 508 行候选评分，计入搜索的网络输入共 553 行。

```powershell
$q = "square(((((((h*(l*((d*h)*o)))+((e*(o*(o*d)))*d))+(d*((e*h)*(h*(l*o)))))+((((h*h)*d)*(e*o))*l))+(h*(h*(d*(o*l)))))+(((((h*(l*h))*h)*l)*h)+(((e*(((d*d)*o)*o))+(((o*((d*d)*e))*o)*e))+((d*o)*(o*d))))))"
python -m v3.rewrites.solve $a retrySquare $q --metamath $mm --wsl --profile square
```

## 复现 55 步的难题

下面直接给出[最短步数下界实验](minimum.md)中的一个等式。解题时看不到证明步骤。这个题在十条局部改写规则下至少需要 27 步，原实验中 19 个手写方法都没在 64 次展开内解出。单题 CPU 复跑重现了原先的 55 步证明，moving 用完了预算。

```powershell
$q = "((d+(f+((d*k)*k)))*((k*m)*((o*((h*k)*(d*c)))*((l*e)*(((((d*j)*g)*p)*(((((h*h)*a)*e)*((l+a)*((k*e)*j)))*(o*(k+o))))*(c*((j*o)*((o*p)*h))))))))=(k*(m*(((((o*((d*c)*(h*k)))*l)*((h*o)*((p*j)*o)))*((g*j)*((((p*o)*(((o+k)*(e*(h*(h*a))))*((j*(l*(k*e)))+((k*(e*a))*j))))*e)*(c*d))))*((d+f)+(d*(k*k))))))"
python -m v3.rewrites.solve $a deep55 $q --metamath $mm --wsl --device cpu --budget 64
```

在同一台机器上，第一道简单的平方展开题，模型用了 13 步，moving 用了 12 步。以上单题演示均不作为新增独立测试。
