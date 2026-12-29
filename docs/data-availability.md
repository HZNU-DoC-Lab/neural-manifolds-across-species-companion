# Data availability

[English](../README.md) · [中文](../README.zh-CN.md) · [Methods](methods.md) · [Figures and analyses](results-map.md) · [Reproduction guide](reproduction.md) · **Data sources** · [Downloads](../DOWNLOADS.md)

This release contains derived statistics, model-level scores and the plotting values required for the paper. [Cohorts](../data/reference/publication/cohorts.csv) identifies the unit and the selection for each biological analysis. [Source keys](../data/reference/publication/tables/Source_keys.csv) identifies the exact numerical inputs used to assemble the panels.

## Original sources

| Analysis | Provider and record | Inputs needed for a new fit |
| --- | --- | --- |
| Reliability | [DANDI 001075, 0.240930.1859](https://dandiarchive.org/dandiset/001075/0.240930.1859) | Wild-type calcium recordings |
| Vision | [TVSD](https://doi.org/10.12751/g-node.hc7zlv), [THINGS-EEG2](https://osf.io/3jk45/) | Image identities and features, trial responses and folds |
| Discrimination | [IBL](https://www.internationalbrainlab.com/), [DANDI 000409](https://dandiarchive.org/dandiset/000409) | CSH025, 12 August 2020, events and region-labelled units |
| Action selection | [Chang et al.](https://zenodo.org/records/11176244), [DANDI 000232](https://dandiarchive.org/dandiset/000232) | Processed recordings, session metadata, matched conditions |
| Accumulation | [Rat B068](https://github.com/Brody-Lab/DePasquale-eLife-2024), [H](https://zenodo.org/records/6555461), [Jones](https://zenodo.org/records/13207505) | Evidence labels, trial timing and simultaneous units |
| Maintenance and updating | [DANDI 000009](https://dandiarchive.org/dandiset/000009), [Allen Dynamic Routing](https://github.com/AllenInstitute/dynamic_routing_analysis) v0.0.303 | Instructed side, rule, response times and regional activity |
| Mouse stimulation | [DANDI 000458, 0.230317.0039](https://doi.org/10.48324/dandi.000458/0.230317.0039) | Pulse events, state labels, spike times, simultaneous populations |
| Responsiveness and primate state | [OpenNeuro ds006623 v1.0.0](https://openneuro.org/datasets/ds006623/versions/1.0.0), [NeuroTycho](https://neurotycho.org/) George | Phase, dose, usable windows and eye condition |
| Sleep | [OpenNeuro ds006366 v1.0.1](https://openneuro.org/datasets/ds006366/versions/1.0.1), [HMC v1.1](https://doi.org/10.13026/t79q-fr32) | Channels, valid epochs, scoring and matched windows |
| Cerebellar intervention | [DANDI 000007, 0.220126.1903](https://dandiarchive.org/dandiset/000007/0.220126.1903) | Trial codes, instructed side, behaviour and ALM activity |
| Language adaptation | [Qwen2.5 family](https://huggingface.co/Qwen) | Exact checkpoint, tokenizer, adapters and evaluation items |

These are provenance links. Request access and check the applicable version, attribution, data-use conditions and redistribution rights with each provider. A link to a task implementation does not supply the original recording release. The [species inventory](../data/reference/publication/tables/Table1_species.csv) documents descriptive coverage at the time of the paper analysis. It does not claim matched inference for every species.

## Distribution boundary

The [MIT license](../LICENSE) covers original software contributed to this project. Original data, images, software dependencies, model weights and tokenizers remain subject to their respective providers’ terms. No third-party weights or raw recordings are bundled.

The visual plots retain only prediction gains in a shared anonymous plotting order. There is no lookup key. Mouse codes can be local to an analysis. Do not join them across files using an ordinal alone. No participant demographics, clinical records, original stimuli, protected outcomes, training checkpoints, private documents or analysis infrastructure are required by the replay.

The [manuscript figures](paper_figures/README.md) include author-supplied concept artwork and numerical plots. MIT covers project code only. The PNGs, concepts and underlying measurements are outside that software licence. The original plotting inputs for S1b and S1c retain anonymous plotting positions and prediction gains only.

## Unit selection

[Supplementary Figure 7](unit-sampling.md) uses derived mouse-level and region-level scores from Allen Dynamic Routing, IBL and DANDI 000458. The [draw tables](../data/aggregates/unit_sampling) contain no raw spike trains. The additional analyses reuse the original animals.

## Supplementary Figure 2e

The [32-channel replay guide](george.md) links to the separate CC0 release asset with 68 original NeuroTycho files. It explains how to reproduce both values from one macaque and why channel selection limits their interpretation.

The authors’ original aggregate data and figures are available under [CC BY 4.0](../data/LICENSE.md). Third-party materials retain their original terms. The separately distributed [NeuroTycho subset](george.md) retains its CC0 dedication.

## Human-derived statistical inputs

The companion includes record-level sleep summaries and participant-level prediction scores for groups 02, 08 and 11. See [attribution, source versions, modifications and terms](../data/DERIVATIVES.md). The three CSVs travel with the code. The original recordings, image files and identity crosswalks are excluded.
