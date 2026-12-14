# 无开放前提的 PA+ 算术题

[随机证明树](../scale/README.md)主要检验能否把已知前提组合成结论。这里进一步研究没有已知前提的算术问题。等式可以在子项上改写。对于整除、偶数和平方，求解器还要恢复没有明写在题目中的见证。

## 在 PA 中证明所需的规则

[构造程序](library.py)使用结合律、交换律、左分配律、等式的对称性、传递性和函数同余性，以及三条见证引入定理。乘法交换律为本轮新增。先对 y 归纳，证明 S(x)·y = x·y + y。归纳步用加法结合律与交换律交换最后两个加数的位置。再用此引理、0·x = 0 和 PA 的乘法递推式，对 y 归纳得到 x·y = y·x。最后消去全称量词，使定理可用于任意两个项。推导由程序指定，模型后续负责组合规则。

本机的[核验记录](library.json)包含基础库与 12 条规则的校验值。库从原始 peano-pa-plus.mm 开始，不新增公理。合并生成的 Hilbert 证明后，官方 Metamath 共读入 282 条公理与 112862 条已证断言，完整核验通过。断言数包括中间步骤。每次重放求解结果也要核验整份库。

```powershell
$r = "outputs/scale-repro"
New-Item -ItemType Directory -Force $r
# Windows 主机使用 Ubuntu 子系统，直接在 Linux 上运行可省略 --wsl
wsl.exe -d Ubuntu -- sh -lc 'gcc -O2 -std=gnu11 outputs/tools/metamath/src/*.c -lm -o outputs/scale-repro/mm64'
python -m v3.rewrites.library "$r/ring" --metamath "$r/mm64" --wsl
```

若已有 v3.synthesis.rules 的输出，可追加参数 `--cache outputs/v3-synthesis/algebra` 复用相应证明。程序检查目标、相异约束和前提，并对最终文件重新运行 VERIFY PROOF *。
