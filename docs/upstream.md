# Reconstructing 17 sets of statistical results

Run commands below in the [prepared working directory](runtime.md). From the checkout, run `python run.py prepare --out outputs/native` and then `cd outputs/native`. All paths in the command tables are relative to that directory.

The [figure index](replay-map.csv) covers the whole paper. This additional command estimates effects from measurements and model outputs before the reported intervals and tests. The group numbers below are analysis IDs. Group 19 adds two controls to the original comparison register. Suffixes b identify companion outputs, not additional independent studies.

## Run all 17 groups

From the prepared directory in a fresh Python 3.12 environment, run

```bash
python -m pip install -r requirements-upstream.txt
python -B -m neural_manifolds.upstream data/upstream outputs/upstream
python -B -m unittest discover -s tests -p test_upstream.py
```

The 17 groups produce 19 CSVs named by output ID. To run only the three comparisons that use human measurements, append `--only 02 08 11`. Use an empty output directory per run. A failing group is identified on stderr after the other groups run. Use `--only` to retry selected IDs.

[Input contract](../src/neural_manifolds/input-contract.json) lists file identities, dimensions and fields. Only selected inputs are checked. CSVs are UTF-8 with LF endings. Row order is part of the saved resampling inputs. Numeric IDs are local to a cohort. Never join them across sources. The archive manifest and documentation do not enter computation. Provider terms continue to apply to derivatives. See the [measurement credits and terms](../data/DERIVATIVES.md) for the three included human-derived tables. See [data access](data-availability.md) for providers and permissions.

| ID | Measurement inputs | Recomputed quantity | External dependency for earlier steps |
|---|---|---|---|
| 01 | worm.csv | 45 eligible worm records. Recomputed repeatability and participation ratio from 110 NWB files. | DANDI 001075 NWB, asset UUID filenames |
| 02 | visual.csv | Two macaques and the same ten EEG participants. Refit 300 image-fold model losses on 178 stimuli. | TVSD MUA, image archive and preprocessed EEG, no sensor-level reconstruction |
| 03 | disc_banks.csv, disc_observed.csv, disc_draws.csv | CSH025 only. Estimate transfer from condition distances and 500 draws per stratum. | Spike-to-distance pipeline, AI checkpoints and original probe bank |
| 04 | animal_rdms.csv, action_rdms.csv | Select alternatives outside each of 12 evaluation mice and recalculate paired advantages. | Per-session stimulus and spike alignment and network probes before distance estimation |
| 05 | animal_rdms.csv, rat_rdms.csv | B068 only, three sessions. Recompute model comparisons. Separate macaque examples remain descriptive. | Rat and macaque recordings, session maps and pre-distance computations |
| 06 | maintenance.csv | Rebuild task-period decoding from 137 NWB files and summarize 24 analysis units. | DANDI 000009 NWB, asset UUID filenames |
| 07 | update_rdms.csv, update_mouse.csv | Original updating panel from 18 held blocks and 295 model distance arrays. Three animals. | Trial responses and original model evaluations before distance estimation |
| 08 | human.csv | Reconstruct 41 windows and refit four models for 11 participants, five for recovery. | Bandpass derivatives, confounds, atlas and cue timing, no image preprocessing |
| 09 | held.csv | Refit propagation models and controls from held stimulus summaries for eight mice. | NWB event and unit alignment, synchronous windows and original feature generation |
| 10 | MSSV.csv | Recreate 12,590 matched pairs from 159,346 mouse windows. 55 analysis units. | Balanced epoch features and EMG, no raw EEG processing |
| 11 | HMC.csv | Recreate 3,007 matched pairs from 13,090 windows. 142 human recordings. | Balanced HMC epoch features and EMG, no raw PSG processing |
| 12 | recovery.csv | Recover 849 paired strata, 17 animals and nine with recovery. | Original regional summaries for all sessions, no spike extraction |
| 14 | trained.csv | Rebuild 598 paired rows from 299 initial and trained models, then 50 comparisons. | Ten shards of episode distances and scores, no new training |
| 16 | language.csv | Recalculate transfer using 30 operation summaries, three adapter seeds per scale. | Base weights, adapter outputs, prompts and original response scoring |
| 17 / 17b | base.csv, early.csv, later.csv | Original exchange versus local interaction and separate 512-probe exchange versus span check (17b). | Original hidden trajectories and task evaluations before the intervention contrasts |
| 18 | bio.csv, ai.json | Rebuild animal observations from 54 NWB files, compare with frozen AI predictions, 74 effects. | DANDI 000007 NWB, SHA-256 filenames. AI profile is a fixed input |
| 19 / 19b | draws.csv, pulse.csv, losses.csv, sim.json | 137 contrasts using thinning draws, pulse summaries and losses. Refit grouped classifier for 4,500 simulations (19b). | Synchronous raw spikes, thinning realizations before feature extraction and original synthetic signal generation |

## Rebuild selected measurements

The following commands use separate licensed inputs. Run in a separate Linux Python 3.11 environment with `python -m pip install -r requirements-extraction.txt`. Use one BLAS and OpenMP thread. Replace ROOT for each cohort and replace the plural placeholders with separate space-delimited paths in original shard order. Write into a fresh directory before comparing against frozen inputs.

```bash
python -B -m neural_manifolds.green ROOT INPUTS/worm.csv
python -B -m neural_manifolds.visual ROOT INPUTS/visual.csv
python -B -m neural_manifolds.delay ROOT INPUTS/maintenance.csv
python -B -m neural_manifolds.response_inputs ROOT INPUTS/human.csv
python -B -m neural_manifolds.sleep_pairs INPUTS/MSSV.csv MOUSE_PARTS
python -B -m neural_manifolds.sleep_pairs INPUTS/HMC.csv HUMAN_PARTS
python -B -m neural_manifolds.regions INPUTS/recovery.csv SESSION_TABLES
python -B -m neural_manifolds.episode_bank INPUTS/trained.csv SHARD_DIRS
python -B -m neural_manifolds.stimulation ROOT INPUTS/bio.csv
```

* For 01, 06 and 18, store one file per entry in [green](../src/neural_manifolds/green-bank.csv), [delay](../src/neural_manifolds/delay-bank.csv) and [stimulation](../src/neural_manifolds/stimulation-bank.txt), respectively. Append .nwb to the asset UUID or digest. Checksum and order matter. For 18 the per-session CSV conversion preserves floating-point ties in the original sign-flip calculation. The AI predictions remain fixed.
* For 02 use Fmua.mat and Nmua.mat (train_MUA), pictures.zip and 01.npy through 10.npy in the original participant order. The [stimulus list](../src/neural_manifolds/images.csv) specifies the EEG indices and folds. No image or participant arrays are bundled.
* For 08, supply global-inputs.json with atlas and source_inputs entries (path, sha256), global-window-source.csv with pipeline and derivative identities, and human-source-support-corrected.json with timing and file references in rows. Use paths relative to ROOT. The atlas TSV needs network_label. With the admitted window table alone, use `python -B -m neural_manifolds.response windows.csv INPUTS/human.csv`. Do not infer unavailable timing.
* For 10 and 11, pass eligible balanced CSV windows with file, individual, start_s, stage (0 wake, 1 sleep), log_emg, raw_pr, corr_pr, correlation and slow_fraction. Matching uses 0.2 within-recording standard deviations. For 12 pass the original sessions-regions.csv followed by nine population.csv files with unique session, target, depth, current and area keys. For 14 each shard contains rho.csv and episode-distances.npz.
* If an extraction differs in serialization or numerical precision, inspect the scientific keys, cohort and cell differences separately. Do not replace the contract to force a pass. The statistical command accepts only the frozen byte identities. A public accession by itself does not supply all project-specific windows, checkpoints or model predictions.

## Rebuild from original study exports

The [command map](upstream-map.csv) links the 17 analysis groups to related panels. A group replays the stated endpoint, which can cover only part of a panel. For an authorized study export run `python -B -m neural_manifolds.source_tables ID ROOT INPUTS`, replacing ID with a two-digit group below. The extraction writes only a matching subset of the statistical inputs. Use the statistics command above for the next step. No internal file paths or data access tokens are needed. The following exports precede estimation of the group effects. They are not raw neural recordings.

| ID | Files under ROOT in original source order |
|---|---|
| 03 | AI-predicted-distance-source.csv, exploratory-before-score-freeze.json (four ordered condition labels), frozen-feature-control-source.csv, four-condition-block-bootstrap-source.csv and mismatch/00/mismatch.csv through mismatch/09/mismatch.csv |
| 04 | biological.csv and action/00/networks.csv through action/09/networks.csv |
| 05 | biological.csv and rat/&lt;anchor&gt;/networks.csv for 19 original anchor IDs sorted lexically |
| 07 | geometry.csv and update/00/model-geometry.csv through update/09/model-geometry.csv |
| 09 | held-pulse-source.csv for leave-one-animal-out fits |
| 16 | language-operation-seed-source.csv with frozen and adapted scores |
| 17 | per-model-conditioned-outcomes.csv, calibration/00.json through calibration/79.json in baseline row order with calibration_reference, and seeds.csv from the 512-probe experiment |
| 19 | draws.csv, pulse.csv, losses.csv and cohort-index.json with 4,500 scenario replicates in rows. Session is blank for 111 pooled reference records (rep = −1). The pulse contrast is paired on animal and current. |

## How to interpret the checks

The validation compares matched analysis keys to archived development outputs, using absolute tolerance 1e−9 for numerical fields and exact labels and missingness. The earlier 32-probe interaction and the 512-probe interaction use different perturbations. A reversal of direction between them is not a replication failure. Group 19b predicts known classes with held-out replicate groups from simulation features. It does not regenerate those signals. These checks neither train new networks nor evaluate protected samples. [The original reproduction instructions](replay.md) cover the remaining analyses and the separate artwork environment.
