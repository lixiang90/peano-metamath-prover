# 有改写长度下界的补充挑战

## 结果

[配对统计](minimum_results.json) · [验证及超限日志](minimum_results_verification.json) · [控制算法的异常处理](recover.py)

| 每题预算 | 下界层 | 模型 | 最强单个手写算法 moving | 差值及其 95% 区间，百分点 | 模型解出且 19 种手写方法均未解出 |
| --- | --- | ---: | ---: | ---: | ---: |
| 64 | 全部 256 | 236 | 80 | +60.94 [54.30, 66.80] | 137 |
| 64 | 14 至 17，128 题 | 121 | 52 | +53.91 [46.09, 61.72] | 58 |
| 64 | 至少 20，128 题 | 115 | 28 | +67.97 [59.38, 76.56] | 79 |
| 128 | 全部 256 | 251 | 142 | +42.58 [37.10, 48.05] | 83 |
| 128 | 14 至 17，128 题 | 127 | 77 | +39.06 [31.25, 46.88] | 33 |
| 128 | 至少 20，128 题 | 124 | 65 | +46.09 [37.50, 53.91] | 50 |

在 64 次预算、下界至少 20 步的题上，模型和 moving 共同解出 27 道，仅模型解出 88 道，仅 moving 解出 1 道，都失败 12 道。模型给出的 115 条路径实际用了 28 至 64 步，中位数 44 步。区间按 32 个种子成组配对自助抽样 10000 次。每个手写方法各享有完整预算，最后一列还有意允许它们合并结果。所有成功都已在官方 Metamath 中验证。

**运行记录。** 仅在 128 次预算下，abstract 的两次局部试探因分配律会把项长度从 91、93 增至 99、97 而触发求解器异常。原求解器和限制保持不变。重跑这一组时仅捕获确认超限的异常，按失败记满预算，保留题号和细节。即使给它两道题全分，也只有 31 题，最高分仍为 142。将超限都当作手写成功，[逐题复核](exhibits.json)后模型独占数仍为 83。重放时可在生成该组预测前执行以下命令，再让原流程逐份验算。若首次运行因该异常停止，输出目录应为空。

```powershell
python -m v3.rewrites.recover "$r/ring" "$a/length_lock.json" minimum_extra_hand2
```

## 取样与锁定

[取样清单](minimum_data.json) · [参考路径的验证](minimum_reference.json) · [求解前锁定的配置](minimum_lock.json) · [下界推导](bounds.md)

在原始算术配置已经锁定后，增加一组独立的难题。额外取样规则先在开发分区检查了产率，未按任何算法的成功或失败选题。这组不改变主测试，不用来选择权重。主模型仍为 selfTree 的 parts，手写对照仍为主测试的 19 个方法，每题分别比较 64 次与 128 次展开。

从随机生成的 26 到 38 个叶子的二叉树开始，叶子从 5 到 16 个字母的随机集合中抽取，每棵树的加号概率在 0.05 到 0.20 之间均匀取值。要求有 4 到 80 个展开单项式，完全展开超过 95 个符号。每次随机走 40 到 64 步，随机确定哪一端作起点。只保留归入独立测试分区的多项式组，再排除原有测试和人工例题的多项式组。

32 个新种子，每个种子分别抽取 4 道下界在 14 到 17 之间的题，4 道下界至少为 20 的题。这里使用[基础下界](bounds.py)，没有枚举第一步。14 到 17 指计算出来的下界所在的区间，实际最短证明仍可能更长。总共 256 道无开放前提的等式，全部参考解已通过官方 Metamath 验证。最高的计算下界为 29 步。这里的“步”仅限这十种单点改写。两档预算的题相同。

```powershell
$a = "$r/ring"
python -m v3.rewrites.minimum $a "$r/sealMinimum.json" "$r/minimum_data.json" --workers 4
python -m v3.rewrites.audit $a minimumTest --reference --metamath "$r/mm64" --wsl --workers 6
python -m v3.scale.trial $a "$a/length_lock.json" --freeze "$r/sealMinimum.json"
python -m v3.scale.trial $a "$a/length_lock.json" --metamath "$r/mm64" --wsl --workers 6
python -m v3.scale.score $a "$a/length_lock.json" "$a/length_results.json"
```

要生成原始面板的下界分布，可另运行 `python -m v3.rewrites.hardness $a dev distantDev flatDev test distantTest flatTest --workers 4 --out "$r/bounds_data.json"`。所有证明搜索程序都不接收这些统计量。
