# Analysis figures F1–F21

[English](../README.md) · [中文](../README.zh-CN.md) · [Methods](methods.md) · [Figures and analyses](results-map.md) · [Reproduction guide](reproduction.md) · [Data sources](data-availability.md) · [Downloads](../DOWNLOADS.md)

These labels refer only to the [additional figures](../figures/analysis). For the paper see the [results map](results-map.md).

## Images and operations

The macaque-to-human comparison pairs 178 shared images between TVSD and THINGS EEG2. The macaques were evaluated separately against the same human data. A positive number is a reduction in error. The two estimates share participants and cannot be treated as independent replications.

In F7, one row per mouse pairs the same-operation correlation with a competing operation chosen without that mouse. The initial adjusted probability for the −0.324 contrast was 0.005859. With the larger sensitivity family in F10 the estimate stays fixed and the adjusted probability becomes 0.052734. A different comparator, chosen for proximity in accuracy, log effective dimension and split reliability, changes the estimate itself to −0.024. The latter pair still differed by 18.53 percentage points in accuracy. Intervals condition on fitted folds.

## State and stimulation

F1 pairs wakefulness and isoflurane within 17 mice. F2 uses nine with recovery data. These samples overlap. Each mouse has equal weight. The baseline covers −500 to 0 ms and the response covers 25 to 500 ms. Net firing is response minus baseline. F3 reports regional estimates. F4 adjusts within common support, so its sample sizes and estimates differ from F1.

F8 uses 32 thinning draws. Awake spikes were retained with probability min(1, anaesthetized rate / awake rate) within each source condition, separately by window. Matching means cannot restore cell identity. In the ten-mouse refit comparison, the mean accuracy difference between anaesthesia and thinning was −0.164 (Holm P = 0.26562). In eight synchronous mice the estimated gain from coordination was −0.160. Restriction to seven animals with attainable rates gave −0.103. Both intervals include zero.

F9 contains simulations only. Of 500 simulated exchange disruptions, 219 were labelled correctly and 223 were classified as matched information loss. These simulations diagnose ambiguity in the method and never contribute to biological sample counts.

## Models and interventions

F12 contains 299 model rows. Match seeds within task across architectures. Of 745 pairs, 477 have zero accuracy gap. The 210 comparisons share models. A nonsignificant result cannot establish equivalence.

For F13 and F15, select full-dose rows before release and the intact reference. Pair by family, task and seed. The local readout averages refit_A and refit_B. F15 subtracts the equal-rank random arm from the local span arm. Four cells each have 20 seeds. Lower decodability survives Holm correction in all four. A drop in task accuracy survives in three. Missing coordination at intermediate doses remains missing.

F6 and F14 retain earlier rescue conditions measured in percent. A is intact, B is cut, C1 is alignment, C2 is a linear readout, D2 is sham and E is reconnection. Accumulation lacks reconnection data. F14B shows three biological prediction comparisons for each site and stimulation code. Keep those effects separate from model accuracy.

The comparison register retains the original endpoints. The supplemental exchange-minus-span interactions use a separate calibration and pairing. Compare their definitions before comparing signs. The exported intervals and raw P values are inherited. The local checks recalculate Holm adjustments within the original 134 endpoint, four interaction and 210 architecture tests.

[Source tables](../data/aggregates/figures) · [Reproduction](reproduction.md)

## V11 supplement

F16 identifies the question and unit for each study. F17 reports the baseline and shuffled-identity gains in prediction error separately from correlation. F18 reuses the same mice across comparator choices. The underlying 13 contrasts use the full correction family, including panels omitted from the display. The single-macaque comparisons in [lip-controls.csv](../data/aggregates/checks/lip-controls.csv) have no population interval.

F19 and the 512-probe check bank use different items. Pair the same model and seed within each bank. Method 1 aligns representations and method 2 learns a linear behavioural readout. The three Holm families retain all planned slots (5, 35, 40), including missing restoration comparisons. The four calibration-eligible models in F20 all enter the supplemental analysis. A later loss of balance does not exclude a seed. F13 exchange minus none is the cut contrast. Span minus none measures local coding-direction removal. The joint summary supplies the original marginal intervals for coordination. No P values were borrowed across interventions.

F21 compares a new temporal convolutional family on familiar development probes to existing families. Pair all metrics within operation and seed. In the trained-reference comparison keep the trained TCN fixed. Subtract its rank correlation with the old untrained reference from its correlation with the trained reference. For transfer change, hold the trained reference fixed and compare final and initial TCN representations. The references are averages of distance ranks across available families. The two contrasts answer different questions.

For V11 matched actions, two-measure operating points and TCN tests the replay uses 5,000 resamples of paired differences (NumPy default_rng seed 0 in source order), percentile intervals, exact two-sided sign flips and within-family Holm adjustment. The supplementary estimates are exploratory. No protected outcomes enter the review.
