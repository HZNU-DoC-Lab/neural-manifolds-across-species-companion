"""Extract the original spectral endpoint from intact Green NWB files."""

import argparse
import hashlib
from pathlib import Path

import h5py
import numpy as np
import pandas as pd
from scipy.stats import pearsonr


def describe(x):
    eig = np.maximum(np.linalg.eigvalsh(np.cov(x, rowvar=False)), 0)
    parts = np.array(
        [
            np.linalg.eigvalsh(np.cov(v, rowvar=False))[::-1]
            for v in np.array_split(x, 3)
        ]
    )
    correlations = [
        pearsonr(parts[i], np.delete(parts, i, axis=0).mean(axis=0)).statistic
        for i in range(3)
    ]
    return eig.sum() ** 2 / (eig @ eig), np.mean(correlations)


def extract(root, roster):
    rows = []
    for row in roster.itertuples():
        p = root / (row.asset + ".nwb")
        with p.open("rb") as fp:
            if hashlib.file_digest(fp, "sha256").hexdigest() != row.digest:
                raise ValueError("NWB digest differs from original bank")
        with h5py.File(p, "r") as f:
            group = f["processing/ophys/GreenSignals/BaseGreenSignal"]
            ts = group["timestamps"][:]
            x = group["data"][:]
            subject = int(f["general/subject/subject_id"].asstr()[()])
            genotype = f["general/subject/genotype"].asstr()[()]
        if not np.all(np.diff(ts) > 0) or len(ts) != len(x) or genotype != "WT":
            raise ValueError("Unexpected cohort or sampling clock")
        rng = np.random.default_rng(0)
        for repeat in range(5):
            if ts[-1] - ts[0] < 60:
                break
            i = int(rng.choice(np.flatnonzero(ts <= ts[-1] - 60)))
            b = x[i : np.searchsorted(ts, ts[i] + 60)]
            avail = np.flatnonzero(np.isfinite(b).all(axis=0))
            if len(avail) < 12:
                continue
            sel = np.sort(rng.choice(avail, 12, replace=False))
            pr, reliability = describe(b[:, sel])
            rows.append((subject, genotype, pr, reliability))
    table = pd.DataFrame(
        rows, columns=["individual", "genotype", "PR", "spectral_repeatability"]
    )
    result = table.groupby(["individual", "genotype"]).mean().reset_index()
    if len(result) != 45:
        raise ValueError("Expected 45 eligible records")
    result["individual"] = np.arange(10001, 10001 + len(result))
    return result


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    roster = pd.read_csv(Path(__file__).with_name("green-bank.csv"))
    extract(args.root, roster).to_csv(args.output, index=False)
