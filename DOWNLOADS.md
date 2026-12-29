# Downloads

[English](README.md) · [中文](README.zh-CN.md) · [Methods](docs/methods.md) · [Figures and analyses](docs/results-map.md) · [Reproduction guide](docs/reproduction.md) · [Data sources](docs/data-availability.md) · **Downloads**

## [v0.1.0](https://github.com/HZNU-DoC-Lab/neural-manifolds-across-species-companion/releases/tag/v0.1.0)

[Complete ZIP](https://github.com/HZNU-DoC-Lab/neural-manifolds-across-species-companion/releases/download/v0.1.0/NMAS-v0.1.0.zip) · [SHA-256](https://github.com/HZNU-DoC-Lab/neural-manifolds-across-species-companion/releases/download/v0.1.0/SHA256SUMS.txt) · [Data terms](data/LICENSE.md)

Source files · [NMAS-Source-Data.zip](https://github.com/HZNU-DoC-Lab/neural-manifolds-across-species-companion/releases/download/v0.1.0/NMAS-Source-Data.zip)

Extract the named ZIP and run `python -B run.py verify` from its root. SHA256SUMS.txt covers the uploaded files, excluding itself. GitHub also generates separate source archives.

解压本版完整 ZIP，在根目录运行 `python -B run.py verify`。摘要清单覆盖上传附件，不含自身。GitHub 自动生成的源码包单独提供。

## Files and resources

[George recording subset · CC0](https://github.com/HZNU-DoC-Lab/neural-manifolds-across-species-companion/releases/download/v0.1.0/George-20120731PF-S2e-32ch.zip) · [Source and scope](docs/george.md) · [ZIP checksums](https://github.com/HZNU-DoC-Lab/neural-manifolds-across-species-companion/releases/download/v0.1.0/SHA256SUMS)

Use the Source Data archive for the plotted values and the repository archive for code, tests and figure sources.

[Source Data ZIP](https://github.com/HZNU-DoC-Lab/neural-manifolds-across-species-companion/releases/download/v0.1.0/NMAS-Source-Data.zip) · [Column guide](docs/Guide.txt) · [Packaging script](scripts/build_source_data.py)

[Release v0.1.0](https://github.com/HZNU-DoC-Lab/neural-manifolds-across-species-companion/releases/tag/v0.1.0) · [Complete repository ZIP](https://github.com/HZNU-DoC-Lab/neural-manifolds-across-species-companion/archive/refs/tags/v0.1.0.zip) · [SHA-256 file inventory](MANIFEST.csv)

| Material | Where to start |
| --- | --- |
| Study comparisons | [18 comparisons](data/reference/publication/tables/Table1.csv) |
| Paper figures | [Four main and seven supplementary figures](docs/results-map.md) · [83 CSVs](data/panels) · [Original figure scripts](docs/paper_figures/README.md) |
| Supplementary tables | [CSV tables](data/reference/publication/tables) · [input keys](data/reference/publication/tables/Source_keys.csv) |
| Further analysis | [21 plots](figures/analysis) · [source tables](data/aggregates/figures) · [statistical checks](data/aggregates/checks) |
| Run locally | [Instructions](docs/reproduction.md) · [Expected results](data/reference) |

The complete archive contains the scripts and their offline inputs. Extract it before running the commands. The [source guide](docs/data-availability.md) lists upstream data separately.

## Supplementary Figure 2e

The [32-channel replay guide](docs/george.md) links to the separate CC0 release asset with 68 original NeuroTycho files. It explains how to reproduce both values from one macaque and why channel selection limits their interpretation.

## Release checksums

Use the [SHA-256 manifest](https://github.com/HZNU-DoC-Lab/neural-manifolds-across-species-companion/blob/v0.1.0/MANIFEST.csv) to check the files in the [v0.1.0 snapshot](https://github.com/HZNU-DoC-Lab/neural-manifolds-across-species-companion/tree/v0.1.0).

[Code license](LICENSE) · [Aggregate data and figures](data/LICENSE.md)

## Human-derived statistical inputs

The companion includes record-level sleep summaries and participant-level prediction scores for groups 02, 08 and 11. See [attribution, source versions, modifications and terms](data/DERIVATIVES.md). The three CSVs travel with the code. The original recordings, image files and identity crosswalks are excluded.
