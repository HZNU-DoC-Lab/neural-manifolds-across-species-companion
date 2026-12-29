"""Refit response and time-to-recovery models from eligible window features."""

import argparse
from pathlib import Path
import pandas as pd
import numpy as np
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline


def refit(x):

    n = ["fd", "stim", "run3", "variance", "noise", "snr"]
    g = ["local_pr", "motor", "local_lag"]
    c = ["coord", "crosslag"]
    rows = []
    support = []
    for target, data in [
        ("response", x),
        (
            "recovery",
            x.dropna(subset=["remaining"])
            .sort_values("first")
            .drop_duplicates("individual"),
        ),
    ]:
        for dose in (False, True):
            nn = n + (["dose"] if dose else [])
            z = data.dropna(subset=nn + g + c)
            support.append(
                dict(
                    target=target,
                    dose=dose,
                    subjects=z.individual.nunique(),
                    windows=len(z),
                )
            )
            if z.individual.nunique() < 3:
                continue
            for uid, held in z.groupby("individual"):
                teach = z[z.individual != uid]
                w = 1 / teach.groupby("individual").individual.transform("size")
                w = w / w.mean()
                v = (
                    held[["individual", "run", "first", "state", "remaining"]]
                    .copy()
                    .assign(target=target, dose_control=dose)
                )
                for tag, cols in [
                    ("MN", nn),
                    ("MNG", nn + g),
                    ("MNC", nn + c),
                    ("MNGC", nn + g + c),
                ]:
                    if target == "response":
                        m = make_pipeline(
                            StandardScaler(), LogisticRegression(C=1, max_iter=2000)
                        ).fit(
                            teach[cols],
                            teach.state,
                            logisticregression__sample_weight=w,
                        )
                        p = m.predict_proba(held[cols])[:, 1]
                        v[tag + "_pred"] = p
                        v[tag] = -np.log(
                            np.maximum(np.where(held.state == 1, p, 1 - p), 1.0e-15)
                        )
                    else:
                        m = make_pipeline(StandardScaler(), Ridge(alpha=1)).fit(
                            teach[cols], teach.remaining
                        )
                        p = m.predict(held[cols])
                        v[tag + "_pred"] = p
                        v[tag] = ((p - held.remaining) / teach.remaining.std()) ** 2
                rows.append(v)

    result = pd.concat(rows)
    result.individual = pd.factorize(result.individual, sort=True)[0] + 10001
    return result[["individual", "target", "dose_control", "MN", "MNG", "MNC", "MNGC"]]


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("windows", type=Path)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    refit(pd.read_csv(args.windows)).to_csv(args.output, index=False)
