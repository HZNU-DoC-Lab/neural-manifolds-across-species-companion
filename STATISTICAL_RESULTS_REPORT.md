# Statistical Results Report

[English](README.md) · [中文](README.zh-CN.md) · [Reproduction](docs/reproduction.md) · [Results](docs/results-map.md) · [Data](docs/data-availability.md)

**Neural Manifolds Across Species · V11 evidence · companion v0.1.0**

[Panel index](publication/panels.csv) · [Methods](docs/methods.md) · [Cohorts](publication/cohorts.csv) · [All 18 comparisons](publication/tables/Table1.csv) · [Reproduction](docs/reproduction.md)

## What the experiments establish

Macaque responses helped predict human visual EEG. A shared task label was a poor guide to which artificial network would predict mouse activity. Training aligned representations across architectures in four operations. In a memory task, a network could still encode the sample while failing to act on it. A supplementary readout recovered part of the lost accuracy. The animal results leave the causal role of communication unresolved.

We distinguish 15 development tests from three descriptive comparisons. All 18 have evidence. None satisfies the complete protocol or formal independent validation criteria. Unfavourable estimates count as results. Independent probes reuse trained models, and out-of-fold estimates can share training observations.

Intervals below are marginal 95% intervals. P values are adjusted within the named family unless labelled raw. The historical register uses q for an adjusted P value. A blank test field reflects the available analysis. Percentage points (pp) describe differences in accuracy or fractions. Correlation differences are in coefficient units.

## 1. Shared structure across species

In 45 wild-type nematode recordings, spectral repeatability averaged 0.9868 [0.9836, 0.9899], adjusted P = 0.0002. This measures stability within recordings. The [species inventory](publication/tables/Table1_species.csv) distinguishes nine sources of evidence with different modalities and individual coverage.

Across 178 common images, adding either macaque's responses reduced prediction error for nine of ten people. Eight improved with both macaques. The mean gains were small and also exceeded the gains under shuffled image identity. The error differences below use the figure scale. Divide by 1,000 for raw mean squared error. The two analyses share participants.

| Panel | Contrast or group | n | Estimate | Unit | 95% interval | Adjusted P |
| --- | --- | ---: | ---: | --- | --- | ---: |
| [F1b](publication/source/F1b.csv) | Image · F | 10 | 0.474 | MSE × 1000 | [0.2072, 0.6883] | 0.01953 |
| [F1b](publication/source/F1b.csv) | Shuffle · F | 10 | 0.494 | MSE × 1000 | [0.2312, 0.7102] | 0.01953 |
| [F1b](publication/source/F1b.csv) | Image · N | 10 | 0.7536 | MSE × 1000 | [0.4466, 1.067] | 0.01562 |
| [F1b](publication/source/F1b.csv) | Shuffle · N | 10 | 0.7678 | MSE × 1000 | [0.4526, 1.089] | 0.01562 |
| [F1c](publication/source/F1c.csv) | F | 10 | 0.06072 | r | [0.05253, 0.06924] | 0.01172 |
| [F1c](publication/source/F1c.csv) | N | 10 | 0.06482 | r | [0.05215, 0.07685] | 0.01172 |

The result concerns visual dissimilarities in this stimulus set. It cannot establish a shared manifold across all nine species.

## 2. Does matching the operation improve prediction?

The mean mouse action-selection correlation was −0.037 for the same task and +0.287 for the competitor selected on other animals. Eleven of 12 mice favoured the competitor. For Δr = −0.324, the original seven-test adjustment gives P = 0.00586 and the 60-test family gives P = 0.05273. Both estimates use the same 12 differences. The latter adjustment is shown below. A negative sign means the alternative performed better.

| Panel | Contrast or group | n | Estimate | Unit | 95% interval | Adjusted P |
| --- | --- | ---: | ---: | --- | --- | ---: |
| [F1g](publication/source/F1g.csv) | Selected | 12 | -0.324 | Δr | [-0.4321, -0.2029] | 0.05273 |
| [F1g](publication/source/F1g.csv) | Nearest | 12 | -0.024 | Δr | [-0.08818, 0.05827] | 1 |
| [F1g](publication/source/F1g.csv) | Accuracy | 12 | 0.007024 | Δr | [-0.05968, 0.09036] | 1 |
| [F1g](publication/source/F1g.csv) | Mean | 12 | -0.08708 | Δr | [-0.1609, 0.006408] | 1 |
| [F1g](publication/source/F1g.csv) | Untrained | 12 | 0.01058 | Δr | [-0.07605, 0.09296] | 1 |
| [F1g](publication/source/F1g.csv) | Random | 12 | -0.02193 | Δr | [-0.1088, 0.06347] | 1 |
| [S1g](publication/source/S1g.csv) | 0.15 | 12 | -0.3422 | Δr | [-0.4091, -0.2741] | 0.0293 |
| [S1g](publication/source/S1g.csv) | 0.35 | 12 | -0.3803 | Δr | [-0.4694, -0.2825] | 0.0293 |
| [S1g](publication/source/S1g.csv) | 0.7 | 12 | -0.342 | Δr | [-0.4442, -0.2263] | 0.05273 |
| [S1g](publication/source/S1g.csv) | 1.0 | 12 | -0.3721 | Δr | [-0.4516, -0.2767] | 0.05273 |
| [S1h](publication/source/S1h.csv) | 0.15 | 12 | -0.04259 | Δr | [-0.07191, -0.007357] | 1 |
| [S1h](publication/source/S1h.csv) | 0.35 | 12 | -0.1073 | Δr | [-0.1497, -0.04748] | 0.2603 |
| [S1h](publication/source/S1h.csv) | 0.7 | 12 | -0.0511 | Δr | [-0.1198, 0.03705] | 1 |
| [S1h](publication/source/S1h.csv) | 1.0 | 12 | -0.04098 | Δr | [-0.1054, 0.04067] | 1 |

In the table, Selected uses the other mice, Nearest matches performance, dimension and split reliability, and Accuracy uses the closest performance alone. Nearest and Accuracy both reduce the gap. Absolute accuracy differences remained appreciable, so the analysis cannot isolate task identity. See [ability controls](data/checks/matched-actions.csv). The operating-strength comparisons in S1g and S1h use different competitors.

The six discrimination regions come from one mouse. Both macaques had higher correlations than shuffled accumulation controls. The rat-selected control favoured the same task in H but favoured the alternative in Jones. Maintenance is a within-mouse decoding result. Updating has three units. These comparisons have different inferential limits.

| Panel | Contrast or group | n | Estimate | Unit | 95% interval | Adjusted P |
| --- | --- | ---: | ---: | --- | --- | ---: |
| [F1d](publication/source/F1d.csv) | CA3 | 1 | -0.03643 | Δr | — | — |
| [F1d](publication/source/F1d.csv) | LP | 1 | -0.002487 | Δr | — | — |
| [F1d](publication/source/F1d.csv) | MB | 1 | -0.1271 | Δr | — | — |
| [F1d](publication/source/F1d.csv) | VPL | 1 | -0.03687 | Δr | — | — |
| [F1d](publication/source/F1d.csv) | VPM | 1 | -0.1101 | Δr | — | — |
| [F1d](publication/source/F1d.csv) | ZI | 1 | -0.09932 | Δr | — | — |
| [F1h](publication/source/F1h.csv) | Same · H | 1 | 0.4018 | r | — | — |
| [F1h](publication/source/F1h.csv) | Mean other · H | 1 | 0.3143 | r | — | — |
| [F1h](publication/source/F1h.csv) | Shuffled · H | 1 | -0.01747 | r | — | — |
| [F1h](publication/source/F1h.csv) | Same · Jones | 1 | 0.3013 | r | — | — |
| [F1h](publication/source/F1h.csv) | Mean other · Jones | 1 | 0.2865 | r | — | — |
| [F1h](publication/source/F1h.csv) | Shuffled · Jones | 1 | -0.0131 | r | — | — |
| [S1i](publication/source/S1i.csv) | H | 1 | 0.2516 | Δr | — | — |
| [S1i](publication/source/S1i.csv) | Jones | 1 | -0.0953 | Δr | — | — |
| [F1i](publication/source/F1i.csv) | Delay | 24 | 4.447 | pp | [2.752, 6.23] | 0.0003 |
| [F1j](publication/source/F1j.csv) | Updating | 3 | -0.6617 | Δr | [-0.7059, -0.5966] | 1 |

## 3. Neural activity across states

Each of 17 mice showed lower baseline firing under isoflurane. The mean fell from 5.521 to 1.346 Hz, a 75.61% reduction relative to the awake mean. Poststimulus rates fell from 5.605 to 1.301 Hz. The net evoked change was uncertain. Restricting the analysis to 15 mice with overlapping stimulation conditions gave a similar pattern. S2f uses jackknife t intervals.

| Panel | Contrast or group | n | Estimate | Unit | 95% interval | Adjusted P |
| --- | --- | ---: | ---: | --- | --- | ---: |
| [F2c](publication/source/F2c.csv) | Baseline | 17 | -4.175 | Hz | [-4.647, -3.749] | 0.0001831 |
| [F2c](publication/source/F2c.csv) | Response | 17 | -4.304 | Hz | [-4.745, -3.907] | 0.0001831 |
| [F2c](publication/source/F2c.csv) | Net | 17 | -0.1293 | Hz | [-0.2641, 0.001033] | 0.2812 |
| [S2f](publication/source/S2f.csv) | Pre | 15 | -3.879 | Hz | [-4.642, -3.116] | 3.486e-07 |
| [S2f](publication/source/S2f.csv) | Post | 15 | -4.101 | Hz | [-4.799, -3.403] | 5.971e-08 |
| [S2f](publication/source/S2f.csv) | Net | 15 | -0.2314 | Hz | [-0.4672, 0.004392] | 0.2692 |

In the nine mice with recovery data, mean baseline firing moved from 5.300 to 1.391 to 4.589 Hz. All nine rose during recovery. The mean recovered 81.8% of the loss. The interval samples one recovery period and cannot establish full recovery. S2a, S2b and S2c show baseline, total poststimulus and baseline-subtracted responses respectively.

| Panel | Contrast or group | n | Estimate | Unit | 95% interval | Adjusted P |
| --- | --- | ---: | ---: | --- | --- | ---: |
| [S2a](publication/source/S2a.csv) | Iso − Aw | 9 | -3.909 | Hz | [-4.73, -3.218] | 0.03906 |
| [S2a](publication/source/S2a.csv) | Rec − Iso | 9 | 3.197 | Hz | [2.464, 4.075] | 0.03906 |
| [S2a](publication/source/S2a.csv) | Rec − Aw | 9 | -0.7116 | Hz | [-1.172, -0.2476] | 0.1367 |
| [S2b](publication/source/S2b.csv) | Iso − Aw | 9 | -4.073 | Hz | [-4.826, -3.412] | 0.03906 |
| [S2b](publication/source/S2b.csv) | Rec − Iso | 9 | 3.186 | Hz | [2.499, 4.008] | 0.03906 |
| [S2b](publication/source/S2b.csv) | Rec − Aw | 9 | -0.8867 | Hz | [-1.277, -0.4678] | 0.04688 |
| [S2c](publication/source/S2c.csv) | Iso − Aw | 9 | -0.1638 | Hz | [-0.3648, 0.04316] | 0.3672 |
| [S2c](publication/source/S2c.csv) | Rec − Iso | 9 | -0.01131 | Hz | [-0.1085, 0.07875] | 0.8125 |
| [S2c](publication/source/S2c.csv) | Rec − Aw | 9 | -0.1751 | Hz | [-0.3252, -0.02143] | 0.2812 |

Intensity decoding declined by 21.44 pp. Its adjusted P was 0.0391 across 20 tests and 0.1504 across 77. Thinning awake spikes largely reproduced the fixed-decoder decline. Residual loss after refitting was imprecise after adjustment. Neither the human responsiveness analysis nor the mouse propagation analysis showed reliable additional predictive value from coordination. S2d uses thinned controls and F2i uses native awake controls.

| Panel | Contrast or group | n | Estimate | Unit | 95% interval | Adjusted P |
| --- | --- | ---: | ---: | --- | --- | ---: |
| [F2f](publication/source/F2f.csv) | Unmatched | 10 | -21.44 | pp | [-27.88, -15.47] | 0.1504 |
| [F2f](publication/source/F2f.csv) | Fixed | 10 | -0.9317 | pp | [-3.795, 0.9399] | 1 |
| [F2f](publication/source/F2f.csv) | Refitted | 10 | -16.4 | pp | [-24.29, -8.813] | 0.2656 |
| [F2h](publication/source/F2h.csv) | No dose | 11 | -0.07469 | Log loss | [-0.1757, 0.001611] | 0.9375 |
| [F2h](publication/source/F2h.csv) | Dose | 11 | 0.002693 | Log loss | [-0.06166, 0.06237] | 1 |
| [F2i](publication/source/F2i.csv) | MOs → LD | 8 | -0.1515 | Scaled MSE | [-0.5042, 0.1773] | 1 |
| [S2d](publication/source/S2d.csv) | All | 8 | -0.16 | Scaled MSE | [-0.3836, 0.02247] | 1 |
| [S2d](publication/source/S2d.csv) | Attainable | 7 | -0.1027 | Scaled MSE | [-0.2764, 0.06255] | 1 |
| [F2g](publication/source/F2g.csv) | Mouse | 55 | 8.812 | pp | [7.318, 10.34] | 0.0008 |
| [F2g](publication/source/F2g.csv) | Human | 142 | 25.82 | pp | [23.88, 27.7] | 0.0008 |
| [S2e](publication/source/S2e.csv) | Closed | 1 | 1.499 | Δ dimension | — | — |
| [S2e](publication/source/S2e.csv) | Opened | 1 | 1.413 | Δ dimension | — | — |

The sleep effects both point toward more slow activity. They differ in recording modality, stage and window length. One macaque contributed both eye conditions. In 500 simulated communication disruptions the classifier identified 219 correctly and assigned 223 to information loss. The remaining 58 comprised 29 deletions and 29 mixed outcomes. [All simulated mechanisms and coverage](data/figures/F9.csv) document why weak prediction gains cannot exclude a coordination deficit.

## 4. What converges during training?

The 299 reference runs include 59 discrimination runs and 60 per other task. We averaged over families within seed. The 50 new causal TCN runs represent ten seeds per operation. We tested 20 contrasts across the five operations. The final network was closer to the trained reference in four operations after correction. In action selection accuracy was 89.06%, yet the advantage over the initial reference was uncertain. Similarity to the same trained reference actually fell from initialisation to the final checkpoint.

| Panel | Contrast or group | n | Estimate | Unit | 95% interval | Adjusted P |
| --- | --- | ---: | ---: | --- | --- | ---: |
| [F3b](publication/source/F3b.csv) | Acc | 10 | 0.6598 | Δρ | [0.6306, 0.6896] | 0.09766 |
| [F3b](publication/source/F3b.csv) | Upd | 10 | 0.6453 | Δρ | [0.6038, 0.6818] | 0.09766 |
| [F3b](publication/source/F3b.csv) | Mem | 10 | 0.2966 | Δρ | [0.2387, 0.3574] | 0.09766 |
| [F3b](publication/source/F3b.csv) | Disc | 10 | 0.2918 | Δρ | [0.2557, 0.3344] | 0.09766 |
| [F3b](publication/source/F3b.csv) | Act | 10 | 0.2727 | Δρ | [0.2231, 0.3221] | 0.09766 |
| [F3f](publication/source/F3f.csv) | Acc | 10 | 0.7617 | Δρ | [0.7342, 0.7868] | 0.03906 |
| [F3f](publication/source/F3f.csv) | Upd | 10 | 0.7616 | Δρ | [0.7445, 0.776] | 0.03906 |
| [F3f](publication/source/F3f.csv) | Mem | 10 | 0.3664 | Δρ | [0.2111, 0.5087] | 0.03906 |
| [F3f](publication/source/F3f.csv) | Disc | 10 | 0.2962 | Δρ | [0.2562, 0.3388] | 0.03906 |
| [F3f](publication/source/F3f.csv) | Act | 10 | -0.0574 | Δρ | [-0.1393, 0.02767] | 0.2441 |
| [F3g](publication/source/F3g.csv) | Acc | 10 | 0.5679 | Δρ | [0.5313, 0.603] | 0.03906 |
| [F3g](publication/source/F3g.csv) | Upd | 10 | 0.6146 | Δρ | [0.5921, 0.6344] | 0.03906 |
| [F3g](publication/source/F3g.csv) | Mem | 10 | 0.2887 | Δρ | [0.1307, 0.4377] | 0.05469 |
| [F3g](publication/source/F3g.csv) | Disc | 10 | 0.1277 | Δρ | [0.05193, 0.1951] | 0.05469 |
| [F3g](publication/source/F3g.csv) | Act | 10 | -0.2572 | Δρ | [-0.3322, -0.1683] | 0.03906 |
| [F3j](publication/source/F3j.csv) | 0.5B | 3 | 2.778 | pp | [1.562, 3.646] | 0.5 |
| [F3j](publication/source/F3j.csv) | 3B | 3 | 7.292 | pp | [-8.333, 23.96] | 0.75 |

Figure 3b measures change in reference task geometry. Figures 3f and 3g compare different references and different checkpoints, respectively. The early checkpoint is descriptive. Of the 50 early-to-final comparisons, 23 have unchanged accuracy. The [four metrics per operation](publication/tables/Table2.csv) retain both endpoints and interval estimates. Among 745 reference pairs, 477 have equal accuracy. No [architecture-pair test](data/checks/architecture.csv) survived correction across 210 tests. Each language-model size has only three adaptation seeds and one base model.

## 5. Can a network use the information it retains?

The intervention series includes 80 modular models, 20 seeds in each architecture–operation cell. In GRU maintenance, task accuracy fell from 85.47% to 52.03% in the mean and fell in all 20 models. Module A sample decoding was 84.66% before and 84.82% after interruption. Module B changed from 84.62% to 83.63%. With the intact choice decoder, module B fell from 84.68% to 49.83%. Refitting within state yielded 84.72% and 78.30%. Decoder trials are separate from behavioural probes.

| Panel | Contrast or group | n | Estimate | Unit | 95% interval | Adjusted P |
| --- | --- | ---: | ---: | --- | --- | ---: |
| [F4e](publication/source/F4e.csv) | Accuracy · GRU mem | 20 | -33.44 | pp | [-38.28, -28.91] | — |
| [F4e](publication/source/F4e.csv) | Content B · GRU mem | 20 | -0.9912 | pp | [-1.769, -0.2167] | — |
| [F4e](publication/source/F4e.csv) | Accuracy · GRU acc | 20 | -40.78 | pp | [-44.84, -36.72] | — |
| [F4e](publication/source/F4e.csv) | Content B · GRU acc | 20 | -5.624 | pp | [-6.28, -4.967] | — |
| [F4e](publication/source/F4e.csv) | Accuracy · RNN mem | 20 | -10 | pp | [-19.69, 0.9375] | — |
| [F4e](publication/source/F4e.csv) | Content B · RNN mem | 20 | -11.46 | pp | [-15.64, -7.479] | — |
| [F4e](publication/source/F4e.csv) | Accuracy · RNN acc | 20 | -23.75 | pp | [-30.94, -16.88] | — |
| [F4e](publication/source/F4e.csv) | Content B · RNN acc | 20 | -14.37 | pp | [-19.09, -9.736] | — |
| [F4f](publication/source/F4f.csv) | Cut · mem | 20 | -0.1483 | Δ score | [-0.4721, 0.07756] | — |
| [F4f](publication/source/F4f.csv) | Local · mem | 20 | 0.02794 | Δ score | [-0.04138, 0.09546] | 1 |
| [F4f](publication/source/F4f.csv) | Cut · acc | 20 | -0.0317 | Δ score | [-0.0397, -0.02461] | — |
| [F4f](publication/source/F4f.csv) | Local · acc | 20 | -0.0754 | Δ score | [-0.08508, -0.0667] | 0.0002556 |
| [S4d](publication/source/S4d.csv) | GRU mem | 20 | -6.415 | pp | [-8.804, -4.108] | — |
| [S4d](publication/source/S4d.csv) | GRU acc | 20 | -5.624 | pp | [-6.28, -4.967] | — |
| [S4d](publication/source/S4d.csv) | RNN mem | 20 | -14.13 | pp | [-18.68, -9.509] | — |
| [S4d](publication/source/S4d.csv) | RNN acc | 20 | -14.37 | pp | [-19.09, -9.736] | — |
| [S4e](publication/source/S4e.csv) | GRU mem | 20 | -34.85 | pp | [-36.85, -33.02] | — |
| [S4e](publication/source/S4e.csv) | GRU acc | 20 | -38.96 | pp | [-43.21, -34.82] | — |
| [S4e](publication/source/S4e.csv) | RNN mem | 20 | -32.15 | pp | [-34.01, -29.86] | — |
| [S4e](publication/source/S4e.csv) | RNN acc | 20 | -23.84 | pp | [-28.46, -18.74] | — |
| [S4g](publication/source/S4g.csv) | A · GRU mem | 20 | -0.0658 | Δr | [-0.08455, -0.04834] | — |
| [S4g](publication/source/S4g.csv) | B · GRU mem | 20 | -0.001669 | Δr | [-0.003065, -0.0007365] | — |
| [S4g](publication/source/S4g.csv) | A · GRU acc | 20 | -0.6121 | Δr | [-0.6461, -0.5757] | — |
| [S4g](publication/source/S4g.csv) | B · GRU acc | 20 | -0.0005101 | Δr | [-0.0006544, -0.000385] | — |
| [S4g](publication/source/S4g.csv) | A · RNN mem | 20 | -0.4673 | Δr | [-0.6268, -0.3187] | — |
| [S4g](publication/source/S4g.csv) | B · RNN mem | 20 | -0.07473 | Δr | [-0.1426, -0.02196] | — |
| [S4g](publication/source/S4g.csv) | A · RNN acc | 20 | -0.525 | Δr | [-0.6216, -0.4302] | — |
| [S4g](publication/source/S4g.csv) | B · RNN acc | 20 | -0.2057 | Δr | [-0.2665, -0.1497] | — |

**Intervention identity matters.** The GRU coordination changes after interruption were −0.148 for maintenance and −0.032 for accumulation. The values +0.028 and −0.075 refer to local removal. We retain the cut intervals without assigning the local-removal P values to them. See [all groups](publication/source/S4h.csv) and [geometry](publication/tables/Table4.csv). Geometric similarity does not measure a percentage of memory retained.

On 32 probes, the primary orthogonal alignment raised accuracy to 56.41%. Its interval includes zero gain. The supplementary linear readout reached 70.94% and improved 18 of 20 models. Restoring communication reached 85.78%. The linear readout recovered 56.5% of the mean behavioural loss, calculated as (70.94 − 52.03) / (85.47 − 52.03). The remaining gap cannot distinguish lost computation from readout limitations. The additional 512 probes used the same adapters.

| Panel | Contrast or group | n | Estimate | Unit | 95% interval | Adjusted P |
| --- | --- | ---: | ---: | --- | --- | ---: |
| [F4h](publication/source/F4h.csv) | Align − cut | 20 | 4.375 | pp | [-0.9375, 10.16] | 0.2994 |
| [F4h](publication/source/F4h.csv) | Fit − cut | 20 | 18.91 | pp | [12.19, 25.78] | 0.0035 |
| [F4h](publication/source/F4h.csv) | Fit − sham | 20 | 26.56 | pp | [20.78, 32.81] | 0.0035 |
| [F4h](publication/source/F4h.csv) | Fit − rejoin | 20 | -14.84 | pp | [-19.22, -10.62] | 0.0035 |
| [S5a](publication/source/S5a.csv) | Align · GRU mem | 20 | 4.375 | pp | [-0.9375, 10.16] | 0.2994 |
| [S5a](publication/source/S5a.csv) | Linear · GRU mem | 20 | 18.91 | pp | [12.19, 25.78] | 0.0035 |
| [S5a](publication/source/S5a.csv) | Align · GRU acc | 20 | 20 | pp | [15.31, 24.84] | 0.0035 |
| [S5a](publication/source/S5a.csv) | Linear · GRU acc | 20 | 34.53 | pp | [30.15, 39.06] | 0.0035 |
| [S5a](publication/source/S5a.csv) | Align · RNN mem | 20 | -2.5 | pp | [-6.562, 1.562] | 1 |
| [S5a](publication/source/S5a.csv) | Linear · RNN mem | 20 | 16.72 | pp | [9.219, 25.31] | 0.0038 |
| [S5a](publication/source/S5a.csv) | Align · RNN acc | 20 | 2.031 | pp | [-2.188, 6.719] | 1 |
| [S5a](publication/source/S5a.csv) | Linear · RNN acc | 20 | 10.47 | pp | [4.219, 17.5] | 0.1395 |
| [S5b](publication/source/S5b.csv) | Align · GRU mem | 20 | 5.264 | pp | [2.9, 7.637] | 0.0128 |
| [S5b](publication/source/S5b.csv) | Linear · GRU mem | 20 | 19.89 | pp | [16.23, 23.74] | 0.004 |
| [S5b](publication/source/S5b.csv) | Align · GRU acc | 20 | 21.46 | pp | [16.44, 26.43] | 0.004 |
| [S5b](publication/source/S5b.csv) | Linear · GRU acc | 20 | 35.18 | pp | [30.87, 39.29] | 0.004 |
| [S5b](publication/source/S5b.csv) | Align · RNN mem | 20 | 1.611 | pp | [-3.331, 6.006] | 1 |
| [S5b](publication/source/S5b.csv) | Linear · RNN mem | 20 | 21.07 | pp | [15.54, 27.02] | 0.004 |
| [S5b](publication/source/S5b.csv) | Align · RNN acc | 20 | 2.314 | pp | [0.2246, 4.482] | 0.4851 |
| [S5b](publication/source/S5b.csv) | Linear · RNN acc | 20 | 10.16 | pp | [6.894, 13.91] | 0.004 |
| [S5c](publication/source/S5c.csv) | 32 · GRU mem | 20 | 10.78 | pp | [4.219, 17.34] | 0.0177 |
| [S5c](publication/source/S5c.csv) | 512 · GRU mem | 20 | 5.176 | pp | [3.037, 7.598] | 0.004 |
| [S5c](publication/source/S5c.csv) | 32 · GRU acc | 20 | 29.06 | pp | [23.91, 34.22] | 0.0035 |
| [S5c](publication/source/S5c.csv) | 512 · GRU acc | 20 | 31.08 | pp | [26.25, 35.62] | 0.004 |
| [S5c](publication/source/S5c.csv) | 32 · RNN mem | 20 | 3.594 | pp | [-4.844, 12.19] | 1 |
| [S5c](publication/source/S5c.csv) | 512 · RNN mem | 20 | 2.09 | pp | [-4.532, 8.887] | 1 |
| [S5c](publication/source/S5c.csv) | 32 · RNN acc | 20 | 20.47 | pp | [10.31, 32.35] | 0.017 |
| [S5c](publication/source/S5c.csv) | 512 · RNN acc | 20 | 21.67 | pp | [12.57, 31.87] | 0.004 |
| [S5d](publication/source/S5d.csv) | 32 · GRU mem | 20 | 4.375 | pp | [-0.9375, 10.16] | 0.2994 |
| [S5d](publication/source/S5d.csv) | 512 · GRU mem | 20 | 5.264 | pp | [2.9, 7.637] | 0.0128 |
| [S5d](publication/source/S5d.csv) | 32 · GRU acc | 20 | 20 | pp | [15.31, 24.84] | 0.0035 |
| [S5d](publication/source/S5d.csv) | 512 · GRU acc | 20 | 21.46 | pp | [16.44, 26.43] | 0.004 |
| [S5d](publication/source/S5d.csv) | 32 · RNN mem | 20 | -2.5 | pp | [-6.562, 1.562] | 1 |
| [S5d](publication/source/S5d.csv) | 512 · RNN mem | 20 | 1.611 | pp | [-3.331, 6.006] | 1 |
| [S5d](publication/source/S5d.csv) | 32 · RNN acc | 20 | 2.031 | pp | [-2.188, 6.719] | 1 |
| [S5d](publication/source/S5d.csv) | 512 · RNN acc | 20 | 2.314 | pp | [0.2246, 4.482] | 0.4851 |

[Table 3](publication/tables/Table3.csv) contains all 80 test positions. The eight missing restoration contrasts concern accumulation. The original three-way match had zero successes in 11,520 candidate combinations. Four RNN accumulation seeds passed the two-measure calibration and three retained balance in evaluation. All four remain included. These results cannot establish selective causal mediation.

| Panel | Contrast or group | n | Estimate | Unit | 95% interval | Adjusted P |
| --- | --- | ---: | ---: | --- | --- | ---: |
| [S6a](publication/source/S6a.csv) | Cut − Local | 4 | 0.1465 | pp | [-0.09766, 0.3906] | 1 |
| [S6a](publication/source/S6a.csv) | Cut − Rnd | 4 | -0.09766 | pp | [-0.6836, 0.293] | 1 |
| [S6a](publication/source/S6a.csv) | Local − Rnd | 4 | -0.2441 | pp | [-0.5859, 0] | 1 |
| [S6b](publication/source/S6b.csv) | Cut − Local | 4 | 0.8948 | pp | [-0.496, 2.289] | 1 |
| [S6b](publication/source/S6b.csv) | Cut − Rnd | 4 | 0.1506 | pp | [-0.7937, 1.146] | 1 |
| [S6b](publication/source/S6b.csv) | Local − Rnd | 4 | -0.7443 | pp | [-1.092, -0.3958] | 1 |
| [S6c](publication/source/S6c.csv) | Cut − Local | 4 | -0.0006313 | Δ score | [-0.001708, 0.0005202] | 1 |
| [S6c](publication/source/S6c.csv) | Cut − Rnd | 4 | -0.0009983 | Δ score | [-0.001835, -0.0001859] | 1 |
| [S6c](publication/source/S6c.csv) | Local − Rnd | 4 | -0.0003669 | Δ score | [-0.001309, 0.0009176] | 1 |
| [S6d](publication/source/S6d.csv) | Dentate · D3 | 3 | 5.937 | pp | [5.937, 5.938] | 1 |
| [S6d](publication/source/S6d.csv) | Dentate · D4 | 3 | 4.983 | pp | [3.074, 5.938] | 1 |
| [S6d](publication/source/S6d.csv) | Fastigial · F1 | 6 | 5.903 | pp | [5.833, 5.938] | 1 |
| [S6d](publication/source/S6d.csv) | Fastigial · F2 | 6 | 5.039 | pp | [3.241, 5.938] | 1 |
| [S6d](publication/source/S6d.csv) | Fastigial · F5 | 4 | 5.563 | pp | [4.815, 5.938] | 1 |
| [S6d](publication/source/S6d.csv) | Fastigial · F6 | 4 | 5.938 | pp | [5.937, 5.938] | 1 |
| [S6e](publication/source/S6e.csv) | Dentate · D3 | 3 | 1.198 | pp | [1.198, 1.198] | 1 |
| [S6e](publication/source/S6e.csv) | Dentate · D4 | 3 | 4.387 | pp | [1.198, 6.719] | 1 |
| [S6e](publication/source/S6e.csv) | Fastigial · F1 | 6 | 2.265 | pp | [1.198, 4.105] | 1 |
| [S6e](publication/source/S6e.csv) | Fastigial · F2 | 6 | 2.278 | pp | [0.8709, 4.088] | 1 |
| [S6e](publication/source/S6e.csv) | Fastigial · F5 | 4 | 3.625 | pp | [1.198, 6.052] | 1 |
| [S6e](publication/source/S6e.csv) | Fastigial · F6 | 4 | 2.561 | pp | [1.396, 3.726] | 1 |
| [S6f](publication/source/S6f.csv) | Dentate · D3 | 3 | -21.64 | pp | [-25.35, -16.06] | 1 |
| [S6f](publication/source/S6f.csv) | Dentate · D4 | 3 | -16.87 | pp | [-25.14, -10.64] | 1 |
| [S6f](publication/source/S6f.csv) | Fastigial · F1 | 6 | -19.03 | pp | [-23.7, -14.69] | 1 |
| [S6f](publication/source/S6f.csv) | Fastigial · F2 | 6 | -0.6376 | pp | [-11.44, 10.02] | 1 |
| [S6f](publication/source/S6f.csv) | Fastigial · F5 | 4 | -12.82 | pp | [-20.11, -5.533] | 1 |
| [S6f](publication/source/S6f.csv) | Fastigial · F6 | 4 | -4.675 | pp | [-7.161, -1.665] | 1 |

S6c reports native values here and multiplies them by 1,000 on the axis. Biological differences are comparator error minus model error. The model improved on some alternative predictors but lost to zero change in all six conditions. Paired codes share animals. The six rows include 13 mice in total. [Interaction estimates](publication/tables/Interaction_variants.csv) separate the historical comparison from the full-dose exchange versus local-subspace contrast.

## Interpretation and remaining uncertainty

| Explanation | Evidence and limit |
| --- | --- |
| Geometry dominates impairment | Local geometry changed unevenly. Orthogonal realignment alone gave an uncertain primary gain. |
| Coordination dominates impairment | Cutting communication impaired behaviour. The coordination score differed by operation, and held-out animal prediction did not isolate a unique contribution. |
| Several processes change together | Partial readout recovery leaves room for altered computation and local information loss. Their contributions cannot be identified separately here. |
| Activity and measurement matter | Thinning reproduced much of the decoding decline. Simulated mechanisms often received the wrong label. |
| Several internal solutions support a task | Strong action accuracy coexisted with little evidence for the same final geometry. Other operations showed convergence. |

## Complete comparison register

The [machine-readable register](publication/tables/Table1.csv) retains the original scales, sample definitions and separate qualification flags. Each identifier names one scientific question. The panel tables above give additional contrasts within those questions.

| ID | Sample | Estimate and interval where available | Scope |
| --- | --- | --- | --- |
| S1_atlas_reliability | 45 records | WT +0.98682 [+0.98364, +0.98992] q=0.0002 | development |
| S1_cross_species_transfer | 2 macaques, 10 people | F +0.00047402 [+0.00020723, +0.00068825] q=0.01953 / N +0.00075356 [+0.00044659, +0.0010675] q=0.01562 | development |
| S2_discrimination | 1 mouse | CA3 -0.036433 / LP -0.0024865 / MB -0.12709 / VPL -0.03687 / VPM -0.11014 / ZI -0.099321 | descriptive |
| S2_action_selection | 12 mice | action -0.324 [-0.43211, -0.20286] q=0.005859 | development |
| S2_accumulation | 2 macaques, 1 reference rat | Rat B068 −0.35161 vs best  ·  Jones, n=1, same minus mean alternative +0.0148, minus rat-selected alternative -0.0953  ·  H n=1, same minus mean alternative +0.0876, minus rat-selected +0.2516 | descriptive |
| S2_maintenance | 24 mice | +0.044471 [+0.027517, +0.062305] q=0.0003 | development |
| S2_updating | 3 mice | -0.66171 [-0.7059, -0.59655] q=1 | development |
| S3_human_behavior_delta_C | 11 people | +0.0026934 [-0.061661, +0.06237] q=1 | development |
| S3_mouse_propagation_delta_C | 8 mice | predictive -0.15151 [-0.5042, +0.17735] q=1 | development |
| S3_mouse_sleep | 55 mice | +0.088119 [+0.073179, +0.10338] q=0.0008 | development |
| S3_human_sleep | 142 records | +0.25815 [+0.2388, +0.277] q=0.0008 | development |
| S3_recovery | 9 mice | overall -0.88667 [-1.2766, -0.46784] q=0.04688 | development |
| S3_primate_expansion | 1 macaque | Closed +1.4992 / Opened +1.4132 | descriptive |
| S4_trained_vs_untrained | 10 seeds per task | accumulation +0.65981 [+0.63059, +0.68956] q=0.09766 / action_selection +0.27266 [+0.22309, +0.3221] q=0.09766 / discrimination +0.2918 [+0.25571, +0.33436] q=0.09766 / maintenance +0.29657 [+0.23868, +0.35741] q=0.09766 / updating +0.64534 [+0.60378, +0.68175] q=0.09766 | development |
| S4_architecture_generalization | 10 seeds per task | accumulation n=10 +0.7617 [0.7342, 0.7868] Holm=0.03906  ·  action_selection n=10 -0.0574 [-0.1393, 0.0277] Holm=0.2441  ·  discrimination n=10 +0.2962 [0.2562, 0.3388] Holm=0.03906  ·  maintenance n=10 +0.3664 [0.2111, 0.5087] Holm=0.03906  ·  updating n=10 +0.7616 [0.7445, 0.7760] Holm=0.03906 | development |
| S4_language_transfer | 3 seeds per base | qwen_0_5b language +2.7778 [+1.5625, +3.6458] q=0.5 / qwen_3b language +7.2917 [-8.3333, +23.958] q=0.75 | development |
| S5_intervention_by_outcome | 20 seeds per group | maintenance modular_rnn +2.5416 [+1.4275, +3.7201] q=0.0006 / accumulation modular_rnn +4.7229 [+3.0124, +6.3469] q=0.0006 / maintenance modular_gru -7.9072 [-9.1054, -6.7466] q=0.0004 / accumulation modular_gru -76.211 [-86.298, -66.275] q=0.0004 | development |
| S5_held_out_biological_profile | 13 mice, 6 conditions | ALM Dentate 3 -21.636 [-25.352, -16.059] q=1 / ALM Dentate 4 -16.867 [-25.145, -10.644] q=1 / ALM Fastigial 1 -19.025 [-23.704, -14.686] q=1 / ALM Fastigial 2 -0.6376 [-11.443, +10.019] q=1 / ALM Fastigial 5 -12.821 [-20.109, -5.5327] q=1 / ALM Fastigial 6 -4.6747 [-7.1611, -1.6652] q=1 | development |
