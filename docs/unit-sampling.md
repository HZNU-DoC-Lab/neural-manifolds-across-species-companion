# Supplementary Figure 7 | Unit sampling

We retained the original analyses in Fig. 1d,j, Fig. 2i and Supplementary Table 1 (03, 07, 09). These post hoc checks use the same animals, trials, models and partitions. They are not additional independent validations.

| Panel | Derived input | What is compared |
| --- | --- | --- |
| a | [Updating](../data/unit_sampling/updating.csv) | Three mice, MOs and ACAd. Same task minus best alternative, averaged across mice. Original 72 units, all 539. The six comparisons use best, mean of alternatives, shuffled, cue, rule and required action. |
| b | [Discrimination](../data/unit_sampling/discrimination.csv) | Four shared conditions in CSH025. One session, two probes, eight regions with at least 12 eligible units each. LH and RSPagl5 came from the second probe. Compare the same task with the best or mean alternative. Correlations use spike counts. |
| c,d | [Propagation](../data/unit_sampling/propagation.csv) | Eight mice. MNG and MNGC are held-out scaled losses without and with coordination. Their difference is positive for an improvement. All 575 MOs and 469 LD units enter the full analysis, compared with 192 original units. Both source and target sets vary. The analysis includes M2 and all other mice. |

Draw −1 denotes the original selection where available, 0 denotes all eligible units and 1–1000 identify random draws. Mouse labels are local to each analysis. The mouse-level means give each animal equal weight. The region-level results come from one mouse. The best alternative is a stringent descriptive benchmark selected within each comparison, not an independently selected model.

We sampled 12 units without replacement per region per mouse in each draw, holding the selection fixed across conditions. The generators used PCG64 with base seed 20261223 and source and stratum indices. In discrimination the second probe added no units to the original six regions. We therefore added the common-size check after inspecting coverage and the full results. MB has exactly 12 units and VPL has 13, allowing one and thirteen distinct sets, respectively. Values can recur across draws.

Run `python publication/unit_sampling.py` for estimates and `python reproduce.py --tables-only` to rebuild and compare the four panels. Run `python paper_figures/render.py` in the [artwork environment](../paper_figures/README.md) to draw the figure and `python source_data/build.py` for the journal archive. The CSVs support replay from derived scores, not reconstruction of the spike processing, model fits or random subsets from raw recordings. Those steps require the [original sources](data-availability.md), unit masks, reference models and frozen partitions.

The central 95% range across draws describes the effects of unit selection. Animal intervals condition on the fitted predictions and use 5,000 equal-weight bootstrap resamples (seed 0). Tests enumerate two-sided sign flips by mouse. The six updating contrasts use Holm adjustment. The supplementary propagation P value is unadjusted. The original primary families remain unchanged.
