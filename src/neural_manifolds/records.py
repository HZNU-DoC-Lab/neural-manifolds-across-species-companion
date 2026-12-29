"""Canonical population records and leakage-resistant sample handling.

Rows are native-time observations, never a concatenation of independent samples.
Invalid rows may contain NaN; valid rows must be finite. Sequential trial means
are a separate observation kind and cannot enter dynamic/coordination analyses.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Mapping
import json
import numpy as np


SCHEMA_VERSION = "1.0"
MISSING_STATES = frozenset({"unknown", "not_recorded", "qc_excluded"})


@dataclass
class PopulationRecord:
    X: np.ndarray
    time_s: np.ndarray
    valid: np.ndarray
    segment_id: np.ndarray
    unit_id: np.ndarray
    source_id: str
    cohort_id: str
    subject_id: str
    session_id: str
    run_id: str
    modality: str
    population_kind: str = "simultaneous"
    unit_kind: str = "recorded_unit"
    units: list[dict[str, Any]] = field(default_factory=list)
    events: list[dict[str, Any]] = field(default_factory=list)
    trials: list[dict[str, Any]] = field(default_factory=list)
    states: list[dict[str, Any]] = field(default_factory=list)
    exclusions: list[dict[str, Any]] = field(default_factory=list)
    covariates: dict[str, np.ndarray] = field(default_factory=dict)
    provenance: dict[str, Any] = field(default_factory=dict)
    architecture_id: str | None = None
    training_seed: int | None = None
    environment_seed: int | None = None

    def validate(self, *, for_coordination: bool = False, min_units: int = 1) -> "PopulationRecord":
        self.X = np.asarray(self.X, dtype=float)
        self.time_s = np.asarray(self.time_s, dtype=float)
        self.valid = np.asarray(self.valid)
        self.segment_id = np.asarray(self.segment_id)
        self.unit_id = np.asarray(self.unit_id).astype(str)
        if self.X.ndim != 2 or min(self.X.shape) == 0:
            raise ValueError("X must be a nonempty T by N matrix")
        t, n = self.X.shape
        for name in ("time_s", "valid", "segment_id"):
            if getattr(self, name).shape != (t,):
                raise ValueError(f"{name} must have one entry per sample")
        if self.valid.dtype != np.bool_:
            raise ValueError("valid must be an explicit boolean mask")
        if self.unit_id.shape != (n,) or len(set(self.unit_id)) != n:
            raise ValueError("unit_id must uniquely identify every column")
        if n < min_units:
            raise ValueError(f"ineligible: {n} units; estimator requires {min_units}")
        if not np.all(np.isfinite(self.time_s)) or np.any(np.diff(self.time_s) <= 0):
            raise ValueError("native timestamps must be finite and strictly increasing")
        if not self.valid.any() or not np.all(np.isfinite(self.X[self.valid])):
            raise ValueError("no valid finite population samples")
        if self.population_kind not in {"simultaneous", "sequential_trial_means"}:
            raise ValueError("population_kind must declare simultaneity or sequential trial means")
        if for_coordination and self.population_kind != "simultaneous":
            raise ValueError("ineligible: sequentially recorded populations cannot establish trial-level coordination")
        for key in ("source_id", "cohort_id", "subject_id", "session_id", "run_id", "modality"):
            if not isinstance(getattr(self, key), str) or not getattr(self, key).strip():
                raise ValueError(f"missing nesting key: {key}")
        # A repeated label after an intervening segment would join disjoint runs.
        changes = np.r_[True, self.segment_id[1:] != self.segment_id[:-1]]
        ordered = self.segment_id[changes].tolist()
        if len(set(map(str, ordered))) != len(ordered):
            raise ValueError("segment_id must identify each contiguous acquisition segment uniquely")
        for name, values in self.covariates.items():
            arr = np.asarray(values)
            if arr.shape[0] != t:
                raise ValueError(f"covariate {name} is not timestamp aligned")
        if self.units and len(self.units) != n:
            raise ValueError("units metadata length does not match columns")
        for table_name in ("events", "trials", "states"):
            for row in getattr(self, table_name):
                if "start_s" in row and "stop_s" in row and row["stop_s"] < row["start_s"]:
                    raise ValueError(f"invalid interval in {table_name}")
        return self

    def eligible_runs(self, *, max_gap_factor: float = 1.5) -> list[np.ndarray]:
        """Return clean contiguous indices; censoring and clock gaps break histories."""
        self.validate()
        dtime = np.diff(self.time_s)
        same_segment = self.segment_id[1:] == self.segment_id[:-1]
        native = dtime[same_segment & self.valid[1:] & self.valid[:-1]]
        if not native.size:
            return [np.array([i]) for i in np.flatnonzero(self.valid)]
        native_dt = float(np.median(native))
        break_before = np.r_[True, (~same_segment) | (dtime > max_gap_factor * native_dt)]
        break_before |= ~self.valid
        break_before[1:] |= ~self.valid[:-1]
        run_label = np.cumsum(break_before)
        return [np.flatnonzero((run_label == key) & self.valid) for key in np.unique(run_label[self.valid])]

    @property
    def identity(self) -> tuple[str, ...]:
        return (self.source_id, self.cohort_id, self.subject_id, self.session_id, self.run_id)


@dataclass
class TrainingScaler:
    """A frozen training/reference scaler; never independently z-score states."""
    mean_: np.ndarray
    scale_: np.ndarray
    fit_indices: np.ndarray
    fit_split: str
    with_scale: bool

    @classmethod
    def fit(cls, X: np.ndarray, train_indices: np.ndarray, *, fit_split: str,
            with_scale: bool = False) -> "TrainingScaler":
        x = np.asarray(X, float)
        idx = np.asarray(train_indices)
        if idx.dtype == bool:
            idx = np.flatnonzero(idx)
        idx = idx.astype(int)
        if x.ndim != 2 or idx.size < 2 or len(np.unique(idx)) != len(idx):
            raise ValueError("scaler requires at least two unique training rows")
        if np.any(idx < 0) or np.any(idx >= len(x)) or not np.isfinite(x[idx]).all():
            raise ValueError("invalid scaler training samples")
        if not fit_split:
            raise ValueError("fit_split is required for provenance")
        mean = x[idx].mean(axis=0)
        std = x[idx].std(axis=0, ddof=1) if with_scale else np.ones(x.shape[1])
        std = np.where(std > np.finfo(float).eps, std, 1.0)
        return cls(mean, std, idx.copy(), fit_split, with_scale)

    def transform(self, X: np.ndarray) -> np.ndarray:
        x = np.asarray(X, float)
        if x.ndim != 2 or x.shape[1] != len(self.mean_):
            raise ValueError("scaler feature mismatch")
        return (x - self.mean_) / self.scale_


def check_disjoint_splits(splits: Mapping[str, np.ndarray], *, forbidden_buffer: int = 0) -> None:
    """Check immutable sample indices; buffer is in native samples, within a run."""
    items = [(name, np.asarray(rows, dtype=int)) for name, rows in splits.items()]
    for i, (name, rows) in enumerate(items):
        if len(np.unique(rows)) != len(rows):
            raise ValueError(f"duplicate rows in {name}")
        for other, alternate in items[i + 1:]:
            if np.intersect1d(rows, alternate).size:
                raise ValueError(f"split overlap: {name} and {other}")
            if forbidden_buffer and rows.size and alternate.size:
                merged = np.sort(np.r_[rows, alternate])
                membership = np.isin(merged, rows)
                if np.any((membership[1:] != membership[:-1]) & (np.diff(merged) <= forbidden_buffer)):
                    raise ValueError(f"insufficient split buffer: {name} and {other}")


def group_folds(groups: np.ndarray, n_splits: int = 5) -> list[tuple[np.ndarray, np.ndarray]]:
    """Deterministic, sample-balanced folds, never splitting an independent group."""
    groups = np.asarray(groups)
    if groups.ndim != 1:
        raise ValueError("groups must be one dimensional")
    unique, inverse, count = np.unique(groups, return_inverse=True, return_counts=True)
    k = min(int(n_splits), len(unique))
    if k < 2:
        raise ValueError("at least two independent groups are required")
    bins: list[list[int]] = [[] for _ in range(k)]
    loads = np.zeros(k, dtype=int)
    for key in np.argsort(-count, kind="stable"):
        target = int(np.argmin(loads))
        bins[target].append(int(key))
        loads[target] += count[key]
    return [(np.flatnonzero(~np.isin(inverse, b)), np.flatnonzero(np.isin(inverse, b))) for b in bins]


def save_record(record: PopulationRecord, path: str | Path) -> None:
    """Equivalent-array format: pickle-free NPZ plus auditable JSON metadata."""
    record.validate()
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    arrays = {key: getattr(record, key) for key in ("X", "time_s", "valid", "unit_id")}
    arrays["segment_id"] = record.segment_id.astype(str)
    for name, values in record.covariates.items():
        if np.asarray(values).dtype == object:
            raise ValueError(f"covariate {name} must be numeric or explicit unicode, never pickle")
        arrays[f"covariate__{name}"] = np.asarray(values)
    metadata = {key: value for key, value in vars(record).items() if key not in
                {"X", "time_s", "valid", "segment_id", "unit_id", "covariates"}}
    metadata["schema_version"] = SCHEMA_VERSION
    np.savez_compressed(path.with_suffix(".npz"), **arrays)
    path.with_suffix(".json").write_text(json.dumps(metadata, indent=2, allow_nan=False), encoding="utf-8")


def load_record(path: str | Path) -> PopulationRecord:
    path = Path(path)
    metadata = json.loads(path.with_suffix(".json").read_text(encoding="utf-8"))
    if metadata.pop("schema_version") != SCHEMA_VERSION:
        raise ValueError("unsupported population record schema")
    with np.load(path.with_suffix(".npz"), allow_pickle=False) as archive:
        arrays = {key: archive[key] for key in ("X", "time_s", "valid", "segment_id", "unit_id")}
        covariates = {key.split("__", 1)[1]: archive[key] for key in archive if key.startswith("covariate__")}
    return PopulationRecord(**arrays, **metadata, covariates=covariates).validate()
