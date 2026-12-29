# Study details and original commands

[Home](../README.md) · [Runtime paths](runtime.md)

Run the original commands below in the directory created by `python run.py prepare --out outputs/native`. The links open the corresponding files in this release.

## Main findings

**Reading Figure 4** · Figure 4a shows where we cut communication. Compare the network’s own accuracy (b) with a separate decoder’s performance (c). Panel g shows how accuracy changed when we varied the readout while holding the recurrent weights fixed. We measured decoding and behaviour on separate trials in the same networks.

[![Communication, local decoding and behavioural readout in recurrent networks](../figures/main/F4.png)](../figures/main/F4.png)

**Source data** · [Figure 4c · Local decoding](../data/panels/F4c.csv) · [Figure 4g · Behavioural readout](../data/panels/F4g.csv) · [Panel index](../data/panels/Code/panels.csv) · [All contrasts](../data/reference/publication/tables/Table3.csv)

| Question | Comparison | Findings and scope |
| --- | --- | --- |
| What visual structure is shared across species? | For 178 images, we predicted dissimilarities in human EEG responses from image features alone and then added inferior temporal responses from each of two macaques. | Mean error fell by 0.000474 [0.000207, 0.000688] and 0.000754 [0.000447, 0.001068]. Both comparisons used the same ten people. |
| Does a model trained on the same task better predict mouse neural geometry? | For each held-out mouse, we compared action selection with an alternative task chosen on the other 11 mice. Each mouse contributed 59 model comparisons. | Action selection predicted geometry less well in 11 of 12 mice. The mean difference in correlation was −0.324 [−0.432, −0.203]. Other ways of choosing the comparator narrowed the gap. |
| How much of the decoding loss under anaesthesia could lower firing rates explain? | We compared the same mice awake and under isoflurane, then randomly thinned awake spikes to assess the contribution of firing rate. | Baseline firing fell from 5.521 to 1.346 Hz in 17 mice, a paired change of −4.175 Hz [−4.647, −3.749]. In the ten mice with decoding results, thinning reproduced much of the drop in fixed-decoder performance. |
| Do trained networks converge on similar representations? | We compared a temporal convolutional network with reference networks before and after training, reusing the same ten seed numbers across tasks. | In four of five tasks, the network more closely resembled trained references. The change in correlation for action selection was −0.057 [−0.139, 0.028]. |
| Can a different readout restore accuracy after the cut? | Across 20 GRU seeds, we compared orthogonal alignment retaining the original output weights with a separately fitted linear readout. We evaluated 32 probes and checked another 512. | In the primary analysis, alignment gained 4.38 percentage points [−0.94, 10.16], Holm-adjusted *P* = 0.2994. In the secondary analysis, the linear readout raised accuracy to 70.94%, a gain of 18.91 points [12.19, 25.78], adjusted *P* = 0.0035. |

Brackets give marginal 95% intervals. We tested 15 comparisons on development data and reported three descriptively. None of the 18 comparisons has undergone formal independent confirmation.

## Getting started

### Environment and commands

Run the following commands from the repository root in a fresh Python 3.12 environment.

```bash
python -m pip install -r requirements.txt
python reproduce.py
```

### Expected output

The command checks the files, recalculates statistics, checks 83 panels and writes 10 analysis redraws and 21 supporting figures under [outputs/](../scripts/reproduce.py). Use `python reproduce.py --tables-only` to skip drawing.

### Redraw the manuscript figures

Use a **separate** Python 3.12 environment with Liberation Sans for the authors’ figure scripts. The [figure guide](paper_figures/README.md) links the 600 dpi PNGs and all 83 panel tables.

```bash
python -m pip install -r paper_figures/Code/requirements.txt
python paper_figures/render.py
```

## Figures and analyses

[Manuscript figure code](../src/neural_manifolds/visualization/Code/draw.py) · [Statistical code](../src/neural_manifolds/analysis/analysis.py)

| Figure | Comparison | Findings and sources |
| --- | --- | --- |
| [Figure 1](../figures/main/F1.png) | We compared visual representations and tested whether matching the task improved predictions in mice. | Macaque responses improved EEG predictions in humans. Models trained on other tasks often predicted mouse action-selection geometry better. [Schematic description](../data/panels/F1a.csv) |
| [Figure 2](../figures/main/F2.png) | We compared firing and decoding in awake and anaesthetised mice. | Thinning awake spikes reproduced much of the decline in fixed-decoder performance. [Schematic description](../data/panels/F2a.csv) |
| [Figure 3](../figures/main/F3.png) | We compared a new network with reference networks before and after training. | The new network more closely resembled trained references in four of five tasks. [Schematic description](../data/panels/F3a.csv) |
| [Figure 4](../figures/main/F4.png) | We interrupted communication and compared readouts. | The gain depended on the readout. The gain from orthogonal alignment remained uncertain. [Schematic description](../data/panels/F4a.csv) |

Each row links to the schematic description for panel a. For quantitative panels, see the [source index](results-map.md) and [figure guide](paper_figures/README.md).

### Does the choice of recorded units matter?

[Supplementary Fig. 7](../figures/supplementary/S7.png) compares the original units, all eligible units and 1,000 draws of 12 units per region per mouse. For updating, all draws favoured the best alternative over the same task (three mice). For discrimination, all eight regions in one mouse favoured the best alternative, but only four favoured the mean alternative. For propagation, adding coordination improved prediction in 418 draws. One of eight mice contributed much of the full-sample loss. These post hoc checks quantify sensitivity to unit selection. [Data and statistical replay](unit-sampling.md)

## Reproduction scope

| Goal | Available materials | Additional requirements |
| --- | --- | --- |
| Repeat the statistical comparisons | Derived measurements, comparator selection, seed-level tests and analysis redraws | Runs offline after installation |
| Redraw the paper figures | All 11 figures, source tables for 83 panels and plotting code | Separate Python 3.12 environment and Liberation Sans |
| Refit encoders, train networks or repeat interventions | Method implementations and analysis guides | Original recordings, stimuli, checkpoints and computing environment as applicable |

**Supplementary Figure 2e** · The [replay guide](george.md) links to 68 original NeuroTycho files in a separate CC0 release asset. Both estimates come from one macaque and use the first 32 channels in filename order. The other 96 channels were unavailable for replay. Whether another subset or the full 128 channels would give similar estimates remains open.
[Methods](methods.md) · [Figures and analyses](results-map.md) · [Reproduction guide](reproduction.md) · [Data sources](data-availability.md) · [Downloads](../DOWNLOADS.md)
