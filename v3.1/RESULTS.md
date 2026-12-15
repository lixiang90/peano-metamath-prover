# v3.1 实验记录

[研究计划](README.md) · [公开题面](problems.md) · [评估协议](evaluation.md)

2026 年 12 月 15 日。本页只记录公开开发实验。尚未抽取或开封计划中的独立考卷。公开题会影响工具设计，不能据此推断盲测胜率。模型输入为数学数据，未使用竞赛文本或解答训练。

## 1959 P1　互素

在 PA+ 中证明 $\forall n\in\mathbb N,\ \gcd(21n+4,14n+3)=1$，含 $n=0$。[原题](https://www.imo-official.org/assets/documents/problems/1959/1959_eng.pdf#page=1)要求证明相应分数不可约，分母对自然数恒正。[完整证书](evidence/imo1959p1/proofs.mm)最后一条为 `o31_coprime_result_0`。[官方日志](evidence/imo1959p1/proofs.log)和[验证指纹](evidence/imo1959p1/proofs.verified.json)覆盖全部 48 条证明。

给定两个多项式和目标常数 1，系数模型的首个联合输出为 $(-2,3)$。这是下面消元式的两个参数。

$$
3(14n+3)=2(21n+4)+1
$$

[程序](olympiad/eliminate.py)证明任意公因子整除右边的 1，再由它等于 1 推出互素。任意自然数的比较、乘法分配律、加法消去、整除作差等都在同一文件内由 PA+ 证明。证书没有引入负整数减法。临时假设在导出前全部解除。

[三种方法](evidence/imo1959p1/generated.json)产生同一组系数，共用同一份确定性证书。按绝对值之和枚举在第 50 次试出，精确有理消元和模型都在第一次输出正确答案。精确消元明显更快。**这里的学习成果仅为消元参数预测。** 互素归约、证明结构、形式化及多项式工具均为人工设计。按计划应将精确消元保留为强对照。

## 消元训练

[生成器](olympiad/combine.py)在非负多项式系数表上随机做可逆行变换，逆向维护整数权重。每条样本都通过整型逐项相等检查。标签表示局部代数恒等式，未将它们计作已通过 Metamath 的证明。训练输入不含变换记录或原题号。每张训练表至少有三个非零单项式列，公开题只有两列。开发表先固定，按忽略行列排列的指纹排除重合。各面板已用于诊断，均属开发数据。

[模型](olympiad/network.py)有 927,513 个参数。六层注意力在多项式行与单项式列之间交替。每行输出一个从 −12 到 12 的权重分布，按联合概率提出整数组合。下表统计首个提案满足目标恒等式的题数，各轮按普通开发集选择检查点。

| 训练 | 不同训练表 | 更新次数 | 选中步 | 普通 / 1024 | 稠密 / 1024 | 7 至 8 个前提 / 1024 | 两行两列 / 12 |
|---|---:|---:|---:|---:|---:|---:|---:|
| [C01](evidence/c01.json) | 480,000 | 20,000 | 19,000 | 697 | 197 | 86 | 12 |
| [C02](evidence/c02.json) | 1,020,000 | 20,000 | 20,000 | 648 | 218 | 98 | 12 |

两轮训练每次 384 张表，单卡 RTX 3090。C02 保持初始化、网络与 768 万次抽样预算不变，扩充稠密表与更多前提的训练组。两类分别多解 21 与 12 道，普通题少解 49 道。7 至 8 个前提的面板对 C02 已不属于长度外推。没有证据支持全面替换 C01。手写消元可以直接求解这类满秩问题，后续研究重点在需要选择证明路线的题。

## 本机复现

在仓库根目录用 PowerShell。模型文件与输出目录留在本机。按需指定官方 Metamath 的位置。独立复核现有证书无需显卡和重新训练。

```powershell
$env:PYTHONPATH="$PWD\v3.1;$PWD;$PWD\src;$PWD\v2_1;$PWD\v2"
$r="outputs/v31-replay"
python -m pytest -q v3.1/olympiad
python v3.1/verify.py v3.1/evidence/imo1959p1/proofs.mm --metamath outputs/tools/metamath/metamath.exe
python -m olympiad.fit "$r/c01" --steps 20000 --per-shape 60000
python -m olympiad.eliminate "$r/e01" --checkpoint "$r/c01/best.pt"
python v3.1/verify.py "$r/e01/proofs.mm" --metamath outputs/tools/metamath/metamath.exe
```

核验脚本只读复核 `v3.1/evidence` 内的留档。在其他目录会在证书旁写入日志和摘要。不同平台、换行、文件位置与运行用时会影响日志指纹。GPU 训练结果可能随软件和硬件有所差异。


## 1986 P1　从选择模数到证明存在一对数

[题意](problems.md#选择模数并闭合全部分支)中的两个存在量词、成员关系、两数不同及排除条件全部保留。[程序](olympiad/nonsquare.py)使用手写反证归约。如果没有符合条件的数对，那么 $2d,5d,13d$ 都能写成某个平方加一。三条方程的根互相独立。余数检查器寻找一个模数，使它们没有共同的 $d$。

[证书生成器](olympiad/modproof.py)先用 PA 归纳证明整除分解覆盖全部自然数，再按低位分支。模 4 时 $d$ 有三类被排除，剩下一类继续细分到模 16。共 7 个关于 $d$ 的分支、76 个与平方根有关的矛盾叶子。每个叶子用自然数恒等式和序排除两种余数相等。没有把余数表当公理。

[完整证明](evidence/imo1986p1/proofs.mm)最后一条是 `o31_nonsquare_result`。[官方日志](evidence/imo1986p1/proofs.log)及[指纹](evidence/imo1986p1/proofs.verified.json)覆盖 51 条证明。选择重点检查与 $d$ 配对的三对数，是开发时写入的策略。模型只负责模数优先级。

### 模数排序的第一轮

[生成器](olympiad/residues.py)独立抽样 $f_i(x)=g_i(y_i)$，系数非负、次数不超过 4，过滤掉所有方程同时为一次式对纯平方加常数的系统。训练集 48 万题，开发集只保留在 18 个候选素数幂内存在矛盾的系统。每个标签由有限域或剩余类环上的完整枚举产生，只有形式化证书可用于声称原题获证。没有找到矛盾时不得推断有解。

[M01](evidence/m01.json)训练 20,000 步，每批 512。主目标预测最小有效模数，副目标预测每个模数的有效性。开发集按首次找到矛盾前尝试的模数之和选择权重，包含命中的模数。这个量近似需要检查的余数数量，不能代替端到端耗时。固定频数排序每步选能覆盖最多未解训练题的模数。按成本排序再除以模数大小。

| [方法](evidence/modfirst.json) | 普通题首选命中 / 2048 | 普通题模数总和 | 平移系数模数总和 | 5 至 6 条方程模数总和 | 真题第几次找到矛盾 |
|---|---:|---:|---:|---:|---:|
| 从小到大 | 696 | 31,695 | 34,993 | 10,999 | 10 |
| 按覆盖频数 | 1,446 | 91,101 | 97,756 | 68,802 | 1，模 32 |
| 按覆盖与成本 | 696 | 29,176 | 33,873 | 10,870 | 10 |
| M01，第 14,000 步 | 1,717 | 16,548 | 40,507 | 6,773 | 8，模 16 |

M01 在平移后的系数上比手写顺序更费力。全体方法都能给这道公开题找到矛盾。[用 M01 从头重跑](evidence/imo1986p1/m01.json)得到了与升序完全相同的证书，重新通过独立核验。频数排序先试模 32，单看首选命中容易高估这种方法。

## 1988 P6　给定换根思路的上限实验

[完整证书](evidence/imo1988p6/proofs.mm)最后一条 `o31_quotient_square` 直接证明[原题](problems.md#下降法)的全称命题，完全平方由存在见证表示。[官方日志](evidence/imo1988p6/proofs.log)及[指纹](evidence/imo1988p6/proofs.verified.json)覆盖 53 条证明。

[下降证明](olympiad/descent.py)先处理更一般的命题。设 $x,y>0$，自然数 $q,r,h$ 满足

$$
x^2+y^2=qxy+r,\qquad r+h=q+1.
$$

则 $r$ 是平方数。原题取 $r=q,h=1$。把两数排成 $x\ge y$，手动给出关系 $x+c=qy$。如果 $x=qy+w+1$，消去公共项得 $r=x(w+1)+y^2$，超过 $q+1$，所以自然数 $c$ 存在。程序构造了 $xc+r=y^2$ 以及 $(y,c)$ 满足原关系的证明。$r=0$ 或 $c=0$ 可给出平方根。否则 $0<c<y$。

真正调用的 PA 归纳对较小坐标的上界进行，同时量化较小坐标和两数之差。每次调用先证明新数对满足同一假设和更小的界。中间命题 `o31_descent` 也有独立的 `$p` 证明。

[给定换根关系的复跑](evidence/imo1988p6/given.json)与首次证书逐字节相同。这里的代数变形、换根和归纳方案由人设计。此次测量对应给定计划的开发档位。能核验该证明，说明符号工具具备执行这种计划的能力。

### 补充复现命令

```powershell
python -m olympiad.fit "$r/c02" --steps 20000 --per-shape 60000 --hard
python -m olympiad.modfit "$r/m01" --features raw --steps 20000
python -m olympiad.modstudy "$r/modfirst.json" "$r/m01/best.pt"
python -m olympiad.nonsquare "$r/n01"
python -m olympiad.nonsquare "$r/n02" --checkpoint "$r/m01/best.pt"
python -m olympiad.descent "$r/d01" --given-product
python v3.1/verify.py "$r/n01/proofs.mm" "$r/n02/proofs.mm" "$r/d01/proofs.mm"
```

## 两项后续试验

### 补充系数余数特征

[M02](evidence/m02.json)与 M01 使用相同的 48 万题和 2 万步预算，另外输入每个系数对 12 个小素数幂的余数比例。[对照表](evidence/modboth.json)显示，普通题的模数总和仅从 16,548 降到 16,530，首选命中减少 15 题。平移系数时从 40,507 恶化到 41,712。1986 P1 从第 8 次提前至第 5 次选到模 16。此改动没有解决分布外退化。

### 由展开方程生成另一根

[合成数据](olympiad/symmetry.py)先抽取 $T(u,v,w)$，再构造关于 $x^2-Tx$ 的多项式。输入只有展开后打乱顺序的各项，明确指定主变量 $x$。训练题的 $x$ 次数为 2、4、6，每道至少 6 项。二次题排除常数部分含系数绝对值为 1 的纯平方项的情形，防止两道公开题及简单重命名进入训练。训练仍然提供了换根这一类操作的大量同族例子。

[模型](olympiad/symfit.py)有 181 万参数，10 个查询分别输出 $T$ 的各单项式系数，范围 0 至 5。联合提案须经 $F(T-x,u,v,w)=F(x,u,v,w)$ 的整系数检查，再[翻译成 PA 项](olympiad/discover.py)。检查不通过即尝试下一项。预算为 64，神经路径用尽预算即失败。只在旁边运行精确对照，不能拿它补救模型。

[S01](evidence/s01.json)用 40 万张表进行 20,000 次更新，每批 256 张。按普通开发集整式完全正确数和损失选择第 12,000 步。普通题 1,536/1,536，极短方程 1,024/1,024，八次式 809/1,024，四项的 $T$ 为 1,023/1,024。末步的八次式为 829/1,024。高次外推是最明显的缺口。

| 题目 | 神经网络首次给出的 $T$ | 按系数和枚举 | 精确求解 |
|---|---|---:|---:|
| [1988 P6](evidence/imo1988p6/s01.json) | $qb$ | 第 6 次 | 第 1 次 |
| [2007 P5](evidence/imo2007p5/s01.json) | $4kb+2b$ | 64 次均失败 | 第 1 次 |

这两个首选从第 3,000 步的[第一次](evidence/imo1988p6/interim.json)和[第二次](evidence/imo2007p5/interim.json)试跑到选中步均成功。两个检查点分别重建的证书内容完全一致。精确方法由前两项 $Ax^d+Bx^{d-1}$ 求 $dAT=-2B$，在本生成器的整个范围都适用，单题更快。模型只生成了一个局部对象，不能把这两题的成功归给模型独有的能力。

## 2007 P5　从平方整除到换根

[原题](problems.md#第二轮的四个检查)的两个减一分别用自然数 $u,v$ 满足 $Su=4ab,\ Sv=4a^2$ 表示，正整数下均存在，由后继单射唯一。[证书](evidence/imo2007p5/proofs.mm)的最后一条 `o31_divisor_square` 以存在满足这两个等式且 $u\mid v^2$ 的数为条件，证明 $a=b$。[官方日志](evidence/imo2007p5/proofs.log)与[指纹](evidence/imo2007p5/proofs.verified.json)覆盖全部 55 条证明。

[首次实现](olympiad/difference.py)人工选取整除变换。由 $bv+b=au+a$ 推出 $u\mid (a-b)^2$，比较两数后用较大数 $x$、较小数 $y$ 和自然数差表达。设商为 $k$，得到 $x^2+y^2+k=(4k+2)xy$。若 $k=0$，差为零。否则使用模型提出的 $x+c=(4k+2)y$，证明 $xc=y^2+k$，证明新的一对仍满足原等式，再证明 $0<c<y$。[组合搜索](olympiad/positive.py)用带符号的单项式乘等式并相加，找到正系数矛盾后在 PA+ 中逐项重建。[搜索记录](evidence/imo2007p5/generated.json)给出每个矛盾的乘数。最后调用与 1988 P6 共享的归纳框架，排除正商。

```powershell
python -m olympiad.modfit "$r/m02" --features small --steps 20000
python -m olympiad.modstudy "$r/modboth.json" "$r/m01/best.pt" "$r/m02/best.pt"
python -m olympiad.symfit "$r/s01" --features plain
python -m olympiad.discover "$r/d03" "$r/s01/best.pt"
python -m olympiad.difference "$r/v03" --checkpoint "$r/s01/best.pt"
python v3.1/verify.py "$r/d03/proofs.mm" "$r/v03/proofs.mm"
```

### 自动提出整除变换

从提交 `980212d` 的人工变换继续撤提示。[多项式约化器](olympiad/lifts.py)只读取 $Su=M,\ Sv=F,\ u\mid v^e$。依次尝试低次单项式 $A$，做整系数多项式除法 $A(F-1)=B(M-1)+R$。检查 $R^e-k(M-1)$ 是否关于两主坐标对称，能否视为首一二次式。通过的首个非平凡约化给出 $A=b,B=a,R=a-b$。这次两个乘数直接进入 `offset` 的形式证明。模型收到的是搜索生成的方程。检查器对变换和换根分别验算。高层仍指定了找对称二次式和对差的平方作下降的路线。

[四个系数的记录](evidence/imo2007p5/lifts.json)包括新等式、检查点指纹、形式陈述与官方校验的证书指纹。S01 对 $m=2,3,4,5$ 的四个方程均首选命中，完整证明逐个通过验证。$m=4$ 与人工变换版证书的 SHA-256 相同。其余三例只用来测试程序泛化，均不增加独立竞赛题计数。复现时给 `olympiad.difference` 加 `--coefficient 3` 等选项，使用空输出目录即可。

## 2001 P6　搜索互相配合的因子和界

[原题](problems.md#第二轮的四个检查)给定 $a>b>c>d>0$ 和 $ac+bd=(b+d+a-c)(b+d-a+c)$，要证明 $p=ab+cd$ 非素。[主定理](evidence/imo2001p6/proofs.mm) `o31_nonprime` 使用整数对直接表示两个差。令 $U=b+d+a,\ V=b+d+c$，假设写成 $UV+ca=ac+bd+Ua+cV$，即使某因子为负也等价。[官方日志](evidence/imo2001p6/proofs.log)和[指纹](evidence/imo2001p6/proofs.verified.json)覆盖 51 条证明。

这一轮使用纯符号搜索。人指定了用素数整除乘积反证的策略，程序[从方程找出因子](olympiad/ideal.py)、[找到加强的界并组合证明](olympiad/composite.py)。将假设写为 $E=a^2-ac+c^2-b^2-bd-d^2=0$。搜索尝试变量、两变量和差、将方程限制到变量子集得到的多项式。对候选乘积 $H$，解整系数恒等式 $H=EU+pV$。只有找到正且严格小于 $p$ 的各因子才能使用。

[第 1,141 个乘积](evidence/imo2001p6/generated.json)通过检查。前面已有三个满足恒等式的乘积，给定的界检查器没能确认它们的全部界。最终得到

$$
(b^2-c^2)(b^2+bd+d^2)=-b^2 E+(ab+cd)(ab-bc-cd).
$$

程序依次比较相邻差与最小的数，发现 $a-b\le d$ 时可把整个方程化为正数等于零。因此 $a>b+d$，于是第二因子比 $p$ 小，因为 $p-(b^2+bd+d^2)=b(a-b-d)+d(c-d)>0$。第一因子也严格介于 0 和 $p$ 之间。若 $p$ 是素数，它整除这两个因子的乘积，依次消去两因子便得到 $p\mid1$，矛盾。

[素数整除引理](olympiad/euclid.py)在同一文件里从 `df-prime` 和两次强归纳推导。若 $p\nmid y$，寻找满足 $p\mid my$ 的最小正数 $m<p$。反复减 $m$ 证明每个满足 $p\mid ny$ 的数都被 $m$ 整除，因而 $m\mid p$，只能为 1，矛盾。强归纳本身由普通 PA 归纳证明。实现中把四次恒等式先证明成单独引理，只在二次的界和因子表示上代入序关系，避免对高次式全面展开。

```powershell
python -m olympiad.composite "$r/p02" --verbose
python v3.1/verify.py "$r/p02/proofs.mm"
```

同机一次对照。加 `--direct` 后[全面展开](evidence/imo2001p6/direct.json)耗时 265.8 秒，证书 4,062,060 字节，[验证通过](evidence/imo2001p6/direct.verified.json)。先证明乘积引理时为 16.6 秒、1,169,248 字节。两次搜索找到同一乘积，时间差主要来自构造 PA 证明。两次运行有部分重叠，不作为正式计时对照。

## 两道需要先求答案的原题

这两题单列。求解器输入不含答案。先搜索候选，再构造含候选值的完整陈述，原始谓词、量词、答案及证书指纹由[测试](olympiad/test_answers.py)核对。以下均为程序化符号推理。

### 1996 P4　求最小值

[原卷第二天第 1 题](https://www.imo-official.org/assets/documents/problems/1996/1996_eng.pdf#page=2)要求两个平方的根都是正整数。设 $x^2=15a+16b,\ y^2+15b=16a$。[最小值搜索](olympiad/minimum.py)输出 **231361**，取 $a=14911,b=x=y=481$ 即达到。[形式陈述和证书](evidence/imo1996p4/proofs.mm)的最后一条 `o31_minimum` 同时证明两个平方对任一正整数解均不小于 $481^2$，以及存在满足约束并达到该值的解。[官方日志](evidence/imo1996p4/proofs.log)和[指纹](evidence/imo1996p4/proofs.verified.json)覆盖 64 条证明。

手写消元策略给出 $15x^2+16y^2=(15^2+16^2)a$。[搜索记录](evidence/imo1996p4/generated.json)从右边系数的因子中筛出 13 和 37。以 $p=37$ 为例，若 $x$ 不被 $p$ 整除，必存在 $jx=kp+1$。于是 $15+16(jy)^2$ 会被 $p$ 整除，但没有一种余数能做到。对另一根、另一模数分别重复这一论证。[程序](olympiad/quadratic.py)用 PA 归纳给出剩余类覆盖证明，在每类构造逆元或导出矛盾。再用 $6\cdot37=17\cdot13+1$ 证明两根都被 $481$ 整除。由正性得到一般下界。求实例只需尝试该下界的正倍数，搜索上限仅限制找实例的尝试次数。

### 1994 P4　求全部有序对

[原题](https://www.imo-official.org/assets/documents/problems/1994/1994_eng.pdf)要求 $(n^3+1)/(mn-1)$ 为整数。[分类器](olympiad/classify.py)和[证明生成器](olympiad/pairs.py)共同给出

$$
\{(1,2),(1,3),(2,1),(2,2),(2,5),(3,1),(3,5),(5,2),(5,3)\}.
$$

[主定理](evidence/imo1994p4/proofs.mm) `o31_pairs` 为双向等价。左边是两个数均为正数并存在 $d>0$ 使 $Sd=mn$ 且 $d\mid 1+n^3$，右边是上述九种取值的析取。[官方日志](evidence/imo1994p4/proofs.log)和[指纹](evidence/imo1994p4/proofs.verified.json)覆盖 54 条证明。

与 2007 P5 共用多项式约化器，自动生成 $d\mid m+n^2$ 和 $d\mid m^2+n$ 等事实。程序分别处理 $m\le n$ 和 $n<m$，没有假设可交换两数。选择较小数的前驱和两数的距离作坐标，在每个区域尝试找一个已知倍数 $F$ 和整数 $k\ge0$，使 $0<F-kd<d$ 在该区域恒成立。这会排除整个区域。如果证不出，则把某坐标分为最小值和余下的无穷区间。在搜索预算用完时，只要还有一个区间未解决就拒绝给出完整答案。

[实际搜索树](evidence/imo1994p4/generated.json)检查 178 个不同区域后选出含 23 片叶子的证明。9 个解，1 个分母为零的点，13 个余数矛盾。矛盾中 11 个覆盖无穷区域。反向逐一构造 9 个商并验证。[回归](olympiad/test_answers.py)另测不同指数与常数、合法性和预算太小时的失败。

```powershell
python -m olympiad.minimum "$r/min02" --verbose
python -m olympiad.pairs "$r/pair02" --verbose
python v3.1/verify.py "$r/min02/proofs.mm" "$r/pair02/proofs.mm"
```

## 换根的外推实验

用[同一次评估](evidence/symall.json)重新读取五轮按各自普通开发集选出的权重。每轮均训练 2 万步，批量 256，网络 181 万参数。S01 至 S04 的 40 万个训练多项式及抽样配置相同。S05 删去所有二次训练题，只保留 25 万个四次和六次多项式，选点的普通开发集也去掉二次题。下表的普通题固定回原 1,536 题，包含二次题。均统计完整系数向量一次全对。

| 训练 | 选中步 | 普通 / 1536 | 极短 / 1024 | 八次 / 1024 | 四项 $T$ / 1024 | 十次 / 1024 |
|---|---:|---:|---:|---:|---:|---:|
| [S01 绝对次数](evidence/s01.json) | 12000 | 1536 | 1024 | 809 | 1023 | 618 |
| [S02 距最高次的距离](evidence/s02.json) | 9000 | 1536 | 1024 | 161 | 1024 | 79 |
| [S03 距离封顶为 2，查询位置固定](evidence/s03.json) | 9000 | 1536 | 1024 | 339 | 1024 | 79 |
| [S04 再归一化次高项](evidence/s04.json) | 5000 | 1536 | 1024 | 1024 | 1024 | 1024 |
| [S05 去掉二次训练题](evidence/s05.json) | 4000 | 1536 | 1024 | 1024 | 1022 | 1024 |
| 精确首项法 | — | 1536 | 1024 | 1024 | 1024 | 1024 |

S02 对次数外推有害。S03 把查询与多项式项分开，并消除训练时从未更新过的距离嵌入，仍未恢复。S04 进一步把次高项系数乘以 $2/d$，连续次数特征改为与最高次的截断距离。这项设计利用了首项法的代数知识，已将问题简化到匹配单项式并恢复系数比。S05 隔离了整个二次训练族，仍能在 1988 P6 和 2007 P5 首选给出相应关系。**模型能迁移这一局部操作，精确算法在同一范围内仍有优势。** 训练时每轮都观察诊断面板，十次式是追加开发测试。S04、S05 的成功不能外推到任意多项式或任意竞赛题。

```powershell
python -m olympiad.symfit "$r/s02" --features relative
python -m olympiad.symfit "$r/s03" --features capped
python -m olympiad.symfit "$r/s04" --features scaled
python -m olympiad.symfit "$r/s05" --features scaled --no-quadratics
python -m olympiad.symstudy "$r/symall.json" "$r/s01/best.pt" "$r/s02/best.pt" "$r/s03/best.pt" "$r/s04/best.pt" "$r/s05/best.pt"
```

## 额外公开开发题 · 1982 P4

本次另外从 1983 年之前的正赛挑选工具测试题，和七道原定校准题分开报告。[1982 年原卷第 4 题](https://www.imo-official.org/assets/documents/problems/1982/1982_eng.pdf)令 $F(x,y)=x^3-3xy^2+y^3$。第一问要求对于每个正整数 $n$，从 $F(x,y)=n$ 的一个整数解得到至少三个不同的整数解。第二问要求排除 $n=2891$。

[完整陈述与证明](evidence/imo1982p4/proofs.mm)的 `o31_integerCubic` 是两问的合取。[官方日志](evidence/imo1982p4/proofs.log)与[指纹](evidence/imo1982p4/proofs.verified.json)覆盖 54 条证明。用两个自然数的差代表任意整数，用交叉加法定义相等。三个解两两不同是指它们代表的整数点不同。第一问保留另外八个自然数见证的存在量词。第二问量化任意四个自然数，覆盖所有带符号的取值。

[整数变换搜索](olympiad/orbit.py)尝试有限阶的整系数仿射变换，模型输出四个矩阵元素和两个中心坐标，联合概率排序只保留合法候选。对每个提案检查整个多项式不变，随后在 PA 中证明变换保持方程。当前形式编译器处理固定原点且常数项为零的情形。变换种类、寻找两个迭代点的计划和模数策略都来自程序。

[实际记录](evidence/imo1982p4/generated.json)中，训练第 10,000 步的第二次提案是 $T(x,y)=(-y,x-y)$。按参数绝对值之和枚举第 7 次命中。程序构造 $T^2(x,y)=(y-x,-x)$，对每一对点假设相等，分别以行列式消元得到 $x=y=0$，与 $n>0$ 矛盾。第二问从小到大扫描，发现模 9 无解且多项式按单项式检查的周期只有 3。只要在 PA 中证明模 3 的覆盖以及 9 个分支的矛盾，就能排除所有整数解。模型没有参与选模数。

[O01](evidence/o01.json)用 60 万个[随机群平均多项式](olympiad/lattice.py)训练 2 万步，每批 512。度数为 4 或 6，先从 19 个整数矩阵和中心在 $[-4,4]^2$ 的格点抽样，求一个随机多项式在有限轨道上的和，作平移、消去常数并归一化公因数。[网络](olympiad/orbitfit.py)只看到展开系数，输出 6 个整数的分布。用普通开发集选择第 19,000 步。[该检查点](evidence/imo1982p4/o01.json)在原题上第三次提出正确关系，重新生成字节相同的完整证明。不能挑用命中更早的中途权重作主结果。

| 开发组 | 矩阵全对 / 2048 | 中心全对 / 2048 | 联合首选 / 2048 | 联合前 16 / 2048 |
|---|---:|---:|---:|---:|
| 普通 | 2039 | 1932 | 1927 | 2043 |
| 三次多项式，中心化后三次项均非零 | 670 | 450 | 231 | 537 |
| 中心在训练范围外 | 1862 | 0 | 0 | 9 |
| 8 个未见矩阵 | 0 | 1477 | 0 | 0 |

标签按生成时的整数仿射变换计分，矩阵与其逆取同一个规范方向。这里测量局部对象恢复。给定的仿射候选全集只有 $27\times17^2$ 个元素，穷举本身足以解出公开题。两个零分面板暴露了固定类别预测对未训练输出的限制。

```powershell
python -m olympiad.orbitfit "$r/o01"
python -m olympiad.cubic "$r/cube05" --checkpoint "$r/o01/best.pt"
python v3.1/verify.py "$r/cube05/proofs.mm"
```

## 模数排序再试

[M03](evidence/m03.json)按每个候选模数分别对系数取余。用同一网络编码 $f(x)-g(y)$ 的系数，再聚合各条方程的信息，最后在模数间做注意力。输入不提供解的枚举表。训练数据、抽样次数与前两轮相同。参数量为 97 万，M02 为 92 万。按普通题模数总和选出第 13,000 步。

[配对结果](evidence/mod3.json)中，M03 将平移系数面板的模数总和从 M02 的 41,712 降到 19,255，首选命中从 989/2048 提高到 1,619/2048。普通题模数总和降至 14,544，多方程面板降至 6,607。1986 P1 [第 3 次选中模 16](evidence/imo1986p1/m03.json)，证明复核通过。搜索工作量在三组都降低了。所有方法在尝试全部模数后都能找到同样多的矛盾。网络推理的开销不包含在模数总和内。

```powershell
python -m olympiad.modfit "$r/m03" --features local
python -m olympiad.modstudy "$r/mod3.json" "$r/m01/best.pt" "$r/m02/best.pt" "$r/m03/best.pt"
python -m olympiad.nonsquare "$r/n03" --checkpoint "$r/m03/best.pt"
```

## 变换外推的改进

[O02](evidence/o02.json)复用 O01 的训练题、2 万步和批量 512，改成对每个候选矩阵应用同一个打分器。训练时只在 19 个矩阵间做选择，另 8 个未见矩阵不出现在训练损失里。把每个矩阵 $M=\left(\begin{smallmatrix}a&b\\c&d\end{smallmatrix}\right)$ 写在自己保持的正定二次型 $cx^2+(d-a)xy-by^2$ 所确定的坐标里。在该椭圆上等角取 16 个方向，输入最高齐次部分在这些方向的归一化值的平方。平移不影响最高次项。中心由次高项系数的线性方程[直接求出](olympiad/frames.py)。最后做完整整系数检查。

[同一份对照](evidence/frames.json)对每种排序都使用精确的中心求解器。每组 2,048 题，列出首个矩阵即正确的数量。全部 8,192 个标签对应的中心都单独重新求出并用整数计算检查不变性。

| 排序 | 普通 | 三次式 | 未见平移 | 未见矩阵 | 1982 P4 尝试次数 |
|---|---:|---:|---:|---:|---:|
| 矩阵大小 | 119 | 0 | 118 | 0 | 3 |
| O01 只取矩阵分数 | 2039 | 670 | 1862 | 0 | 3 |
| O02 共用打分器 | 2048 | 2048 | 2048 | 2048 | 1 |
| 手写二阶矩 | 2048 | 2048 | 2048 | 2048 | 1 |

平移外推改进的一部分来自解析求中心。未见矩阵的改进还需要改变打分方法。手写方法利用同样 16 个值，以相对于 $2\theta$ 的正弦、余弦加权和的模长升序排序。这个必要条件在此次面板上已足够区分候选。虽然 [O02 的首选](evidence/imo1982p4/o02.json)进入了重新核验的正式证明，这类题优先保留二阶矩算法。

```powershell
python -m olympiad.framefit "$r/o02"
python -m olympiad.framestudy "$r/frames.json" "$r/o01/best.pt" "$r/o02/best.pt"
python -m olympiad.cubic "$r/cube06" --checkpoint "$r/o02/best.pt"
python v3.1/verify.py "$r/cube06/proofs.mm"
```

## 额外公开开发题 · 1969 P1

[原题](https://www.imo-official.org/assets/documents/problems/1969/1969_eng.pdf)要求任意大的正整数 $a$，使每个自然数 $n$ 都满足 $n^4+a$ 不是素数。[正式陈述](evidence/imo1969p1/proofs.mm)最后的 `o31_unbounded` 是 $\forall K\,\exists a\, (K<a\land\forall n\,\neg\operatorname{prime}(n^4+a))$，包括 $n=0$。[官方日志](evidence/imo1969p1/proofs.log)和[指纹](evidence/imo1969p1/proofs.verified.json)覆盖 51 条证明。

[算法](olympiad/completion.py)把问题转成补齐二元齐次多项式的末项。人工给出策略，尝试两个次数相同、首项系数为 1 的因子，系数绝对值至多 8。[模型](olympiad/factorfit.py)输入次数和可见系数 $(1,0,0,0)$，联合预测左因子的系数。右因子由已知各项顺次确定，所有乘积系数都要重新检查。程序还要求每个因子在 $n\ge y$ 和 $n\le y$ 两个区域都能按系数证明至少为 $y^2$。这样得到

$$
(n^2+2ny+2y^2)(n^2-2ny+2y^2)=n^4+4y^4.
$$

[证书构造器](olympiad/unbounded.py)取 $y=K+2$，选 $a=4y^4$。将带负号的因子改写成自然数式，在两个区域分别取 $(n-y)^2+y^2$ 或 $(y-n)^2+y^2$。由两个因子都大于 1 导出与素数定义的矛盾。模型没有决定分解形式、系数界或 $y$ 的取法。

[F01](evidence/f01.json)的 48 万个随机样本取自 8 种次数分拆，训练 20,000 步，每批 512。训练时总次数在 5 到 9 之间，排除了中间系数全零的多项式。训练标签只作整数运算检查。按普通开发题选择第 17,000 步。[该模型](evidence/imo1969p1/f01.json)在 86 个合法因子中首选命中，与[第 5,000 步的第 2 次提案](evidence/imo1969p1/generated.json)生成相同字节的证明。按系数大小枚举第 10 次成功。更强的手写对照对每个左因子和右因子的每种合法末项，检查令 $y=1$、$n=\pm17$ 后的整除性。它把候选缩至 3 个，也首选命中，耗时更短。筛选本身需要扫描候选库。

同一代码把输入改为八次幂，候选库增至 18,304 个因子。上述整除筛选[首选找到](evidence/imo1969p1/octave.json) $a=4y^8$，所得[核验记录](evidence/imo1969p1/octave.verified.json)可用以下命令复现。这个推广不另计真题。

```powershell
python -m olympiad.factorfit "$r/f01"
python -m olympiad.unbounded "$r/u02" --checkpoint "$r/f01/best.pt"
python -m olympiad.unbounded "$r/u08" --degree 8 --mode wide
python v3.1/verify.py "$r/u02/proofs.mm" "$r/u08/proofs.mm"
```

### 增加稀疏训练样本

[F02](evidence/f02.json)额外使用 30 万个稀疏因子乘积，训练步数和网络保持不变，按普通开发题选第 18,000 步。下表是[相同 5,632 题](evidence/fact02.json)的首个合法候选成功数。训练日志另统计每个系数独立取最高分的结果，可能组合成非法因子。这里都在相同的合法候选库里搜索。

| 方法 | 普通 / 2048 | 稀疏 / 2048 | 另一因子六次 / 1024 | 两因子均二次 / 512 |
|---|---:|---:|---:|---:|
| 系数大小 | 6 | 143 | 0 | 23 |
| F01 | 597 | 670 | 34 | 61 |
| F02 | 606 | 1501 | 33 | 74 |
| 代入 $\pm1,\pm2$ | 56 | 358 | 5 | 87 |
| 代入 $\pm1,\pm2$ 再用 F02 | 1694 | 1948 | 410 | 341 |
| 代入 $\pm17$ | 2015 | 2025 | 1023 | 509 |

$\pm17$ 来自系数界的两倍加一。它在至多 4 次完整补全内覆盖了所有样本，扫描代入点与网络推理的成本都在次数之外。F02 在稀疏题上显著进步，次数外推没有同步改善。[原题上第 6 次命中](evidence/imo1969p1/f02.json)，比 F01 多试 5 次。正式证明与 F01 相同。今后对这类有限补全优先采用整除性筛选。

```powershell
python -m olympiad.factorfit "$r/f02" --augment
python -m olympiad.factorstudy "$r/fact02.json" "$r/f01/best.pt" "$r/f02/best.pt"
python -m olympiad.unbounded "$r/u03" --checkpoint "$r/f02/best.pt"
```

## 模数的幂次合并

[M04](evidence/m04.json)延续 M03 的参数量、训练数据和步数，预先计算每个模数下 $z,z^2,z^3,z^4$ 在所有余数上的取值。若两列相同，先把对应的系数相加，例如模 2 时可把所有正次幂并到一次项。查表没有使用目标方程的解。

[配对结果](evidence/mod4.json)中，首选命中数在普通、平移、多方程组分别为 1,832、1,657、2,004，每组 2,048 题。相对 M03，多命中 50、38、26 题。累计扫描的模数总和从 14,544、19,255、6,607 变为 14,717、18,582、6,463。普通题首选更准，后续代价却略高。[1986 P1](evidence/imo1986p1/m04.json)依次尝试 8、13、16，在第 3 次成功，证明重新核验通过。

```powershell
python -m olympiad.modfit "$r/m04" --features sieve
python -m olympiad.modstudy "$r/mod4.json" "$r/m01/best.pt" "$r/m02/best.pt" "$r/m03/best.pt" "$r/m04/best.pt"
python -m olympiad.nonsquare "$r/n04" --checkpoint "$r/m04/best.pt"
```

## 额外公开开发题 · 1981 P3

[原卷](https://www.imo-official.org/assets/documents/problems/1981/1981_eng.pdf)要求在 $1\le m,n\le1981$ 且 $(n^2-mn-m^2)^2=1$ 时最大化 $m^3+n^3$。结果为 **5,034,507,976**，由 $(987,1597)$ 取得。[正式陈述与完整证明](evidence/imo1981p3/proofs.mm)的 `o31_maximum` 同时证明普遍上界和存在性。将 $p=n^2,q=mn+m^2$ 代入自然数等式 $p^2+q^2=2pq+1^2$，在 PA 中推出两种差的方向。[日志](evidence/imo1981p3/proofs.log)与[指纹](evidence/imo1981p3/proofs.verified.json)覆盖 99 条证明。

[极值求解器](olympiad/maximum.py)的输入为任意二元二次式的 6 个有符号系数、绝对值、两个坐标区间和目标幂次。没有题号、递推参数和答案。人工给出的总体方法是划分整数区域、找全可行点并证明极值。[搜索过程](olympiad/sectors.py)从两个非负的局部坐标 $x,y$ 出发，每次选择以下动作之一。

1. 切出 $x=0$，剩下的区域令 $x=1+u$。
2. 对 $y$ 做同样的事。
3. 分成 $x=y$、$x=y+1+u$ 和 $y=x+1+u$ 三块。

方程两边的差系数同号且常数项严格同号，或新区域已经越过上界时，整块排除。若只剩一个坐标就沿该轴继续切分。未完成的搜索不允许报出最大值。[编译器](olympiad/sectorproof.py)逐一证明子区域的覆盖、等式变换、矛盾和上界。以往大整数乘法曾使 Python 递归栈溢出，现按依赖顺序编译证明图。

[手写策略的搜索树](evidence/imo1981p3/generated.json)共 130 个节点，两种符号各得到 8 组解。逐个排除触及 2,048 节点上限。局部坐标反复作大小比较，相当于在原变量中自动形成越来越大的线性组合。在这个例子里无需事先给出斐波那契递推。

### 从单步模仿到估计后续成本

[随机生成](olympiad/sectordata.py)二次式、变量范围与部分可行点。训练与开发数据在原方程层面排除交换变量、整体倍乘和反号的重复。每组训练使用 60 万个分支状态、20,000 步、每批 1,024。状态含随机经过的中间节点。训练没有使用竞赛题解。各模型以普通开发集首步相对五步前瞻的平均额外代价选检查点。下表只统计完整的解集搜索，未将证书生成时间折入节点数。

| 方案 | 1981 P3 搜索结果 |
|---|---:|
| [T01](evidence/t01.json) 输入系数的符号及对数幅度，模仿[五步前瞻](olympiad/sectorlabels.py) | 超过 160 层深度限制 |
| [T02](evidence/t02.json) 增加候选子区域系数和范围估计 | 345 个节点 |
| [T03](evidence/t03.json) 改用小范围、大范围与无一次项方程混合训练 | 173 个节点 |
| [T04](evidence/t04.json) 在 T03 上加入每种动作的[后续树大小](olympiad/rollout.py)，后续用三步前瞻，截断于 256 个节点 | 145 个节点 |

T03 起训练的无一次项方程排除了三个二次系数绝对值相同的情形。T04 中途权重曾在这道题上用 130 个节点，仍按预设的普通开发集准则选取第 12,000 步。对照使用相同的分支、终止条件和预算。独立的判别式枚举可直接算出答案，用于检查解集，不产生当前 PA 证书。

```powershell
python -m olympiad.maximum "$r/max02" --coeff 0 0 0 -1 -1 1 --lo 1 1 --hi 1981 1981 --level 1 --power 3
python v3.1/verify.py "$r/max02/proofs.mm"
python -m olympiad.sectorfit "$r/t01"
python -m olympiad.sectorfit "$r/t02" --features children
python -m olympiad.sectorfit "$r/t03" --features children --mix
python -m olympiad.sectorfit "$r/t04" --features children --mix --roll 3
python -m olympiad.maximum "$r/max_t04" --coeff 0 0 0 -1 -1 1 --lo 1 1 --hi 1981 1981 --level 1 --power 3 --checkpoint "$r/t04/best.pt"
```

### 用模型实际选定的分支重新构造证明

[T05](evidence/t05.json)把 T04 的后续模拟深度从 3 调为 4。它在 1981 P3 的 32 次自由选择中每次都比较两个坐标，完整树 130 个节点，和恒比较策略一样。[模型选出的整题证明](evidence/neural1981/proofs.mm)含 98 条已验证断言，[搜索记录](evidence/neural1981/generated.json)绑定所用权重的 SHA-256，[官方日志](evidence/neural1981/proofs.log)与[验证指纹](evidence/neural1981/proofs.verified.json)对应此文件。T02 至 T04 也分别重新生成与核验。不同树的[第 2 版](evidence/neural1981/t02.verified.json)、[第 3 版](evidence/neural1981/t03.verified.json)、[第 4 版](evidence/neural1981/t04.verified.json)保留生成记录与核验结果。没有把同一道题重复计分。

[2,048 个开发方程](evidence/tree5.json)上，256 个节点内解完的数量如下。每组 512 题。五步前瞻从每个状态往下看五层，用坐标范围估算没走完的子树。前瞻和网络的计算都不计入树节点。这里比较的是完整解集搜索，已与逐行求判别式的数值结果核对。

| 方法 | 普通 | 大系数 | 大范围 | 无一次项 |
|---|---:|---:|---:|---:|
| 五步前瞻 | 436 | 408 | 377 | 507 |
| T05 | 439 | 416 | 388 | 512 |

开发集上净多解 27 道。逐节点调用 PyTorch 的时间较长。另用[事先约定的新样本](SECTOR-PROTOCOL.md)比较不同预算和推理时间。

```powershell
python -m olympiad.sectorfit "$r/t05" --features children --mix --roll 4
python -m olympiad.maximum "$r/max_t05" --coeff 0 0 0 -1 -1 1 --lo 1 1 --hi 1981 1981 --level 1 --power 3 --checkpoint "$r/t05/best.pt"
python v3.1/verify.py "$r/max_t05/proofs.mm"
python -m olympiad.sectorstudy "$r/tree5.json" "$r/t01/best.pt" "$r/t02/best.pt" "$r/t03/best.pt" "$r/t04/best.pt" "$r/t05/best.pt"
```

## 额外公开开发题 · 1977 P5

[原卷](https://www.imo-official.org/assets/documents/problems/1977/1977_eng.pdf)的未知量是正整数 $a,b$。将 $a^2+b^2$ 除以 $a+b$，商和余数满足 $q^2+r=1977$。[完整证明](evidence/imo1977p5/proofs.mm)的 `o31_quotientPairs` 为双向等价，量化所有 $a,b$，内部保留 $q,r$ 的存在性、除法等式和严格余数界。四个有序解是 $(7,50),(37,50),(50,7),(50,37)$。[日志](evidence/imo1977p5/proofs.log)与[指纹](evidence/imo1977p5/proofs.verified.json)覆盖 79 条证明。

这题使用纯符号方法。[求解器](olympiad/quotient.py)试探最大的可能商 $\lfloor\sqrt{1977}\rfloor$。要确认它是唯一值，必须分别排除更小和更大的情形。把 $r<a+b$ 及商的不等式写成带自然数差值的等式，再由[通用搜索](olympiad/nonnegative.py)从所有等式的倍式中寻找系数非负、常数为正的多项式与若干平方项之和。线性规划只提供候选，整数展开与形式证明各检查一次。

[实际系数](evidence/imo1977p5/generated.json)显示上界分支用二次组合即被排除。下界分支需要三次组合，自动用到了 $(a-b)^2$。两者合起来确定 $q=44,r=41$。此时配方得到 $(a-22)^2+(b-22)^2=1009$。[平方和分类](olympiad/norm.py)证明较小距离从 0 到 22 的全部情形，发现只能是 15 和 28，再从自然数的差恢复原变量并检查每组解。当前实现要求商为偶数、存在正整数解、平方和枚举上限不超过 128。猜商、选择配方和划分步骤由人设计，数值与非负组合由程序计算。

```powershell
python -m olympiad.quotient "$r/q1977b" 1977
python v3.1/verify.py "$r/q1977b/proofs.mm"
```

## 新生成的二次方程 · 预先固定的比较

[方案](SECTOR-PROTOCOL.md)先于新样本生成提交。按[固定脚本](olympiad/sectorhold.py)生成 2,048 题。新方程的本原二次项范围与训练和开发的原方程分离。[完整统计](evidence/hold.json)与[逐题轨迹](evidence/hold.traces.json)保留数据与权重指纹、各预算成功数、运行时间及配对差异。轨迹按四个面板和方法排列，二元组依次为完成树的节点数和耗时纳秒，0 节点表示超出预算。

**主比较。** T05 与五步前瞻在 256 节点内分别完成 1,766 与 1,756 题。模型独有 40，前瞻独有 30，净增 10。配对双侧精确检验 $p=0.282$，没有足够证据确认优势。七步前瞻完成 1,774 题，超过 T05。不能把下表中表现最好的次要配置改报为主比较。

| 方法 | 128 节点 | 256 节点 | 512 节点 | 512 节点且 ≤ 5 ms | ≤ 25 ms | 全部搜索耗时 / 秒 |
|---|---:|---:|---:|---:|---:|---:|
| 恒比较 | 898 | 1083 | 1307 | 1307 | 1307 | 1.20 |
| 根据二次项符号选路 | 971 | 1222 | 1518 | 1517 | 1517 | 1.07 |
| 两步前瞻 | 703 | 1268 | 1505 | 1129 | 1505 | 9.93 |
| 五步前瞻 | 1474 | 1756 | 1887 | 1884 | 1887 | 1.92 |
| 七步前瞻 | 1497 | 1774 | 1925 | 1313 | 1910 | 10.87 |
| T05 | 1427 | 1766 | 1929 | 823 | 1738 | 23.67 |
| [T06](evidence/t06.json) | 1444 | 1783 | 1953 | 857 | 1773 | 21.54 |
| [T07](evidence/t07.json) | 1364 | 1717 | 1908 | 1907 | 1907 | 1.16 |
| [T08](evidence/t08.json) | 1380 | 1718 | 1925 | 1925 | 1925 | 1.07 |

T06 将后续模拟深度增加到 5。T07、T08 分别用 64、128 宽的三层 ReLU 网络和[编译后的单样本推理](olympiad/compact.py)，恢复只读当前系数的简化输入。它们的根节点选择分别与 PyTorch 一致 2,048 次。T08 在 5 ms 和 512 节点的双重约束下比五步前瞻多完成 41 题，放宽到 25 ms 时与七步前瞻相差 15 题，完全取消限时时与七步前瞻相同。支持继续测试小模型在频繁调用时的价值。成绩受硬件、并行负载和执行实现影响。各方法都以 512 节点和 160 层为上限运行一次。这个时间包含完整构树，不含导出、验证与训练，没有把这里的 2,048 题计入正式获证数量。

```powershell
python -m olympiad.sectorfit "$r/t06" --features children --mix --roll 5
python -m olympiad.sectorfit "$r/t07" --features compact --mix --roll 3 --width 64 --layers 3 --dropout 0 --lr 0.0016 --batch 2048
python -m olympiad.sectorfit "$r/t08" --features compact --mix --roll 3 --width 128 --layers 3 --dropout 0 --lr 0.0016 --batch 2048
$env:OPENBLAS_NUM_THREADS = "1"
$env:OMP_NUM_THREADS = "1"
$env:MKL_NUM_THREADS = "1"
python -m olympiad.sectorhold "$r/hold.json" "$r/t05/best.pt" "$r/t06/best.pt" "$r/t07/best.pt" "$r/t08/best.pt"
```
