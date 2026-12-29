"""Selective modular interventions, independent coding bases and rescue.

Manipulation checks are measurements, never assumptions of selectivity. These
outputs support downstream independent-seed inference; episodes are not seeds.
"""
from __future__ import annotations

from pathlib import Path
import hashlib
import os

import numpy as np

DOSES = (0., .1, .25, .5, .75, 1.)
INTEGER_DELAYS = (0, 1, 2, 4, 8)


def coding_basis(activity, variables, rank=1):
    """Independent-training regression basis, orthonormalized using QR."""
    x = np.asarray(activity, dtype=np.float64)
    y = np.asarray(variables, dtype=np.float64)
    if y.ndim == 1:
        y = y[:, None]
    mean = x.mean(0)
    centered = x-mean
    coefficients = np.linalg.solve(centered.T @ centered + np.eye(x.shape[1]) * 1e-3, centered.T @ (y-y.mean(0)))
    u, _, _ = np.linalg.svd(coefficients, full_matrices=False)
    rank = min(rank, u.shape[1], x.shape[1])
    q, _ = np.linalg.qr(u[:, :rank])
    return q, mean


def remove_subspace(activity, basis, mean, dose):
    """Equation 8: h' = h - alpha U U^T(h - mu), row-vector form."""
    x, u, mean = np.asarray(activity), np.asarray(basis), np.asarray(mean)
    if not np.allclose(u.T @ u, np.eye(u.shape[1]), atol=1e-6):
        raise ValueError("Coding basis must be orthonormal")
    if not 0 <= dose <= 1:
        raise ValueError("Projection dose must be in [0,1]")
    return x-float(dose)*((x-mean)@u)@u.T


class ModularIntervention:
    """Controller for per-episode intervention windows, paired noise and delays."""
    def __init__(self, family, dose, start, stop=None, basis=None, mean=None, delay=0, seed=0, target="a"):
        self.family, self.dose = family, float(dose)
        self.start, self.stop = np.asarray(start), None if stop is None else np.asarray(stop)
        self.basis, self.mean, self.delay, self.seed, self.target = basis, mean, int(delay), int(seed), target
        self.message_lags, self.state_delta_norms = [], []
        self.n_local_updates = 0
        if self.family not in ("none", "exchange", "delay", "jitter", "local", "random_subspace", "noise", "suppression"):
            raise ValueError(f"Unsupported intervention {family!r}")
        if not 0 <= self.dose <= 1:
            raise ValueError("Dose must lie in [0,1]")

    def _mask(self, t, reference):
        import torch
        active = t >= self.start
        if self.stop is not None:
            active &= t < self.stop
        return torch.as_tensor(active, device=reference.device, dtype=reference.dtype)[:, None]

    def messages(self, t, a, b, history_a, history_b):
        import torch
        mask = self._mask(t, a)
        if self.family == "exchange":
            gain = 1-self.dose*mask
            return a*gain, b*gain
        if self.family in ("delay", "jitter"):
            lag = self.delay
            if self.family == "jitter" and lag:
                # A prespecified deterministic jitter sequence, paired across
                # seeds and doses; no local update is skipped or duplicated.
                lag = int(np.random.default_rng(self.seed+t).integers(0, 2*lag+1))
            self.message_lags.append(lag)
            if lag == 0:
                return a, b
            # Current h is the state at t; histories[-1] is also current h,
            # hence t-lag corresponds to history[t-lag-1]. Negative past is 0.
            old_a = history_a[t-lag-1] if t-lag-1 >= 0 else torch.zeros_like(a)
            old_b = history_b[t-lag-1] if t-lag-1 >= 0 else torch.zeros_like(b)
            return a*(1-mask)+old_a*mask, b*(1-mask)+old_b*mask
        return a, b

    def states(self, t, a, b):
        import torch
        self.n_local_updates += 1
        mask = self._mask(t, a)
        before_a, before_b = a, b
        if self.family in ("local", "random_subspace"):
            u = torch.as_tensor(self.basis, device=a.device, dtype=a.dtype)
            mean = torch.as_tensor(self.mean, device=a.device, dtype=a.dtype)
            if self.target in ("a", "both"):
                a = a-self.dose*mask*((a-mean)@u)@u.T
            if self.target in ("b", "both"):
                b = b-self.dose*mask*((b-mean)@u)@u.T
        elif self.family == "suppression":
            a, b = a*(1-self.dose*mask), b*(1-self.dose*mask)
        elif self.family == "noise":
            generator = torch.Generator(device=a.device).manual_seed(self.seed+t)
            # Initial generic noise scale is a development choice. Matching
            # variance/norm/performance requires a separate validation calibration.
            a = a+self.dose*.1*mask*torch.randn(a.shape, device=a.device, generator=generator)
            b = b+self.dose*.1*mask*torch.randn(b.shape, device=b.device, generator=generator)
        delta = ((a-before_a).square().sum(-1)+(b-before_b).square().sum(-1)).sqrt().mean()
        self.state_delta_norms.append(float(delta.detach()))
        return a, b


def _ridge_decoder(train_x, train_y, test_x, test_y):
    train_y = np.asarray(train_y)
    mean = train_x.mean(0)
    x = train_x-mean
    weights = np.linalg.solve(x.T@x+np.eye(x.shape[1])*.1, x.T@(train_y-train_y.mean()))
    prediction = (test_x-mean)@weights+train_y.mean()
    threshold = (float(np.min(train_y))+float(np.max(train_y)))/2
    return float(((prediction > threshold) == (test_y > threshold)).mean())


def _array_hash(arrays):
    digest = hashlib.sha256()
    for name, value in sorted(arrays.items()):
        array = np.asarray(value)
        if array.dtype.hasobject:
            raise ValueError("Pickled/object arrays cannot identify intervention evidence")
        digest.update(name.encode()); digest.update(str(array.dtype).encode())
        digest.update(str(array.shape).encode()); digest.update(array.tobytes(order="C"))
    return digest.hexdigest()


def _atomic_npz_once(path, **arrays):
    """Recover an interrupted receipt without rewriting an existing result."""
    path = Path(path)
    if path.exists():
        with np.load(path, allow_pickle=False) as existing:
            if set(existing.files) != set(arrays) or _array_hash({k: existing[k] for k in existing.files}) != _array_hash(arrays):
                raise ValueError(f"Existing immutable intervention result differs: {path.name}")
        return
    tmp = path.with_suffix(path.suffix+".tmp")
    with tmp.open("wb") as stream:
        np.savez_compressed(stream, **arrays)
        stream.flush(); os.fsync(stream.fileno())
    os.replace(tmp, path)
