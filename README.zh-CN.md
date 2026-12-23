# Neural Manifolds Across Species｜跨物种神经流形

[![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=flat)](#快速上手)
[![Release](https://img.shields.io/github/v/release/HZNU-DoC-Lab/neural-manifolds-across-species-companion?style=flat)](https://github.com/HZNU-DoC-Lab/neural-manifolds-across-species-companion/releases)
[![License](https://img.shields.io/badge/license-MIT-22863a?style=flat)](LICENSE)
[![Repository size](https://img.shields.io/github/repo-size/HZNU-DoC-Lab/neural-manifolds-across-species-companion?style=flat)](https://github.com/HZNU-DoC-Lab/neural-manifolds-across-species-companion)
[![Stars](https://img.shields.io/github/stars/HZNU-DoC-Lab/neural-manifolds-across-species-companion?style=flat)](https://github.com/HZNU-DoC-Lab/neural-manifolds-across-species-companion/stargazers)
[![Forks](https://img.shields.io/github/forks/HZNU-DoC-Lab/neural-manifolds-across-species-companion?style=flat)](https://github.com/HZNU-DoC-Lab/neural-manifolds-across-species-companion/forks)

[English](README.md) · [论文图表与源数据](docs/results-map.md) · [研究方法](docs/methods.md) · [复现说明](docs/reproduction.md) · [数据来源](docs/data-availability.md) · [下载](DOWNLOADS.md)

[下载投稿源数据](https://github.com/HZNU-DoC-Lab/neural-manifolds-across-species-companion/releases/download/v0.1.0/NMAS-Source-Data.zip) · [生成 ZIP](source_data/build.py) · [字段说明](source_data/Guide.txt)

4 张主图、7 张补图和 4 张补表各有一份 CSV。图 4a 的双向箭头表示干预同时切断两个方向的通信。

本仓库提供以下文稿的配套代码和材料。

**Representational similarity dissociates from learning convergence and behavioural readout**

[Neural Manifolds Across Species Research Team, HZNU-DoC-Lab](CITATION.cff)

## 研究概述

我们通过五项研究比较生物与人工神经网络如何表征刺激、学习任务和使用记忆。在循环网络的记忆任务中，通信中断后更换读取器，可以恢复部分损失的正确率。

[![通信、局部信息与行为](paper_figures/Main/F4.png)](paper_figures/Main/F4.png)

**图 4** 的 c 面板显示独立解码器能读出什么，g 面板显示模型换用不同读取方式后能答对多少题。[面板源表](paper_figures/Code/panels.csv) · [全部对照](publication/tables/Table3.csv)

## 主要发现

| 研究 | 结果 | 分析范围 |
| --- | --- | --- |
| 1 · 视觉表征 | 考虑图片特征后，加入两只猕猴的神经响应分别使人类脑电预测误差降低 0.000474 [0.000207, 0.000688] 和 0.000754 [0.000447, 0.001068]。 | 两只猕猴、178 张图片、同一批 10 人 |
| 2 · 相同任务 | 12 只鼠中有 11 只，动作选择模型的预测弱于用其他鼠选出的异任务模型。相关系数平均相差 −0.324 [−0.432, −0.203]。换用其他匹配方法后差距缩小。 | 12 只鼠，每只对应 59 组模型比较 |
| 3 · 脑状态 | 异氟烷麻醉期间，基线放电从 5.521 降至 1.346 Hz，配对变化为 −4.175 Hz [−4.647, −3.749]。随机减少清醒时的放电也能重现固定解码器的大部分表现下降。 | 17 只鼠用于放电比较，10 只用于解码 |
| 4 · 学习 | 五项任务中有四项，新时间卷积网络的表征更接近训练后的参考网络。动作选择的相关增量为 −0.057 [−0.139, 0.028]。 | 每项任务 10 个种子，各任务沿用同一组种子编号 |
| 5 · 记忆读取 | 通信中断后，记忆正确率从 85.47% 降至 52.03%。换用线性读取器后升至 70.94%，提高 18.91 个百分点 [12.19, 25.78]。主要检验中，正交对齐的收益仍不确定。 | 20 个 GRU 种子，32 道题，另用 512 道题核验 |

方括号为单项效应的 95% 区间。18 项比较中，15 项完成限定开发检验，3 项有描述性分析，正式独立验证仍为 0 项。

### 选择哪些神经单元会影响结论吗？

[补图 7](paper_figures/Supplement/S7.png)比较原样本、全部合格单元和每只鼠每个脑区随机抽取 12 个单元的结果。规则更新中，3 只鼠的平均差在 1,000 次抽样中都偏向最佳异任务模型。辨别中，同一只鼠的 8 个脑区都偏向最佳异任务模型，改用异任务平均值后只有 4 个脑区仍如此。刺激传播中，加入协调信息后有 418 次预测改善，8 只鼠中有 1 只对全量均值影响很大。抽样用于事后检验单元选择的影响，独立动物数保持不变。[源表与统计复算](docs/unit-sampling.md)

## 快速上手

### 环境与命令

建议使用独立的 Python 3.12 环境，在仓库根目录执行。

```bash
python -m pip install -r requirements.txt
python reproduce.py
```

### 预期输出

程序校验文件、复算统计量并核对 83 个面板，将 10 张统计复核图和 21 张分析图写入 `outputs/`。只核对统计与表格可执行 `python reproduce.py --tables-only`。

### 论文原图

请为原绘图脚本使用**另一个** Python 3.12 环境并安装 Liberation Sans 字体。[绘图说明](paper_figures/README.md)提供 600 dpi 论文原图和 83 个面板的源表。

```bash
python -m pip install -r paper_figures/Code/requirements.txt
python paper_figures/render.py
```

## 图表与分析

[论文绘图代码](paper_figures/Code/draw.py) · [统计代码](analysis.py)

[分析指南](docs/results-map.md) · [11 张论文原图与绘图说明](paper_figures/README.md)。每行列出一个示例面板。

| 图号或分析 | 图件、代码或方法 | 来源 |
| --- | --- | --- |
| 1 | [F1.png](paper_figures/Main/F1.png) | [F1a.csv](paper_figures/Code/source/F1a.csv) |
| 2 | [F2.png](paper_figures/Main/F2.png) | [F2a.csv](paper_figures/Code/source/F2a.csv) |
| 3 | [F3.png](paper_figures/Main/F3.png) | [F3a.csv](paper_figures/Code/source/F3a.csv) |
| 4 | [F4.png](paper_figures/Main/F4.png) | [F4a.csv](paper_figures/Code/source/F4a.csv) |

## 复现范围

从已发布的派生测量值开始，可以离线复核对照选择、种子级检验和图表生成。从原始信号拟合编码模型、重新训练网络和重复干预还需另备输入，详见[复现说明](docs/reproduction.md)。

## 仓库结构

| 目录 | 内容 |
| --- | --- |
| [paper_figures](paper_figures/) | 论文原图、绘图代码与面板 CSV |
| [publication](publication/) | 补表、独立统计复核图与生成代码 |
| [data](data/) 和 [results](results/) | 统计输入和预期输出 |
| [neural_manifolds](neural_manifolds/) | 神经群体分析、学习、干预与读取方法 |
| [figures/analysis](figures/analysis/) | 采用独立编号的分析图 |
| [tests](tests/) | 软件检查 |

## 数据获取

请查看[来源及使用条件](docs/data-availability.md)和[文件清单](MANIFEST.csv)。库中不含原始记录、刺激图片、参与者身份对应表或模型权重。

## 引用

请引用[软件版本](CITATION.cff)和实际使用的数据来源。首页题名对应本版材料所依据的稿件。

## 许可

本项目自有代码采用 [MIT 许可证](LICENSE)。图表、数值结果、第三方数据和模型资产分别遵循相应使用条件。

## 联系与反馈

如有代码或复现问题，请在 [Issues](https://github.com/HZNU-DoC-Lab/neural-manifolds-across-species-companion/issues) 中附上所用版本和运行命令。

## 补图 2e

[复算说明](docs/george.md)提供 68 份原始 MAT 文件的下载入口和复算命令。NeuroTycho 以 CC0 发布原数据。两个点来自同一只猕猴，均使用按文件名排序取得的前 32 导。其余 96 导未能重新取得，换一组电极或使用全部 128 导时结果是否一致仍不清楚。
