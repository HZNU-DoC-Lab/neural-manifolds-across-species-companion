# Neural Manifolds Across Species

[![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=flat)](#getting-started)
[![Release](https://img.shields.io/github/v/release/HZNU-DoC-Lab/neural-manifolds-across-species-companion?style=flat)](https://github.com/HZNU-DoC-Lab/neural-manifolds-across-species-companion/releases)
[![License](https://img.shields.io/badge/license-MIT-22863a?style=flat)](LICENSE)
[![Repository size](https://img.shields.io/github/repo-size/HZNU-DoC-Lab/neural-manifolds-across-species-companion?style=flat)](https://github.com/HZNU-DoC-Lab/neural-manifolds-across-species-companion)
[![Stars](https://img.shields.io/github/stars/HZNU-DoC-Lab/neural-manifolds-across-species-companion?style=flat)](https://github.com/HZNU-DoC-Lab/neural-manifolds-across-species-companion/stargazers)
[![Forks](https://img.shields.io/github/forks/HZNU-DoC-Lab/neural-manifolds-across-species-companion?style=flat)](https://github.com/HZNU-DoC-Lab/neural-manifolds-across-species-companion/forks)

[中文](README.zh-CN.md) · [Figures and source data](docs/results-map.md) · [Methods](docs/methods.md) · [Reproduction](docs/reproduction.md) · [Data availability](docs/data-availability.md) · [Downloads](DOWNLOADS.md)

[Download Source Data](https://github.com/HZNU-DoC-Lab/neural-manifolds-across-species-companion/releases/download/v0.1.0/NMAS-Source-Data.zip) · [Build the ZIP](source_data/build.py) · [Column guide](source_data/Guide.txt)

The archive contains one CSV for each of the eleven figures and four supplementary tables. Figure 4a shows that the intervention interrupted communication in both directions.

This repository contains code and supporting materials for the following manuscript.

**Representational similarity dissociates from learning convergence and behavioural readout**

[Neural Manifolds Across Species Research Team, HZNU-DoC-Lab](CITATION.cff)

## Overview

Across five studies, we compared how biological and artificial networks represent stimuli, learn tasks and use stored information. In a recurrent memory task, a new readout recovered part of the accuracy lost when communication was interrupted.

[![Communication, local decoding and behavioural readout in recurrent networks](paper_figures/Main/F4.png)](paper_figures/Main/F4.png)

**Figure 4.** Panel c shows what a separate decoder could read. Panel g shows what the network could do when its readout changed. [Panel data](paper_figures/Code/panels.csv) · [All contrasts](publication/tables/Table3.csv)

## Main findings

| Study | Finding | Scope |
| --- | --- | --- |
| 1 · Shared visual structure | Macaque responses reduced human EEG prediction error beyond image features. Mean reductions were 0.000474 [0.000207, 0.000688] and 0.000754 [0.000447, 0.001068]. | Two macaques, 178 images, the same ten people |
| 2 · Matching operations | In 11 of 12 mice the action-selection model predicted neural geometry less well than an alternative selected on the other mice. Mean Δr was −0.324 [−0.432, −0.203]. The difference shrank with other comparator choices. | Twelve mice, 59 model comparisons per mouse |
| 3 · Brain state | Baseline firing fell from 5.521 to 1.346 Hz under isoflurane. The paired difference was −4.175 Hz [−4.647, −3.749]. Thinning awake spikes reproduced much of the loss in fixed-decoder performance. | Seventeen mice for firing, ten for decoding |
| 4 · Learning | In four of five tasks a new temporal convolutional network was closer to trained than initial reference networks. Action selection gave Δρ = −0.057 [−0.139, 0.028]. | Ten seeds per task, reused across operations |
| 5 · Reading out memory | After communication was cut, memory accuracy fell from 85.47% to 52.03%. A new linear readout raised accuracy to 70.94%, a gain of 18.91 percentage points [12.19, 25.78]. The primary orthogonal alignment gain was uncertain. | Twenty GRU seeds, 32 probes and a separate 512-probe check |

Brackets give marginal 95% intervals. The 18 comparisons include 15 development tests and three descriptive analyses. None has completed formal independent confirmation.

### Does the choice of recorded units matter?

[Supplementary Fig. 7](paper_figures/Supplement/S7.png) compares the original units, all eligible units and 1,000 draws of 12 units per region per mouse. For updating, all draws favoured the best alternative over the same task (three mice). For discrimination, all eight regions in one mouse favoured the best alternative, but only four favoured the mean alternative. For propagation, adding coordination improved prediction in 418 draws. One of eight mice contributed much of the full-sample loss. These post hoc checks quantify sensitivity to unit selection. [Data and statistical replay](docs/unit-sampling.md)

## Getting started

### Environment and commands

Use Python 3.12 in a fresh environment. Run from the repository root.

```bash
python -m pip install -r requirements.txt
python reproduce.py
```

### Expected outputs

The command checks the files, recalculates statistics, checks 83 panels and writes 10 analysis redraws and 21 supporting figures under `outputs/`. Use `python reproduce.py --tables-only` to skip drawing.

### Original manuscript figures

Use a **separate** Python 3.12 environment with Liberation Sans for the authors’ figure scripts. The [figure guide](paper_figures/README.md) links the 600 dpi PNGs and all 83 panel tables.

```bash
python -m pip install -r paper_figures/Code/requirements.txt
python paper_figures/render.py
```

## Figures and analyses

[Manuscript figure code](paper_figures/Code/draw.py) · [Statistical code](analysis.py)

[Analysis guide](docs/results-map.md) · [All 11 original figures and instructions](paper_figures/README.md). Each row links one example panel.

| Figure or analysis | Figure, code or method | Source |
| --- | --- | --- |
| 1 | [F1.png](paper_figures/Main/F1.png) | [F1a.csv](paper_figures/Code/source/F1a.csv) |
| 2 | [F2.png](paper_figures/Main/F2.png) | [F2a.csv](paper_figures/Code/source/F2a.csv) |
| 3 | [F3.png](paper_figures/Main/F3.png) | [F3a.csv](paper_figures/Code/source/F3a.csv) |
| 4 | [F4.png](paper_figures/Main/F4.png) | [F4a.csv](paper_figures/Code/source/F4a.csv) |

## Reproduction scope

The starting point is the released set of derived measurements. You can repeat the comparator selection, seed-level tests and figure assembly offline. Refitting encoders on signals, learning the original networks and repeating interventions require additional inputs. The [reproduction guide](docs/reproduction.md) separates those steps.

## Repository structure

| Directory | Contents |
| --- | --- |
| [paper_figures](paper_figures/) | Original artwork, plotting code and panel CSVs |
| [publication](publication/) | Supplementary tables and independent analysis redraws |
| [data](data/) and [results](results/) | Statistical inputs and reference outputs |
| [neural_manifolds](neural_manifolds/) | Population analysis, learning, interventions and readout code |
| [figures/analysis](figures/analysis/) | Additional plots with their own numbering |
| [tests](tests/) | Small software checks |

## Data availability

See [source access and reuse terms](docs/data-availability.md) and the [file manifest](MANIFEST.csv). The repository contains no raw recordings, image stimuli, participant key or model checkpoints.

## Citation

Cite the [software release](CITATION.cff) and the sources used in your analysis. The paper title identifies the manuscript version covered here.

## License

The project's original software is available under the [MIT License](LICENSE). Figures, numerical results, third-party data and model assets have separate terms.

## Contact

For questions about the code or results, [open an issue](https://github.com/HZNU-DoC-Lab/neural-manifolds-across-species-companion/issues). Include the version and the command you ran.

## Supplementary Fig. 2e

The [32-channel replay guide](docs/george.md) links to the separate CC0 release asset with 68 original NeuroTycho files. It explains how to reproduce both values from one macaque and why channel selection limits their interpretation.
