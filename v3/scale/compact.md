# 第十三轮，延长证明和扩大变量的取值范围

[训练和开发记录](compact.json) · [冗余前提](compact_noise.json) · [变量代入对照](instance_prior.json)

## 加入紧凑的长树

从[第十一轮](horizon.md)继续训练。混入[新生成](frontier.md)的 98304 道 13 至 20 层的题。共 431388 题，每轮随机排列一次前提，7 轮共 9555 次梯度更新。模型保留 20033509 个参数，长度回归损失权重 0.12。按监控集交叉熵选择第 3 轮。训练本身用时 1063.6 秒，部分时间与算术模型生成训练标签重叠。

| 开发集，同一 reserve10 | 第十一轮 | 第十三轮 |
| --- | ---: | ---: |
| 乱序 / 1024 | 1015 | 1012 |
| 干扰条件可独立证明 / 1024 | 1016 | 1015 |
| 干扰条件由原条件推出 / 1024 | 1013 | 1017 |
| 组合 5 至 12 层 / 1024 | 1010 | 998 |
| 压力 13 至 20 层 / 512 | 488 | 486 |
| 外推 21 至 28 层 / 512 | 389 | 446 |

外推题的净进步为 57 道。446 份通过核验的证明里，326 份达到至少 21 层，最高为 27 层。307 份比生成器提供的参考树浅，369 份使用了不同程序。训练长度的上限提高到了 20 层，新训练题还使用了与外推题一致的紧凑生成偏好。不能把提升全部归因于更长的证明。

## 对同一条证明作代换

长题的[重叠检查](overlap.md)显示，整棵参考树未出现过，但大部分结论能在训练中找到相同的形式。一个证明应该在变量统一代换后仍然成立。用同样的求解器，固定搜索上限，检查这一点对模型有多难。

[生成程序](instance.py)读出 PA+ 语法，随机选结论中的一个 term 或 wff 变量。根据语法生成一棵相应类型的表达式树，每次替换都使用相同的树。将有关的相异约束传递给所有新变量，重新编号，并排除已经见过的题面。评测至少代入四个符号，剔除结论形状出现在前十三轮训练中的样本，再排除公开规则一步可证、参考树无法重放、深度发生变化或题面超长的样本。全体参考证明都经官方 Metamath 核验。评测保留与原问题的对应关系，训练集不会使用这两组的新结论形状。

从 1024 道组合开发题得到 999 对。比较这 **同一批** 问题的前后成绩，预算均为 24 次展开和 16000 次检查或实例化。

| 策略 | 原题 | 代换后 | 仅原题成功 | 仅代换后成功 |
| --- | ---: | ---: | ---: | ---: |
| 第十一轮 reserve10 | 985 | 789 | 200 | 4 |
| 第十三轮 reserve10 | 974 | 781 | 199 | 6 |

纯符号 order 在代换后为 37/999。新测试从 2048 道预留组合题中产生 2012 对，属于同一来源的压力测试，统计总题数时不应相加。这项实验同时增加了输入长度和表达式复杂度。

## 复现

沿用[紧凑树生成步骤](frontier.md)。

```powershell
python -m v3.scale.train $r compactTree --sets warm composeTrain composeHard contextual composeCompact --online --shuffle-dev --dev extended --major --epochs 7 --keep 2 4 6 --warmup 470 --width 384 --heads 6 --enc 6 --dec 5 --dropout 0.15 --lr 0.00016 --batch 320 --seed 41307 --initial "$r/models/costTree/best.pt" --horizon 0.12
$w = "$r/models/compactTree/best.pt"
$m = @("pivot","pair","reserve10")
python -m v3.scale.predict $r shuffled pm13 --weights $w --methods @m
python -m v3.scale.predict $r composedDev lo13 --weights $w --methods @m --batch 128
python -m v3.scale.predict $r stressDev st13 --weights $w --methods @m --batch 96 --cap 48 32000
python -m v3.scale.predict $r sideDev sd13 --weights $w --methods @m
python -m v3.scale.predict $r noiseDev ns13 --weights $w --methods @m
python -m v3.scale.predict $r frontierDev far13 --weights $w --methods @m --batch 96 --cap 64 48000
python -m v3.scale.certify $r pm13 lo13 st13 sd13 ns13 far13 --metamath $mm
python -m v3.scale.development $r "$r/compact.json" --runs pm13 lo13 st13 far13 --models compactTree
python -m v3.scale.robust $r "$r/compact_noise.json" pm13 ns13 sd13
python -m v3.scale.instance $r instanceDev --metamath $mm
python -m v3.scale.instance $r instanceTest --metamath $mm
python -m v3.scale.predict $r instanceDev ig11 --weights "$r/models/costTree/best.pt" --methods @m --batch 128
python -m v3.scale.predict $r instanceDev ig13 --weights $w --methods @m --batch 128
python -m v3.scale.hand $r instanceDev instanceHand --methods focus support order
python -m v3.scale.certify $r ig11 ig13 instanceHand --metamath $mm
python -m v3.scale.development $r "$r/instance_prior.json" --runs ig11 ig13 instanceHand --models costTree compactTree
```
