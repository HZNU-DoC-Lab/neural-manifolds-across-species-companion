"""Nested, held-out predictive coordination; prediction is not transmission.

All models predict identical held-out target rows. Histories never span censored
samples, segment boundaries or clock gaps. fMRI uses contemporaneous conditional
prediction, with no directed interpretation. Simultaneity is an explicit gate.
"""
from __future__ import annotations
from dataclasses import dataclass
from itertools import product
import numpy as np
from .records import PopulationRecord, group_folds


@dataclass
class ReducedRankRidge:
    alpha: float = 1.0
    rank: int | None = None

    def fit(self, X: np.ndarray, Y: np.ndarray) -> "ReducedRankRidge":
        x, y = np.asarray(X, float), np.asarray(Y, float)
        if x.ndim != 2 or y.ndim != 2 or len(x) != len(y) or len(x) < 2:
            raise ValueError("invalid reduced-rank training arrays")
        if not np.isfinite(x).all() or not np.isfinite(y).all() or self.alpha < 0:
            raise ValueError("nonfinite training data or negative regularization")
        self.xmean_ = x.mean(axis=0)
        self.xscale_ = x.std(axis=0, ddof=1)
        self.xscale_[self.xscale_ < np.finfo(float).eps] = 1.0
        self.ymean_ = y.mean(axis=0)
        xc, yc = (x - self.xmean_) / self.xscale_, y - self.ymean_
        gram = xc.T @ xc + self.alpha * np.eye(x.shape[1])
        self.coef_ = np.linalg.lstsq(gram, xc.T @ yc, rcond=None)[0]
        if self.rank is not None and self.rank < min(self.coef_.shape, default=0):
            if self.rank < 1:
                raise ValueError("rank must be positive")
            _, _, vh = np.linalg.svd(xc @ self.coef_, full_matrices=False)
            basis = vh[:self.rank].T
            self.coef_ = self.coef_ @ basis @ basis.T
        return self

    def predict(self, X: np.ndarray) -> np.ndarray:
        x = np.asarray(X, float)
        return ((x - self.xmean_) / self.xscale_) @ self.coef_ + self.ymean_


@dataclass
class HistoryDesign:
    base: np.ndarray
    source: np.ndarray
    target: np.ndarray
    groups: np.ndarray
    target_indices: np.ndarray
    anchor_indices: np.ndarray
    max_history: int
    source_units: int
    target_units: int
    covariate_count: int
    mode: str

    def matrices(self, history: int) -> tuple[np.ndarray, np.ndarray]:
        if self.mode == "contemporaneous":
            return self.base, np.c_[self.base, self.source]
        if not 1 <= history <= self.max_history:
            raise ValueError("history outside the frozen design")
        q = self.base[:, self.max_history * self.target_units:]
        base = np.c_[self.base[:, :history * self.target_units], q]
        return base, np.c_[base, self.source[:, :history * self.source_units]]


def build_history_design(source: PopulationRecord, target: PopulationRecord, *,
                         max_history: int = 4, horizon: int = 1,
                         covariates: np.ndarray | None = None,
                         groups: np.ndarray | None = None,
                         mode: str = "causal_history", min_units: int = 12) -> HistoryDesign:
    source.validate(for_coordination=True, min_units=min_units)
    target.validate(for_coordination=True, min_units=min_units)
    if source.identity != target.identity:
        raise ValueError("source and target must have identical source/individual/session/run identity")
    if set(source.unit_id) & set(target.unit_id):
        raise ValueError("ineligible: source and target unit IDs overlap; self-prediction is not inter-population coordination")
    if not np.array_equal(source.time_s, target.time_s) or not np.array_equal(source.segment_id, target.segment_id):
        raise ValueError("source and target samples are not native-timestamp aligned")
    if mode not in {"causal_history", "contemporaneous"}:
        raise ValueError("unsupported coordination mode")
    if (source.modality.lower() in {"fmri", "bold"} or target.modality.lower() in {"fmri", "bold"}) and mode != "contemporaneous":
        raise ValueError("ineligible: primary fMRI coordination must be contemporaneous")
    if mode == "causal_history" and (max_history < 1 or horizon < 1):
        raise ValueError("causal prediction requires positive history and horizon")
    n = len(source.X)
    q = np.empty((n, 0)) if covariates is None else np.asarray(covariates, float)
    if q.ndim == 1:
        q = q[:, None]
    if q.ndim != 2 or len(q) != n:
        raise ValueError("covariates must align with native samples")
    group = source.segment_id if groups is None else np.asarray(groups)
    if group.shape != (n,):
        raise ValueError("validation groups must align with native samples")
    # Use a union mask: target censoring cannot remain in the predictor history.
    clean = source.valid & target.valid & np.isfinite(q).all(axis=1)
    joint = PopulationRecord(source.X, source.time_s, clean, source.segment_id, source.unit_id,
                             *source.identity, source.modality)
    anchors, outcomes = [], []
    for run in joint.eligible_runs():
        if mode == "contemporaneous":
            candidates = run
            future = run
        else:
            if len(run) < max_history + horizon:
                continue
            candidates = run[max_history - 1:len(run) - horizon]
            future = candidates + horizon
        for anchor, outcome in zip(candidates, future):
            history_start = anchor if mode == "contemporaneous" else anchor - max_history + 1
            if np.all(group[history_start:outcome + 1] == group[outcome]):
                anchors.append(int(anchor))
                outcomes.append(int(outcome))
    anchor, outcome = np.asarray(anchors, int), np.asarray(outcomes, int)
    if len(outcome) < 3:
        raise ValueError("ineligible: insufficient clean history windows")
    if mode == "contemporaneous":
        base, extra = q[anchor], source.X[anchor]
        history = 0
    else:
        base = np.c_[np.concatenate([target.X[anchor - lag] for lag in range(max_history)], axis=1), q[anchor]]
        extra = np.concatenate([source.X[anchor - lag] for lag in range(max_history)], axis=1)
        history = max_history
    return HistoryDesign(base, extra, target.X[outcome], group[outcome], outcome, anchor,
                         history, source.X.shape[1], target.X.shape[1], q.shape[1], mode)


def _choose(design: HistoryDesign, train: np.ndarray, *, full: bool,
            histories: tuple[int, ...], ranks: tuple[int | None, ...], alphas: tuple[float, ...],
            inner_splits: int) -> tuple[int, int | None, float]:
    choices = list(product(histories, ranks, alphas))
    if len(choices) == 1:
        return choices[0]
    folds = group_folds(design.groups[train], inner_splits)
    scores = []
    for history, rank, alpha in choices:
        base, complete = design.matrices(history)
        x = complete if full else base
        losses = []
        for itr, ite in folds:
            tr, te = train[itr], train[ite]
            model = ReducedRankRidge(alpha, rank).fit(x[tr], design.target[tr])
            sq = np.square(design.target[te] - model.predict(x[te])).mean(axis=1)
            # Equal group contributions, not a reward for longer recordings.
            losses.extend([sq[design.groups[te] == g].mean() for g in np.unique(design.groups[te])])
        scores.append(float(np.mean(losses)))
    return choices[int(np.argmin(scores))]


def nested_coordination_gain(source: PopulationRecord, target: PopulationRecord, *,
                             covariates: np.ndarray | None = None, groups: np.ndarray | None = None,
                             histories: tuple[int, ...] = (1, 2, 4),
                             ranks: tuple[int | None, ...] = (1, 2, 4, 8),
                             alphas: tuple[float, ...] = (0.1, 1.0, 10.0), horizon: int = 1,
                             outer_splits: int = 5, inner_splits: int = 3,
                             mode: str = "causal_history", min_units: int = 12) -> dict:
    """C = 1 - SSE(full)/SSE(base); negative values are retained.

    Fold losses are diagnostic and must never be treated as independent animals.
    For subject-level inference call once per subject and aggregate subjects.
    """
    if not histories or not ranks or not alphas:
        raise ValueError("empty frozen hyperparameter grid")
    if mode == "contemporaneous":
        histories = (0,)
    design = build_history_design(source, target, max_history=max(histories), horizon=horizon,
                                  covariates=covariates, groups=groups, mode=mode, min_units=min_units)
    folds = group_folds(design.groups, outer_splits)
    if len(np.unique(design.groups)) < 3 and len(histories) * len(ranks) * len(alphas) > 1:
        raise ValueError("ineligible: nested hyperparameter selection requires three independent groups")
    pred_base = np.full_like(design.target, np.nan)
    pred_full = np.full_like(design.target, np.nan)
    diagnostics = []
    for fold, (train, test) in enumerate(folds):
        selected = {}
        for name, full, storage in (("base", False, pred_base), ("full", True, pred_full)):
            history, rank, alpha = _choose(design, train, full=full, histories=histories,
                                          ranks=ranks, alphas=alphas, inner_splits=inner_splits)
            base, complete = design.matrices(history)
            x = complete if full else base
            estimator = ReducedRankRidge(alpha, rank).fit(x[train], design.target[train])
            storage[test] = estimator.predict(x[test])
            selected[name] = {"history": history, "rank": rank, "alpha": alpha}
        base_sse = float(np.square(design.target[test] - pred_base[test]).sum())
        full_sse = float(np.square(design.target[test] - pred_full[test]).sum())
        diagnostics.append({"fold": fold, "test_groups": np.unique(design.groups[test]).tolist(),
                            "test_count": len(test), "base_sse": base_sse, "full_sse": full_sse,
                            "selected": selected})
    sq_base = np.square(design.target - pred_base).sum(axis=1)
    sq_full = np.square(design.target - pred_full).sum(axis=1)
    denominator = float(sq_base.sum())
    if denominator <= np.finfo(float).eps:
        return {"status": "invalid", "reason": "zero held-out baseline residual variance", "folds": diagnostics}
    return {"status": "complete", "gain": 1.0 - float(sq_full.sum()) / denominator,
            "base_sse": denominator, "full_sse": float(sq_full.sum()),
            "target_indices": design.target_indices, "anchor_indices": design.anchor_indices,
            "groups": design.groups, "prediction_base": pred_base, "prediction_full": pred_full,
            "observed": design.target, "base_squared_error": sq_base, "full_squared_error": sq_full,
            "folds": diagnostics, "mode": mode, "uncertainty_unit": source.subject_id,
            "interpretation": "additional held-out predictive information; no causal transmission inference"}
