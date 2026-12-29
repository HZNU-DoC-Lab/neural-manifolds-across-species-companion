"""Prespecified geometry estimators, noise models and topology controls.

Effective covariance dimension is explicitly distinct from intrinsic dimension.
Unidentifiable or unmeasurable outcomes return a reason, never a numerical zero.
All whitening, factor fits and condition selection belong to discovery folds.
"""
from __future__ import annotations
from dataclasses import dataclass
from itertools import combinations
import numpy as np
from .records import group_folds


def _matrix(X: np.ndarray, minimum: int = 2) -> np.ndarray:
    x = np.asarray(X, float)
    if x.ndim != 2 or len(x) < minimum or x.shape[1] < 1 or not np.isfinite(x).all():
        raise ValueError("expected a finite observation-by-feature matrix")
    return x


def participation_ratio(X: np.ndarray, *, shrinkage: str = "empirical",
                        bootstrap: int = 0, groups: np.ndarray | None = None,
                        seed: int = 0) -> dict:
    x = _matrix(X)
    if shrinkage == "empirical":
        covariance = np.atleast_2d(np.cov(x, rowvar=False, ddof=1))
    elif shrinkage == "ledoit_wolf":
        from sklearn.covariance import LedoitWolf
        covariance = LedoitWolf().fit(x).covariance_
    else:
        raise ValueError("unknown covariance shrinkage")
    eigenvalues = np.linalg.eigvalsh(covariance)
    tolerance = np.finfo(float).eps * max(1.0, float(np.max(np.abs(eigenvalues)))) * len(eigenvalues)
    if np.min(eigenvalues) < -tolerance:
        return {"status": "invalid", "reason": "covariance is not positive semidefinite"}
    eigenvalues = np.maximum(eigenvalues, 0)
    total_variance = float(eigenvalues.sum())
    if total_variance <= np.finfo(float).tiny:
        return {"status": "invalid", "reason": "zero-variance recording", "dimension": None}
    result = {"status": "complete", "dimension": float(total_variance ** 2 / np.square(eigenvalues).sum()),
              "eigenvalues": eigenvalues, "total_variance": total_variance,
              "unit_count": x.shape[1], "sample_count": len(x), "shrinkage": shrinkage,
              "estimand": "spectral effective covariance dimension"}
    if bootstrap:
        if groups is None:
            raise ValueError("block/trial groups required: iid-row bootstrap is invalid for serial observations")
        group = np.asarray(groups)
        if group.shape != (len(x),) or len(np.unique(group)) < 3:
            raise ValueError("at least three independent bootstrap groups required")
        rng = np.random.default_rng(seed)
        keys = np.unique(group)
        values = []
        for _ in range(bootstrap):
            idx = np.concatenate([np.flatnonzero(group == key) for key in rng.choice(keys, len(keys), replace=True)])
            fit = participation_ratio(x[idx], shrinkage=shrinkage)
            if fit["status"] == "complete":
                values.append(fit["dimension"])
        result["bootstrap_ci95"] = np.quantile(values, [0.025, 0.975]).tolist() if values else None
        result["bootstrap_successes"] = len(values)
        result["uncertainty_unit"] = "independent blocks/trials; within-recording conditional uncertainty"
    return result


def factor_dimension_cv(X: np.ndarray, groups: np.ndarray, *,
                        candidate_dims: tuple[int, ...] = (1, 2, 4, 8, 16, 32),
                        n_splits: int = 5, seed: int = 0, max_iter: int = 1000) -> dict:
    """Select factor dimension using grouped held-out likelihood in discovery data.

    The returned fitted mapper is fitted only on the supplied discovery matrix;
    external test rows must be supplied separately to its transform/score methods.
    """
    from sklearn.decomposition import FactorAnalysis
    from sklearn.exceptions import ConvergenceWarning
    import warnings
    x = _matrix(X)
    groups = np.asarray(groups)
    if groups.shape != (len(x),):
        raise ValueError("factor-validation groups do not align with observations")
    folds = group_folds(groups, n_splits)
    minimum_rank = min(np.linalg.matrix_rank(x[tr] - x[tr].mean(axis=0)) for tr, _ in folds)
    candidates = sorted(set(k for k in candidate_dims if 0 < k < minimum_rank and k <= x.shape[1] // 4))
    if not candidates:
        return {"status": "ineligible", "reason": "no factor dimension below training rank and quarter-unit cap"}
    losses, failures = {}, []
    for k in candidates:
        scores = []
        for fold, (tr, te) in enumerate(folds):
            with warnings.catch_warnings(record=True) as captured:
                warnings.simplefilter("always", ConvergenceWarning)
                fit = FactorAnalysis(n_components=k, random_state=seed, max_iter=max_iter).fit(x[tr])
            if any(issubclass(w.category, ConvergenceWarning) for w in captured):
                failures.append({"dimension": k, "fold": fold, "reason": "factor fit did not converge"})
                continue
            score_samples = fit.score_samples(x[te])
            scores.extend([float(score_samples[groups[te] == g].mean()) for g in np.unique(groups[te])])
        losses[k] = float(np.mean(scores)) if len(scores) == len(np.unique(groups)) else None
    eligible = [k for k in candidates if losses[k] is not None and np.isfinite(losses[k])]
    if not eligible:
        return {"status": "failed", "reason": "no candidate converged in all folds", "failures": failures}
    selected = max(eligible, key=lambda k: losses[k])
    with warnings.catch_warnings(record=True) as captured:
        warnings.simplefilter("always", ConvergenceWarning)
        model = FactorAnalysis(n_components=selected, random_state=seed, max_iter=max_iter).fit(x)
    if any(issubclass(w.category, ConvergenceWarning) for w in captured):
        return {"status": "failed", "reason": "final discovery factor fit did not converge", "failures": failures}
    return {"status": "complete", "dimension": selected, "heldout_log_likelihood": losses,
            "model": model, "candidate_dimensions": candidates, "failures": failures,
            "fit_scope": "supplied discovery data only", "uncertainty_unit": "validation groups"}


@dataclass
class NoisePrecision:
    precision: np.ndarray
    fit_split: str
    sample_ids: frozenset[str]
    shrinkage: str


def fit_noise_precision(X: np.ndarray, conditions: np.ndarray, *, fit_split: str,
                        sample_ids: np.ndarray, shrinkage: str = "ledoit_wolf") -> NoisePrecision:
    x = _matrix(X)
    labels = np.asarray(conditions)
    ids = np.asarray(sample_ids).astype(str)
    if labels.shape != (len(x),) or ids.shape != (len(x),) or len(set(ids)) != len(ids) or not fit_split:
        raise ValueError("noise fit requires condition labels, unique sample IDs and a named training split")
    residuals = np.empty_like(x)
    for label in np.unique(labels):
        mask = labels == label
        if mask.sum() < 2:
            raise ValueError("at least two training replicates per noise condition required")
        residuals[mask] = x[mask] - x[mask].mean(axis=0)
    if not np.any(residuals):
        raise ValueError("zero noise variance cannot support a noise precision fit")
    if shrinkage == "ledoit_wolf":
        from sklearn.covariance import LedoitWolf
        precision = LedoitWolf(assume_centered=True).fit(residuals).precision_
    elif shrinkage == "diagonal":
        variance = np.square(residuals).mean(axis=0)
        if np.any(variance <= np.finfo(float).eps):
            raise ValueError("zero residual variance in diagonal noise model")
        precision = np.diag(1 / variance)
    else:
        raise ValueError("unsupported prespecified covariance regularization")
    return NoisePrecision(precision, fit_split, frozenset(ids), shrinkage)


def crossnobis_rdm(X_a: np.ndarray, labels_a: np.ndarray, X_b: np.ndarray, labels_b: np.ndarray, *,
                  noise: NoisePrecision, sample_ids_a: np.ndarray, sample_ids_b: np.ndarray,
                  conditions: tuple | None = None, min_trials: int = 8) -> dict:
    """Independent-partition cross-validated Mahalanobis RDM; negatives retained."""
    a, b = _matrix(X_a), _matrix(X_b)
    la, lb = np.asarray(labels_a), np.asarray(labels_b)
    ia, ib = np.asarray(sample_ids_a).astype(str), np.asarray(sample_ids_b).astype(str)
    if a.shape[1] != b.shape[1] or noise.precision.shape != (a.shape[1], a.shape[1]):
        raise ValueError("RDM/noise feature mismatch")
    if la.shape != (len(a),) or lb.shape != (len(b),) or ia.shape != (len(a),) or ib.shape != (len(b),):
        raise ValueError("RDM condition or sample-ID shape mismatch")
    if len(set(ia)) != len(ia) or len(set(ib)) != len(ib):
        raise ValueError("duplicate evaluation sample IDs")
    if set(ia) & set(ib) or set(ia) & noise.sample_ids or set(ib) & noise.sample_ids:
        raise ValueError("RDM partitions and noise-training samples must be disjoint")
    requested = list(conditions) if conditions is not None else sorted(set(la) & set(lb))
    counts = [{"condition": c, "partition_a": int((la == c).sum()), "partition_b": int((lb == c).sum())} for c in requested]
    if len(requested) < 2 or any(min(row["partition_a"], row["partition_b"]) < min_trials for row in counts):
        return {"status": "ineligible", "reason": "insufficient independent trials per prespecified condition", "coverage": counts}
    means_a = np.array([a[la == c].mean(axis=0) for c in requested])
    means_b = np.array([b[lb == c].mean(axis=0) for c in requested])
    result = np.zeros((len(requested), len(requested)))
    for i, j in combinations(range(len(requested)), 2):
        da, db = means_a[i] - means_a[j], means_b[i] - means_b[j]
        result[i, j] = result[j, i] = float((da @ noise.precision @ db + db @ noise.precision @ da) / (2 * a.shape[1]))
    return {"status": "complete", "rdm": result, "conditions": requested, "coverage": counts,
            "noise_fit_split": noise.fit_split, "negative_distances_retained": True}


def _landmarks(time: np.ndarray, segments: np.ndarray, count: int, separation: float,
               rng: np.random.Generator) -> np.ndarray | None:
    selected: list[int] = []
    for i in rng.permutation(len(time)):
        previous = np.asarray(selected, int)
        if not previous.size or np.all((segments[previous] != segments[i]) | (np.abs(time[previous] - time[i]) >= separation)):
            selected.append(int(i))
            if len(selected) == count:
                return np.sort(np.asarray(selected))
    return None


def _diagram_bottleneck(a: np.ndarray, b: np.ndarray) -> float:
    """Exact finite-diagram bottleneck using thresholded bipartite matching."""
    from scipy.optimize import linear_sum_assignment
    a, b = a[np.isfinite(a).all(axis=1)], b[np.isfinite(b).all(axis=1)]
    n, m = len(a), len(b)
    if not n and not m:
        return 0.0
    cost = np.full((n + m, n + m), np.inf)
    if n and m:
        cost[:n, :m] = np.max(np.abs(a[:, None, :] - b[None, :, :]), axis=2)
    if n:
        cost[np.arange(n), m + np.arange(n)] = (a[:, 1] - a[:, 0]) / 2
    if m:
        cost[n + np.arange(m), np.arange(m)] = (b[:, 1] - b[:, 0]) / 2
    cost[n:, m:] = 0
    levels = np.unique(cost[np.isfinite(cost)])
    lo, hi = 0, len(levels) - 1
    while lo < hi:
        mid = (lo + hi) // 2
        allowed = cost <= levels[mid]
        # A zero-cost full assignment exists iff this threshold graph has a
        # perfect matching. This preserves the exact original threshold test.
        row, col = linear_sum_assignment(~allowed)
        if np.all(allowed[row, col]):
            hi = mid
        else:
            lo = mid + 1
    return float(levels[lo])


def persistent_homology(X: np.ndarray, *, time_s: np.ndarray, segment_id: np.ndarray,
                        landmark_counts: tuple[int, ...] = (500, 1000), repeats: int = 5,
                        temporal_exclusion_s: float = 0.0, seed: int = 0,
                        h2_calibration: dict | None = None, metric: str = "euclidean",
                        profile_2000: dict | None = None,
                        checkpoint_dir=None, progress=None) -> dict:
    """Required H0/H1; H2 only after independently recorded recovery gates.

    Input should be a discovery-fitted unsupervised latent map or validated
    original-space coordinates. Match duration/bandwidth/density across groups
    upstream; this function reports point counts and selected indices explicitly.
    """
    x = _matrix(X)
    time, segments = np.asarray(time_s, float), np.asarray(segment_id)
    if time.shape != (len(x),) or segments.shape != (len(x),) or not np.isfinite(time).all():
        raise ValueError("topology metadata are not sample aligned")
    if repeats < 2 or temporal_exclusion_s < 0:
        raise ValueError("repeated landmarks and nonnegative temporal separation required")
    if 2000 in landmark_counts and not (profile_2000 and profile_2000.get("status") == "passed"
            and profile_2000.get("backend") == "ripser" and profile_2000.get("n_landmarks") == 2000
            and profile_2000.get("elapsed_seconds", 0) > 0 and profile_2000.get("peak_memory_bytes", 0) > 0):
        raise ValueError("2000 landmarks require a passed ripser profile with measured runtime and peak memory")
    h2 = bool(h2_calibration and all(h2_calibration.get(key) is True for key in
              ("torus_recovery", "sphere_recovery", "sampling_adequate")))
    try:
        from ripser import ripser
    except ImportError:
        return {"status": "blocked", "reason": "ripser persistent-homology backend is not installed"}
    checkpoint_root = None
    checkpoint_key = None
    if checkpoint_dir is not None:
        import hashlib, os
        from pathlib import Path
        checkpoint_root = Path(checkpoint_dir)
        checkpoint_root.mkdir(parents=True, exist_ok=True)
        identity = hashlib.sha256()
        for array in (x, time, segments):
            value = np.ascontiguousarray(array)
            identity.update(str((value.shape, value.dtype.str)).encode())
            identity.update(value.tobytes())
        identity.update(repr((landmark_counts, repeats, temporal_exclusion_s,
                              seed, metric, h2)).encode())
        checkpoint_key = identity.hexdigest()
    def emit(**event):
        if progress is not None:
            progress(event)
    rng = np.random.default_rng(seed)
    results = []
    for count in landmark_counts:
        if count not in (500, 1000, 2000):
            raise ValueError("primary landmark counts are 500/1000; 2000 requires profiling")
        selections, diagrams = [], []
        if count > len(x):
            results.append({"landmarks": count, "status": "ineligible", "reason": "insufficient samples"})
            continue
        for repeat in range(repeats):
            selected = _landmarks(time, segments, count, temporal_exclusion_s, rng)
            if selected is None:
                break
            selections.append(selected)
            checkpoint = (checkpoint_root / f"{checkpoint_key}-{count}-{repeat}.npz"
                          if checkpoint_root is not None else None)
            if checkpoint is not None and checkpoint.exists():
                with np.load(checkpoint, allow_pickle=False) as saved:
                    if not np.array_equal(saved["selected"], selected):
                        raise ValueError("topology checkpoint landmark identity differs")
                    diagram = [saved[f"H{d}"] for d in range(3 if h2 else 2)]
                emit(component="topology_diagram", landmarks=count, repeat=repeat,
                     status="reused_verified")
            else:
                emit(component="topology_diagram", landmarks=count, repeat=repeat,
                     status="computing")
                diagram = ripser(x[selected], maxdim=2 if h2 else 1, metric=metric)["dgms"]
                if checkpoint is not None:
                    pending = checkpoint.with_suffix(".pending")
                    with pending.open("wb") as stream:
                        np.savez(stream, selected=selected,
                                 **{f"H{d}": value for d, value in enumerate(diagram)})
                        stream.flush()
                        os.fsync(stream.fileno())
                    os.replace(pending, checkpoint)
                emit(component="topology_diagram", landmarks=count, repeat=repeat,
                     status="saved")
            diagrams.append(diagram)
        if len(diagrams) != repeats:
            results.append({"landmarks": count, "status": "ineligible", "reason": "temporal exclusion prevents requested landmark sampling"})
            continue
        summaries = []
        for dimension in range(3 if h2 else 2):
            life = []
            infinite = []
            for diagram in diagrams:
                values = diagram[dimension]
                finite = values[np.isfinite(values).all(axis=1)]
                lifetimes = finite[:, 1] - finite[:, 0]
                life.append(dict(zip(("q50", "q90", "q95", "q99", "maximum"),
                    np.quantile(lifetimes, [0.5, 0.9, 0.95, 0.99, 1]).tolist())) if len(lifetimes) else None)
                infinite.append(int((~np.isfinite(values[:, 1])).sum()))
            distances = []
            for i, j in combinations(range(repeats), 2):
                distances.append(_diagram_bottleneck(diagrams[i][dimension], diagrams[j][dimension]))
                emit(component="topology_bottleneck", landmarks=count,
                     dimension=dimension, pair=[i, j], status="computed")
            summaries.append({"homology_dimension": dimension, "lifetime_quantiles": life,
                              "infinite_feature_counts": infinite, "bottleneck_distances": distances})
        results.append({"landmarks": count, "status": "complete", "summaries": summaries,
                        "diagrams": diagrams, "selected_indices": selections})
    complete = sum(r["status"] == "complete" for r in results)
    return {"status": "complete" if complete == len(results) else "partial" if complete else "ineligible",
            "results": results, "h2_evaluated": h2,
            "h2_gate": h2_calibration, "temporal_exclusion_s": temporal_exclusion_s,
            "profile_2000": profile_2000,
            "observation_duration_s": float(time[-1] - time[0]),
            "absence_claim_permitted": False,
            "interpretation": "reliability summaries; absence requires scale-matched positive-control power"}


def independent_channel_shifts(X: np.ndarray, segment_id: np.ndarray, *, seed: int = 0,
                                minimum_shift: int = 1) -> np.ndarray:
    x = _matrix(X)
    groups = np.asarray(segment_id)
    if groups.shape != (len(x),):
        raise ValueError("shift segments do not align")
    result = np.empty_like(x)
    rng = np.random.default_rng(seed)
    for group in np.unique(groups):
        idx = np.flatnonzero(groups == group)
        if len(idx) < 2 * minimum_shift + 1 or np.any(np.diff(idx) != 1):
            raise ValueError("null requires contiguous sufficiently long clean segments")
        for unit in range(x.shape[1]):
            shift = int(rng.integers(minimum_shift, len(idx) - minimum_shift + 1))
            result[idx, unit] = np.roll(x[idx, unit], shift)
    return result


def covariance_preserving_phase_null(X: np.ndarray, segment_id: np.ndarray, *, seed: int = 0) -> np.ndarray:
    """Gaussianizing shared-phase surrogate preserving the full cross-spectrum.

    A common random phase per frequency preserves cross-channel covariance and
    approximate/circular autocorrelation, unlike independent channel shifts.
    """
    x = _matrix(X)
    groups = np.asarray(segment_id)
    if groups.shape != (len(x),):
        raise ValueError("phase segments do not align")
    result = np.empty_like(x)
    rng = np.random.default_rng(seed)
    for group in np.unique(groups):
        idx = np.flatnonzero(groups == group)
        if np.any(np.diff(idx) != 1) or len(idx) < 4:
            raise ValueError("phase null requires contiguous clean segments")
        spectrum = np.fft.rfft(x[idx], axis=0)
        phase = rng.uniform(0, 2 * np.pi, len(spectrum))
        phase[0] = 0
        if len(idx) % 2 == 0:
            phase[-1] = 0
        result[idx] = np.fft.irfft(spectrum * np.exp(1j * phase[:, None]), n=len(idx), axis=0)
    return result


def linear_stochastic_surrogate(X: np.ndarray, segment_id: np.ndarray, *, seed: int = 0,
                                ridge: float = 1.0, burnin: int = 1000) -> dict:
    """Fitted stable VAR(1), with measured covariance/autocorrelation discrepancies."""
    x = _matrix(X)
    groups = np.asarray(segment_id)
    if groups.shape != (len(x),):
        raise ValueError("VAR segments do not align")
    pairs = np.flatnonzero(groups[1:] == groups[:-1])
    if len(pairs) < 2:
        return {"status": "ineligible", "reason": "insufficient within-segment transitions"}
    mean = x.mean(axis=0)
    a, b = x[pairs] - mean, x[pairs + 1] - mean
    coefficient = np.linalg.lstsq(a.T @ a + ridge * np.eye(x.shape[1]), a.T @ b, rcond=None)[0]
    radius = float(np.max(np.abs(np.linalg.eigvals(coefficient))))
    if radius >= .999:
        coefficient *= .999 / radius
    residual = b - a @ coefficient
    covariance = np.atleast_2d(np.cov(residual, rowvar=False))
    values, vectors = np.linalg.eigh(covariance)
    noise_map = vectors @ np.diag(np.sqrt(np.maximum(values, 0)))
    rng = np.random.default_rng(seed)
    result = np.empty_like(x)
    for group in np.unique(groups):
        idx = np.flatnonzero(groups == group)
        if np.any(np.diff(idx) != 1):
            raise ValueError("VAR segments must identify contiguous runs")
        state = np.zeros(x.shape[1])
        for step in range(burnin + len(idx)):
            state = state @ coefficient + noise_map @ rng.normal(size=x.shape[1])
            if step >= burnin:
                result[idx[step - burnin]] = state + mean
    observed_cov = np.atleast_2d(np.cov(x, rowvar=False))
    surrogate_cov = np.atleast_2d(np.cov(result, rowvar=False))
    def autocorrelation(values):
        left, right = values[pairs] - values.mean(axis=0), values[pairs + 1] - values.mean(axis=0)
        return np.sum(left * right, axis=0) / np.sqrt(np.sum(left ** 2, axis=0) * np.sum(right ** 2, axis=0))
    return {"status": "complete", "X": result, "coefficient": coefficient,
            "innovation_covariance": covariance,
            "covariance_relative_error": float(np.linalg.norm(surrogate_cov - observed_cov) / max(np.linalg.norm(observed_cov), np.finfo(float).eps)),
            "lag1_autocorrelation_error": float(np.nanmean(np.abs(autocorrelation(result) - autocorrelation(x)))),
            "interpretation": "fitted linear stochastic null; adequacy must be assessed, never assumed"}
