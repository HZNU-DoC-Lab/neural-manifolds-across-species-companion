# Reproduction guide

[English](../README.md) · [中文](../README.zh-CN.md) · [Results](../docs/results-map.md) · [Data](../docs/data-availability.md)

Run [reproduce.py](../reproduce.py) to render the figures. Each row links one example panel.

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
| `python reproduce.py` | Also render and parse the 10 paper figures and 21 additional figures |
| `python analysis.py` | Recalculate selected contrasts and write [reference outputs](../results/) under `outputs/` |
| `python publication/panels.py` | Assemble 79 panel CSVs under `outputs/publication/source/` and the tables under `outputs/publication/tables/` |
| `python publication/draw.py F3 S3` | Draw selected paper figures from the archived panel CSVs. Omit the identifiers to render all in PNG, PDF and SVG under `outputs/paper/` |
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

Numerical replication does not regenerate the journal artwork. The release includes independent figures rendered from the same estimates and panel definitions. The [results map](results-map.md) identifies the inputs and units.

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
