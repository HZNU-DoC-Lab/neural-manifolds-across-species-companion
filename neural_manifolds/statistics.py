"""Independent-unit inference and grouped prediction for the five-study protocol.

Subject/animal/seed is the inferential unit; folds, neurons and RDM entries are
never counted as independent replicates. Intervals on cross-fitted predictions
are explicitly conditional on fitted models unless the whole pipeline is refit.
"""
from __future__ import annotations
from itertools import product
import numpy as np
from .records import group_folds


def holm_adjust(pvalues: np.ndarray) -> np.ndarray:
    p = np.asarray(pvalues, float)
    if np.any((p[np.isfinite(p)] < 0) | (p[np.isfinite(p)] > 1)):
        raise ValueError("p-values outside [0, 1]")
    result = np.full(p.shape, np.nan)
    present = np.flatnonzero(np.isfinite(p))
    # Missing tests still occupy their prespecified family slots.
    order = present[np.argsort(p[present])]
    adjusted = np.maximum.accumulate([(p.size - rank) * p[idx] for rank, idx in enumerate(order)])
    result[order] = np.minimum(adjusted, 1.0)
    return result


def equivalence_test(differences: np.ndarray, *, margin: float = 0.20,
                     baseline_between_individual_sd: float = 1.0, alpha: float = 0.05) -> dict:
    """TOST of paired individual effects against a frozen baseline-SD margin."""
    from scipy.stats import t
    d = np.asarray(differences, float)
    if d.ndim != 1 or not np.isfinite(d).all() or margin <= 0 or baseline_between_individual_sd <= 0:
        raise ValueError("invalid equivalence data or frozen margin")
    if len(d) < 2:
        return {"status": "ineligible", "reason": "at least two independent individuals required", "equivalent": False}
    scaled = d / baseline_between_individual_sd
    mean = float(scaled.mean())
    se = float(scaled.std(ddof=1) / np.sqrt(len(d)))
    if se == 0:
        equivalent = bool(-margin < mean < margin)
        p_lower = 0.0 if mean > -margin else 1.0
        p_upper = 0.0 if mean < margin else 1.0
        ci = [mean, mean]
    else:
        df = len(d) - 1
        p_lower = float(t.sf((mean + margin) / se, df))
        p_upper = float(t.cdf((mean - margin) / se, df))
        half_width = float(t.ppf(1 - alpha, df) * se)
        ci = [mean - half_width, mean + half_width]
        equivalent = bool(p_lower < alpha and p_upper < alpha)
    return {"status": "complete", "equivalent": equivalent, "p_tost": max(p_lower, p_upper),
            "p_lower": p_lower, "p_upper": p_upper, "mean_standardized": mean,
            "ci90_standardized": ci, "margin_standardized": [-margin, margin],
            "baseline_between_individual_sd": baseline_between_individual_sd,
            "n_individuals": len(d), "interpretation": "preserved within margin" if equivalent else "preservation inconclusive or rejected"}


def decoding_preservation(baseline_accuracy: np.ndarray, state_accuracy: np.ndarray, *,
                          chance_accuracy: float | np.ndarray, maximum_relative_loss: float = 0.10,
                          alpha: float = 0.05) -> dict:
    """Noninferiority by baseline-to-chance range plus retained above-chance info."""
    from scipy.stats import t
    base, state = np.asarray(baseline_accuracy, float), np.asarray(state_accuracy, float)
    chance = np.broadcast_to(np.asarray(chance_accuracy, float), base.shape)
    if base.ndim != 1 or base.shape != state.shape or not np.isfinite(np.r_[base, state, chance]).all():
        raise ValueError("paired independent-individual decoder accuracies required")
    if np.any((base < 0) | (base > 1) | (state < 0) | (state > 1) | (chance < 0) | (chance > 1)):
        raise ValueError("accuracy outside [0, 1]")
    if len(base) < 2 or np.any(base <= chance):
        return {"status": "ineligible", "reason": "baseline-to-chance range unresolved", "preserved": False}
    difference = (state - base) / (base - chance)
    retained = state - chance
    df = len(base) - 1
    def lower_bound(values):
        return float(values.mean() - t.ppf(1 - alpha, df) * values.std(ddof=1) / np.sqrt(len(values)))
    loss_lower, retained_lower = lower_bound(difference), lower_bound(retained)
    return {"status": "complete", "preserved": bool(loss_lower > -maximum_relative_loss and retained_lower > 0),
            "relative_change": float(difference.mean()), "relative_change_lower95": loss_lower,
            "above_chance_lower95": retained_lower, "maximum_relative_loss": maximum_relative_loss,
            "n_individuals": len(base), "fixed_or_refit_decoder_must_be_reported": True}


def aggregate_individuals(values: np.ndarray, individuals: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    values, people = np.asarray(values, float), np.asarray(individuals)
    if values.ndim != 1 or people.shape != values.shape or not np.isfinite(values).all():
        raise ValueError("finite session-level values and aligned individual IDs required")
    keys = np.unique(people)
    return keys, np.asarray([values[people == key].mean() for key in keys])


def individual_effect_summary(effects: np.ndarray, *, individual_ids: np.ndarray,
                             bootstrap: int = 5000, permutations: int = 9999,
                             seed: int = 0, alpha: float = 0.05) -> dict:
    """Equal individual weights; sign-flip inference assumes symmetric null effects."""
    keys, estimates = aggregate_individuals(effects, individual_ids)
    if len(keys) < 2:
        return {"status": "ineligible", "reason": "a single animal cannot establish a population effect"}
    if bootstrap < 1 or permutations < 1:
        raise ValueError("positive resampling counts required")
    rng = np.random.default_rng(seed)
    observed = float(estimates.mean())
    draws = np.array([rng.choice(estimates, len(keys), replace=True).mean() for _ in range(bootstrap)])
    if len(keys) <= 16 and 2 ** len(keys) <= permutations:
        signs = np.array(list(product((-1, 1), repeat=len(keys))))
        pvalue = float((np.abs((signs * estimates).mean(axis=1)) >= abs(observed) - 1e-15).mean())
        mode = "exact"
    else:
        extremes = 0
        for _ in range(permutations):
            statistic = (rng.choice([-1, 1], len(keys)) * estimates).mean()
            extremes += abs(statistic) >= abs(observed) - 1e-15
        pvalue = float((1 + extremes) / (1 + permutations))
        mode = "Monte Carlo"
    return {"status": "complete", "mean_effect": observed,
            "ci95": np.quantile(draws, [alpha / 2, 1 - alpha / 2]).tolist(),
            "p_signflip_two_sided": pvalue, "signflip_mode": mode,
            "n_individuals": len(keys), "individual_ids": keys.tolist(),
            "individual_effects": estimates.tolist(),
            "leave_one_individual_out_means": [(estimates.sum() - e) / (len(keys) - 1) for e in estimates],
            "uncertainty": "individual resampling; conditional on the supplied fitted models"}


def _fit_predict(x: np.ndarray, y: np.ndarray, train: np.ndarray, test: np.ndarray,
                 parameter: float, binary: bool) -> np.ndarray:
    from sklearn.preprocessing import StandardScaler
    scaler = StandardScaler().fit(x[train])
    a, b = scaler.transform(x[train]), scaler.transform(x[test])
    if binary:
        from sklearn.linear_model import LogisticRegression
        if len(np.unique(y[train])) != 2:
            raise ValueError("ineligible: endpoint training fold contains only one class")
        fit = LogisticRegression(C=parameter, max_iter=5000, solver="lbfgs").fit(a, y[train])
        if np.any(fit.n_iter_ >= 5000):
            raise ValueError("endpoint logistic model did not converge")
        return fit.predict_proba(b)[:, 1]
    from sklearn.linear_model import Ridge
    return Ridge(alpha=parameter).fit(a, y[train]).predict(b)


def _loss(y: np.ndarray, prediction: np.ndarray, *, binary: bool, scale: float = 1.0) -> np.ndarray:
    if binary:
        p = np.clip(prediction, np.finfo(float).eps, 1 - np.finfo(float).eps)
        return -(y * np.log(p) + (1 - y) * np.log1p(-p))
    return np.square(y - prediction) / scale ** 2


def nested_endpoint_models(nuisance: np.ndarray, geometry: np.ndarray, coordination: np.ndarray,
                           endpoint: np.ndarray, individuals: np.ndarray, *, comparison_id: str,
                           binary: bool = True, outer_splits: int = 5, inner_splits: int = 3,
                           parameters: tuple[float, ...] = (0.1, 1.0, 10.0)) -> dict:
    """Four prespecified models with all scaling/tuning inside subject folds.

    MN = nuisance; MNG = nuisance+geometry; MNC = nuisance+coordination;
    MNGC = all three. Every model uses the same observations and individuals.
    Continuous loss uses training-individual-weighted endpoint SD for scaling.
    """
    y, people = np.asarray(endpoint, float), np.asarray(individuals)
    arrays = [np.asarray(x, float) for x in (nuisance, geometry, coordination)]
    arrays = [x[:, None] if x.ndim == 1 else x for x in arrays]
    if not comparison_id or y.ndim != 1 or people.shape != y.shape or len(np.unique(people)) < 3:
        raise ValueError("comparison ID and at least three independent individuals required")
    if any(x.ndim != 2 or len(x) != len(y) or not np.isfinite(x).all() for x in arrays) or not np.isfinite(y).all():
        raise ValueError("endpoint models require a shared finite eligibility mask; missingness is not zero")
    if binary and not set(np.unique(y)).issubset({0.0, 1.0}):
        raise ValueError("binary endpoint must use measured 0/1 labels")
    if any(x.shape[1] == 0 for x in arrays) or not parameters or min(parameters) <= 0:
        raise ValueError("explicit prespecified nonempty feature sets and positive parameter grid required")
    n, g, c = arrays
    models = {"MN": n, "MNG": np.c_[n, g], "MNC": np.c_[n, c], "MNGC": np.c_[n, g, c]}
    predictions = {name: np.full(len(y), np.nan) for name in models}
    losses = {name: np.full(len(y), np.nan) for name in models}
    diagnostics = []
    for fold, (train, test) in enumerate(group_folds(people, outer_splits)):
        if len(np.unique(people[train])) < 2:
            raise ValueError("ineligible: insufficient individuals for inner validation")
        inner = group_folds(people[train], inner_splits)
        scale = 1.0
        if not binary:
            # Weight each person equally, including within-person variation.
            train_people = np.unique(people[train])
            mean = np.mean([y[train][people[train] == person].mean() for person in train_people])
            variance = np.mean([np.square(y[train][people[train] == person] - mean).mean() for person in train_people])
            scale = float(np.sqrt(variance))
            if scale <= np.finfo(float).eps:
                raise ValueError("invalid: zero training endpoint variance")
        chosen = {}
        for name, x in models.items():
            scores = []
            for parameter in parameters:
                independent_losses = []
                for itrain, itest in inner:
                    tr, te = train[itrain], train[itest]
                    pred = _fit_predict(x, y, tr, te, parameter, binary)
                    # A constant scale does not affect parameter selection.
                    value = _loss(y[te], pred, binary=binary)
                    independent_losses.extend([value[people[te] == person].mean() for person in np.unique(people[te])])
                scores.append(float(np.mean(independent_losses)))
            selected = parameters[int(np.argmin(scores))]
            pred = _fit_predict(x, y, train, test, selected, binary)
            predictions[name][test] = pred
            losses[name][test] = _loss(y[test], pred, binary=binary, scale=scale)
            chosen[name] = {"parameter": selected, "inner_individual_mean_loss": min(scores)}
        diagnostics.append({"fold": fold, "test_individuals": np.unique(people[test]).tolist(),
                            "selected": chosen, "training_loss_scale": scale})
    keys = np.unique(people)
    by_individual = [{"individual_id": person, **{name: float(values[people == person].mean())
                     for name, values in losses.items()}} for person in keys]
    for row in by_individual:
        row["delta_C"] = row["MNG"] - row["MNGC"]
        row["delta_G"] = row["MNC"] - row["MNGC"]
    return {"status": "complete", "comparison_id": comparison_id, "predictions": predictions,
            "losses": losses, "individual_losses": by_individual,
            "delta_C": float(np.mean([row["delta_C"] for row in by_individual])),
            "delta_G": float(np.mean([row["delta_G"] for row in by_individual])),
            "loss": "log_loss" if binary else "training_SD_scaled_squared_error",
            "folds": diagnostics, "uncertainty_unit": "individual", "interpretation": "held-out predictive association"}
