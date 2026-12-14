# 从 16 层训练题到 28 层参考证明

[协议](frontier_protocol.json) · [第十一轮与手写搜索](frontier_prior.json) · [第十二轮](joint_cost.json) · [条件干扰](joint_cost_noise.json)

## 先测试较浅训练集得到的模型

[原先的生成器](compose.py)很难直接把树长到 25 层以上。在两个库各自以第 26 层为目标的 150 次试采中，原配置都没有得到合格题目，正式试跑也触发低产率保护。这个试跑没有进入任何训练或评测。把原本每步最多 4 个可合一的候选增加至 10 个，并惩罚暴露太多不同变量、需要太多子目标的生长方式。调整后的同一批试采分别有 6 与 22 个合格分支。新数据的生成模式有变化，差别还包括树的紧凑程度。

每个生成种子和规则库各取 32 个独立样本，一半在 21 至 24 层，另一半在 25 至 28 层。每题有分支，参考程序最多 56 个动作。排除了此前训练题和预留集的题面指纹，所有参考证明经过官方 Metamath 核验。新增开发 512 题，独立测试 1024 题，使用 64 次展开、48000 次检查或实例化的上限。主测试维持原方案不变。

| 开发集 | 21 至 24 层 / 256 | 25 至 28 层 / 256 | 总计 / 512 |
| --- | ---: | ---: | ---: |
| 手写 order | 23 | 17 | 40 |
| 手写 focus | 18 | 13 | 31 |
| 手写 support | 18 | 12 | 30 |
| 第十一轮 pair | 192 | 145 | 337 |
| 第十一轮 reserve10 | 219 | 170 | 389 |
| 第十二轮 reserve10 | 223 | 168 | 391 |

第十一轮的 reserve10 策略及权重摘要在评测之前固定。训练树至多 16 层，已有第 17 到 20 层的开发样本参与过选模。389 份通过核验的结果中，184 份实际达到 21 层，最深 25 层。其余找到的证书更浅，不能把生成器的参考深度解释为最少所需的推理层数。

## 第十二轮联合训练

对[第十一轮](horizon.md)的全部 20033509 个参数进行 6324 次更新，在动作交叉熵上加权重 0.32 的剩余动作回归损失。监控交叉熵最低点为第 4 个周期，训练 6 个周期共 631 秒。初始长度平均绝对误差从 2.01 步降到 1.64 步。固定 reserve10，乱序题仍为 1015/1024，组合题从 1010 降到 1000，压力题从 488 降到 485。最深的开发集只多两道。综合看，没有理由只因为长度预测变准就替换原有模型。

下一轮从第十一轮重新出发。用紧凑生成法新增 98304 道不同训练题，深度 13 至 20 层，共 2895590 个动作，依次排除之前的所有源、两组新评测和派生的公开对照。此后 17 至 20 层只代表新题泛化，21 至 28 层仍在训练深度以外。

## 复现

需先完成[冗余条件](controls.md)和[剩余步数预测](horizon.md)，并保留之前的训练与预留分区。

```powershell
$prior = @("warm","pilot","validation","test","composedDev","composedTest","bulk","composeTrain","stressDev","stressTest","composeMore","composeHard","contextual")
python -m v3.scale.long $r compactV --start 5300000 --count 8 --size 32 --workers 8 --mode frontier --metamath $mm
python -m v3.scale.long $r compactV --assemble frontierDev --previous @prior
python -m v3.scale.long $r compactT --start 6300000 --count 16 --size 32 --workers 8 --mode frontier --metamath $mm
python -m v3.scale.long $r compactT --assemble frontierTest --previous @prior frontierDev
python -m v3.scale.predict $r frontierDev far11 --weights "$r/models/costTree/best.pt" --methods pivot pair reserve7 reserve10 --cap 64 48000 --batch 96
python -m v3.scale.hand $r frontierDev farHand --methods order focus support --cap 64 48000 --workers 8
python -m v3.scale.certify $r far11 farHand --metamath $mm
python -m v3.scale.development $r "$r/frontier_prior.json" --runs far11 farHand --models costTree
python -m v3.scale.train $r jointCost --sets warm composeTrain composeHard contextual --online --shuffle-dev --dev extended --major --epochs 6 --keep 2 4 --warmup 430 --width 384 --heads 6 --enc 6 --dec 5 --dropout 0.15 --lr 0.00013 --batch 320 --seed 41306 --initial "$r/models/costTree/best.pt" --horizon 0.32
$w = "$r/models/jointCost/best.pt"
$m = @("pivot","pair","reserve10")
python -m v3.scale.predict $r shuffled pm12 --weights $w --methods @m
python -m v3.scale.predict $r composedDev lo12 --weights $w --methods @m --batch 128
python -m v3.scale.predict $r stressDev st12 --weights $w --methods @m --batch 96 --cap 48 32000
python -m v3.scale.predict $r sideDev sd12 --weights $w --methods @m
python -m v3.scale.predict $r noiseDev ns12 --weights $w --methods @m
python -m v3.scale.predict $r frontierDev far12 --weights $w --methods @m --batch 96 --cap 64 48000
python -m v3.scale.certify $r pm12 lo12 st12 sd12 ns12 far12 --metamath $mm
python -m v3.scale.development $r "$r/joint_cost.json" --runs pm12 lo12 st12 far12 --models jointCost
python -m v3.scale.robust $r "$r/joint_cost_noise.json" pm12 ns12 sd12
python -m v3.scale.long $r compactA --start 4400000 --count 192 --size 256 --workers 9 --mode compact --metamath $mm
python -m v3.scale.long $r compactA --assemble composeCompact --previous @prior frontierDev frontierTest
```
