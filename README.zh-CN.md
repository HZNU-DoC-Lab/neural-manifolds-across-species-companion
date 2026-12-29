# Neural Manifolds Across Species｜跨物种神经流形

[![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=flat)](#快速上手)
[![Release](https://img.shields.io/badge/release-v0.1.0-286090?style=flat)](https://github.com/HZNU-DoC-Lab/neural-manifolds-across-species-companion/releases/tag/v0.1.0)
[![Code license](https://img.shields.io/badge/code-MIT-22863a?style=flat)](LICENSE)
[![Data license](https://img.shields.io/badge/data-CC%20BY%204.0-007C83?style=flat)](data/LICENSE.md)
[![Repository size](https://img.shields.io/github/repo-size/HZNU-DoC-Lab/neural-manifolds-across-species-companion?style=flat)](https://github.com/HZNU-DoC-Lab/neural-manifolds-across-species-companion)
[![Stars](https://img.shields.io/github/stars/HZNU-DoC-Lab/neural-manifolds-across-species-companion?style=flat)](https://github.com/HZNU-DoC-Lab/neural-manifolds-across-species-companion/stargazers)
[![Forks](https://img.shields.io/github/forks/HZNU-DoC-Lab/neural-manifolds-across-species-companion?style=flat)](https://github.com/HZNU-DoC-Lab/neural-manifolds-across-species-companion/forks)

[English](README.md) · [主要发现](#主要发现) · [快速上手](#快速上手) · [图表与分析](#图表与分析) · [复现范围](#复现范围) · [数据获取](#数据获取)

**论文** · *Representational similarity dissociates from learning convergence and behavioural readout*

## 研究概述

一个记忆网络有两个相互通信的模块。切断通信后，网络答错了更多题。我们还能从各模块的活动中读出它记住的内容吗？换一种读取方式，网络能答对更多题吗？

我们切断了两个模块之间的双向通信。网络的正确率从 **85.47% 降至 52.03%**，独立解码器仍能从局部活动中读出记忆内容。保留原输出权重并对齐内部活动后，正确率的变化仍不确定。另行拟合线性读取器后，正确率回升至 70.94%。

这项实验区分了两个问题。神经活动中保留了哪些信息？系统实际用到了哪些信息？围绕这一差别，我们在五项研究中检验了表征相似性与学习、行为之间的关系，比较对象包括人、猕猴、小鼠和人工网络。

## 主要发现

**怎样读图 4** · 图 4a 显示切断通信的位置。先比较网络自身的正确率（b）和独立解码器的表现（c），再看固定循环权重、改变读取方式后，网络的正确率如何变化（g）。解码与行为测量使用同一批网络的不同试次。

[![通信、局部信息与行为](figures/main/F4.png)](figures/main/F4.png)

**源数据** · [图 4c · 局部解码](data/panels/F4c.csv) · [图 4g · 行为读出](data/panels/F4g.csv) · [面板索引](data/panels/Code/panels.csv) · [全部对照](data/reference/publication/tables/Table3.csv)

我们比较了不同物种的神经反应，并在中断模块间通信后检验循环网络还能回忆哪些信息。

| 研究问题 | 比较方法 | 主要发现与适用范围 |
| --- | --- | --- |
| 跨物种的视觉表征有多少共同点？ | 对 178 张图片，先用图像特征预测人类脑电反应间的差异，再分别加入两只猕猴的颞下皮层反应。 | 预测误差分别降低 0.000474 [0.000207, 0.000688] 和 0.000754 [0.000447, 0.001068]。两次比较使用同一批 10 人。 |
| 做同一任务的模型更接近小鼠吗？ | 比较动作选择模型和异任务模型对小鼠神经表征结构的预测。每次用另外 11 只鼠选出对照，在留出的鼠上比较 59 组模型。 | 12 只鼠中有 11 只，动作选择模型预测得更差。相关系数平均相差 −0.324 [−0.432, −0.203]。换用其他对照选法后差距缩小。 |
| 麻醉时放电减少能解释多少解码性能的下降？ | 比较同一只鼠清醒和异氟烷麻醉时的神经活动，再随机减少清醒时的放电，检验放电率的影响。 | 17 只鼠的基线放电率从 5.521 降至 1.346 Hz，配对差为 −4.175 Hz [−4.647, −3.749]。在有解码结果的 10 只鼠中，减少放电就重现了固定解码器的大部分表现下降。 |
| 训练后的网络会形成相似表征吗？ | 将一个时间卷积网络的表征分别与参考网络训练前、训练后的表征比较。每项任务采用相同的 10 个种子编号。 | 五项任务中有四项更接近训练后的参考网络。动作选择任务的相关增量为 −0.057 [−0.139, 0.028]。 |
| 通信中断后，换一种读法能改善作答吗？ | 在 20 个 GRU 种子上，比较保留原输出权重的正交对齐与另行拟合的线性读取器。用 32 道题评价，另用 512 道题核验。 | 主要分析中，正交对齐提高 4.38 个百分点 [−0.94, 10.16]，Holm 校正后 *P* = 0.2994。次要分析中，改用线性读取器后正确率升至 70.94%，提高 18.91 个百分点 [12.19, 25.78]，校正后 *P* = 0.0035。 |

方括号内为各项估计的 95% 区间。18 项比较中，15 项在开发数据上检验，3 项仅作描述。尚无一项完成正式独立验证。

[研究细节与补充结果](docs/analysis-guide.zh-CN.md)

## 快速上手

### 环境与命令

在仓库根目录使用独立的 Python 3.12 环境，先检查发布包，再复算公开统计。

~~~bash
python -m pip install -r configs/requirements-upstream.txt
python run.py verify
python run.py statistics
~~~

### 预期输出

命令核对文件清单并报告 83 个面板映射和 18 项比较，并将 17 组分析的 19 张复算表写入运行目录下的 `outputs/upstream/`。每次运行都会打印在 `outputs/` 下创建的独立目录。

### 重绘论文图表

Python 绘图使用独立环境。Windows 用户请将下方的 `.venv-fig/bin/python` 替换为 `.venv-fig/Scripts/python.exe`。

~~~bash
python -m venv .venv-fig
.venv-fig/bin/python -m pip install -r configs/requirements-figures.txt
python run.py figures --figure-python .venv-fig/bin/python
~~~

在打印出的目录内打开 `outputs/manuscript/`，可查看 4 幅主图和 7 幅补图。

如需一次运行以上三步，请使用 `python run.py reproduce --figure-python .venv-fig/bin/python`。原始流程见[命令指南](docs/runtime.md)。

## 图表与分析

| 图号 | 分析 | 源数据 | 代码 |
| --- | --- | --- | --- |
| [图 1](figures/main/F1.png) | 视觉表征与任务匹配 | [面板数据](docs/figure-inputs.zh-CN.md#图-1) | [绘图脚本](src/neural_manifolds/visualization/Code/draw.py) |
| [图 2](figures/main/F2.png) | 麻醉下的放电与解码 | [面板数据](docs/figure-inputs.zh-CN.md#图-2) | [绘图脚本](src/neural_manifolds/visualization/Code/draw.py) |
| [图 3](figures/main/F3.png) | 训练过程中的表征趋同 | [面板数据](docs/figure-inputs.zh-CN.md#图-3) | [绘图脚本](src/neural_manifolds/visualization/Code/draw.py) |
| [图 4](figures/main/F4.png) | 模块通信与记忆读出 | [面板数据](docs/figure-inputs.zh-CN.md#图-4) | [绘图脚本](src/neural_manifolds/visualization/Code/draw.py) |
| [图 S1](figures/supplementary/S1.png) | 可靠性与跨物种迁移 | [面板数据](docs/figure-inputs.zh-CN.md#图-s1) | [绘图脚本](src/neural_manifolds/visualization/Code/draw.py) |
| [图 S2](figures/supplementary/S2.png) | 放电率与解码对照 | [面板数据](docs/figure-inputs.zh-CN.md#图-s2) | [绘图脚本](src/neural_manifolds/visualization/Code/draw.py) |
| [图 S3](figures/supplementary/S3.png) | 跨架构趋同 | [面板数据](docs/figure-inputs.zh-CN.md#图-s3) | [绘图脚本](src/neural_manifolds/visualization/Code/draw.py) |
| [图 S4](figures/supplementary/S4.png) | 通信中断后的行为与局部解码 | [面板数据](docs/figure-inputs.zh-CN.md#图-s4) | [绘图脚本](src/neural_manifolds/visualization/Code/draw.py) |
| [图 S5](figures/supplementary/S5.png) | 不同探测题组下的读出恢复 | [面板数据](docs/figure-inputs.zh-CN.md#图-s5) | [绘图脚本](src/neural_manifolds/visualization/Code/draw.py) |
| [图 S6](figures/supplementary/S6.png) | 运行条件与生物特征 | [面板数据](docs/figure-inputs.zh-CN.md#图-s6) | [绘图脚本](src/neural_manifolds/visualization/Code/draw.py) |
| [图 S7](figures/supplementary/S7.png) | 神经单元抽样敏感性 | [面板数据](docs/figure-inputs.zh-CN.md#图-s7) | [绘图脚本](src/neural_manifolds/visualization/Code/draw.py) |

## 复现范围

| 复现任务 | 已提供材料 | 额外条件 |
| --- | --- | --- |
| L1 · 重绘图表 | [面板表](data/panels) · [绘图代码](src/neural_manifolds/visualization/render.py) | Python 绘图环境 |
| L2 · 核对统计 | [从中间测量复算](docs/upstream.md) · [逐项命令](docs/upstream-map.csv) | 用公开输入重建有独立回执的 19 张表。完整记录分析需要原数据。 |
| L3 · 重跑实验 | [方法与输入要求](docs/data-availability.md) | 原始记录、刺激材料和网络检查点 |

[详细方法、结果与局限](docs/analysis-guide.zh-CN.md)

[17 组分析的复算命令](docs/upstream.md) · 人猴视觉、人类麻醉反应和人类睡眠均提供衍生测量表。原始记录请从各数据源获取。

## 仓库结构

| 路径 | 内容 |
| --- | --- |
| [run.py](run.py) | 运行入口 |
| [configs](configs) | 命令、依赖与原始路径 |
| [src/neural_manifolds](src/neural_manifolds) | 科研与绘图代码 |
| [scripts](scripts) | 流程工具 |
| [data/aggregates](data/aggregates) | 汇总输入 |
| [data/panels](data/panels) | 图源表与面板索引 |
| [data/upstream](data/upstream) | 分组复算输入 |
| [data/reference](data/reference) | 参考结果 |
| [figures/main](figures/main) | 主图 |
| [figures/supplementary](figures/supplementary) | 补图 |
| [figures/artwork](figures/artwork) | 原始示意图 |
| [figures/analysis](figures/analysis) | 其他分析图 |
| [tests](tests) | 软件检查 |
| [docs](docs) | 方法与复现说明 |

## 数据获取

我们为 4 张主图、7 张补图和 4 张补表各提供一份 CSV。补图 2e 使用的 32 个通道可从 [NeuroTycho 数据子集](docs/george.md)单独下载。代码包不含原始记录、刺激图片、参与者身份对照表或模型检查点。

[下载源数据](https://github.com/HZNU-DoC-Lab/neural-manifolds-across-species-companion/releases/download/v0.1.0/NMAS-Source-Data.zip) · [数据来源与条款](docs/data-availability.md) · [全部下载](DOWNLOADS.md)

## 引用

引用软件时，请按 [CITATION.cff](CITATION.cff) 引用 HZNU-DoC-Lab 发布的 [v0.1.0](https://github.com/HZNU-DoC-Lab/neural-manifolds-across-species-companion/releases/tag/v0.1.0)。使用神经记录时，请同时引用[原始研究及对应数据版本](docs/data-availability.md)。

首次发布 · 2026-12-21 UTC

## 许可

作者编写的代码采用 [MIT 许可](LICENSE)。作者原创的汇总数据和图表采用 [CC BY 4.0 许可](data/LICENSE.md)。第三方数据、模型及其他材料沿用各自的许可条款。

## 联系与反馈

如有复现问题，请在 [Issue](https://github.com/HZNU-DoC-Lab/neural-manifolds-across-species-companion/issues) 中注明软件版本、运行命令、相关图号或分析及实际输出。请勿附上个人数据或受限材料。
