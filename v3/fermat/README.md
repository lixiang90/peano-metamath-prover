# 从等式搜索到费马小定理的固定素数情形

[二元差分归纳进一步证明了 $(x+y)^{13}=x^{13}+y^{13}+2730k$ 等全称命题](binomial.md)

[后续实验通过差分自动提出归纳引理，得到十三次幂模 2730 和连续乘积的证明](differences.md)

[完整记录与公开题面重叠检查](reports.json) · [三次幂的解](cube.json) · [可复用的 11 条局部证明](pascal.json) · [归纳程序](induction.py)

在原有 PA+ 定义中，分别证明了以下九个全称命题。每个 $p$ 都在生成证明前选定。

$$
\forall n\in\mathbb N\quad\exists k\in\mathbb N\quad n^p=n+p\,k,
\qquad p\in\{2,3,5,7,11,13,17,19,23\}.
$$

幂在送入系统时展开成连乘，模数直接写成 $S$ 作用于 0 的次数。没有加新公理，也没有假设任意 $n$ 已有这样的商。这里只证明了固定指数的实例，尚无对所有素数统一量化的证明。

## 哪些步骤由模型完成

我手工选了数学目标、归纳变量、见证的更新方法和需要的子引理形状。模型选择等式改写的位置、方向和顺序。通用程序验证局部动作，插入证明库已有定理的实例，完成同余、代换、存在量词和归纳。最后在同一份数据库中由官方 Metamath 执行 `VERIFY PROOF *`，包括基础库、网络选出的路径和所有应用。任何缺失中间引理或未完成归纳都不能计为成功。

[第一次尝试](questions.py)直接给出 $p=3,5,7$ 时的二项式恒等式，每个给三种括号及因子顺序。预算 256 次展开，项最多 95 个符号。第六轮模型 treeA 的 parts 策略对三次幂 diff3 找到了 136 次改写的证明，手写程序最短 31 次。用相同模型得到的 5 步 collect 加上额外给定的两步结合与交换，组成第一份完整归纳。五次和七次幂的三种表述，所有测试策略都没有直接解出。

[第二次尝试](rows.py)把任务分成 11 个等式，改用第七轮 longWalk 的 first 策略，单题上限 64 次。7 个多步题分别用了 5、7、6、4、3、4、2 步，4 个单步题可由合法邻居检测直接关闭。十种手写对照也都独立解出了全部 11 题。这是引理复用和证明拼接的实例，模型优势的判断请看[独立评测](../rewrites/README.md)。人工例题与保留的测试多项式分组无重叠，部分与训练题同组。

## 为什么这 11 个引理够用

初值取 $k=0$。已知 $n^p=n+pk$ 时，下一项的见证可以取 $k+H_p(n)$，其中

$$
H_p(n)=\sum_{j=1}^{p-1}\frac{\binom pj}{p}n^j.
$$

例如 $H_5(n)=n+2n^2+2n^3+n^4$。生成器在外部计算候选系数。对每个具体数字，证明器在 PA 里重新证明乘以 $p$ 后确实等于对应系数。再使用[秦九韶形式](horner.py)逐行构造 $(n+1)^p=(n^p+1)+p H_p(n)$，代入归纳假设，把 $pk+pH$ 合并成 $p(k+H)$，最后消去旧见证。每一行都保留具体的等式证明。组合数运算只用于选定证明目标。

先用重复相加表示系数，在第七次幂时，单是归纳部分已约 879 MB。改为[二进制项](binary.py)，用 $(1+1)q$ 和 $(1+1)q+1$ 表示偶数和奇数。另把反复出现的[合取引入式](compact.py)单独证一次。第七次幂的归纳部分因此缩小到约 24 MB。下表语句数来自归纳模块导出的证明图，不代表神经搜索步数。文件大小包括通用算术库。

| 指数 | 构造方法 | 归纳证明语句数 | 总大小 MB |
| --- | --- | ---: | ---: |
| 2 | 逐行相加 | 18409 | 366 |
| 3 | 直接等式 | 16661 | 364 |
| 3 | 逐行相加 | 24057 | 393 |
| 5 | 逐行相加 | 38962 | 534 |
| 7 | 逐行相加 | 67189 | 1205 |
| 7 | 二进制 | 9021 | 350 |
| 11 | 二进制 | 16025 | 404 |
| 13 | 二进制 | 22036 | 460 |
| 17 | 二进制 | 38086 | 647 |
| 19 | 二进制 | 53200 | 812 |
| 23 | 二进制 | 87852 | 1281 |

## 只凭小文件重放

先按[算术库](../rewrites/README.md)构造已核验的 library.mm，然后选一个新目录。Windows 下使用 Ubuntu 的 64 位官方验证器，在 Linux 上可省略 `--wsl`。已保存的路径不需要 GPU 或模型文件。

```powershell
$a = "$r/ring"
$mm64 = "$r/mm64"
python -m v3.fermat.induction $a v3/fermat/cube.json "$a/cube" --metamath $mm64 --wsl
foreach ($p in 2,3,5,7) {
    python -m v3.fermat.induction $a v3/fermat/pascal.json "$a/fermat$p" --metamath $mm64 --wsl --prime $p
}
foreach ($p in 7,11,13,17,19,23) {
    python -m v3.fermat.induction $a v3/fermat/pascal.json "$a/binary$p" --metamath $mm64 --wsl --prime $p --binary --compact
}
```

## 从模型重新搜索

准备好[训练数据、独立题面和第七轮权重](../rewrites/paired.md)。同一数字的重放应优先比较命题、步骤和核验结果，GPU 舍入可能改变搜索路径。

```powershell
python -m v3.fermat.questions $a
python -m v3.fermat.rows $a
$h = @("peel","cut","factor","stage","left","align","moving","two","regroup","abstract")
python -m v3.rewrites.hand $a fermat primesHand --methods @h --budget 256
python -m v3.rewrites.hand $a pascal rowHand --methods @h --budget 64
$checkpoints = @{"3e"="broadA/step8000";"4"="broadB/last";"6"="treeA/last";"7"="longWalk/last"}
foreach ($i in "3e","4","6","7") {
    $w = "$a/models/$($checkpoints[$i]).pt"
    python -m v3.rewrites.predict $a fermat "primes$i" --weights $w --methods greedy first balance parts joint guide hybrid deeper --budget 256
    if ($i -in "6","7") {
        python -m v3.rewrites.predict $a pascal "row$i" --weights $w --methods parts first greedy balance guide joint --budget 64
    }
}
python -m v3.rewrites.audit $a primesHand primes3e primes4 primes6 primes7 rowHand row6 row7 --metamath $mm64 --wsl --workers 5
python -m v3.fermat.record $a "$r/fermat" cube fermat2 fermat3 fermat5 fermat7 binary7 binary11 binary13 binary17 binary19 binary23
```

最后一条命令检查前面重放的证明确实使用同一批子引理标签。如果新训练得到不同路径，先不传最后的证明目录名，导出新路径，再以新路径执行重放。
