"""Reproduce Supplementary Fig. 2e from original NeuroTycho MAT files."""
import argparse
import csv
import hashlib
import io
from pathlib import Path
from zipfile import ZipFile

import numpy as np
from scipy.io import loadmat

ROOT = Path(__file__).resolve().parents[1]
BASE = "20120731PF_Anesthesia+and+Sleep_George_Toru+Yanagawa_mat_ECoG128"
IDS = sorted(range(1, 129), key=lambda i: f"ECoG_ch{i}.mat")[:32]


def rows(path):
    with (ROOT / path).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def vector(d):
    (v,) = [a for k, a in d.items() if not k.startswith("__")
            and isinstance(a, np.ndarray) and a.dtype.kind in "fiu" and a.size > 100]
    return v.reshape(-1)


def replay(path):
    expected = {r["file"]: r["sha256"] for r in rows("data/george-files.csv")}
    states = {r["state"]: r for r in rows("data/george-states.csv")}
    seen, pr = set(), {}
    if len(expected) != 68 or len(rows("data/george-files.csv")) != 68:
        raise ValueError("Expected 68 distinct source records")
    with ZipFile(path) as z:
        if any(z.namelist().count(k) != 1 for k in expected):
            raise ValueError("Missing or ambiguous channel or event member")
        for session, labels in [(1, ("AwakeEyesClosed", "AwakeEyesOpened")),
                                (2, ("Anesthetized",))]:
            def mat(name):
                key = f"{BASE}/Session{session}/{name}.mat"
                b = z.read(key)
                if hashlib.sha256(b).hexdigest() != expected[key]:
                    raise ValueError(f"Unexpected file content in {key}")
                seen.add(key)
                return loadmat(io.BytesIO(b), simplify_cells=True)

            clock = vector(mat("ECoGTime"))
            event = mat("Condition")
            starts = np.ravel(event["ConditionIndex"]).astype(int) - 1
            np.testing.assert_allclose(clock[starts], np.ravel(event["ConditionTime"]),
                                       atol=1e-7, rtol=0)
            edge = dict(zip(np.ravel(event["ConditionLabel"]), starts))
            windows = {}
            for state in labels:
                ix = edge[state + "-Start"] + np.arange(60_000)
                if ix[-1] >= edge[state + "-End"]:
                    raise ValueError(state)
                np.testing.assert_allclose(np.diff(clock[ix]), 0.001, atol=1e-9)
                ref = states[state]
                np.testing.assert_allclose(clock[ix[[0, -1]]],
                                           [float(ref["first_s"]), float(ref["last_s"])])
                if ix.size != int(ref["samples"]) or len(IDS) != int(ref["electrodes"]):
                    raise ValueError("Unexpected acquisition dimensions")
                windows[state] = ix, np.empty((ix.size, len(IDS)), dtype=float)
            for j, i in enumerate(IDS):
                x = vector(mat(f"ECoG_ch{i}"))
                if x.size != clock.size:
                    raise ValueError(f"Length mismatch for channel {i}")
                for ix, matrix in windows.values():
                    matrix[:, j] = x[ix]
            for state, (_, matrix) in windows.items():
                eig = np.maximum(np.linalg.eigvalsh(np.cov(matrix, rowvar=False)), 0)
                pr[state] = eig.sum() ** 2 / (eig * eig).sum()
                np.testing.assert_allclose(pr[state], float(states[state]["PR"]), rtol=1e-10)
                print(f"{state}  {pr[state]:.12f}")
    if seen != set(expected) or len(seen) != 68:
        raise ValueError("Unexpected member list")
    for table in ("publication/source/S2e.csv", "paper_figures/Code/source/S2e.csv"):
        values = {r["label"]: float(r["value"]) for r in rows(table)}
        for label in ("Closed", "Opened"):
            change = pr["Anesthetized"] - pr["AwakeEyes" + label]
            np.testing.assert_allclose(change, values[label], rtol=1e-10)
            print(f"{table}  {label}  {change:+.12f}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path, help="Released subset or original NeuroTycho ZIP")
    replay(parser.parse_args().archive)
