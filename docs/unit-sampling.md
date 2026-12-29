# Supplementary Figure 7 · Unit sampling

[English](../README.md) · [中文](../README.zh-CN.md) · [Methods](methods.md) · [Figures and analyses](results-map.md) · [Reproduction guide](reproduction.md) · [Data sources](data-availability.md) · [Downloads](../DOWNLOADS.md)

We retained the original analyses in Fig. 1d,j, Fig. 2i and Supplementary Table 1 (03, 07, 09). These post hoc checks use the same animals, trials, models and partitions. They are not additional independent validations.

| Panel | Derived input | What is compared |
| --- | --- | --- |
| a | [Updating](../data/aggregates/unit_sampling/updating.csv) | Three mice, MOs and ACAd. Same task minus best alternative, averaged across mice. Original 72 units, all 539. The six comparisons use best, mean of alternatives, shuffled, cue, rule and required action. |
| b | [Discrimination](../data/aggregates/unit_sampling/discrimination.csv) | Four shared conditions in CSH025. One session, two probes, eight regions with at least 12 eligible units each. LH and RSPagl5 came from the second probe. Compare the same task with the best or mean alternative. Correlations use spike counts. |
| c,d | [Propagation](../data/aggregates/unit_sampling/propagation.csv) | Eight mice. MNG and MNGC are held-out scaled losses without and with coordination. Their difference is positive for an improvement. All 575 MOs and 469 LD units enter the full analysis, compared with 192 original units. Both source and target sets vary. The analysis includes M2 and all other mice. |

Draw −1 denotes the original selection where available, 0 denotes all eligible units and 1–1000 identify random draws. Mouse labels are local to each analysis. The mouse-level means give each animal equal weight. The region-level results come from one mouse. The best alternative is a stringent descriptive benchmark selected within each comparison, not an independently selected model.

We sampled 12 units without replacement per region per mouse in each draw, holding the selection fixed across conditions. The generators used PCG64 with base seed 20261223 and source and stratum indices. In discrimination the second probe added no units to the original six regions. We therefore added the common-size check after inspecting coverage and the full results. MB has exactly 12 units and VPL has 13, allowing one and thirteen distinct sets, respectively. Values can recur across draws.

Run `python publication/unit_sampling.py` for estimates and `python reproduce.py --tables-only` to rebuild and compare the four panels. Run `python paper_figures/render.py` in the [artwork environment](paper_figures/README.md) to draw the figure and `python source_data/build.py` for the journal archive. The CSVs support replay from derived scores, not reconstruction of the spike processing, model fits or random subsets from raw recordings. Those steps require the [original sources](data-availability.md), unit masks, reference models and frozen partitions.

The central 95% range across draws describes the effects of unit selection. Animal intervals condition on the fitted predictions and use 5,000 equal-weight bootstrap resamples (seed 0). Tests enumerate two-sided sign flips by mouse. The six updating contrasts use Holm adjustment. The supplementary propagation P value is unadjusted. The original primary families remain unchanged.


## Optional check from the earlier intermediate tables

Run `python -m pip install scipy==1.17.0 scikit-learn==1.8.0` in the statistics environment. Then run `python -m neural_manifolds.sampling_inputs ROOT` with lawful access to the original intermediate exports. The exported files below are external. The command reads them locally and prints aggregate checks.

| Relative input | Check |
|---|---|
| Allen/blocks.csv.gz | Average the three block pairs in MOs and ACAd within animal and draw. |
| IBL-panel.csv.gz | Select the counts transform and map legacy and full to draws −1 and 0. |
| DANDI/per-animal.csv | Compare MNG and MNGC by draw and anonymous mouse for all draws. |
| DANDI/differences.csv.gz | For draws −1 and 0, refit the four nested models using eight animal folds. Check held-out losses and both increments to absolute tolerance 1e−9. |

Use CSV headers as in the [input checker](../src/neural_manifolds/sampling_inputs.py). The original and all-unit propagation estimates use the same nuisance terms (pre, variability, covariate_current, log_count, local), geometry (pr, info), coordination (native) and endpoint (ld). The 1,000 subsamples use stored predictions. The initial generator keys were [20261223, 1, sorted area index] for discrimination, [20261223, 2, original animal number, area index] for updating (MOs then ACAd), and [20261223, 3, original animal number] for propagation (MOs then LD in one stream). These keys alone cannot recover the groups without the original ordering and quality masks.
