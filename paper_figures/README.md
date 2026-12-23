# Original manuscript figures

[English](../README.md) · [中文](../README.zh-CN.md) · [All 83 panels](Code/panels.csv) · [Results map](../docs/results-map.md) · [Data and reuse](../docs/data-availability.md)

These are the eleven PNGs embedded in the manuscript and supplementary information. The plotting script adds the reverse arrow to the original Figure 4a schematic to show the bidirectional cut. All numerical panels retain their original values. The PNGs match the [reference digests](PNG_SHA256.txt). The [supplementary tables](../publication/tables/) and [accuracy comparator](Code/matched-actions.csv) accompany the panels.

| Figures | Original PNGs |
| --- | --- |
| Main | [1](Main/F1.png) · [2](Main/F2.png) · [3](Main/F3.png) · [4](Main/F4.png) |
| Supplementary | [1](Supplement/S1.png) · [2](Supplement/S2.png) · [3](Supplement/S3.png) · [4](Supplement/S4.png) · [5](Supplement/S5.png) · [6](Supplement/S6.png) · [7](Supplement/S7.png) |

## Rendering

Install Liberation Sans and use Python 3.12 in a new environment separate from the statistical replay. Run from the repository root.

```bash
python -m pip install -r paper_figures/Code/requirements.txt
python paper_figures/render.py
```

The wrapper copies [Code](Code/) to `outputs/manuscript/Code/`, runs [checkpoints.py](Code/checkpoints.py) to regenerate S3f from F3c and F3h, runs [check.py](Code/check.py) and then [draw.py](Code/draw.py). It checks the rendered images against the reference PNGs. Differences due to fonts and rasterisation are reported. The command writes PNG, PDF and SVG files in the Main and Supplement folders under `outputs/manuscript/`. It also produces combined PDFs. Run `python paper_figures/render.py --check-only` for the numerical checks alone.

The four conceptual illustrations are in [Code/concepts](Code/concepts/). The other 75 panels use [plotting tables](Code/source/). S1b–c retain only the anonymous bar positions and the plotted error reductions. The public distribution excludes unused individual-level columns. Source names in the CSVs refer to estimates identified in the [statistical inputs](../publication/tables/Source_keys.csv). S2f uses the rounded baseline and net effects from the adjusted subset. Full precision is available in [the coefficient table](../data/figures/F4.csv).

## 中文说明

以上 4 张主图和 7 张补图对应修订稿。绘图脚本在图 4a 补上反向箭头，表示双向通信同时切断。请在独立的 Python 3.12 环境安装 Liberation Sans 字体，按上面的命令运行。程序会先核对面板数据，再生成 PNG、PDF 和 SVG 并比较原图。图 3h 保留逐种子轨迹，补图 2f 显示调整后的基线与净响应，补图 3f 按早期与终点正确率是否相同标记。统计复核版另见[分析图目录](../publication/figures/)。
