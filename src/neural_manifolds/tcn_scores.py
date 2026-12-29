"""Rebuild TCN seed scores from saved development arrays and reference distances."""
import csv
import hashlib
from pathlib import Path

import numpy as np
from scipy.spatial.distance import pdist
from scipy.stats import rankdata, spearmanr


def score(a, b):
    return float(spearmanr(a, b).statistic) if np.ptp(a) and np.ptp(b) else np.nan


def metrics(operation, seed, folder, identity, bank):
    # The historical reference index 201 has no eligible distance bank.
    rows = [r for r in identity if int(r["seed"]) == seed and r["operation"] == operation]
    if len(rows) not in (5, 6) or len({r["family"] for r in rows}) != len(rows):
        raise ValueError("Expected five or six separate reference architectures")
    if any(int(r["index"]) == 201 or r["family"] == "v11_causal_tcn" for r in rows):
        raise ValueError("Invalid reference")
    result = dict(operation=operation, seed=seed, baseline_families=len(rows))
    for stage in ("untrained", "early", "final"):
        with np.load(folder / (stage + "_states.npz"), allow_pickle=False) as z:
            digest = hashlib.sha256(z["observations"].tobytes() + z["targets"].tobytes()).hexdigest()
            if any(r["bank"] != digest for r in rows):
                raise ValueError("Incompatible probe bank")
            report = z["report"] & z["valid"]
            report[:, 1:] &= ~z["report"][:, :-1]
            i, p = np.nonzero(report)
            expected = np.repeat(np.arange(32), 8 if operation == "updating" else 1)
            if not np.array_equal(i, expected) or p.min() < 1:
                raise ValueError("Unexpected development trial or report count")
            target = z["targets"][i, p]
            h = z["hidden"][i, p - 1].astype(float)
            y = z["latent_stimulus_sign"].reshape(-1) if operation == "maintenance" else target
            d = pdist(h - h.mean(0), "sqeuclidean")
            actual = pdist(y.astype(float)[:, None], "sqeuclidean")
            a = z["logits"][i, p].argmax(1)
            s = np.linalg.svd(h - h.mean(0), compute_uv=False) ** 2
            values = dict(accuracy=(a == target).mean(), pr=s.sum() ** 2 / (s @ s),
                          rho=score(d, actual), omission=(a == 0).mean(), n=len(a))
            for mode in ("final", "untrained"):
                ranks = np.stack([rankdata(bank[r["index"] + "_" + mode + "_pre"]) for r in rows])
                if ranks.shape != (len(rows), len(d)):
                    raise ValueError("Incompatible distances")
                if stage == "untrained" and mode == "final":
                    for row, ref in zip(rows, ranks):
                        np.testing.assert_allclose(score(ref, actual), float(row["rho"]),
                                                   rtol=1e-6, atol=1e-8, equal_nan=True)
                values["from_" + mode] = score(d, ranks.mean(0))
            result.update({stage + "_" + k: v for k, v in values.items()})
    return result


if __name__ == "__main__":
    import argparse
    from .tcn import OPERATIONS
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("root", type=Path)
    cli.add_argument("output", type=Path)
    args = cli.parse_args()
    with (args.root / "identity.csv").open(encoding="utf8") as f:
        items = list(csv.DictReader(f))
    if len(items) != 299 or len({r["index"] for r in items}) != 299:
        raise ValueError("Reference roster incomplete or duplicated")
    records = []
    for j in range(1000, 1010):
        folder = args.root / str(j)
        with np.load(folder / "episode-distances.npz", allow_pickle=False) as bank:
            for op in OPERATIONS:
                records.append(metrics(op, j, folder / op, items, bank))
    with args.output.open("x", newline="", encoding="utf8") as f:
        writer = csv.DictWriter(f, fieldnames=list(records[0]))
        writer.writeheader()
        writer.writerows(records)
