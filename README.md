# Neural Manifolds Across Species

[![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=flat)](#getting-started)
[![Release](https://img.shields.io/badge/release-v0.1.0-286090?style=flat)](https://github.com/HZNU-DoC-Lab/neural-manifolds-across-species-companion/releases/tag/v0.1.0)
[![Code license](https://img.shields.io/badge/code-MIT-22863a?style=flat)](LICENSE)
[![Data license](https://img.shields.io/badge/data-CC%20BY%204.0-007C83?style=flat)](data/LICENSE.md)
[![Repository size](https://img.shields.io/github/repo-size/HZNU-DoC-Lab/neural-manifolds-across-species-companion?style=flat)](https://github.com/HZNU-DoC-Lab/neural-manifolds-across-species-companion)
[![Stars](https://img.shields.io/github/stars/HZNU-DoC-Lab/neural-manifolds-across-species-companion?style=flat)](https://github.com/HZNU-DoC-Lab/neural-manifolds-across-species-companion/stargazers)
[![Forks](https://img.shields.io/github/forks/HZNU-DoC-Lab/neural-manifolds-across-species-companion?style=flat)](https://github.com/HZNU-DoC-Lab/neural-manifolds-across-species-companion/forks)

[中文](README.zh-CN.md) · [Main findings](#main-findings) · [Getting started](#getting-started) · [Figures and analyses](#figures-and-analyses) · [Reproduction scope](#reproduction-scope) · [Data availability](#data-availability)

**Manuscript** · *Representational similarity dissociates from learning convergence and behavioural readout*

## Overview

A memory network makes more mistakes when its two modules can no longer communicate. Can we still tell what it remembers from the activity in each module? Would a different readout help it answer more questions correctly?

We interrupted communication in both directions. Accuracy fell from **85.47% to 52.03%**, yet a separate decoder could still recover the remembered item from local activity. The gain from aligning activity while keeping the original output weights was uncertain. A separately fitted linear readout brought accuracy back to 70.94%.

The experiment separates the information present in neural activity from the information a system uses to answer a question. Across five studies in humans, macaques, mice and artificial networks, we asked how much similarity in neural representations tells us about learning and behaviour.

## Main findings

**Reading Figure 4** · Figure 4a shows where we cut communication. Compare the network’s own accuracy (b) with a separate decoder’s performance (c). Panel g shows how accuracy changed when we varied the readout while holding the recurrent weights fixed. We measured decoding and behaviour on separate trials in the same networks.

[![Communication, local decoding and behavioural readout in recurrent networks](figures/main/F4.png)](figures/main/F4.png)

**Source data** · [Figure 4c · Local decoding](data/panels/F4c.csv) · [Figure 4g · Behavioural readout](data/panels/F4g.csv) · [Panel index](data/panels/Code/panels.csv) · [All contrasts](data/reference/publication/tables/Table3.csv)

We compared neural responses across species and tested what recurrent networks could still recall when communication between modules was interrupted.

| Question | Comparison | Findings and scope |
| --- | --- | --- |
| What visual structure is shared across species? | For 178 images, we predicted dissimilarities in human EEG responses from image features alone and then added inferior temporal responses from each of two macaques. | Mean error fell by 0.000474 [0.000207, 0.000688] and 0.000754 [0.000447, 0.001068]. Both comparisons used the same ten people. |
| Does a model trained on the same task better predict mouse neural geometry? | For each held-out mouse, we compared action selection with an alternative task chosen on the other 11 mice. Each mouse contributed 59 model comparisons. | Action selection predicted geometry less well in 11 of 12 mice. The mean difference in correlation was −0.324 [−0.432, −0.203]. Other ways of choosing the comparator narrowed the gap. |
| How much of the decoding loss under anaesthesia could lower firing rates explain? | We compared the same mice awake and under isoflurane, then randomly thinned awake spikes to assess the contribution of firing rate. | Baseline firing fell from 5.521 to 1.346 Hz in 17 mice, a paired change of −4.175 Hz [−4.647, −3.749]. In the ten mice with decoding results, thinning reproduced much of the drop in fixed-decoder performance. |
| Do trained networks converge on similar representations? | We compared a temporal convolutional network with reference networks before and after training, reusing the same ten seed numbers across tasks. | In four of five tasks, the network more closely resembled trained references. The change in correlation for action selection was −0.057 [−0.139, 0.028]. |
| Can a different readout restore accuracy after the cut? | Across 20 GRU seeds, we compared orthogonal alignment retaining the original output weights with a separately fitted linear readout. We evaluated 32 probes and checked another 512. | In the primary analysis, alignment gained 4.38 percentage points [−0.94, 10.16], Holm-adjusted *P* = 0.2994. In the secondary analysis, the linear readout raised accuracy to 70.94%, a gain of 18.91 points [12.19, 25.78], adjusted *P* = 0.0035. |

Brackets give marginal 95% intervals. We tested 15 comparisons on development data and reported three descriptively. None of the 18 comparisons has undergone formal independent confirmation.

[Study details and supplementary results](docs/analysis-guide.md)

## Getting started

### Environment and commands

From the repository root, use a clean Python 3.12 environment. Run the archive check and recalculate the public statistics.

~~~bash
python -m pip install -r configs/requirements-upstream.txt
python run.py verify
python run.py statistics
~~~

### Expected output

The commands check the file manifest and report results for 83 panel mappings and 18 comparisons. The upstream step recomputes 19 tables for 17 groups in `outputs/upstream/`. Each run prints its directory under `outputs/`.

### Redraw the manuscript figures

For Python plots, use a separate environment with the figure dependencies. On Windows replace `.venv-fig/bin/python` with `.venv-fig/Scripts/python.exe`.

~~~bash
python -m venv .venv-fig
.venv-fig/bin/python -m pip install -r configs/requirements-figures.txt
python run.py figures --figure-python .venv-fig/bin/python
~~~

Find the 4 main and 7 supplementary figures in `outputs/manuscript/` inside the printed directory.

To run all three steps together, use `python run.py reproduce --figure-python .venv-fig/bin/python`. See the [command guide](docs/runtime.md) for the original workflows.

## Figures and analyses

| Figure | Analysis | Source data | Code |
| --- | --- | --- | --- |
| [Figure 1](figures/main/F1.png) | Visual representations and task matching | [Panel data](docs/figure-inputs.md#figure-1) | [Plot script](src/neural_manifolds/visualization/Code/draw.py) |
| [Figure 2](figures/main/F2.png) | Firing and decoding under anaesthesia | [Panel data](docs/figure-inputs.md#figure-2) | [Plot script](src/neural_manifolds/visualization/Code/draw.py) |
| [Figure 3](figures/main/F3.png) | Representational convergence during training | [Panel data](docs/figure-inputs.md#figure-3) | [Plot script](src/neural_manifolds/visualization/Code/draw.py) |
| [Figure 4](figures/main/F4.png) | Communication and memory readout | [Panel data](docs/figure-inputs.md#figure-4) | [Plot script](src/neural_manifolds/visualization/Code/draw.py) |
| [Figure S1](figures/supplementary/S1.png) | Reliability and cross-species transfer | [Panel data](docs/figure-inputs.md#figure-s1) | [Plot script](src/neural_manifolds/visualization/Code/draw.py) |
| [Figure S2](figures/supplementary/S2.png) | Firing rates and decoding controls | [Panel data](docs/figure-inputs.md#figure-s2) | [Plot script](src/neural_manifolds/visualization/Code/draw.py) |
| [Figure S3](figures/supplementary/S3.png) | Convergence across architectures | [Panel data](docs/figure-inputs.md#figure-s3) | [Plot script](src/neural_manifolds/visualization/Code/draw.py) |
| [Figure S4](figures/supplementary/S4.png) | Behaviour and local decoding after disconnection | [Panel data](docs/figure-inputs.md#figure-s4) | [Plot script](src/neural_manifolds/visualization/Code/draw.py) |
| [Figure S5](figures/supplementary/S5.png) | Readout recovery across probe sets | [Panel data](docs/figure-inputs.md#figure-s5) | [Plot script](src/neural_manifolds/visualization/Code/draw.py) |
| [Figure S6](figures/supplementary/S6.png) | Operating conditions and biological profiles | [Panel data](docs/figure-inputs.md#figure-s6) | [Plot script](src/neural_manifolds/visualization/Code/draw.py) |
| [Figure S7](figures/supplementary/S7.png) | Sensitivity to unit sampling | [Panel data](docs/figure-inputs.md#figure-s7) | [Plot script](src/neural_manifolds/visualization/Code/draw.py) |

## Reproduction scope

| Reproduction task | Included materials | Additional requirements |
| --- | --- | --- |
| L1 · Redraw figures | [Panel tables](data/panels) · [Plotting code](src/neural_manifolds/visualization/render.py) | Python plotting environment |
| L2 · Check statistics | [Upstream estimates](docs/upstream.md) · [Command map](docs/upstream-map.csv) | Rebuild the 19 supported tables from their released inputs. Full recording analyses require the original datasets. |
| L3 · Rerun experiments | [Methods and input requirements](docs/data-availability.md) | Original recordings, stimuli and network checkpoints |

[Detailed methods, results and limitations](docs/analysis-guide.md)

[Commands for 17 analyses](docs/upstream.md) · The visual, responsiveness and sleep comparisons use derived measurements. Original recordings stay with their providers.

## Repository structure

| Path | Contents |
| --- | --- |
| [run.py](run.py) | Command line |
| [configs](configs) | Commands, dependencies and original paths |
| [src/neural_manifolds](src/neural_manifolds) | Research and plotting code |
| [scripts](scripts) | Workflow utilities |
| [data/aggregates](data/aggregates) | Aggregate inputs |
| [data/panels](data/panels) | Figure tables and panel index |
| [data/upstream](data/upstream) | Inputs for group-level estimates |
| [data/reference](data/reference) | Reference results |
| [figures/main](figures/main) | Main figures |
| [figures/supplementary](figures/supplementary) | Supplementary figures |
| [figures/artwork](figures/artwork) | Original artwork |
| [figures/analysis](figures/analysis) | Additional plots |
| [tests](tests) | Software checks |
| [docs](docs) | Methods and reproduction guides |

## Data availability

We provide one CSV for each of four main figures, seven supplementary figures and four supplementary tables. A separate [NeuroTycho download](docs/george.md) contains the 32 channels used in Supplementary Fig. 2e. The code archive excludes raw recordings, image stimuli, participant keys and model checkpoints.

[Download Source Data](https://github.com/HZNU-DoC-Lab/neural-manifolds-across-species-companion/releases/download/v0.1.0/NMAS-Source-Data.zip) · [Data sources and terms](docs/data-availability.md) · [All downloads](DOWNLOADS.md)

## Citation

For the software, cite HZNU-DoC-Lab, [v0.1.0](https://github.com/HZNU-DoC-Lab/neural-manifolds-across-species-companion/releases/tag/v0.1.0), using [CITATION.cff](CITATION.cff). When using the recordings, also cite the [original studies and data releases](docs/data-availability.md).

First release · 2026-12-21 UTC

## License

The authors’ code is available under the [MIT License](LICENSE). Their original aggregate data and figures are available under [CC BY 4.0](data/LICENSE.md). Third-party data, models and other materials retain their original terms.

## Contact

For questions about reproduction, please open an [issue](https://github.com/HZNU-DoC-Lab/neural-manifolds-across-species-companion/issues) with the software version, command, relevant figure or analysis and observed output. Please omit personal data and restricted materials.
