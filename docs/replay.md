# Reproducing the results

Run commands below in the [prepared working directory](runtime.md). From the checkout, run `python run.py prepare --out outputs/native` and then `cd outputs/native`. All paths in the command tables are relative to that directory.

[Panel and table index](replay-map.csv) · [Data access](data-availability.md) · [Protocol and inference](methods.md)

[Additional upstream statistics](upstream.md) · [Inputs and commands by analysis](upstream-map.csv)

## Three different checks

1. **L1 · Rendering.** In the artwork environment run `python paper_figures/render.py`. It rebuilds 4 main and 7 supplementary figures in PNG, PDF and SVG. The four a panels of Figures 1–4 use existing concept illustrations. Their CSVs describe layouts. The other 79 panels plot numerical data. Supplementary Figure 7 contributes four of these. The separate analysis layouts stop at Supplementary Figure 6.
2. **L2 · Statistical replay.** In the statistics environment run `python reproduce.py`. See [the scope table](reproduction.md#expected-output) for inherited estimates. The script compares archived and reconstructed tables at absolute and relative tolerance 1e−10. [The panel audit](../scripts/panel_audit.py) also compares the authors’ sources against the reconstruction at absolute tolerance 1e−12. Approval of all panel comparisons means the displayed quantities agree at the documented precision. It does not imply that all models have been refitted.
3. **L3 · Original inputs.** Follow the [George instructions](george.md) for the complete S2e replay from the separately released MAT files. The example covers one animal and 32 filename-ordered electrodes. For access to other materials follow each [provider’s conditions](data-availability.md). Full training, raw recording pipelines and protected evaluations are outside the default commands.

## Figure 4 and Supplementary Table 3

```bash
python rescue_statistics.py
python -m unittest discover -s tests
```

The two inputs are [32 probes](../data/aggregates/figures/F19.csv) and [512 additional probes](../data/aggregates/checks/rescue-check.csv). Only bank, family, task, seed, n and nine accuracy columns enter inference. The optional `--input` accepts a combined CSV with these fields. Rows are sorted on identity. The implementation checks a canonical digest of these fields, independent of row order. Incorrect cells, duplicates, unmatched seeds, missing observations and spurious restoration values are errors. The standalone computation has no dependency on expected intervals or P values.

Each family and task has 20 independent training seeds (2000–2019). Neither episodes nor the two banks increase this count. The program writes 1,440 paired differences in percentage points to `outputs/rescue-deltas.csv` and 80 slots to `outputs/rescue-effects.csv`. The five contrasts are B−A, C−B, C−D, C−E and (C−B)−(F−A). A denotes intact performance, B the cut, C the adapted readout, D sham adaptation, E reconnection and F adaptation with intact communication. Method 1 uses orthogonal alignment and method 2 uses ridge regression. The same cut measurement occupies a slot in both methods.

For each contrast the [original estimator](../src/neural_manifolds/statistics.py) starts a NumPy default_rng at 0, draws 5,000 bootstrap means by sampling 20 paired seeds with replacement and takes linear 2.5th and 97.5th percentiles. The same stream continues for 9,999 two-sided sign flips. Count absolute means at least as large as the observed absolute mean minus 1e−15. Report (count + 1)/10,000. Intervals are marginal and conditional on the probe bank.

| Holm family | Slots | Estimated | Missing |
|---|---:|---:|---:|
| Primary, 32-probe GRU maintenance alignment | 5 | 5 | 0 |
| Remaining 32-probe contrasts | 35 | 31 | 4 |
| Additional 512-probe bank | 40 | 36 | 4 |

Accumulation had no original E. Its eight gaps have status `no original E` and blank estimates, counts, intervals and tests. The family size includes those slots. The readout follow-up was exploratory. The primary family was specified in the internal plan dated 13 December 2026. The study was not preregistered.

Figure 4g displays 80 seed scores. The paired tests belong to Figure 4h. Alignment gained 4.375 pp (adjusted P = 0.2994). The linear readout gained 18.90625 pp over cut and 26.5625 pp over sham and remained 14.84375 pp below reconnection (all three adjusted P = 0.0035). Display rounding is separate from inference.

### Earlier input stages

For custodians with access to original response archives, run `python -m neural_manifolds.rescue_trials ROOT scores.csv`, then `python rescue_statistics.py --input scores.csv`. ROOT must have one subdirectory per model index (360–439), each with one attempt containing primary.npz and check.npz. Each has target and per-arm choices with scores_ARM of shape (n, 3). The importer verifies finite scores, argmax, task and counts. It requires no participant identifiers. Model order is RNN maintenance, RNN accumulation, GRU maintenance and GRU accumulation, in blocks of 20 ascending seeds. The response archives, original checkpoints and adapters are external. The [adapter functions](../src/neural_manifolds/rescue.py) describe the fitting and response step. The replay starts after those responses have been made.

## Figure 3 and Supplementary Table 2

The original worker installed a temporary model factory. The companion routes `v11_causal_tcn` through [build_model](../src/neural_manifolds/models.py) to the same [Causal and spec4](../src/neural_manifolds/tcn.py), with the original supervised loop and one CPU thread. A training profile recorded PyTorch 2.6.0+cu124. For the CPU engineering check and S2e replay use Python 3.12 and `python -m pip install numpy==1.26.4 scipy==1.17.0 torch==2.4.0`. Use a separate Python environment with NumPy, SciPy and PyTorch. The lightweight prefix and resume test uses two updates. It provides software evidence only.

```bash
python -m neural_manifolds.tcn_check
```

The following are optional upstream commands. The first runs one full fit with 100,000 updates. Use a fresh directory or a trusted compatible checkpoint made with this implementation. Never load untrusted checkpoint files. Historical private checkpoint identities cannot be interchanged with this build.

```bash
python -m neural_manifolds.tcn maintenance 1000 ROOT/1000/maintenance
python -m neural_manifolds.tcn_scores ROOT scores.csv
```

For the scoring command use all five operations (action_selection, maintenance, discrimination, accumulation, updating) and seeds 1000–1009. For each operation the files are untrained_states.npz, early_states.npz and final_states.npz at updates 0, 1,000 and 100,000. These are fixed checkpoints, independent of best validation accuracy. AdamW uses learning rate 0.0003, weight decay 0.01 and batch size 128. Validation runs every 1,000 updates on 1,024 trials. Development probes use validation stream 999 with 32 trials, distinct from fitting. Updating contributes eight report onsets per trial, hence 256 onsets per seed. Other operations have 32. The statistical unit remains the training seed.

The scoring command additionally requires ROOT/identity.csv with index, family, operation, seed, bank and rho for the 299 eligible reference runs, plus ROOT/SEED/episode-distances.npz with INDEX_final_pre and INDEX_untrained_pre vectors. The bank is SHA-256 of concatenated observation and target bytes in original order. Hidden states are taken one step before report onset, logits at onset. Reference dissimilarities are ranked within family and averaged before computing Spearman correlation. See [scoring code](../src/neural_manifolds/tcn_scores.py). These intermediate files are external. The released [seed scores](../data/aggregates/checks/tcn-seeds.csv) suffice for the 20 contrasts. Supplementary Figure 3f describes paired changes without adding a hypothesis test.

## Comparing the two panel sets

- F1a has different layout wording. The four concept illustrations are inputs to rendering.
- F1g uses two names for the same matched-action source. S1b and S1c use different display orders. Compare the joint pairs of anonymous gains.
- F3h contains 150 seed values in the paper and 15 means in the analysis. S3f recodes the task and equality indicator, with accuracies in percent or fractions.
- S2f displays Pre as Baseline and Net to three decimals, with the small adjusted P shown as <0.001. The analysis table also includes Post.
- All remaining numerical panels use the same fields and values. The audit writes `outputs/publication/semantic-audit.csv`. The [guide](unit-sampling.md) explains the original unit and draw definitions for S7.
