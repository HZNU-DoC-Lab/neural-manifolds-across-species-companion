# Neural Manifolds Across Species

Paper companion for **Representational similarity dissociates from learning convergence and behavioural readout**.

[中文](README.zh-CN.md) · [Statistical Results Report](STATISTICAL_RESULTS_REPORT.md) · [Figures and source data](docs/results-map.md) · [Methods](docs/methods.md) · [Reproduction](docs/reproduction.md) · [Data availability](docs/data-availability.md) · [Downloads](DOWNLOADS.md)

## Research question

When two systems solve the same task, do they represent it in the same way? If a memory can still be decoded, can the system use it to make a choice? We compare neural recordings and artificial networks across five studies.

## Main findings

| Study | Finding | Scope |
| --- | --- | --- |
| 1 · Shared visual structure | Macaque responses reduced human EEG prediction error beyond image features. Mean reductions were 0.000474 [0.000207, 0.000688] and 0.000754 [0.000447, 0.001068]. | Two macaques, 178 images, the same ten people |
| 2 · Matching operations | In 11 of 12 mice the action-selection model predicted neural geometry less well than an alternative selected on the other mice. Mean Δr was −0.324 [−0.432, −0.203]. The difference shrank with other comparator choices. | Twelve mice, 59 model comparisons per mouse |
| 3 · Brain state | Baseline firing fell from 5.521 to 1.346 Hz under isoflurane. The paired difference was −4.175 Hz [−4.647, −3.749]. Thinning awake spikes reproduced much of the loss in fixed-decoder performance. | Seventeen mice for firing, ten for decoding |
| 4 · Learning | In four of five tasks a new temporal convolutional network was closer to trained than initial reference networks. Action selection gave Δρ = −0.057 [−0.139, 0.028]. | Ten seeds per task, reused across operations |
| 5 · Reading out memory | After communication was cut, memory accuracy fell from 85.47% to 52.03%. A new linear readout raised accuracy to 70.94%, a gain of 18.91 percentage points [12.19, 25.78]. The primary orthogonal alignment gain was uncertain. | Twenty GRU seeds, 32 probes and a separate 512-probe check |

Brackets give marginal 95% intervals. The 18 comparisons include 15 development tests and three descriptive analyses. None has completed formal independent confirmation.

[![Communication, local decoding and behavioural readout in recurrent networks](publication/figures/F4.png)](publication/figures/F4.pdf)

**Figure 4.** Panel c shows what a separate decoder could read. Panel g shows what the network could do when its readout changed. [Panel data](publication/panels.csv) · [All contrasts](publication/tables/Table3.csv)

## Quick start

Use Python 3.12 in a fresh environment. Run from the repository root.

```bash
python -m pip install -r requirements.txt
python reproduce.py
```

The command verifies the file manifest, recalculates statistics, checks 79 panels and writes four main figures, six supplementary figures and 21 analysis figures under `outputs/`. Use `python reproduce.py --tables-only` to skip drawing.

## Reproduction scope

The starting point is the released set of derived measurements. You can repeat the comparator selection, seed-level tests and figure assembly offline. Refitting encoders on signals, learning the original networks and repeating interventions require additional inputs. The [reproduction guide](docs/reproduction.md) separates those steps.

## Repository guide

| Directory | Contents |
| --- | --- |
| [publication](publication/) | Paper panels, graphics, supplementary tables and their builders |
| [data](data/) and [results](results/) | Statistical inputs and reference outputs |
| [neural_manifolds](neural_manifolds/) | Population analysis, learning, interventions and readout code |
| [figures/analysis](figures/analysis/) | Additional plots with their own numbering |
| [tests](tests/) | Small software checks |

## Data

See [source access and reuse terms](docs/data-availability.md) and the [file manifest](MANIFEST.csv). The repository contains no raw recordings, image stimuli, participant key or model checkpoints.

## Citation

Cite the [software release](CITATION.cff) and the sources used in your analysis. The paper title identifies the manuscript version covered here.

## License

The project's original software is available under the [MIT License](LICENSE). Figures, numerical results, third-party data and model assets have separate terms.
