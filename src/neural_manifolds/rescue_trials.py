"""Aggregate original readout response archives. No checkpoint or pickle loading."""
import csv
from pathlib import Path

import numpy as np


def aggregate(root):
    for index in range(360, 440):
        task = "maintenance" if index // 20 % 2 == 0 else "accumulation"
        family = "modular_rnn" if index < 400 else "modular_gru"
        seed = 2000 + index % 20
        directory, = [p.parent for p in (root / str(index)).glob("*/primary.npz")]
        for bank, n in [("primary", 32), ("check", 512)]:
            row = dict(bank=bank, family=family, task=task, seed=seed, n=n)
            with np.load(directory / (bank + ".npz"), allow_pickle=False) as data:
                target = data["target"]
                if target.shape != (n,) or not np.isin(target, [1, 2]).all():
                    raise ValueError("Invalid first-report targets")
                if ("E" in data) != (task == "maintenance"):
                    raise ValueError("Restoration status inconsistent with task")
                for arm in "A B C1 C2 D1 D2 E F1 F2".split():
                    if arm == "E" and task == "accumulation":
                        row[arm] = None
                        continue
                    action, logits = data[arm], data["scores_" + arm]
                    if logits.shape != (n, 3) or not np.isfinite(logits).all():
                        raise ValueError("Invalid response scores")
                    np.testing.assert_array_equal(action, logits.argmax(1))
                    row[arm] = 100 * np.mean(action == target)
            yield row


if __name__ == "__main__":
    import argparse
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("root", type=Path)
    cli.add_argument("output", type=Path)
    args = cli.parse_args()
    rows = list(aggregate(args.root))
    with args.output.open("x", newline="", encoding="utf8") as out:
        writer = csv.DictWriter(out, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
