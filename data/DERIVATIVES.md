# Human-derived measurements and attribution

[Data licence](LICENSE.md) · [Study sources](../docs/data-availability.md) · [Replay commands](../docs/upstream.md)

The NMAS contributors at HZNU-DoC-Lab calculated the statistical inputs below. They apply [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/legalcode.en) to their original contributions. The source terms below remain in effect. Credit the source authors and NMAS, identify the version used and describe further changes. The original providers do not endorse this analysis. The licences carry no warranties and do not grant rights over personal information or third-party photographs.

Each table uses local codes for matching repeated observations. The same number in different cohorts has no common meaning. These codes are not a key to participant identities. The tables contain no recordings, images, original subject labels, contact details, dates or demographic profiles. Do not attempt to identify participants. The [input contract](../src/neural_manifolds/input-contract.json) fixes the exact rows, fields and byte identities used for inference.

## 02 · Visual transfer

[visual.csv](upstream/visual.csv) contains 20 rows. The same ten human participants were evaluated separately for macaques F and N. For 178 shared stimuli we computed image and neural dissimilarities and fitted held-out image predictions. The exported quantities are baseline, augmented and mismatched prediction errors and a rank correlation. The independent human sample is ten. Neither the images nor the EEG and macaque time series are included.

- Paolo Papale and Pieter Roelfsema, [TVSD](https://doi.org/10.12751/g-node.hc7zlv), G-Node, 15 November 2024. [Provider licence](https://doi.gin.g-node.org/10.12751/g-node.hc7zlv/) · CC BY 4.0.
- Alessandro T. Gifford, Kshitij Dwivedi, Gemma Roig and Radoslaw M. Cichy, [THINGS-EEG2](https://osf.io/3jk45/), [NeuroImage (2022)](https://doi.org/10.1016/j.neuroimage.2022.119754). The [OSF project record with its licence](https://api.osf.io/v2/nodes/3jk45/?embed=license) specifies CC BY 4.0. The underlying THINGS stimulus collection is described by [Hebart et al. (2019)](https://doi.org/10.1371/journal.pone.0223792). Obtain any stimuli from their providers under the applicable terms.

## 08 · Responsiveness and recovery

[human.csv](upstream/human.csv) contains 92 held-out loss rows for 11 participants, including five with an eligible recovery endpoint. Each row gives the target, dose-control indicator and four model losses. We extracted features from eligible imaging windows, fitted models excluding each participant in turn and retained loss values. The statistics first average repeated measurements within a participant and analysis condition.

Zirui Huang et al., [Michigan Human Anesthesia fMRI Dataset-1, OpenNeuro ds006623 v1.0.0](https://doi.org/10.18112/openneuro.ds006623.v1.0.0). The [versioned metadata](https://raw.githubusercontent.com/OpenNeuroDatasets/ds006623/1.0.0/dataset_description.json) specify [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). The original data remain under CC0. Please cite the studies requested by the authors, Huang et al. in [Scientific Reports (2018)](https://doi.org/10.1038/s41598-018-31436-z), [Cell Reports (2021)](https://doi.org/10.1016/j.celrep.2021.109081) and [NeuroImage (2021)](https://doi.org/10.1016/j.neuroimage.2021.118042).

## 11 · Human sleep

[HMC.csv](upstream/HMC.csv) contains summaries for 142 recordings. We matched wake and sleep epochs within each recording using log EMG, obtaining 3,007 pairs from 13,090 eligible windows. The table gives counts, sleep-minus-wake differences before and after matching and their changes. Neither epochs nor pair counts are treated as independent participants.

Diego Alvarez-Estevez and Roselyne Rijsman, [Haaglanden Medisch Centrum sleep staging database, v1.1](https://doi.org/10.13026/t79q-fr32), PhysioNet (2022), RRID SCR_007345. [PhysioNet licence](https://physionet.org/content/hmc-sleep-staging/view-license/1.1/) · CC BY 4.0. Cite the [original study (2021)](https://doi.org/10.1371/journal.pone.0256111) and the [PhysioNet platform paper](https://doi.org/10.1038/s44360-026-00096-z).

## Recalculate these three groups

In the [prepared working directory](../docs/runtime.md) with the statistics dependencies installed, run

```bash
python -B -m neural_manifolds.upstream data/upstream outputs/three --only 02 08 11
```

This estimates the group statistics without downloading the recordings. For a new extraction use the [provider-input instructions](../docs/upstream.md#rebuild-selected-measurements). Original preprocessed arrays, timing metadata and balanced epoch features are needed for those earlier steps. This replay does not redo raw signal preprocessing.
