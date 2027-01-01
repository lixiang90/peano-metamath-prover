# 怎样读一条机器自己发现的中间知识

下面五个例子选自第一次盲测结束后的结果，便于解释。展示时才查看符号含义。它们没有参与出题、训练、生成算法设计或选库。每个例子给两道题。原求证器使用旧库在 72 个状态内都没有找到证明，扩展库只用到 9 个状态。若只看 9 个状态的预算，单加这一条也成功，撤回这一条就失败。

## 不使用等号的例子

在 PA 的删减输入，主方案中编号 163 的规则可以译成

$$
R,\quad R\Rightarrow(\neg Q\Rightarrow\neg P)\quad\vdash\quad P\Rightarrow Q.
$$

机器的证明只用了三个基础调用。先从两个前提取得 $\neg Q\Rightarrow\neg P$。公理 `ax-3` 给了从这句话到 $P\Rightarrow Q$ 的蕴含，再用一次分离规则。系统保存的是左右两端和一个能够展开的程序。以后只要这些槽能匹配，就可以把三步作为一次调用使用。

在第 79 批的第 5085 号问题里，系统还拿到 $Q\Rightarrow P$，目标是 $P\Leftrightarrow Q$。它在双向等价的证明中调用了这条规则。在第 16 批的第 1039 号问题里，它把 $Q$ 换成了一个等价式，外部几层调用把结果继续嵌进很长的上下文。后一道题的长度很大一部分来自重复结构。这说明了复用，也暴露出人工阅读时该例的数学深度有限。

[证书](evidence/cases/examples/trim-pa/pair.mm)内的 `record.0` 是这条规则。`record.3`、`record.5` 为两次调用，紧跟其后的 `record.4`、`record.6` 是各自完全展开后的证明。[跟踪记录](evidence/cases/examples/trim-pa/case.json)里的 `bindings` 列出每次实际代入的对象。

## 一条由失败需求引出的知识

QL 的第 1879 号条目出自障碍重证，属于更严的新颖池。在这份输入的记号下，三次结合律和两次传递性可得到

$$
((((a\vee b)\vee c)\vee d)\vee e)=a\vee(b\vee(c\vee(d\vee e))).
$$

系统没有把这个等式作为模板。它在探测中遇到需求，重新证明并从证明程序推回可代换的一般陈述。这条知识在新颖组有 15 道严格撤回失解。即使放宽旧库上限到 72，仍留下 6 道。其中 3172 和 4658 来自前后两个半区、不同生成机制，前者带条件，后者无条件。两题的外层根规则和代换实例不同，母题的原证明也没有该连通程序。这个例子说明一次证明中反复出现的结构也能成为其他证明的中间步骤，尚不能证明它在广泛人类数学中有价值。

## 可直接复查的题对

|输入与方案|编号|题号|严格撤回失解|旧库放宽后保留|文件|
|---|---:|---|---:|---:|---|
|删减 PA，主方案|163|1039，5085|4|2|[MM](evidence/cases/examples/trim-pa/pair.mm) · [调用](evidence/cases/examples/trim-pa/case.json)|
|QL，新颖池|1879|3172，4658|15|6|[MM](evidence/cases/examples/ql/pair.mm) · [调用](evidence/cases/examples/ql/case.json)|
|PA，新颖池|1007|3417，6854|3|3|[MM](evidence/cases/examples/pa/pair.mm) · [调用](evidence/cases/examples/pa/case.json)|
|删减 HOL，主方案|4285|514，7456|15|5|[MM](evidence/cases/examples/trim-hol/pair.mm) · [调用](evidence/cases/examples/trim-hol/case.json)|
|ISet，新颖池|327|469，7318|2|2|[MM](evidence/cases/examples/iset/pair.mm) · [调用](evidence/cases/examples/iset/case.json)|

每份 MM 文件包含本次用到的基础库和五到七条可以独立验证的 `$p`。同一份文件中的两道题彼此不引用。旧库中用到的条目也独立从公理证明。查看 `$d` 或 JSON 中的 `disjoint`，以免在有变量约束时错误地概括引理。JSON 的 `base`、`added`、`alone`、`removed`、`long` 依次记录旧库、完整新增、只加该条、撤回该条、旧库长搜索，数组顺序为动作树、状态数、试探次数和终止原因。所有编号从零起。

从仓库根目录重新导出一对。把 `--official` 去掉也能在本机没有官方可执行程序时检查记号栈。

```powershell
python v3.4/run.py case outputs/v34-example ql novel 1879 --grade disparate --depth v3.4/evidence/longer/deep --official
```
