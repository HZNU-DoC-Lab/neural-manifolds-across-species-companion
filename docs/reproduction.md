[Original command paths / 原始命令路径](runtime.md)


[Panel and table commands](replay-map.csv) · [Seed inference, checkpoint selection and replay boundaries](replay.md)

# Reproduction guide

[English](../README.md) · [中文](../README.zh-CN.md) · [Methods](methods.md) · [Figures and analyses](results-map.md) · **Reproduction guide** · [Data sources](data-availability.md) · [Downloads](../DOWNLOADS.md)

Run commands from the repository root in Python 3.12. Use separate environments for the statistical analyses and the manuscript artwork. See [unit sampling](unit-sampling.md) for the sampling checks and [Supplementary Figure 2e](george.md) for the original 32-channel example.

## Unit sampling

[Supplementary Figure 7](unit-sampling.md) is rebuilt from derived scores during the statistical replay. Use the authors’ rendering command for the new artwork. The separate set of ten analysis redraws covers F1–4 and S1–6.

## Rebuild the Source Data archive

From a checkout of the updated branch, use a new output directory. Both commands use only the Python standard library.

```sh
python -B run.py prepare --out outputs/native
python -B outputs/native/source_data/build.py
```

The [builder](../scripts/build_source_data.py) writes `outputs/native/outputs/NMAS-Source-Data.zip`. Compare its members with the [v0.1.0 archive](https://github.com/HZNU-DoC-Lab/neural-manifolds-across-species-companion/releases/download/v0.1.0/NMAS-Source-Data.zip). The archive contains eleven figure CSVs, four supplementary table CSVs, the [guide](Guide.txt) and SHA256SUMS.txt. The updated builder reproduces the guide and checksums as well as the tables. ZIP compression may vary across platforms, so check the extracted files against the released member hashes. Exclude rows labelled `mouse_input` when counting plotted estimates. Sections D and E of Supplementary Table 1 report cohort sizes and inclusion criteria.

在更新后的分支根目录用上面两条命令生成源数据包。请选择尚不存在的输出目录。解压后对照 v0.1.0 发布包内的 SHA256SUMS.txt，逐项检查 11 张图表数据、4 张补表及说明文件。不同平台的压缩结果可能不同。统计图上估计值的数量时，排除标为 `mouse_input` 的小鼠输入行。补充表 1 的 D、E 部分列出队列规模和纳入范围。

For the eleven original manuscript figures, follow the [separate plotting instructions](paper_figures/README.md). The statistical replay below uses a different, independently drawn set of figures.

This release starts from numerical summaries of neural recordings and model evaluations. The full replay runs on CPU with no dataset downloads or credentials. It leaves the inputs untouched and replaces only generated files under [outputs/](../scripts/reproduce.py).

## Environment and commands

Use CPython 3.12. From the repository root create an environment and install the four pinned packages.

```bash
python -m venv .venv
# Linux or macOS
source .venv/bin/activate
# Windows PowerShell users can instead run .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python reproduce.py
```

| Command | What to expect |
| --- | --- |
| `python reproduce.py --tables-only` | Validate the numerical inputs, recompute statistical checks and compare all panel and supplementary CSVs with the archived versions |
| `python reproduce.py` | Also render and parse the 10 analysis redraws and 21 additional figures |
| `python analysis.py` | Recalculate selected contrasts and write [reference outputs](../data/reference) under [outputs/](../scripts/reproduce.py) |
| `python publication/panels.py` | Assemble 83 panel CSVs under [outputs/publication/source/](../src/neural_manifolds/publication/panels.py) and the tables under [outputs/publication/tables/](../src/neural_manifolds/publication/panels.py) |
| `python publication/draw.py F3 S3` | Draw selected analysis panels from the archived panel CSVs. Omit the identifiers to render all in PNG, PDF and SVG under [outputs/paper/](../src/neural_manifolds/publication/draw.py) |
| `python plots.py` | Render the additional analysis series in PNG and SVG under [outputs/figures/](../src/neural_manifolds/visualization/plots.py) |
| `python -m unittest discover -s tests` | Check task generation, alignment and multiplicity on artificial inputs. The optional network check requires PyTorch. The rescue integration test uses the actual seed banks |

The workflow checks numerical input identities as they are read. The original archive inventory is separate from these checks. Do not run with Python optimisation enabled. The replay compares numerical tables to tolerance, verifies graphics format and dimensions, and permits platform-specific font or vector metadata differences.

## Expected output

| Entry | Starting point | Verification | Additional inputs for upstream work |
| --- | --- | --- | --- |
| Figures 1 and S1 | Anonymous gain pairs and correlation matrices | Visual means, both exact gain tests, 9/10 and 8/10 counts. Re-select the best alternative for each of 12 mice × 59 anchors × 6 conditions using the other 11 mice. Verify signs, mean and sensitivity comparisons. | Images, EEG and spikes, original trial definitions, folded prediction fits and reference models |
| Figures 2 and S2 | Mouse-level paired rates, fitted effects, simulation confusion counts | Within-animal changes, baseline subtraction, exact baseline sign test and classification fractions. Decoding, sleep, adjusted firing, propagation and human responsiveness intervals are inherited. | Raw simultaneous signals, events, quality masks, state and stimulus timing, nuisance variables and fitted models |
| Figures 3 and S3 | Reference results and 50 causal-network seed rows | Recompute all 20 TCN means, intervals, sign flips and Holm values. Check checkpoint differences, accuracy ties and architecture-pair corrections. Language estimates are inherited. | Exact training and evaluation streams, reference checkpoints, hidden states, language weights and adaptation records |
| Figures 4 and S4–S6 | Model-by-condition summaries, readout trials aggregated by seed and biological contrasts | Recompute all 72 estimable contrasts from paired scores, including intervals, sign-flip tests and Holm adjustments. Eight gaps remain missing. Recompute 12 local versus random contrasts and operating-point tests. The separate manipulation summaries and mouse benchmark estimates are inherited. | Networks, adapters, trial banks, population trajectories, biological recordings and fixed trial splits |

The statistical replay checks independently drawn panels. The original plotting workflow uses its own pinned environment and writes to [outputs/manuscript/](../src/neural_manifolds/visualization/render.py). The [results map](results-map.md) identifies the inputs and units.

## Working with the tables

[publication/panels.csv](../data/reference/publication/panels.csv) maps figure letters to source files. A source beginning with `#` resolves under [data/figures](../data/aggregates/figures), one beginning with `@` under [data/checks](../data/aggregates/checks), and other measurement sources under [publication/frozen](../data/reference/publication/frozen). Design panels contain layout labels. Read `value` in the accompanying `unit`. A subject can denote an anonymous plotting position, a mouse or a seed, depending on the panel. For example, this reproduces the linear readout gain in percentage points.

```python
import pandas as pd
d = pd.read_csv("publication/source/F4g.csv")
x = d.pivot(index="subject", columns="label", values="value")
print((x.Linear - x.Cut).mean())  # 18.90625
```

## Scientific modules

[neural_manifolds](../src/neural_manifolds) contains the population record contract, geometry and coordination estimators, calibration, paired inference, original task generators, supervised and policy training routines, the causal network and the modular interruption and readout code. The original resource-management layer is omitted. The language component covers loss accumulation. The [TCN replay guide](replay.md) covers the model factory, optional upstream fit and fixed-checkpoint scoring. No training starts in a replay.

PyTorch is needed for neural-network components. Some geometry and inference methods also use SciPy, scikit-learn or ripser. These optional routines have no claim of end-to-end raw-data reproduction here. Use only trusted checkpoints in training routines that restore local optimiser and random-generator state. See [data availability](data-availability.md) before accessing upstream sources.

## File checks

The analysis checks its numerical inputs separately from the archive inventory. To verify the archived SHA-256 values, use the [v0.1.0 source archive](https://github.com/HZNU-DoC-Lab/neural-manifolds-across-species-companion/archive/refs/tags/v0.1.0.zip) and its [manifest](https://github.com/HZNU-DoC-Lab/neural-manifolds-across-species-companion/blob/v0.1.0/MANIFEST.csv).

## Supplementary Figure 2e

The [32-channel replay guide](george.md) links to the separate CC0 release asset with 68 original NeuroTycho files. It explains how to reproduce both values from one macaque and why channel selection limits their interpretation.
