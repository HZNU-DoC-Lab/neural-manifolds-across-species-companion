"""Rebuild canonical statistical inputs from original study exports, never from test results."""

import argparse
from pathlib import Path
import hashlib
import json
import numpy as np
import pandas as pd


def build(root, group):
    def read(p):
        return pd.read_csv(root / p, float_precision="round_trip")

    def encode(x):
        for k in ["individual", "animal", "session", "individual_id"]:
            if k in x:
                if k == "session" and "rep" in x and x[k].isna().any():
                    if not x[k].isna().equals(x.rep.eq(-1)):
                        raise ValueError("Missing session outside pooled reference")
                    ids = pd.factorize(x[k], sort=True)[0]
                    x[k] = pd.Series(ids + 10001, index=x.index, dtype="Int64").mask(ids < 0)
                    continue
                if x[k].isna().any():
                    raise ValueError("Missing unit")
                x[k] = pd.factorize(x[k], sort=True)[0] + 10001
        return x.to_csv(index=False, lineterminator="\n")

    def rdm(x, fields):
        return encode(x[fields.split() + list("abcdef")].copy())

    def shards(pattern, count):
        files = sorted(root.glob(pattern))
        if len(files) != count:
            raise ValueError("Wrong shard count for " + pattern)
        return files

    def pool(paths):
        return pd.concat([read(p) for p in paths], ignore_index=True)

    tables = {}
    if group == "03":
        models = read("AI-predicted-distance-source.csv")
        models["operation"] = "discrimination"
        models["anchor"] = models["index"]
        z = pd.concat(
            [models, pool(shards("mismatch/*/mismatch.csv", 10))], ignore_index=True
        )
        freeze = json.loads((root / "exploratory-before-score-freeze.json").read_text())
        labels = [t["condition"] for t in freeze["conditions"]]
        mp = [(labels[i], labels[j]) for i, j in zip(*np.triu_indices(4, 1))]
        y = z.pivot(
            index=["family", "seed", "anchor", "operation"],
            columns=["condition_a", "condition_b"],
            values="predicted_distance",
        ).loc[:, mp]
        if 201 in z["index"].values or y.shape != (295, 6):
            raise ValueError("Model roster")
        y.columns = list("abcdef")
        feat = read("frozen-feature-control-source.csv")
        fl = []
        for (area, tr), g in feat.groupby(["area", "transform"]):
            rows = (
                g[g.control == "stimulus"]
                .set_index(["condition_a", "condition_b"])
                .loc[mp]
            )
            for j, (_, item) in enumerate(rows.iterrows()):
                fl.append(
                    dict(
                        area=area,
                        transform=tr,
                        pair=j,
                        stimulus=item.distance,
                        observed=item.mouse_distance,
                    )
                )
        raw = read("four-condition-block-bootstrap-source.csv")
        tables["disc_banks.csv"] = encode(y.reset_index())
        tables["disc_observed.csv"] = encode(pd.DataFrame(fl))
        tables["disc_draws.csv"] = encode(
            raw.drop(columns="reused_original_defined_draw")
        )
    elif group in ("04", "05"):
        x = read("biological.csv")
        tables["animal_rdms.csv"] = rdm(
            x[x.count_ok], "operation individual session area split_rho"
        )
        if group == "04":
            tables["action_rdms.csv"] = rdm(
                pool(shards("action/*/networks.csv", 10)),
                "operation anchor training index",
            )
        else:
            models = [
                read(p).assign(anchor=int(p.parent.name))
                for p in shards("rat/*/networks.csv", 19)
            ]
            tables["rat_rdms.csv"] = rdm(
                pd.concat(models, ignore_index=True), "anchor training index"
            )
    elif group == "07":
        tables["update_rdms.csv"] = rdm(
            pool(shards("update/*/model-geometry.csv", 10)),
            "family seed operation model",
        )
        tables["update_mouse.csv"] = rdm(read("geometry.csv"), "animal area pair")
    elif group == "09":
        tables["held.csv"] = encode(read("held-pulse-source.csv"))
    elif group in ("16", "19"):
        files = (
            {"language": "language-operation-seed-source"}
            if group == "16"
            else {k: k for k in ["draws", "pulse", "losses"]}
        )
        for name, source in files.items():
            frame = read(source + ".csv")
            cols = [
                k
                for k in frame
                if not k.startswith("vs_")
                and k
                not in ("difference", "paired_gain_pp", "excess", "delta_C", "delta_G")
            ]
            tables[name + ".csv"] = encode(frame[cols].copy())
        if group == "19":
            rows = json.loads((root / "cohort-index.json").read_text())["rows"]
            tables["sim.json"] = json.dumps(
                [
                    {
                        k: r[k]
                        for k in (
                            "scenario",
                            "replicate",
                            "individual_metrics",
                            "failures",
                        )
                    }
                    for r in rows
                ]
            )
    elif group == "17":
        ids = ["family", "task", "seed"]
        metrics = ["content_A", "content_B", "coordination", "task_use"]
        all_cases = pd.read_csv(root / "per-model-conditioned-outcomes.csv")
        cases = all_cases[
            all_cases.case_id.isin(
                ["exchange_dose1_delay0_rescue0", "local_dose1_delay0_rescue0"]
            )
        ]
        tables["early.csv"] = encode(cases[ids + ["intervention"] + metrics])
        base = []
        for path in shards("calibration/*.json", 80):
            obj = json.loads(path.read_text())
            base.append(
                {
                    **{k: obj[k] for k in ids},
                    **{k: obj["calibration_reference"][k] for k in metrics},
                }
            )
        tables["base.csv"] = encode(pd.DataFrame(base))
        z = read("seeds.csv")
        z = z[
            (z.arm == "none")
            | ((z.dose == 1) & z.arm.isin(["span", "exchange"]) & ~z.released)
        ]
        tables["later.csv"] = encode(
            z[
                ids
                + ["arm", "refit_A", "refit_B", "coordination", "task_accuracy"]
                + [k for k in z if k.startswith("sdref_")]
            ]
        )
    else:
        raise ValueError("Unknown export group")
    return tables


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("group", choices="03 04 05 07 09 16 17 19".split())
    cli.add_argument("root", type=Path)
    cli.add_argument("output", type=Path)
    args = cli.parse_args()
    entries = json.loads(Path(__file__).with_name("input-contract.json").read_text())
    expected = {
        f: rec["sha256"]
        for i in (args.group, args.group + "b")
        for f, rec in entries.get(i, {}).items()
    }
    tables = build(args.root.resolve(), args.group)
    if set(tables) != set(expected):
        raise ValueError("Unexpected input names")
    for name, data in tables.items():
        if hashlib.sha256(data.encode()).hexdigest() != expected[name]:
            raise ValueError("Different source or serialization for " + name)
    args.output.mkdir(parents=True, exist_ok=True)
    for name, data in tables.items():
        (args.output / name).write_bytes(data.encode())
        print(name, expected[name])
