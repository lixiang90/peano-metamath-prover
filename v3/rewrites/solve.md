# 输入一道自己的题

[求解入口](solve.py)在 PA+ 内验证每一道解出的题。它使用与[独立算术测试](results.md)相同的第十轮 selfTree 权重、parts 和手写 moving，每个方法单独获得一份展开预算。可用 CPU，也可用 CUDA。运行前需要锁定的训练权重、公共算术库及对应的官方 Metamath 验证器。仓库只保存了这些文件的[校验值](frozen.json)。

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

## 复现 55 步的难题

下面直接给出[最短步数下界实验](minimum.md)中的一个等式。解题时看不到证明步骤。这个题在十条局部改写规则下至少需要 27 步，原实验中 19 个手写方法都没在 64 次展开内解出。单题 CPU 复跑重现了原先的 55 步证明，moving 用完了预算。

```powershell
$q = "((d+(f+((d*k)*k)))*((k*m)*((o*((h*k)*(d*c)))*((l*e)*(((((d*j)*g)*p)*(((((h*h)*a)*e)*((l+a)*((k*e)*j)))*(o*(k+o))))*(c*((j*o)*((o*p)*h))))))))=(k*(m*(((((o*((d*c)*(h*k)))*l)*((h*o)*((p*j)*o)))*((g*j)*((((p*o)*(((o+k)*(e*(h*(h*a))))*((j*(l*(k*e)))+((k*(e*a))*j))))*e)*(c*d))))*((d+f)+(d*(k*k))))))"
python -m v3.rewrites.solve $a deep55 $q --metamath $mm --wsl --device cpu --budget 64
```

在同一台机器上，第一道简单的平方展开题，模型用了 13 步，moving 用了 12 步。以上单题演示均不作为新增独立测试。
