[Original command paths / 原始命令路径](runtime.md)

# Supplementary Figure 2e · Macaque electrocorticography

[English](../README.md) · [中文](../README.zh-CN.md) · [Methods](methods.md) · [Figures and analyses](results-map.md) · [Reproduction guide](reproduction.md) · [Data sources](data-availability.md) · [Downloads](../DOWNLOADS.md)

[Download the 32-channel subset](https://github.com/HZNU-DoC-Lab/neural-manifolds-across-species-companion/releases/download/v0.1.0/George-20120731PF-S2e-32ch.zip) · [File checksums](../data/aggregates/george-files.csv) · [State estimates](../data/aggregates/george-states.csv) · [Plotted differences](../data/reference/publication/source/S2e.csv)

## Data and reuse

Toru Yanagawa, Laboratory for Adaptive Intelligence, BSI, RIKEN, [NeuroTycho, Anesthesia and Sleep](https://neurotycho.org/anesthesia-and-sleep-task). George, 31 July 2012, propofol, recording 20120731PF. [NeuroTycho](https://neurotycho.org/) dedicates its downloadable data to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). This dedication applies to the source data. The project's MIT licence covers the replay code.

The separate release asset contains 68 original MAT files from Sessions 1 and 2, each with 32 channel files, Condition.mat and ECoGTime.mat. The ZIP has been repacked. Each member retains its original path and bytes. We verified the file sizes and CRC-32 values against the original ZIP directory and SHA-256 hashes against the acquisition records. The full recording has 128 channels per session. Session 3 does not contribute to panel e.

## Replay from the original samples

From the repository root, in the statistical replay environment, install SciPy and supply the path to the ZIP. No extraction is needed.

```bash
python -m pip install scipy==1.17.0
python publication/george.py George-20120731PF-S2e-32ch.zip
```

The script reads the original condition indices as one-based and checks them against the time vector. It takes the first 60,000 samples at 1 kHz in each state. Effective dimensionality is the squared sum of channel covariance eigenvalues divided by the sum of their squares.

| State | Session | First to last sample (s) | Effective dimensionality |
| --- | --- | --- | --- |
| Awake, eyes closed | 1 | 996.096–1056.095 | 1.388134 |
| Awake, eyes open | 1 | 6.439–66.438 | 1.474162 |
| Propofol | 2 | 784.951–844.950 | 2.887329 |

Subtracting each awake estimate from the same propofol estimate gives +1.499195 and +1.413167. The script checks both plotting tables. Panel e uses the value column only. The historical recovery column is outside this comparison.

## Scope

During data acquisition, the download script sorted the original channel filenames lexicographically and retrieved the first 32 (IDs 1, 10–12 and 100–127). It reused the same IDs across sessions. This deterministic subset provides no guarantee of representative spatial coverage. We could not retrieve the other 96 channels per session for reanalysis. Sensitivity to alternative subsets and the result for the full array remain unknown. Both points describe one macaque. The resampling checks in Supplementary Fig. 7 concern mice.
