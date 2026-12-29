# Methods

[Upstream replay](upstream.md) · [Panel and table commands](replay-map.csv) · [Seed inference and checkpoint selection](replay.md)

[English](../README.md) · [中文](../README.zh-CN.md) · **Methods** · [Figures and analyses](results-map.md) · [Reproduction guide](reproduction.md) · [Data sources](data-availability.md) · [Downloads](../DOWNLOADS.md)

The [results map](results-map.md) connects each comparison to its figure. The [cohort table](../data/reference/publication/cohorts.csv) identifies the sampling units.

## Observations and predictions

We ask how well the relations among conditions correspond across systems. Distances describe pairs of conditions. Inference uses the person, mouse, record or training seed identified in the [comparison register](../data/reference/publication/tables/Table1.csv). Distances that share an image, electrodes, repeated sessions, windows and multiple models predicting the same animal do not supply additional animals.

**Vision.** The shared set has 178 images. Human EEG dissimilarities are the target. Predictions use image features alone or include macaque inferior temporal responses. The evaluation holds out a participant and image fold. Average error reductions within participant before comparing people. The 3,080 evaluated pairs per person share stimuli. Both macaques use the same people. Shuffled image identity tests correspondence. The two gains and rank correlation each enter the respective macaque's correction family.

**Operations.** Correct action-selection trials form four cells from rule and stimulus sign. For each of 59 architecture–seed combinations select the alternative with the largest average correlation on the other 11 mice. Take the difference for the omitted mouse and average within that mouse. Estimates condition on the fitted folds, which overlap. The six panels of the underlying action matrix cover the full pool, balanced trials and four strengths. Proximity in accuracy, log effective dimension and split reliability still leaves an accuracy gap. The accuracy-only comparison uses the nearest alternative, without requiring exact equality. For accumulation, the rat-selected alternative remains fixed for each macaque. The maintenance test measures instructed-side decoding during the delay. It cannot quantify a same-operation transfer advantage.

## Brain state

Stimulus location, depth, current and recording region are paired within mouse. Baseline spans −500 to 0 ms and response 25 to 500 ms relative to stimulation. Subtract baseline to obtain the net response. The recovery subset and the adjusted subset overlap the 17 mice. The adjusted analysis uses 233 observations from 15 mice under common support, with current, depth, stimulation site, recording region and local status as covariates. Its reported REML contrasts use mouse jackknife standard errors and t intervals.

We compare native awake recordings, thinned awake recordings and isoflurane. Each of 32 thinning draws retains spikes with probability min(1, anaesthetised rate / awake rate) in the corresponding condition and window. Target rates above the original cannot be reproduced by thinning. We compare the fixed awake decoder with state-specific refits. A readable signal does not establish equivalence. The propagation model uses synchronous populations in secondary motor cortex and lateral dorsal thalamus, with separate pulses supplying features and outcomes.

Coordination gain (ΔC) measures the held-out loss reduction when coordination enters alongside local information, geometry and covariates. Compare baseline, local, coordination and joint models on the same held-out units. Positive gain indicates lower error. Human log loss and mouse scaled squared error use different units. The simulations have known mechanisms and assess classification ambiguity. Sleep analyses average matched windows within recording and, for mice, within animal. Human N2 and mouse NREM use different signals and window lengths.

## Training and intervention

Across 299 reference runs, average over available families within operation and seed. Causal temporal convolutional networks use 32 channels, nine dilated residual layers and three temporal taps. AdamW uses a learning rate of 0.0003, weight decay 0.01 and batches of 128 independently generated training trials. Evaluation uses separate validation inputs matched by operation and seed. Checkpoints correspond to initialisation, 1,000 and 100,000 updates. Average distance ranks over available families to construct the references. Figure 3f holds the final network fixed and varies the reference. Figure 3g holds the trained reference fixed and varies the network checkpoint.

For each of two architectures and two operations we retain all 20 seeds. Compare exchange reduction, timing perturbations, local coding-subspace removal, generic perturbation and restoration where recorded. Full communication interruption suppresses both messages. Restoration releases the cut without replaying the stimulus. Memory content means sample sign. Accumulation content means required choice. The decoding trials and the behavioural probes are paired by model only. Strict balance requires matching activity variance, perturbation size and performance loss. Supplementary Fig. 6a–c uses a separate two-measure calibration.

The readout is restricted to module B at first report. Fit on 1,024 separate trials (stream 51001) with frozen recurrent weights. Centred orthogonal Procrustes maps cut states to intact states and retains the original output weights. The supplementary ridge fit predicts three-way targets with a unit penalty and unpenalised intercept. Sham fits permute target rows without fixed points using seed 51002 plus model seed. Repeated class labels can still coincide. Stream 999 supplies 32 evaluation probes, stream 1001 supplies 512 basis trials and the last 512 trials of stream 1002 supply additional probes for the same adapters. No intact evaluation state is supplied to a rescue. The mouse benchmark compares absolute discrepancies in behaviour, fixed choice decoding and refitted choice decoding, averaged across endpoints.

## Inference

We report marginal 95% intervals and two-sided paired tests. The TCN, ability-matched action and operating-point replays resample independent pairs 5,000 times (NumPy default_rng, seed 0, original row order), take percentile limits and enumerate sign flips. The readout tests use 5,000 paired seed bootstrap draws followed by 9,999 random sign flips in the same generator stream, reset to seed 0 for each test. See the [five contrasts](replay.md). The released P values retain each original Holm family, including the five planned primary, 35 additional original-probe and 40 additional-bank readout contrasts. Eight restoration comparisons have no observed counterpart. The extended action family and the extended thinning family are reported alongside the original adjustments. A marginal interval can exclude zero while an adjusted test remains inconclusive. No result here establishes equivalence by failing to reject a difference.

The [analysis-figure notes](analysis-notes.md) describe the separate numbering for the 21 additional figures.
