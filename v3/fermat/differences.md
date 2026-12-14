# 从差分自动提出归纳引理

[结论与核验摘要](difference_results.json) · [12 个局部改写及证据](atoms.json) · [归纳规划](differences.py) · [多项式证明](polynomial.py) · [压缩证书](compressed.py)

## 已通过的全称命题

每行对所有自然数 $n$ 成立，其中 $k$ 为存在量化的自然数。$P_r(n)$ 表示 $n(n+1)\cdots(n+r-1)$。表内所有幂和连乘都会展开，模数用 $0,S,+,\times$ 组成的二进制数项表示。每行是一次独立的 PA+ 证明。

|目标|自动选出的模数，从目标到末个引理|导出时的逻辑推导结点|
|---|---|---:|
|$n^3=n+6k$|6，2|10,727|
|$n^5=n+30k$|30，6，3|18,595|
|$n^7=n+42k$|42，6，3|28,236|
|$n^9=n+30k$|30，10，5，5，5|95,432|
|$n^{13}=n+2730k$|2730，210，105，35，35，7，7|440,258|
|$P_6(n)=720k$|720，120，24，6，2|48,227|
|$P_8(n)=40{,}320k$|40320，5040，720，120，24，6，2|141,095|
|$P_{12}(n)=479{,}001{,}600k$|479001600，39916800，3628800，362880，40320，5040，720，120，24，6，2|622,526|

计数包括合一后的逻辑推导与量词处理。按归纳阶段分开导出时，相同的局部推导可能在几个阶段各计一次。这里没有把这些结点说成网络搜索的深度。程序只证明相应整除性，并未在 PA 里证明模数是最大的，也没有统一量化次数。

## 用五次幂看它如何决定要补哪条引理

希望证明 $n^5=n+30k$。若已知 $n$ 的结果，向 $n+1$ 推进时需要多出的量能被 30 整除。令 $\Delta P(n)=P(n+1)-P(n)$，程序先找出系数里的公因子，得到

$$
\Delta(n^5)-1=5U(n),\qquad U(n)=n^4+2n^3+2n^2+n.
$$

系数只有因子 5，离 30 还差 6。程序就把“$U(n)$ 可被 6 整除”当作一条新的全称引理。同样的计算再做一次，

$$
\Delta U(n)=2(V(n)+3),\qquad V(n)=2n^3+6n^2+7n.
$$

现在只缺“$V(n)$ 可被 3 整除”。最后 $\Delta V(n)=3(2n^2+6n+5)$，系数已经足够。三条命题在零处都成立。证明器先归纳得到最后一条，然后依次把它用到上一级归纳步骤。减法只用于解释规划器的整数计算，提交的恒等式一律把项移到等号另一边，使用自然数加法。

一般步骤从多项式和是否保留 $n$ 这一项出发，取各阶前向差分在 0 处的最大公因数作候选模数 $m$。对增量系数和 $m$ 再求最大公因数 $c$，若 $m/c>1$，除掉 $c$ 后去掉已可整除的常数项，对剩下的多项式提出模 $m/c$ 的新命题。次数严格下降，即使模数连续几层相同也会终止。PA 中重新证明每个恒等式，用存在量词引入更新后的商，逐个消去旧的见证，最后应用归纳。

## 分工与限制

手工设定了幂和连乘两类目标、差分算法、归纳方法，以及规范化程序需要的 12 种局部等式。幂次、模数和低次引理之间没有逐题写死的推导表。目标族和次数由实验者选择，程序计算模数与具体引理。第十轮 selfTree 的 parts 求解器按每题 64 次展开上限产生 12 条局部证明，长度 1 至 6 步，其中五条仅一步即可关闭。每条都重新编译成有证明的定理。它们参与秦九韶形式的多项式变换。这个实验没有隔离出模型对归纳的独立增益，模型优势应看[预留测试](../rewrites/results.md)。

最初八项连乘在多个进程重叠时验证耗尽了 WSL 内存。改用标准 Metamath 压缩证明，共享有类型的子表达式和已证明步骤，逐个导出归纳引理后再执行一次全库 `VERIFY PROOF *`。该题归纳部分从约 907 MB 变成约 2.74 MB，后者已通过。三次幂另用两种导出方式验证了同一个命题。所有成功记录都来自包含 PA+、已证算术库、网络局部证明、辅助命题和最终结论的同一文件。

## 复现

先按[算术说明](../rewrites/README.md)在实验目录下构建已核验的 ring/library.mm。下列重放直接使用仓库提供的路径，无需显卡。Windows 下使用 WSL 的 64 位 Metamath，Linux 环境去掉 --wsl。

```powershell
$a = "$r/ring"
python -m v3.fermat.differences $a "$a/delta_power_5" power 5 --metamath "$r/mm64" --wsl
python -m v3.fermat.differences $a "$a/packed_power_13" power 13 --compressed --metamath "$r/mm64" --wsl
python -m v3.fermat.differences $a "$a/packed_product_8" product 8 --compressed --metamath "$r/mm64" --wsl
python -m v3.fermat.differences $a "$a/packed_product_12" product 12 --compressed --metamath "$r/mm64" --wsl
python -m v3.fermat.records_delta $a delta_power_5 packed_power_13 packed_product_8 packed_product_12 --out "$r/checked.json"
```

小次数也可以启用压缩。原始记录中 delta_power_3 使用 --staged 单独导出各层且不压缩，其他 delta 前缀使用默认模式，packed 前缀使用 --compressed。若要重跑 12 条代数路径，可在空白算术目录完成模型训练后执行以下操作。

```powershell
python -m v3.fermat.atoms $a
python -m v3.rewrites.predict $a difference atom_demo --weights "$a/models/selfTree/last.pt" --budget 64 --batch 128 --methods parts
python -m v3.rewrites.audit $a atom_demo --metamath "$r/mm64" --wsl
python -m v3.fermat.atoms $a --run atom_demo --out "$r/atoms.json"
```
