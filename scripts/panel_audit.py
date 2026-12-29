"""Check manuscript panel identities and semantics against the analysis replay."""
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
ART = ROOT / "paper_figures/Code"
REPLAY = ROOT / "outputs/publication"
CONCEPTS = {"F1a", "F2a", "F3a", "F4a"}
TASK = dict(zip(["accumulation", "updating", "maintenance", "discrimination", "action_selection"],
                ["Acc", "Upd", "Mem", "Disc", "Act"]))


def close(x, y):
    np.testing.assert_allclose(x, y, atol=1e-12, rtol=0)


def equal(a, b):
    pd.testing.assert_frame_equal(a, b, check_dtype=False, check_exact=False, atol=1e-12, rtol=0)


def read(folder, key):
    return pd.read_csv(folder / "source" / (key + ".csv"), keep_default_na=False,
                       float_precision="round_trip")


def audit():
    a = pd.read_csv(ART / "panels.csv").set_index("panel", verify_integrity=True)
    b = pd.read_csv(ROOT / "publication/panels.csv").set_index("panel", verify_integrity=True)
    if len(a) != 83 or set(a.index) != set(b.index) or not {"S7a", "S7b", "S7c", "S7d"} <= set(a.index):
        raise ValueError("Panel inventory mismatch")
    results = []
    seeds = pd.read_csv(ROOT / "data/checks/tcn-seeds.csv", float_precision="round_trip")
    seeds["group"] = seeds.operation.map(TASK)
    seeds = seeds.rename(columns={"seed": "subject"}).set_index(["group", "subject"], verify_integrity=True)
    for key, r in a.iterrows():
        x, y = read(ART, key), read(REPLAY, key)
        if (len(x) != r.rows or len(y) != b.loc[key, "rows"] or
                r.file != b.loc[key, "file"] or r.file != f"source/{key}.csv" or
                r.panel_type != ("concept" if key in CONCEPTS else "numeric")):
            raise ValueError(key)
        rule = "same fields and values"
        if key in CONCEPTS:
            if not (ART / "concepts" / (key + ".png")).is_file():
                raise FileNotFoundError(key)
            rule = "illustration and design rows only"
            if key == "F1a":
                equal(x.drop(columns="label"), y.drop(columns="label"))
                rule += ", wording differs"
            else:
                equal(x, y)
        elif key == "F1g":
            equal(x.replace({"source": {"matched-actions.csv": "@matched-actions"}}), y)
            rule = "source alias"
        elif key in ("S1b", "S1c"):
            equal(x.drop(columns="value"), y.drop(columns="value"))
            def joint(folder):
                pairs = pd.concat([read(folder, k).set_index("subject", verify_integrity=True).value
                                   for k in ("S1b", "S1c")], axis=1, keys=["F", "N"])
                return pairs.sort_values(["F", "N"]).reset_index(drop=True)
            equal(joint(ART), joint(REPLAY))
            rule = "joint anonymous pairs, permuted display positions"
        elif key == "F3h":
            for label, stage in zip(("Initial", "Early", "Final"), ("untrained", "early", "final")):
                u = x[x.label == label].set_index(["group", "subject"], verify_integrity=True)
                close(u.value.sort_index(), seeds[stage + "_from_final"].sort_index())
                pd.testing.assert_index_equal(u.index.sort_values(), seeds.index.sort_values())
            agg = x.groupby(["group", "label", "unit"]).value.agg(value="mean", n="size")
            equal(agg, y.set_index(["group", "label", "unit"])[["value", "n"]].sort_index())
            rule = "150 seed values to 15 means"
        elif key == "S2f":
            if set(y.label) != {"Pre", "Post", "Net"} or set(x.label) != {"Baseline", "Net"}:
                raise ValueError(key)
            for row in x.itertuples():
                other = y.set_index("label").loc["Pre" if row.label == "Baseline" else row.label]
                close([row.value, row.lo, row.hi], np.round([other.value, other.lo, other.hi], 3))
                if row.n != other.n or row.unit != other.unit or row.holm != (
                        "<0.001" if other.holm < .001 else f"{other.holm:.3f}"):
                    raise ValueError(row)
            rule = "Pre and Net rounded to 3 decimals, Post only in analysis"
        elif key == "S3f":
            i = x.set_index(["group", "subject"], verify_integrity=True).sort_index()
            j = y.set_index(["label", "subject"], verify_integrity=True).sort_index()
            pd.testing.assert_index_equal(i.index, j.index, check_names=False)
            close(i.value, j.value)
            close(i.value, i.final_rho - i.early_rho)
            close(i.change_pp, i.final_accuracy - i.early_accuracy)
            for t in ("early", "final"):
                close(i[t + "_rho"], seeds.loc[i.index, t + "_from_final"])
                close(i[t + "_accuracy"], 100 * j[t + "_accuracy"])
            np.testing.assert_array_equal(i.same_score, j.group == "Equal")
            np.testing.assert_array_equal(i.same_score, i.early_accuracy == i.final_accuracy)
            rule = "operation and seed, percent vs fraction, same-score coding"
        else:
            equal(x, y)
        results.append((key, r.panel_type, len(x), len(y), rule))
    frame = pd.DataFrame(results, columns=["panel", "type", "paper_rows", "analysis_rows", "comparison"])
    frame.to_csv(REPLAY / "semantic-audit.csv", index=False)
    print(frame.groupby("type").size().to_dict(), "panels checked")


if __name__ == "__main__":
    audit()
