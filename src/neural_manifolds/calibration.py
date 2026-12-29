"""Synthetic estimator calibration, explicitly distinct from biological evidence.

The default regime is an engineering pilot. Biological mechanism adjudication
remains blocked until dimensions, durations, trial structures and observation
models are calibrated to an audited recording. At least 500 independent cohort
datasets per scenario are required for the confirmatory simulation stage.
"""
from __future__ import annotations
from dataclasses import asdict, dataclass
from pathlib import Path
import csv
import hashlib
import json
import os
import time
import numpy as np
from .records import PopulationRecord
from .geometry import participation_ratio, persistent_homology
from .coordination import ReducedRankRidge, nested_coordination_gain
from .statistics import equivalence_test


SCENARIOS = ("null", "pure_suppression", "code_rotation", "occupancy_change",
             "exchange_disruption", "local_information_deletion", "mixed",
             "covariance_matched_information_loss", "common_input")
FEATURES = ("dimension_change", "log_variance_change", "fixed_accuracy_change",
            "refit_accuracy_change", "coordination_change")


@dataclass(frozen=True)
class SimulationConfig:
    n_samples: int = 1200
    n_units: int = 12
    latent_dimension: int = 3
    n_segments: int = 6
    n_individuals: int = 8
    dt_s: float = 0.025
    coupling: float = 0.7
    observation_noise: float = 0.30
    common_input: float = 0.25
    suppression: float = 0.50
    occupancy_scale: float = 2.5
    calcium_tau_s: float = 0.0
    hemodynamic_tau_s: float = 0.0
    observation_regime: str = "synthetic_default_not_empirically_calibrated"
    empirical_dimensions_verified: bool = False
    expected_standardized_effects: tuple[float, ...] = (0.2, 0.5, 0.8)

    def validate(self) -> None:
        if self.n_units < 12 or not 1 <= self.latent_dimension <= self.n_units // 4:
            raise ValueError("simulation must honor the 12-unit and quarter-unit dimension defaults")
        if self.n_segments < 4 or self.n_samples // self.n_segments < 20 or self.n_individuals < 3:
            raise ValueError("insufficient segments, duration or independent individuals")
        if self.dt_s <= 0 or self.observation_noise < 0 or not 0 <= self.suppression <= 1:
            raise ValueError("invalid observation or suppression parameters")
        if self.calcium_tau_s < 0 or self.hemodynamic_tau_s < 0:
            raise ValueError("observation filtering constants cannot be negative")


def _ar(rng: np.random.Generator, length: int, dimension: int, rho: float) -> np.ndarray:
    x = np.empty((length, dimension))
    x[0] = rng.normal(size=dimension)
    for t in range(1, length):
        x[t] = rho * x[t - 1] + np.sqrt(1 - rho ** 2) * rng.normal(size=dimension)
    return x


def _filter(x: np.ndarray, tau: float, dt: float, segments: np.ndarray) -> np.ndarray:
    if tau == 0:
        return x.copy()
    # A causal first-order observation kernel is a sensitivity model, not a full
    # biophysical calcium/BOLD model. Never join separate segments.
    decay = np.exp(-dt / tau)
    y = np.empty_like(x)
    for segment in np.unique(segments):
        idx = np.flatnonzero(segments == segment)
        state = x[idx[0]].copy()
        for t in idx:
            state = decay * state + (1 - decay) * x[t]
            y[t] = state
    return y


def simulate_pair(config: SimulationConfig, scenario: str, *, seed: int = 0,
                  subject_id: str = "simulated_0") -> dict:
    """Paired synthetic conditions with known operations and an explicit readout.

    Pure suppression preserves the latent code while reducing its amplitude
    against fixed observation noise. Occupancy changes a fixed linear manifold's
    sampled distribution. Covariance-matched scrambling preserves the empirical
    source covariance exactly while deleting alignment to the external label.
    """
    config.validate()
    if scenario not in SCENARIOS:
        raise ValueError(f"unknown scenario: {scenario}")
    rng = np.random.default_rng(seed)
    n, p, k = config.n_samples, config.n_units, config.latent_dimension
    segments = np.minimum(np.arange(n) * config.n_segments // n, config.n_segments - 1)
    latent = np.empty((n, k))
    common = np.empty((n, 1))
    private = np.empty((n, k))
    for segment in range(config.n_segments):
        idx = np.flatnonzero(segments == segment)
        latent[idx] = _ar(rng, len(idx), k, .82)
        common[idx] = _ar(rng, len(idx), 1, .70)
        private[idx] = _ar(rng, len(idx), k, .35)
    load_a = np.linalg.qr(rng.normal(size=(p, k)))[0].T
    load_b = np.linalg.qr(rng.normal(size=(p, k)))[0].T
    load_common = rng.normal(size=(1, p)) / np.sqrt(p)
    occupancy = latent.copy()
    state_latent = latent.copy()
    state_coupling = base_coupling = config.coupling
    amplitude = 1.0
    common_scale = config.common_input
    if scenario == "pure_suppression":
        amplitude = config.suppression
    elif scenario == "occupancy_change":
        occupancy[:, 0] *= config.occupancy_scale
        state_latent = occupancy
    elif scenario == "exchange_disruption":
        state_coupling *= .10
    elif scenario == "local_information_deletion":
        state_latent[:, 0] = 0
    elif scenario == "mixed":
        amplitude = config.suppression
        state_coupling *= .10
        state_latent[:, 0] *= .10
    elif scenario == "common_input":
        # There is no direct exchange in either condition. Apparent directed
        # predictability must be interpreted using the known common input.
        base_coupling = state_coupling = 0.0
        common_scale = max(1.5, common_scale)

    def downstream(z, coupling):
        out = np.zeros((n, k))
        for segment in range(config.n_segments):
            idx = np.flatnonzero(segments == segment)
            for t in idx[1:]:
                out[t] = .45 * out[t - 1] + coupling * z[t - 1] + .35 * private[t]
        return out

    baseline_signal_a = latent @ load_a + common_scale * common @ load_common
    state_signal_a = amplitude * state_latent @ load_a + common_scale * common @ load_common
    baseline_signal_b = downstream(latent, base_coupling) @ load_b + common_scale * common @ load_common
    state_signal_b = downstream(amplitude * state_latent, state_coupling) @ load_b + common_scale * common @ load_common
    for tau in (config.calcium_tau_s, config.hemodynamic_tau_s):
        baseline_signal_a = _filter(baseline_signal_a, tau, config.dt_s, segments)
        state_signal_a = _filter(state_signal_a, tau, config.dt_s, segments)
        baseline_signal_b = _filter(baseline_signal_b, tau, config.dt_s, segments)
        state_signal_b = _filter(state_signal_b, tau, config.dt_s, segments)
    observed = [s + config.observation_noise * rng.normal(size=s.shape) for s in
                (baseline_signal_a, baseline_signal_b, state_signal_a, state_signal_b)]
    if scenario == "code_rotation":
        # Flip the task-bearing axis in a full orthonormal observation map;
        # fixed codes fail while a state-refitted code remains recoverable.
        direction = load_a[0]
        rotation = np.eye(p) - 2 * np.outer(direction, direction)
        observed[2] = observed[2] @ rotation
    if scenario == "covariance_matched_information_loss":
        observed[2] = observed[0].copy()
        for segment in range(config.n_segments):
            idx = np.flatnonzero(segments == segment)
            observed[2][idx] = observed[0][rng.permutation(idx)]
    metadata = dict(time_s=np.arange(n) * config.dt_s, valid=np.ones(n, bool), segment_id=segments,
                    source_id="synthetic_calibration", cohort_id="independent_simulated_cohort",
                    subject_id=subject_id, session_id="paired_conditions", run_id="continuous_segments",
                    modality="synthetic", provenance={"scenario": scenario, "seed": seed,
                    "observation_regime": config.observation_regime})
    records = [PopulationRecord(X=x, unit_id=np.array([f"{population}_{j}" for j in range(p)]),
                **metadata).validate() for x, population in zip(observed, ("source", "target", "source", "target"))]
    return {"source_baseline": records[0], "target_baseline": records[1],
            "source_state": records[2], "target_state": records[3],
            "labels": (latent[:, 0] > 0).astype(int), "common_input": common,
            "truth": {"scenario": scenario, "baseline_coupling": base_coupling,
                      "state_coupling": state_coupling, "latent_dimension": k,
                      "latent_manifold_dimension_unchanged": scenario in
                      {"null", "pure_suppression", "code_rotation", "occupancy_change", "exchange_disruption", "common_input"},
                      "covariance_exactly_matched": scenario == "covariance_matched_information_loss",
                      "is_biological_result": False}}


def _balanced_accuracy(labels, prediction):
    levels = np.unique(labels)
    if len(levels) != 2:
        return np.nan
    return float(np.mean([(prediction[labels == level] == level).mean() for level in levels]))


def pair_metrics(pair: dict, *, include_uncontrolled_gain: bool = False) -> dict:
    baseline, state = pair["source_baseline"], pair["source_state"]
    groups, labels = baseline.segment_id, pair["labels"]
    train = np.flatnonzero(groups < len(np.unique(groups)) // 2)
    test = np.flatnonzero(groups >= len(np.unique(groups)) // 2)
    y = (2 * labels - 1)[:, None]
    fixed = ReducedRankRidge(alpha=1.0).fit(baseline.X[train], y[train])
    refit = ReducedRankRidge(alpha=1.0).fit(state.X[train], y[train])
    base_acc = _balanced_accuracy(labels[test], (fixed.predict(baseline.X[test])[:, 0] > 0).astype(int))
    fixed_acc = _balanced_accuracy(labels[test], (fixed.predict(state.X[test])[:, 0] > 0).astype(int))
    refit_acc = _balanced_accuracy(labels[test], (refit.predict(state.X[test])[:, 0] > 0).astype(int))
    before, after = participation_ratio(baseline.X[test]), participation_ratio(state.X[test])
    if before["status"] != "complete" or after["status"] != "complete":
        raise ValueError("invalid synthetic variance: calibration failure")
    gains = []
    for condition in ("baseline", "state"):
        result = nested_coordination_gain(pair[f"source_{condition}"], pair[f"target_{condition}"],
                    covariates=pair["common_input"], histories=(1,), ranks=(None,), alphas=(1.0,), outer_splits=3)
        if result["status"] != "complete":
            raise ValueError("invalid held-out simulation prediction: calibration failure")
        gains.append(result["gain"])
    metrics = {"dimension_change": after["dimension"] - before["dimension"],
               "log_variance_change": float(np.log(after["total_variance"] / before["total_variance"])),
               "fixed_accuracy_change": fixed_acc - base_acc,
               "refit_accuracy_change": refit_acc - base_acc,
               "coordination_change": gains[1] - gains[0],
               "baseline_accuracy": base_acc, "state_fixed_accuracy": fixed_acc,
               "state_refit_accuracy": refit_acc, "baseline_coordination": gains[0], "state_coordination": gains[1]}
    if include_uncontrolled_gain:
        for condition in ("baseline", "state"):
            result = nested_coordination_gain(pair[f"source_{condition}"], pair[f"target_{condition}"],
                        histories=(1,), ranks=(None,), alphas=(1.0,), outer_splits=3)
            metrics[f"{condition}_uncontrolled_coordination"] = result.get("gain")
    return metrics


def wilson_interval(successes: int, count: int, *, z: float = 1.959963984540054) -> list[float]:
    if count < 1:
        return [float("nan"), float("nan")]
    fraction = successes / count
    center = (fraction + z * z / (2 * count)) / (1 + z * z / count)
    half = z * np.sqrt(fraction * (1 - fraction) / count + z * z / (4 * count * count)) / (1 + z * z / count)
    return [float(center - half), float(center + half)]


def gaussian_design_precision(*, n_replicates: int, n_individuals: int, effects=(0.0, 0.2, 0.5, 0.8), seed=0) -> dict:
    """Known-truth check of t intervals/power/TOST, not neural-estimator coverage."""
    from scipy.stats import t
    rng = np.random.default_rng(seed)
    results = []
    for effect in effects:
        covered = rejected = equivalent = 0
        for _ in range(n_replicates):
            values = rng.normal(effect, 1.0, n_individuals)
            se = values.std(ddof=1) / np.sqrt(n_individuals)
            half = t.ppf(.975, n_individuals - 1) * se
            covered += bool(values.mean() - half <= effect <= values.mean() + half)
            rejected += bool(2 * t.sf(abs(values.mean() / se), n_individuals - 1) < .05)
            equivalent += bool(equivalence_test(values, margin=.2)["equivalent"])
        results.append({"true_standardized_effect": effect, "interval_coverage": covered / n_replicates,
                        "interval_coverage_mc95": wilson_interval(covered, n_replicates),
                        "type_I_error" if effect == 0 else "power": rejected / n_replicates,
                        "rejection_mc95": wilson_interval(rejected, n_replicates),
                        "equivalence_resolution": equivalent / n_replicates})
    return {"model": "independent Gaussian individual effects, known unit variance",
            "neural_estimator_interval_coverage_validated": False, "results": results}


def _mechanism_confusion(rows: list[dict], scenarios: tuple[str, ...], features: tuple[str, ...]) -> dict:
    # Split complete replicate datasets; no individual or condition from a test
    # replicate enters discovery. This is a diagnostic classifier, not a causal
    # adjudicator or biological trained endpoint model.
    count = max(row["replicate"] for row in rows) + 1
    cut = count // 2
    if cut < 1 or count - cut < 1:
        return {"status": "ineligible", "reason": "at least two replicate datasets required"}
    train = [row for row in rows if row["replicate"] < cut]
    test = [row for row in rows if row["replicate"] >= cut]
    a = np.array([[row[name] for name in features] for row in train])
    mean, scale = a.mean(axis=0), a.std(axis=0)
    scale[scale < 1e-12] = 1
    centroids = np.array([np.mean([[(row[name] - mean[j]) / scale[j] for j, name in enumerate(features)]
                         for row in train if row["scenario"] == scenario], axis=0) for scenario in scenarios])
    confusion = np.zeros((len(scenarios), len(scenarios)), int)
    for row in test:
        x = (np.array([row[name] for name in features]) - mean) / scale
        guess = int(np.argmin(np.square(centroids - x).sum(axis=1)))
        confusion[scenarios.index(row["scenario"]), guess] += 1
    recall = np.diag(confusion) / confusion.sum(axis=1)
    pair_checks = []
    for lhs, rhs in (("exchange_disruption", "pure_suppression"), ("null", "covariance_matched_information_loss"),
                     ("code_rotation", "local_information_deletion")):
        if lhs not in scenarios or rhs not in scenarios:
            continue
        selected = [row for row in test if row["scenario"] in (lhs, rhs)]
        cent = centroids[[scenarios.index(lhs), scenarios.index(rhs)]]
        correct = 0
        for row in selected:
            x = (np.array([row[name] for name in features]) - mean) / scale
            correct += (lhs, rhs)[int(np.argmin(np.square(cent - x).sum(axis=1)))] == row["scenario"]
        pair_checks.append({"scenario_pair": [lhs, rhs], "accuracy": correct / len(selected),
                            "mc95": wilson_interval(correct, len(selected)),
                            "test_cohort_datasets": len(selected),
                            "interpretation": "unresolved" if wilson_interval(correct, len(selected))[0] <= .5 else
                            "distinguishable in this simulated regime; empirical applicability unverified"})
    return {"status": "complete", "features": list(features), "labels": list(scenarios),
            "confusion_counts": confusion.tolist(), "recall": recall.tolist(),
            "balanced_accuracy": float(np.mean(recall)), "pairwise_checks": pair_checks,
            "training_replicates_per_scenario": cut, "test_replicates_per_scenario": count - cut,
            "classifier": "discovery-standardized nearest centroid, frozen on test replicates"}


def run_calibration(output_dir: str | Path, *, n_replicates: int = 500,
                    config: SimulationConfig | None = None, seed: int = 0,
                    pilot: bool = False, scenarios: tuple[str, ...] = SCENARIOS) -> dict:
    """Run >=500 independent synthetic cohort datasets for every selected scenario.

    Partial progress is written after each cohort. A failed estimator is retained
    with its reason and makes the scientific calibration status incomplete.
    ``pilot=True`` permits a short software check and is never an acceptance run.
    """
    from scipy.stats import t
    cfg = config or SimulationConfig()
    cfg.validate()
    if n_replicates < 500 and not pilot:
        raise ValueError("the proposal requires >=500 independent datasets per scenario; use pilot=True only for software development")
    if n_replicates < 1 or not scenarios or len(set(scenarios)) != len(scenarios):
        raise ValueError("positive replication and unique scenarios required")
    if any(scenario not in SCENARIOS for scenario in scenarios):
        raise ValueError("unsupported calibration scenario")
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    started = time.monotonic()
    rows, errors, summary = [], [], []
    signature = hashlib.sha256(json.dumps({"config": asdict(cfg), "seed": seed,
        "calibration_implementation": "1.0"}, sort_keys=True).encode()).hexdigest()
    resumed = 0
    for scenario in scenarios:
        # Use the global scenario index so array workers and a monolithic run
        # produce exactly the same independent replicate seeds.
        scenario_index = SCENARIOS.index(scenario)
        cohort_dir = out / "cohorts" / scenario
        cohort_dir.mkdir(parents=True, exist_ok=True)
        for replicate in range(n_replicates):
            checkpoint = cohort_dir / f"{replicate:06d}.json"
            if checkpoint.exists():
                saved = json.loads(checkpoint.read_text(encoding="utf-8"))
                if saved.get("signature") != signature:
                    raise ValueError(f"immutable calibration checkpoint has a different config/seed: {checkpoint}")
                cohort, failures = saved["individual_records"], saved["errors"]
                resumed += 1
            else:
                cohort, failures = [], []
                for individual in range(cfg.n_individuals):
                    rng_seed = int(np.random.SeedSequence([seed, scenario_index, replicate, individual]).generate_state(1)[0])
                    try:
                        pair = simulate_pair(cfg, scenario, seed=rng_seed, subject_id=f"sim_{replicate}_{individual}")
                        metric = pair_metrics(pair, include_uncontrolled_gain=scenario == "common_input")
                        record = {"scenario": scenario, "replicate": replicate, "individual": individual, "seed": rng_seed, **metric}
                        # Reject nonfinite metrics before recording completion.
                        json.dumps(record, allow_nan=False)
                        cohort.append(record)
                    except Exception as exc:
                        failures.append({"scenario": scenario, "replicate": replicate, "individual": individual,
                            "seed": rng_seed, "status": "failed", "reason": f"{type(exc).__name__}: {exc}"})
                saved = {"signature": signature, "scenario": scenario, "replicate": replicate,
                         "individual_records": cohort, "errors": failures}
                temporary = checkpoint.with_suffix(f".{os.getpid()}.tmp")
                temporary.write_text(json.dumps(saved, allow_nan=False), encoding="utf-8")
                # One Slurm worker owns one scenario; a same-signature resume
                # reuses the immutable checkpoint and never silently retries it.
                os.replace(temporary, checkpoint)
            errors.extend(failures)
            if len(cohort) != cfg.n_individuals or failures:
                continue
            means = {name: float(np.mean([row[name] for row in cohort])) for name in FEATURES}
            row = {"scenario": scenario, "replicate": replicate, **means}
            for name in FEATURES:
                values = np.array([person[name] for person in cohort])
                se = values.std(ddof=1) / np.sqrt(len(values))
                p = float(2 * t.sf(abs(values.mean() / se), len(values) - 1)) if se > 0 else float(values.mean() == 0)
                row[f"{name}_p"] = p
            rows.append(row)
    for scenario in scenarios:
        selected = [row for row in rows if row["scenario"] == scenario]
        entry = {"scenario": scenario, "complete_cohort_datasets": len(selected), "features": {}}
        for feature in FEATURES:
            significant = sum(row[f"{feature}_p"] < .05 for row in selected)
            entry["features"][feature] = {"mean_change": float(np.mean([row[feature] for row in selected])) if selected else None,
                 "type_I_error" if scenario == "null" else "detection_rate_not_known_effect_power": significant / len(selected) if selected else None,
                 "rejection_mc95": wilson_interval(significant, len(selected)) if selected else None}
        summary.append(entry)
    fields = ["scenario", "replicate", *FEATURES, *[f"{name}_p" for name in FEATURES]]
    suffix = "_" + scenarios[0] if len(scenarios) == 1 else ""
    with (out / f"calibration_cohorts{suffix}.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    completed = len(rows) == len(scenarios) * n_replicates and not errors
    result = {"status": "development_pilot" if pilot else "simulation_complete" if completed else "incomplete",
              "is_biological_result": False, "config": asdict(cfg), "n_replicates": n_replicates,
              "seed": seed, "scenarios": list(scenarios), "summary": summary, "errors": errors,
              "checkpoint_signature": signature, "resumed_cohort_datasets": resumed,
              "mechanism_confusion": _mechanism_confusion(rows, scenarios, FEATURES) if completed else None,
              "covariance_only_confusion": _mechanism_confusion(rows, scenarios, ("dimension_change",)) if completed else None,
              "known_truth_precision": gaussian_design_precision(n_replicates=n_replicates,
                 n_individuals=cfg.n_individuals, effects=(0.0, *cfg.expected_standardized_effects), seed=seed + 100000),
              "elapsed_seconds": time.monotonic() - started,
              "scientific_gate": "requires regime-specific validation, neural-estimator interval coverage, topology controls and review",
              "empirical_mechanism_adjudication_permitted": False,
              "limitations": ["Generic Gaussian precision checks do not validate neural-estimator interval coverage.",
                   "First-order calcium/BOLD sensitivity filters do not establish a biophysical observation model.",
                   "Failure or overlap in a mechanism-confusion matrix prohibits adjudication of those mechanisms.",
                   "Default dimensions are not a verified substitute for discovered recording dimensions."]}
    (out / f"calibration_report{suffix}.json").write_text(json.dumps(result, indent=2, allow_nan=False), encoding="utf-8")
    return result


def topology_positive_controls(output_dir: str | Path, *, seed: int = 0, n_points: int = 1200,
                                h2_sampling_adequate: bool = False) -> dict:
    """Ring/torus/sphere/cloud recovery, retaining failures and finite-sample scale.

    H2 sampling adequacy requires an external profiling/power decision; it is
    never enabled merely because the point cloud was named a torus or sphere.
    """
    if n_points < 1000:
        raise ValueError("positive controls must exercise the 500 and 1000 landmark regimes")
    rng = np.random.default_rng(seed)
    angle = rng.uniform(0, 2 * np.pi, (n_points, 2))
    ring = np.c_[np.cos(angle[:, 0]), np.sin(angle[:, 0]), np.zeros(n_points)]
    torus = np.c_[(2 + .65 * np.cos(angle[:, 1])) * np.cos(angle[:, 0]),
                  (2 + .65 * np.cos(angle[:, 1])) * np.sin(angle[:, 0]), .65 * np.sin(angle[:, 1])]
    sphere = rng.normal(size=(n_points, 3))
    sphere /= np.linalg.norm(sphere, axis=1, keepdims=True)
    cloud = rng.normal(size=(n_points, 3))
    controls = {}
    for name, x in (("ring", ring), ("torus", torus), ("sphere", sphere), ("gaussian_cloud", cloud)):
        result = persistent_homology(x, time_s=np.arange(n_points, dtype=float), segment_id=np.zeros(n_points, int),
                    repeats=3, seed=seed, h2_calibration={"torus_recovery": False, "sphere_recovery": False,
                    "sampling_adequate": h2_sampling_adequate})
        # Preserve actual diagrams as arrays, plus JSON-compatible summaries.
        for row in result.get("results", []):
            row.pop("diagrams", None)
            row.pop("selected_indices", None)
        controls[name] = result
    report = {"status": "requires_review", "controls": controls,
              "h2_gate": {"torus_recovery": False, "sphere_recovery": False,
                          "sampling_adequate": h2_sampling_adequate},
              "interpretation": "positive-control results require matched-scale power and null review; no torus label inferred from H1 alone"}
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / "topology_positive_controls.json").write_text(json.dumps(report, indent=2, allow_nan=False), encoding="utf-8")
    return report
