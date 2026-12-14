# 第十、十一轮，子树信息和两种缩短证明的方法

[训练及常规开发题](teachers.json) · [长题](teachers_distant.json) · [完全展开](teachers_flat.json) · [公开案例](teachers_cases.json) · [手写改写标签](cut_distillation.json)

第九轮在原题上找到更多捷径，但长题的解题率没有跟着提高。第十轮在相同训练集上加入[直接读取左右子树](tree.md)的结构。保留第四轮的起始权重，新加的残差分支初始输出为零。同样 512 个样本一批，20000 次更新，种子 71252。读取子树和增加参数量一起发生，由 2301707 个参数升至 2635211 个。

第十一轮对第六轮的训练集使用手写 stage 构造路径。在 101985 题中，99800 题能由它直接求解，57984 题有更短的直接解。再允许沿原证明和新证明之间的合法动作走捷径，合计缩短 81016 道，占 79.4%。动作总数从 5309683 降至 4346406。和第六轮一样，再混入 walk 及 broadShort，批量 576，更新 20000 次，种子 71251。标签变短，意味着按动作抽样时每道题的权重也会变化。

| 最终检查点 | 训练秒数 | 普通 parts / 1024 | 长题 parts / 512 | 完全展开 first / 512 |
| --- | ---: | ---: | ---: | ---: |
| 第七轮，原始长路径 | 882.53 | 1010 | 492 | 229 |
| 第八轮，两端交替 | 725.72 | 1006 | 493 | 208 |
| 第九轮，旧网络和路径捷径 | 706.22 | 1012 | 488 | 227 |
| 第十轮，第九轮数据加子树输入 | 870.10 | 1017 | 495 | 242 |
| 第十一轮，改写展开式的训练标签 | 867.20 | 1010 | 479 | 288 |

普通题预算 32，长题 64，完全展开 128。以上为同一批开发题的正式核验结果。各次运行有时与其他处理重叠，秒数不用于比较吞吐量。第十轮较第九轮三项分别多 5、7、15 题。第十一轮在完全展开上比第六轮的 first 少 9 题，依然没有超过手写代数构造算法。缩短路径本身不能保证学生学得更好。按[既定规则](../scale/selection.md)对开发集选型，另作[随机种子复跑](../scale/replication.md)。

## 复现

沿用[第九轮的长题数据](self.md)、[第六轮的完全展开训练集](tree.md)，模型的 last 指更新 20000 次以后的权重。

```powershell
$a = "$r/ring"
python -m v3.rewrites.teach_cut $a dense cutDense --method stage --budget 128 --workers 8
python -m v3.rewrites.pack $a cutDense cutDense --workers 7
python -m v3.rewrites.train $a distSelf selfTree --extra broadShort walk --initial "$a/models/broadB/last.pt" --mix --keep 5000 10000 15000 --updates 20000 --warmup 760 --batch 512 --lr 0.00035 --seed 71252 --children
python -m v3.rewrites.train $a cutDense cutTree --extra broadShort walk --initial "$a/models/broadB/last.pt" --mix --keep 4000 8000 12000 16000 --updates 20000 --warmup 750 --batch 576 --lr 0.00034 --seed 71251 --children
```

求解和证书命令见[第七、八轮](paired.md)，将两个模型名换为 selfTree 和 cutTree，轮号换为 10 和 11。统一使用选择脚本时建议保留相同的运行名前缀。
