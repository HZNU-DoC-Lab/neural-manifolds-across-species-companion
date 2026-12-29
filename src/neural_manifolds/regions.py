"""Bind two-state and three-state regional summaries without reusing a session."""

import argparse
from pathlib import Path
import pandas as pd


def merge(files):
    data = pd.concat([pd.read_csv(f) for f in files], ignore_index=True)
    q = (
        data[(data.awake_n > 0) & (data.isoflurane_n > 0)]
        .dropna(subset=["isoflurane-awake"])
        .copy()
    )
    if q.duplicated(["session", "target", "depth", "current", "area"]).any():
        raise ValueError("Duplicate stimulus stratum")
    q["three"] = q.recovery_n > 0
    for col in ["animal", "session"]:
        q[col] = pd.factorize(q[col], sort=True)[0] + 10001
    return q.sort_values(["session", "target", "depth", "current", "area"]).reset_index(
        drop=True
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("output", type=Path)
    p.add_argument("files", type=Path, nargs="+")
    args = p.parse_args()
    merge(args.files).to_csv(args.output, index=False)
