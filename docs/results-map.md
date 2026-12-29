# Figures and analyses

[Upstream replay](upstream.md) · [Panel and table commands](replay-map.csv) · [Seed inference and checkpoint selection](replay.md)

[English](../README.md) · [中文](../README.zh-CN.md) · [Methods](methods.md) · **Figures and analyses** · [Reproduction guide](reproduction.md) · [Data sources](data-availability.md) · [Downloads](../DOWNLOADS.md)

The [manuscript figures](paper_figures/README.md) and the [additional analyses](analysis-notes.md) use different numbering. Use the panel links below to locate the source tables.

[Source Data ZIP](https://github.com/HZNU-DoC-Lab/neural-manifolds-across-species-companion/releases/download/v0.1.0/NMAS-Source-Data.zip) · [Column guide](Guide.txt) · [Build instructions](reproduction.md#journal-source-data)

[83-panel index](../data/panels/Code/panels.csv) · [Source keys and hashes](../data/reference/publication/tables/Source_keys.csv)

## Paper figures

The eleven PNGs are the images embedded in the manuscript and supplement. Each letter opens the corresponding plotting CSV. For panels 1a–4a, the [artwork](../figures/artwork) supplies the image and the CSV describes its content. Use the [authors’ scripts](paper_figures/README.md) to regenerate PDF, SVG and PNG files.

| Figure | Question or measure | Files | Panel source tables |
| --- | --- | --- | --- |
| F1 | Visual correspondence and task matching | [PNG](../figures/main/F1.png) | [a](../data/panels/F1a.csv) · [b](../data/panels/F1b.csv) · [c](../data/panels/F1c.csv) · [d](../data/panels/F1d.csv) · [e](../data/panels/F1e.csv) · [f](../data/panels/F1f.csv) · [g](../data/panels/F1g.csv) · [h](../data/panels/F1h.csv) · [i](../data/panels/F1i.csv) · [j](../data/panels/F1j.csv) |
| F2 | Neural activity across states | [PNG](../figures/main/F2.png) | [a](../data/panels/F2a.csv) · [b](../data/panels/F2b.csv) · [c](../data/panels/F2c.csv) · [d](../data/panels/F2d.csv) · [e](../data/panels/F2e.csv) · [f](../data/panels/F2f.csv) · [g](../data/panels/F2g.csv) · [h](../data/panels/F2h.csv) · [i](../data/panels/F2i.csv) · [j](../data/panels/F2j.csv) |
| F3 | Learning across architectures | [PNG](../figures/main/F3.png) | [a](../data/panels/F3a.csv) · [b](../data/panels/F3b.csv) · [c](../data/panels/F3c.csv) · [d](../data/panels/F3d.csv) · [e](../data/panels/F3e.csv) · [f](../data/panels/F3f.csv) · [g](../data/panels/F3g.csv) · [h](../data/panels/F3h.csv) · [i](../data/panels/F3i.csv) · [j](../data/panels/F3j.csv) |
| F4 | Communication and functional rescue | [PNG](../figures/main/F4.png) | [a](../data/panels/F4a.csv) · [b](../data/panels/F4b.csv) · [c](../data/panels/F4c.csv) · [d](../data/panels/F4d.csv) · [e](../data/panels/F4e.csv) · [f](../data/panels/F4f.csv) · [g](../data/panels/F4g.csv) · [h](../data/panels/F4h.csv) · [i](../data/panels/F4i.csv) · [j](../data/panels/F4j.csv) |
| S1 | Reliability and control selection | [PNG](../figures/supplementary/S1.png) | [a](../data/panels/S1a.csv) · [b](../data/panels/S1b.csv) · [c](../data/panels/S1c.csv) · [d](../data/panels/S1d.csv) · [e](../data/panels/S1e.csv) · [f](../data/panels/S1f.csv) · [g](../data/panels/S1g.csv) · [h](../data/panels/S1h.csv) · [i](../data/panels/S1i.csv) |
| S2 | Recovery, propagation and primate state | [PNG](../figures/supplementary/S2.png) | [a](../data/panels/S2a.csv) · [b](../data/panels/S2b.csv) · [c](../data/panels/S2c.csv) · [d](../data/panels/S2d.csv) · [e](../data/panels/S2e.csv) · [f](../data/panels/S2f.csv) |
| S3 | Similarity to the trained reference | [PNG](../figures/supplementary/S3.png) | [a](../data/panels/S3a.csv) · [b](../data/panels/S3b.csv) · [c](../data/panels/S3c.csv) · [d](../data/panels/S3d.csv) · [e](../data/panels/S3e.csv) · [f](../data/panels/S3f.csv) |
| S4 | Behaviour, local representations and coordination | [PNG](../figures/supplementary/S4.png) | [a](../data/panels/S4a.csv) · [b](../data/panels/S4b.csv) · [c](../data/panels/S4c.csv) · [d](../data/panels/S4d.csv) · [e](../data/panels/S4e.csv) · [f](../data/panels/S4f.csv) · [g](../data/panels/S4g.csv) · [h](../data/panels/S4h.csv) |
| S5 | Readout adaptation on two probe sets | [PNG](../figures/supplementary/S5.png) | [a](../data/panels/S5a.csv) · [b](../data/panels/S5b.csv) · [c](../data/panels/S5c.csv) · [d](../data/panels/S5d.csv) |
| S6 | Matched perturbations and biological prediction | [PNG](../figures/supplementary/S6.png) | [a](../data/panels/S6a.csv) · [b](../data/panels/S6b.csv) · [c](../data/panels/S6c.csv) · [d](../data/panels/S6d.csv) · [e](../data/panels/S6e.csv) · [f](../data/panels/S6f.csv) |
| S7 | [Unit sampling](unit-sampling.md) | [PNG](../figures/supplementary/S7.png) | [a](../data/panels/S7a.csv) · [b](../data/panels/S7b.csv) · [c](../data/panels/S7c.csv) · [d](../data/panels/S7d.csv) |

**Units.** Figure 1b and S1b–c use 1,000 times the raw error reduction. S6c multiplies its CSV values by 1,000 at display time. The other panels use the CSV units. In Figure 1g, Accuracy is the accuracy-only comparator. Figure 3h shows means, 3i the seed scatter and 3j the language results. Supplementary Fig. 2f uses 15 mice under common support. S3f contrasts the final and early checkpoints. Filled markers denote unchanged accuracy.

The [analysis redraws](../figures/review/figures) use a separate [numerical index](../data/reference/publication/panels.csv). In S2f the paper displays baseline and net changes. The analysis export also retains the total response. Figure 3h uses 150 checkpoint observations for the 15 plotted means. S1b–c have a common anonymous order within each series.

## Tables and comparisons

| Supplementary table | Files |
| --- | --- |
| 1 · Scope | [18 comparisons](../data/reference/publication/tables/Table1.csv) · [nine species](../data/reference/publication/tables/Table1_species.csv) · [cohort units and exclusions](../data/reference/publication/tables/Table1_cohorts.csv) |
| 2 · TCN learning | [20 contrasts](../data/reference/publication/tables/Table2.csv) · [50 runs](../data/aggregates/checks/tcn-seeds.csv) |
| 3 · Readout | [80 contrast slots](../data/reference/publication/tables/Table3.csv) · [seed data](../data/aggregates/figures/F19.csv) · [additional probes](../data/aggregates/checks/rescue-check.csv) |
| 4 · Local geometry | [Eight estimates](../data/reference/publication/tables/Table4.csv) · [intervention summaries](../data/aggregates/checks/cut-summary.csv) |

Table 1 supplies a public cohort summary. Detailed demographic records and the manuscript files are excluded. Blank table cells retain unavailable tests or contrasts.

| Comparison ID | Sample | Evidence in the paper or companion |
| --- | --- | --- |
| S1_atlas_reliability | 45 records | S1a |
| S1_cross_species_transfer | 2 macaques, 10 people | 1a–c, S1b–c |
| S2_discrimination | 1 mouse | 1d, S7b |
| S2_action_selection | 12 mice | 1e–g, S1d–h |
| S2_accumulation | 2 macaques, 1 reference rat | 1h, S1i |
| S2_maintenance | 24 mice | 1i |
| S2_updating | 3 mice | 1j, S7a |
| S3_human_behavior_delta_C | 11 people | 2h |
| S3_mouse_propagation_delta_C | 8 mice | 2i, S2d, S7c–d |
| S3_mouse_sleep | 55 mice | 2g |
| S3_human_sleep | 142 records | 2g |
| S3_recovery | 9 mice | 2b–e, S2a–c, S2f |
| S3_primate_expansion | 1 macaque | S2e |
| S4_trained_vs_untrained | 10 seeds per task | 3b |
| S4_architecture_generalization | 10 seeds per task | 3c–i, S3 |
| S4_language_transfer | 3 seeds per base | 3j |
| S5_intervention_by_outcome | 20 seeds per group | 4b–i, S4, S5, S6a–c, [interaction variants](../data/reference/publication/tables/Interaction_variants.csv) |
| S5_held_out_biological_profile | 13 mice, 6 conditions | 4j, S6d–f |

## Additional analysis figures

This is a separate numbering system. The analysis table F4, for example, supplies paper panel S2f. [Analysis notes](analysis-notes.md) explain the contrast definitions.

| Analysis | Topic | Source | Images |
| --- | --- | --- | --- |
| A01 | Awake and anaesthetized mice | [CSV](../data/aggregates/figures/F1.csv) | [PNG](../figures/analysis/F1.png) · [SVG](../figures/analysis/F1.svg) |
| A02 | Recovery in the three-state subset | [CSV](../data/aggregates/figures/F2.csv) | [PNG](../figures/analysis/F2.png) · [SVG](../figures/analysis/F2.svg) |
| A03 | Regional changes in net response (Hz) | [CSV](../data/aggregates/figures/F3.csv) | [PNG](../figures/analysis/F3.png) · [SVG](../figures/analysis/F3.svg) |
| A04 | Adjusted firing-rate contrasts (Hz) | [CSV](../data/aggregates/figures/F4.csv) | [PNG](../figures/analysis/F4.png) · [SVG](../figures/analysis/F4.svg) |
| A05 | Local decoding and remote prediction | [CSV](../data/aggregates/figures/F5.csv) | [PNG](../figures/analysis/F5.png) · [SVG](../figures/analysis/F5.svg) |
| A06 | Recovery on separate scales | [CSV](../data/aggregates/figures/F6.csv) | [PNG](../figures/analysis/F6.png) · [SVG](../figures/analysis/F6.svg) |
| A07 | Operation controls | [CSV](../data/aggregates/figures/F7.csv) | [PNG](../figures/analysis/F7.png) · [SVG](../figures/analysis/F7.svg) |
| A08 | Thinning as a firing-rate control | [CSV](../data/aggregates/figures/F8.csv) | [PNG](../figures/analysis/F8.png) · [SVG](../figures/analysis/F8.svg) |
| A09 | Which mechanisms can the simulation distinguish? | [CSV](../data/aggregates/figures/F9.csv) | [PNG](../figures/analysis/F9.png) · [SVG](../figures/analysis/F9.svg) |
| A10 | Sensitivity to comparator choice | [CSV](../data/aggregates/figures/F10.csv) | [PNG](../figures/analysis/F10.png) · [SVG](../figures/analysis/F10.svg) |
| A11 | Five operations and their observation units | [CSV](../data/aggregates/figures/F11.csv) | [PNG](../figures/analysis/F11.png) · [SVG](../figures/analysis/F11.svg) |
| A12 | Training and representation geometry | [CSV](../data/aggregates/figures/F12.csv) | [PNG](../figures/analysis/F12.png) · [SVG](../figures/analysis/F12.svg) |
| A13 | Full-dose perturbations | [CSV](../data/aggregates/figures/F13.csv) | [PNG](../figures/analysis/F13.png) · [SVG](../figures/analysis/F13.svg) |
| A14 | Rescue and biological prediction | [CSV](../data/aggregates/figures/F14.csv) | [PNG](../figures/analysis/F14.png) · [SVG](../figures/analysis/F14.svg) |
| A15 | Local removal minus equal-rank random removal | [CSV](../data/aggregates/figures/F15.csv) | [PNG](../figures/analysis/F15.png) · [SVG](../figures/analysis/F15.svg) |
| A16 | Five studies and their analysis units | [CSV](../data/aggregates/figures/F16.csv) | [PNG](../figures/analysis/F16.png) · [SVG](../figures/analysis/F16.svg) |
| A17 | Visual transfer · same ten people | [CSV](../data/aggregates/figures/F17.csv) | [PNG](../figures/analysis/F17.png) · [SVG](../figures/analysis/F17.svg) |
| A18 | Action selection · comparator sensitivity | [CSV](../data/aggregates/figures/F18.csv) | [PNG](../figures/analysis/F18.png) · [SVG](../figures/analysis/F18.svg) |
| A19 | Readout rescue with communication cut | [CSV](../data/aggregates/figures/F19.csv) | [PNG](../figures/analysis/F19.png) · [SVG](../figures/analysis/F19.svg) |
| A20 | Joint calibration and evaluation | [CSV](../data/aggregates/figures/F20.csv) | [PNG](../figures/analysis/F20.png) · [SVG](../figures/analysis/F20.svg) |
| A21 | Held architecture · 10 paired seeds per operation | [CSV](../data/aggregates/figures/F21.csv) | [PNG](../figures/analysis/F21.png) · [SVG](../figures/analysis/F21.svg) |

## Supplementary Figure 2e

The [32-channel replay guide](george.md) links to the separate CC0 release asset with 68 original NeuroTycho files. It explains how to reproduce both values from one macaque and why channel selection limits their interpretation.
