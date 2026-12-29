"""Refit image prediction from the original IT matrices, 178 shared stimuli and preprocessed EEG vectors."""

from pathlib import Path
import argparse
import io
import zipfile

import h5py
import numpy as np
import pandas as pd
from PIL import Image
from scipy.spatial.distance import pdist
from scipy.stats import spearmanr


def filekey(k):
    if isinstance(k, bytes):
        k = k.decode()
    return str(k).replace("\\", "/").split("/")[-1].strip().lower()


def visual(root, ids, people, pictures, matrices):
    keep = ids.image.tolist()
    if (
        len(set(keep)) != 178
        or keep != sorted(keep)
        or len(people) != 10
        or not np.array_equal(ids.fold, np.arange(178) % 5)
    ):
        raise ValueError("Unexpected stimulus bank or folds")
    ix = ids.eeg.to_numpy()
    rows = []
    hold = []
    with zipfile.ZipFile(pictures) as z:
        names = {filekey(i): i for i in z.namelist() if "__MACOSX" not in i}
        vec = {
            k: np.asarray(
                Image.open(io.BytesIO(z.read(names[k])))
                .convert("RGB")
                .resize((16, 16)),
                float,
            ).ravel()
            / 255
            for k in keep
        }
    for m in ["F", "N"]:
        with h5py.File(matrices[m], "r") as f:
            raw = f["train_MUA"][()]
        if raw.shape[0] == 1024:
            raw = raw.T
        if raw.shape != (22248, 1024):
            raise ValueError("TVSD shape")
        sub = (
            raw[ids.row.to_numpy()][:, 768:1024]
            if m == "N"
            else raw[ids.row.to_numpy()][:, 512:832]
        )
        X = sub[:, np.isfinite(sub).all(0)]
        a0, b0 = np.triu_indices(len(keep), 1)
        z = np.stack([vec[k] for k in keep])
        F = np.stack(
            [
                abs(v[a0] - v[b0])
                for v in [
                    z.reshape(len(z), -1, 3)
                    @ np.array([0.299, 0.587, 0.114])
                    @ np.ones(256)
                    / 256,
                    z.std(1),
                ]
            ]
            + [pdist(z)],
            1,
        )
        g = pdist(X, "correlation")
        shuf = pdist(np.random.default_rng(0).permutation(X), "correlation")
        Y = {
            k: pdist(np.load(people[k], allow_pickle=False)[ix], "correlation")
            for k in people
        }
        for k, y in Y.items():
            learn = np.mean([v for p, v in Y.items() if p != k], 0)
            row = dict(
                individual=k, monkey=m, n_images=len(ix), rho=spearmanr(g, y).statistic
            )
            for label, design in [
                ("base", F),
                ("plus", np.c_[F, g]),
                ("mismatch", np.c_[F, shuf]),
            ]:
                errors = []
                for fold in range(5):
                    train = (a0 % 5 != fold) & (b0 % 5 != fold)
                    test = (a0 % 5 == fold) & (b0 % 5 == fold)
                    U = np.c_[np.ones(len(y)), design]
                    pred = (
                        U[test] @ np.linalg.lstsq(U[train], learn[train], rcond=None)[0]
                    )
                    errors.extend((pred - y[test]) ** 2)
                    hold.append(
                        dict(
                            person=k,
                            monkey=m,
                            fold=fold,
                            model=label,
                            n=int(test.sum()),
                            mse=np.mean((pred - y[test]) ** 2),
                        )
                    )
                row[label] = np.mean(errors)
            row.update(
                gain=row["base"] - row["plus"], specific=row["mismatch"] - row["plus"]
            )
            rows.append(row)
    if len(hold) != 300:
        raise ValueError("Incomplete fold results")
    result = pd.DataFrame(rows)
    result.individual = pd.factorize(result.individual, sort=True)[0] + 10001
    return result[
        ["individual", "monkey", "n_images", "base", "plus", "mismatch", "rho"]
    ]


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    r = args.root
    visual(
        r,
        pd.read_csv(Path(__file__).with_name("images.csv")),
        {i: r / f"{i:02d}.npy" for i in range(1, 11)},
        r / "pictures.zip",
        {m: r / (m + "mua.mat") for m in "FN"},
    ).to_csv(args.output, index=False)
