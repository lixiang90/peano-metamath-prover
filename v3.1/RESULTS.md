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
