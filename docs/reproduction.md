# Reproduction guide

[English](../README.md) · [中文](../README.zh-CN.md) · [Results](../docs/results-map.md) · [Data](../docs/data-availability.md)

## Unit sampling

[Supplementary Figure 7](unit-sampling.md) is rebuilt from derived scores during the statistical replay. Use the authors’ rendering command for the new artwork. The separate set of ten analysis redraws covers F1–4 and S1–6.

## Journal Source Data

Run `python source_data/build.py` in the repository root to write `outputs/NMAS-Source-Data.zip` using only the Python standard library. The [released ZIP](https://github.com/HZNU-DoC-Lab/neural-manifolds-across-species-companion/releases/download/v0.1.0/NMAS-Source-Data.zip) includes one CSV per figure and supplementary table, together with a [guide](../source_data/Guide.txt). Additional anonymous mouse-level inputs are marked `mouse_input`. Filter those rows out when counting plotted estimates.

在仓库根目录运行 `python source_data/build.py` 可生成同一份投稿源数据包。补充表 1 的 D、E 两部分提供公开的队列规模及纳入范围。部分分析仅提供汇总值。

For the eleven original manuscript figures, follow the [separate plotting instructions](../paper_figures/README.md). The statistical replay below uses a different, independently drawn set of figures.

This release starts from numerical summaries of neural recordings and model evaluations. The full replay runs on CPU with no dataset downloads or credentials. It leaves the inputs untouched and replaces only generated files under `outputs/`.

## Environment and entry points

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
| `python reproduce.py --tables-only` | Verify [MANIFEST.csv](../MANIFEST.csv), recompute statistical checks and compare all panel and supplementary CSVs with the archived versions |
| `python reproduce.py` | Also render and parse the 10 analysis redraws and 21 additional figures |
| `python analysis.py` | Recalculate selected contrasts and write [reference outputs](../results/) under `outputs/` |
| `python publication/panels.py` | Assemble 83 panel CSVs under `outputs/publication/source/` and the tables under `outputs/publication/tables/` |
| `python publication/draw.py F3 S3` | Draw selected analysis panels from the archived panel CSVs. Omit the identifiers to render all in PNG, PDF and SVG under `outputs/paper/` |
| `python plots.py` | Render the additional analysis series in PNG and SVG under `outputs/figures/` |
| `python -m unittest discover -s tests` | Check task generation, alignment and multiplicity on artificial inputs. A fourth check runs when PyTorch is installed |

The workflow checks that the listed inputs are present. Do not run with Python optimisation enabled. The replay compares numerical tables to tolerance, verifies graphics format and dimensions, and permits platform-specific font or vector metadata differences.

## What is recalculated

| Entry | Starting point | Verification | Additional inputs for upstream work |
| --- | --- | --- | --- |
| Figures 1 and S1 | Anonymous gain pairs and correlation matrices | Visual means, both exact gain tests, 9/10 and 8/10 counts. Re-select the best alternative for each of 12 mice × 59 anchors × 6 conditions using the other 11 mice. Verify signs, mean and sensitivity comparisons. | Images, EEG and spikes, original trial definitions, folded prediction fits and reference models |
| Figures 2 and S2 | Mouse-level paired rates, fitted effects, simulation confusion counts | Within-animal changes, baseline subtraction, exact baseline sign test and classification fractions. Decoding, sleep, adjusted firing, propagation and human responsiveness intervals are inherited. | Raw simultaneous signals, events, quality masks, state and stimulus timing, nuisance variables and fitted models |
| Figures 3 and S3 | Reference results and 50 causal-network seed rows | Recompute all 20 TCN means, intervals, sign flips and Holm values. Check checkpoint differences, accuracy ties and architecture-pair corrections. Language estimates are inherited. | Exact training and evaluation streams, reference checkpoints, hidden states, language weights and adaptation records |
| Figures 4 and S4–S6 | Model-by-condition summaries, readout trials aggregated by seed and biological contrasts | Verify 72 available readout estimates across two banks and Holm families using archived raw P values. Recompute 12 local versus random contrasts and operating-point tests. Cut intervals and mouse benchmark estimates are inherited. | Networks, adapters, trial banks, population trajectories, biological recordings and fixed trial splits |

The statistical replay checks independently drawn panels. The original plotting workflow uses its own pinned environment and writes to `outputs/manuscript/`. The [results map](results-map.md) identifies the inputs and units.

## Working with the tables

`publication/panels.csv` maps figure letters to source files. A source beginning with `#` resolves under `data/figures/`, one beginning with `@` under `data/checks/`, and other measurement sources under `publication/frozen/`. Design panels contain layout labels. Read `value` in the accompanying `unit`. A subject can denote an anonymous plotting position, a mouse or a seed, depending on the panel. For example, this reproduces the linear readout gain in percentage points.

```python
import pandas as pd
d = pd.read_csv("publication/source/F4g.csv")
x = d.pivot(index="subject", columns="label", values="value")
print((x.Linear - x.Cut).mean())  # 18.90625
```

## Scientific modules

[neural_manifolds](../neural_manifolds/) contains the population record contract, geometry and coordination estimators, calibration, paired inference, original task generators, supervised and policy training routines, the causal network and the modular interruption and readout code. The original resource-management layer is omitted. The language component covers loss accumulation. The causal model class and training specification are supplied separately from the original runner. No training starts in a replay.

PyTorch is needed for neural-network components. Some geometry and inference methods also use SciPy, scikit-learn or ripser. These optional routines have no claim of end-to-end raw-data reproduction here. Use only trusted checkpoints in training routines that restore local optimiser and random-generator state. See [data availability](data-availability.md) before accessing upstream sources.

## File checks

The public checks use the inventory to locate required files. Archived digests describe the original snapshot. They are not compared with the working copy.

## Supplementary Fig. 2e

The [32-channel replay guide](george.md) links to the separate CC0 release asset with 68 original NeuroTycho files. It explains how to reproduce both values from one macaque and why channel selection limits their interpretation.
