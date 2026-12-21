# Neural Manifolds Across Species

论文 **Representational similarity dissociates from learning convergence and behavioural readout** 的代码与统计结果。

[English](README.md) · [统计报告](STATISTICAL_RESULTS_REPORT.md) · [论文图表与源数据](docs/results-map.md) · [研究方法](docs/methods.md) · [复现说明](docs/reproduction.md) · [数据来源](docs/data-availability.md) · [下载](DOWNLOADS.md)

## 研究问题

两个系统做对同一道题时，内部会用相同的方式组织信息吗？能从神经活动中读出记忆，是否意味着系统能用这段记忆做出正确选择？我们用五项研究对照了生物神经记录与人工神经网络。

## 主要发现

| 研究 | 结果 | 分析范围 |
| --- | --- | --- |
| 1 · 视觉表征 | 考虑图片特征后，加入两只猕猴的神经响应分别使人类脑电预测误差降低 0.000474 [0.000207, 0.000688] 和 0.000754 [0.000447, 0.001068]。 | 两只猕猴、178 张图片、同一批 10 人 |
| 2 · 相同任务 | 12 只鼠中有 11 只，动作选择模型的预测弱于用其他鼠选出的异任务模型。相关系数平均相差 −0.324 [−0.432, −0.203]。换用其他匹配方法后差距缩小。 | 12 只鼠，每只对应 59 组模型比较 |
| 3 · 脑状态 | 异氟烷麻醉期间，基线放电从 5.521 降至 1.346 Hz，配对变化为 −4.175 Hz [−4.647, −3.749]。随机减少清醒时的放电也能重现固定解码器的大部分表现下降。 | 17 只鼠用于放电比较，10 只用于解码 |
| 4 · 学习 | 五项任务中有四项，新时间卷积网络的表征更接近训练后的参考网络。动作选择的相关增量为 −0.057 [−0.139, 0.028]。 | 每项任务 10 个种子，各任务沿用同一组种子编号 |
| 5 · 记忆读取 | 通信中断后，记忆正确率从 85.47% 降至 52.03%。换用线性读取器后升至 70.94%，提高 18.91 个百分点 [12.19, 25.78]。主要检验中，正交对齐的收益仍不确定。 | 20 个 GRU 种子，32 道题，另用 512 道题核验 |

方括号为单项效应的 95% 区间。18 项比较中，15 项完成限定开发检验，3 项有描述性分析，正式独立验证仍为 0 项。

[![通信、局部信息与行为](publication/figures/F4.png)](publication/figures/F4.pdf)

**图 4** 的 c 面板显示独立解码器能读出什么，g 面板显示模型换用不同读取方式后能答对多少题。[面板源表](publication/panels.csv) · [全部对照](publication/tables/Table3.csv)

## 快速复现

建议使用独立的 Python 3.12 环境，在仓库根目录执行。

```bash
python -m pip install -r requirements.txt
python reproduce.py
```

程序校验文件、复算统计量并核对 79 个面板，将 4 张主图、6 张补图和 21 张分析图写入 `outputs/`。只核对统计与表格可执行 `python reproduce.py --tables-only`。

## 复现范围

从已发布的派生测量值开始，可以离线复核对照选择、种子级检验和图表生成。从原始信号拟合编码模型、重新训练网络和重复干预还需另备输入，详见[复现说明](docs/reproduction.md)。

## 仓库结构

| 目录 | 内容 |
| --- | --- |
| [publication](publication/) | 论文面板、图片、补表与生成代码 |
| [data](data/) 和 [results](results/) | 统计输入和预期输出 |
| [neural_manifolds](neural_manifolds/) | 神经群体分析、学习、干预与读取方法 |
| [figures/analysis](figures/analysis/) | 采用独立编号的分析图 |
| [tests](tests/) | 软件检查 |

## 数据

请查看[来源及使用条件](docs/data-availability.md)和[文件清单](MANIFEST.csv)。库中不含原始记录、刺激图片、参与者身份对应表或模型权重。

## 引用

请引用[软件版本](CITATION.cff)和实际使用的数据来源。首页题名对应本版材料所依据的稿件。

## 许可

本项目自有代码采用 [MIT 许可证](LICENSE)。图表、数值结果、第三方数据和模型资产分别遵循相应使用条件。
