"""Recreate within-file wake/sleep matches from eligible window features."""

import argparse
from pathlib import Path

import pandas as pd


def match(x):
    metrics = ["raw_pr", "corr_pr", "correlation", "slow_fraction", "log_emg"]
    if x.duplicated(["file", "start_s"]).any():
        raise ValueError("Duplicate epoch")
    out = []
    for _, d in x.groupby("file"):
        if (
            d.individual.nunique() != 1
            or set(d.stage) != {0, 1}
            or d.stage.value_counts().nunique() != 1
        ):
            raise ValueError("Expected balanced support before matching")
        use = d.dropna(subset=["log_emg"]).sort_values(["log_emg", "start_s"])
        a, b = [use[use.stage == i].index.values for i in [0, 1]]
        tol = use.log_emg.std() * 0.2
        i = j = 0
        ia, ib = [], []
        while i < len(a) and j < len(b):
            gap = x.at[a[i], "log_emg"] - x.at[b[j], "log_emg"]
            if abs(gap) <= tol:
                ia.append(a[i])
                ib.append(b[j])
                i += 1
                j += 1
            elif gap < 0:
                i += 1
            else:
                j += 1
        if not ia:
            continue
        row = dict(individual=d.individual.iloc[0], pairs=len(ia))
        old = d.groupby("stage")[metrics].mean()
        new = x.loc[ia + ib].groupby("stage")[metrics].mean()
        for k in metrics:
            row["before_" + k] = old.at[1, k] - old.at[0, k]
            row["matched_" + k] = new.at[1, k] - new.at[0, k]
            row["shift_" + k] = row["matched_" + k] - row["before_" + k]
        out.append(row)
    result = pd.DataFrame(out)
    result.individual = pd.factorize(result.individual, sort=True)[0] + 10001
    return result


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("output", type=Path)
    p.add_argument("files", type=Path, nargs="+")
    args = p.parse_args()
    match(pd.concat([pd.read_csv(f) for f in args.files], ignore_index=True)).to_csv(
        args.output, index=False
    )
