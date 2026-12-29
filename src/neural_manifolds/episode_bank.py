"""Reconstruct the trained-versus-initial family table from episode-distance snapshots."""

import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import rankdata


def summarize(roots):
    x = pd.concat(
        [pd.read_csv(z / "rho.csv", float_precision="round_trip") for z in roots],
        ignore_index=True,
    )
    ds = {}
    for z in roots:
        with np.load(z / "episode-distances.npz", allow_pickle=False) as archive:
            if set(ds) & set(archive.files):
                raise ValueError("Duplicate model snapshot")
            ds.update(dict(archive))
    if x["index"].nunique() != 299 or len(x) != 1196 or 201 in x["index"].values:
        raise ValueError("Unexpected reference roster")
    other = []
    for key, g in x.groupby(["individual", "operation", "phase", "epoch"]):
        if g.bank.nunique() != 1:
            raise ValueError("Different episode banks in a pair")
        vals = [ds[str(i) + "_" + key[3] + "_" + key[2]] for i in g["index"]]
        c = np.corrcoef(rankdata(np.stack(vals), axis=1))
        for j, i in enumerate(g.index):
            other.append((i, float(np.delete(c[j], j).mean())))
    x["across"] = pd.Series(dict(other))
    q = x.pivot(
        index=["operation", "individual", "family", "phase"],
        columns="epoch",
        values=["rho", "net", "across", "choice", "accuracy"],
    )
    q.columns = ["_".join(x) for x in q.columns]
    return q.reset_index()


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("output", type=Path)
    p.add_argument("roots", type=Path, nargs="+")
    args = p.parse_args()
    summarize(args.roots).to_csv(args.output, index=False)
