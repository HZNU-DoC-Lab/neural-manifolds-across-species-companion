"""Reconstruct the four-model feature table from admissible bandpass derivatives."""

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from .response import refit


def features(hum):
    def read(path):
        return json.loads(path.read_text())

    def file_digest(path):
        with path.open("rb") as fp:
            return hashlib.file_digest(fp, "sha256").hexdigest()

    def resolve(path):
        return hum / path

    def checked(record):
        path = resolve(record["path"])
        if file_digest(path) != record["sha256"]:
            raise ValueError("Derivative identity")
        return path

    inp = read(hum / "global-inputs.json")
    lookup = {v["sha256"]: v for v in inp["source_inputs"]}
    atlas = pd.read_csv(checked(inp["atlas"]), sep="\t")
    net = [
        np.where(atlas.network_label == k)[0]
        for k in [
            "Vis",
            "SomMot",
            "DorsAttn",
            "SalVentAttn",
            "Limbic",
            "Cont",
            "Default",
        ]
    ]
    if not (all(len(k) >= 2 for k in net)):
        raise ValueError("Mismatched atlas, derivative or window")
    given = pd.read_csv(hum / "global-window-source.csv")
    meta = read(hum / "human-source-support-corrected.json")["rows"]
    root = resolve(meta[0]["force_path"]).parents[2]
    rows = []
    why = []
    for row in meta:
        run = row["run"]
        sid = row["subject"]
        key = row["run_key"]
        if row["task"] != "imagery" or run not in (2, 3):
            continue
        a0 = given[(given.run_key == key) & (given.pipeline == "bandpass")]
        tr = row.get("source_transition_TR")
        if not tr or not np.isfinite(float(tr)) or not len(a0):
            why.append([key, "missing transition or no admitted window"])
            continue
        tr = float(tr)
        meta0 = lookup[a0.iloc[0].source_derivative_sha256]
        X = pd.read_csv(checked(meta0), sep="\t")
        if not (list(X) == atlas.label.tolist() and len(X) == row["shape"][3]):
            raise ValueError("Mismatched atlas, derivative or window")
        cf0 = resolve(row["confound_path"])
        if not (file_digest(cf0) == row["confounds_sha256"]):
            raise ValueError("Mismatched atlas, derivative or window")
        fd = pd.read_csv(cf0, sep="\t").framewise_displacement.values
        dose = root / "Propofol_Infusion" / sid / (sid + "_task%d_ESC.1D" % run)
        cue = root / "Stimulus_Timing" / sid / (sid + "_task%d_squeeze.1D" % run)
        if not cue.is_file():
            why.append([key, "no named cue"])
            continue
        events = np.loadtxt(cue).ravel()
        esc = np.loadtxt(dose).ravel() if dose.is_file() else []

        for v in a0.itertuples():
            i, j = int(v.first_original_volume), int(v.stop_original_volume_exclusive)
            if not (j <= tr - 2 or i >= tr + 1):
                why.append([key, str(i) + " transition"])
                continue
            state = int((run == 2) == (j <= tr - 2))
            w = X.values[i:j]
            if not (
                len(w) == v.rows and np.isfinite(w).all() and np.isfinite(fd[i:j]).all()
            ):
                raise ValueError("Mismatched atlas, derivative or window")
            Z = np.stack([w[:, k].mean(1) for k in net], axis=1)

            def pr(x):
                cov = np.cov(x.T)
                return np.trace(cov) ** 2 / (cov**2).sum()

            cc = np.corrcoef(Z.T)
            lag = np.corrcoef(Z[:-1].T, Z[1:].T)[:7, 7:]
            mid = np.triu_indices(7, 1)
            raw = dict(
                individual=sid,
                run=run,
                first=i,
                end=j,
                state=state,
                run3=int(run == 3),
                fd=fd[i:j].mean(),
                stim=((events >= i * row["TR_s"]) & (events < j * row["TR_s"])).sum(),
                variance=np.log(v.total_variance),
                noise=np.mean(np.diff(w, axis=0) ** 2) / np.var(w, axis=0).mean(),
                snr=np.log(np.median(w.std(0)) + 1e-12),
                dose=np.mean(esc[i:j]) if len(esc) == len(X) else np.nan,
                local_pr=np.mean([pr(w[:, k]) for k in net]),
                motor=np.log(np.var(Z[:, 1]) / np.var(Z[:, 0])),
                local_lag=np.diag(lag).mean(),
                coord=np.mean(abs(cc[mid])),
                crosslag=np.mean(abs(lag[~np.eye(7, dtype=bool)])),
                remaining=(tr - j) * row["TR_s"] if run == 3 and not state else np.nan,
            )
            rows.append(raw)

    return pd.DataFrame(rows)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    refit(features(args.root)).to_csv(args.output, index=False)
