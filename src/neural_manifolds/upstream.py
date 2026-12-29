"""Recompute development effects from upstream observations. See docs/upstream.md."""

import argparse
import json
from itertools import permutations
from pathlib import Path

import numpy as np
import pandas as pd

from .statistics import individual_effect_summary, nested_endpoint_models


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def read(root, name):
    return pd.read_csv(root / (name + ".csv"), float_precision="round_trip")


def atlas(root):
    return effects(read(root, "worm"), ["genotype"], ["PR", "spectral_repeatability"])


def vision(root):
    s = read(root, "visual")
    require(
        len(s) == 20
        and (s.n_images == 178).all()
        and not s.duplicated(["monkey", "individual"]).any()
        and s.individual.nunique() == 10,
        "paired image bank",
    )
    rows = []
    for monkey, x in s.groupby("monkey"):
        x = x.set_index("individual")
        for name, value in [
            ("gain", x.base - x.plus),
            ("specific", x.mismatch - x.plus),
            ("rho", x.rho),
        ]:
            result = ci(value)
            lo, hi = result.pop("ci95")
            rows.append(
                dict(
                    monkey=monkey,
                    measure=name,
                    **result,
                    lo=lo,
                    hi=hi,
                    positive=(value > 0).sum(),
                    base_mean=x.base.mean(),
                    joint_mean=x.plus.mean(),
                    shuffled_mean=x.mismatch.mean(),
                )
            )
        applyholm(rows[-3:])
        for row in rows[-3:]:
            row["per_monkey_holm"] = row.pop("holm")
    applyholm(rows)
    return pd.DataFrame(rows)


def discrimination(root):
    models = read(root, "disc_banks").set_index(
        ["family", "seed", "anchor", "operation"]
    )
    labels = ["discrimination"] + sorted(
        set(models.index.get_level_values("operation")) - {"discrimination"}
    )
    blocks = [models.xs(k, level="operation").sort_index() for k in labels]
    require(
        all(b.index.equals(blocks[0].index) for b in blocks),
        "mismatched model identity",
    )
    nets = unit(np.stack([b.values for b in blocks]))
    require(nets.shape == (5, 59, 6), "discrimination banks")
    observed = read(root, "disc_observed")
    draws = read(root, "disc_draws")
    rows = []
    for (area, tr), g in observed.groupby(["area", "transform"]):
        ref = g.set_index("pair").loc[range(6)]
        part = draws[(draws.area == area) & (draws["transform"] == tr)]
        bank = part.pivot(index="replicate", columns="pair", values="value").loc[
            range(500), range(6)
        ]
        ds = np.vstack([ref.observed, bank])
        ok = np.isfinite(ds).all(1) & (np.ptp(ds, axis=1) > 0)
        require(ok[0] and ok[1:].any(), "missing original support")
        y = unit(ds[ok])
        scores = (y @ nets.transpose(2, 0, 1).reshape(6, -1)).reshape(len(y), 5, 59)
        same = scores[:, 0].mean(-1)
        best = scores[:, 1:].max(1).mean(-1)
        base = y @ unit(ref.stimulus.to_numpy())
        row = dict(
            area=area,
            transform=tr,
            attempted=500,
            defined=len(y) - 1,
            undefined=501 - len(y),
            mice=1,
            groups=59,
        )
        for k, x in dict(
            same=same,
            best=best,
            difference=same - best,
            stimulus=base,
            vs_stimulus=same - base,
        ).items():
            row[k] = x[0]
            row[k + "_lo"], row[k + "_hi"] = np.quantile(x[1:], [0.025, 0.975])
        rows.append(row)
    return pd.DataFrame(rows)


def unit(x):
    c = x - x.mean(-1, keepdims=True)
    require((np.linalg.norm(c, axis=-1) > 0).all(), "Constant RDM")
    return c / np.linalg.norm(c, axis=-1, keepdims=True)


def bank(root, rat):
    from scipy.spatial.distance import pdist, squareform
    import itertools

    op = "accumulation" if rat else "action_selection"
    d = read(root, "animal_rdms")
    t = read(root, "rat_rdms" if rat else "action_rdms")
    require(
        201 not in t["index"].values and len(t) == (95 if rat else 295),
        "development roster",
    )
    cols = list("abcdef")
    cells = np.array(list(itertools.product([-1, 1], repeat=2)))
    basis = unit(
        np.stack(
            [
                pdist(x[:, None], "sqeuclidean")
                for x in [cells[:, 0], cells[:, 1], cells.prod(1)]
            ]
        )
    )
    modes = [op] + sorted(set(t.training) - {op})
    ids = sorted(t.anchor.unique())
    models = unit(
        np.stack(
            [
                t[t.training == m].set_index("anchor").loc[ids, cols].values
                for m in modes
            ]
        )
    )
    rows = []
    for _, record in d[d.operation == op].iterrows():
        D = squareform(record[cols].to_numpy(float))
        y = unit(
            np.stack(
                [squareform(D[np.ix_(u, u)]) for u in itertools.permutations(range(4))]
            )
        )
        x = models @ y.T
        other = x[1:, :, 0]
        w = pd.DataFrame(x[:, :, 0].T, columns=modes)
        w["anchor"] = ids
        w["operation"] = op
        w["individual"] = record.individual
        w["session"] = record.session
        w["same"] = x[0, :, 0]
        w["best"] = other.max(0)
        w["mean_other"] = other.mean(0)
        w["shuffle"] = x[0, :, 1:].mean(1)
        for name, value in zip(
            ["sign", "choice", "product"]
            if rat
            else ["first_factor", "second_factor", "product"],
            basis @ y[0],
        ):
            w[name] = value
        rows.append(w)
    return pd.concat(rows, ignore_index=True)


def update_bank(root):
    from scipy.spatial.distance import pdist, squareform

    d = read(root, "update_rdms")
    m = read(root, "update_mouse")
    require(
        len(d) == 295 and d.model.is_unique and 201 not in d.model.values,
        "development banks",
    )
    col = list("abcdef")
    cells7 = [(-1, -1), (-1, 1), (1, -1), (1, 1)]
    networks = unit(d[col].to_numpy())
    rows = []
    X = np.array(cells7)
    ctrl = unit(
        np.stack(
            [
                pdist(x[:, None], "sqeuclidean")
                for x in [X[:, 1], X[:, 0], X[:, 0] * X[:, 1]]
            ]
        )
    )
    for _, q in m.iterrows():
        z = squareform(q[col].to_numpy(float))
        meta = dict(individual=q.animal, area=q.area, pair=q["pair"])
        for order in [[0, 1, 2, 3], [1, 0, 2, 3], [0, 1, 3, 2], [1, 0, 3, 2]]:
            x = unit(squareform(z[np.ix_(order, order)]))
            a = d[["family", "seed", "operation"]].copy()
            a["r"] = networks @ x
            wide = a.pivot(index=["family", "seed"], columns="operation", values="r")
            wrong = wide.drop(columns="updating")
            r = dict(
                **meta,
                permutation="p" + "".join(map(str, order)),
                same=wide.updating.mean(),
                best=wrong.max(axis=1).mean(),
                mean_other=wrong.mean(axis=1).mean(),
                **dict(zip(["cue", "rule", "required_action"], ctrl @ x)),
            )
            rows.append(r)
    raw = pd.DataFrame(rows)
    keys = ["individual", "area", "pair"]
    x = raw[raw.permutation == "p0123"].set_index(keys).drop(columns="permutation")
    x["shuffle"] = raw[raw.permutation != "p0123"].groupby(keys).same.mean()
    return x.reset_index()


def action(root):
    op = "action_selection"
    d = bank(root, False)
    ops = sorted(["discrimination", "accumulation", "maintenance", "updating"])
    z = (
        d[d.operation == op]
        .groupby(["individual", "session", "anchor"])[ops + [op]]
        .mean()
        .groupby(["individual", "anchor"])
        .mean()
        .reset_index()
    )
    require(
        z.shape[0] == 12 * 59 and z.groupby("individual").size().eq(59).all(),
        "anchor roster",
    )
    scores = {}
    for j in z.individual.unique():
        train = z[z.individual != j].groupby("anchor")[ops].mean()
        held = z[z.individual == j].set_index("anchor")
        scores[j] = np.mean(
            [r[op] - r[train.loc[i].idxmax()] for i, r in held.iterrows()]
        )
    x = d
    x = (
        x[x.operation == op]
        .groupby(["individual", "session"])
        .mean(numeric_only=True)
        .groupby(level=0)
        .mean()
    )
    x["diff"] = pd.Series(scores)
    for k in [
        "best",
        "mean_other",
        "shuffle",
        "first_factor",
        "second_factor",
        "product",
    ]:
        x["vs_" + k] = x.same - x[k]
    return adjust(
        [
            dict(measure=k, family="action", **interval(x[k]))
            for k in x
            if k == "diff" or k.startswith("vs_")
        ]
    )


def accumulation(root):
    x = bank(root, True).drop(
        columns=[
            "operation",
            "accumulation",
            "discrimination",
            "action_selection",
            "maintenance",
            "updating",
        ]
    )
    for k in ["best", "mean_other", "shuffle", "sign", "choice", "product"]:
        x["vs_" + k] = x.same - x[k]
    return (
        x.groupby(["individual", "session"])
        .mean(numeric_only=True)
        .groupby(level=0)
        .mean()
        .reset_index()
    )


def maintenance(root):
    x = read(root, "maintenance")
    w = (
        x[x.delay.notna()]
        .groupby("individual")[["sample", "delay", "fixed", "later_use"]]
        .mean()
        .reset_index()
    )
    w["delay_vs_sample"] = w.delay - w["sample"]
    w["change_readout"] = w.delay - w.fixed
    w["delay_vs_chance"] = w.delay - 0.5
    w["panel"] = "response_plan"
    return effects(
        w, ["panel"], ["delay_vs_sample", "change_readout", "delay_vs_chance"]
    )


def updating(root):
    x = update_bank(root)
    scores = []
    for k in ["best", "mean_other", "shuffle", "cue", "rule", "required_action"]:
        scores.append("vs_" + k)
        x[scores[-1]] = x.same - x[k]
    units = (
        x.groupby(["individual", "area"])[scores]
        .mean()
        .groupby(level=0)
        .mean()
        .reset_index()
    )
    units["panel"] = "both"
    return effects(units, ["panel"], scores)


def human(root):
    x = read(root, "human")
    keys = ["target", "dose_control"]
    avg = (
        x.groupby(keys + ["individual"])[["MN", "MNG", "MNC", "MNGC"]]
        .mean()
        .reset_index()
    )
    avg["deltaC"] = avg.MNG - avg.MNGC
    avg["deltaG"] = avg.MNC - avg.MNGC
    return effects(avg, keys, ["deltaC", "deltaG"])


def propagation(root):
    summary = []
    tab = read(root, "held")
    require(
        not tab.duplicated(["individual", "state", "current", "panel"]).any(),
        "duplicate pulse",
    )
    for panel, contrast_name in [
        ("pair", "isoflurane-awake"),
        ("three", "isoflurane-awake"),
        ("three", "recovery-isoflurane"),
        ("three", "recovery-awake"),
    ]:
        h = tab[tab.panel == panel]
        b0, a0 = contrast_name.split("-")

        def state(name):
            return (
                h[h.state == name]
                .drop(columns=["panel", "state"])
                .set_index(["individual", "current"])
            )

        d = state(b0) - state(a0)
        d["log_count"] = np.log(state(b0).outcomes / state(a0).outcomes)
        d = d.reset_index().dropna(
            subset=[
                "ld",
                "pr",
                "info",
                "native",
                "swap",
                "shift",
                "common",
                "reverse",
                "pre",
                "local",
                "log_count",
                "variability",
            ]
        )
        d = (
            d[d.groupby("current").individual.transform("size") >= 2]
            .copy()
            .reset_index(drop=True)
        )
        d["covariate_current"] = d.current / 10
        meta = dict(panel=panel, contrast=contrast_name)
        who = d.individual.astype(str).to_numpy()
        n = d.individual.nunique()
        y = d.ld.to_numpy()
        require(
            n >= 3 and not d.duplicated(["individual", "current"]).any(),
            "propagation folds",
        )
        for c in ["native", "swap", "shift", "common", "reverse", "without_local"]:
            cov = ["pre", "variability", "covariate_current", "log_count"] + (
                [] if c == "without_local" else ["local"]
            )
            res = nested_endpoint_models(
                d[cov].values,
                d[["pr", "info"]].values,
                d[["native" if c == "without_local" else c]].values,
                y,
                who,
                comparison_id="S3_mouse_propagation_delta_C_development",
                binary=False,
                outer_splits=n,
            )
            e = pd.DataFrame(res["individual_losses"])
            for v in ["delta_C", "delta_G"]:
                summary.append(
                    dict(
                        meta,
                        metric=v,
                        control=c,
                        family="predictive",
                        **interval(e[v]),
                        **e[["MN", "MNG", "MNC", "MNGC"]].mean().to_dict(),
                    )
                )
            if c == "native":
                native = e.set_index("individual_id")
            elif c == "without_local":
                x = e.set_index("individual_id").MN - native.MN
                summary.append(
                    dict(
                        meta,
                        metric="add_local",
                        control=c,
                        family="predictive",
                        **interval(x),
                    )
                )
            else:
                x = e.set_index("individual_id").MNGC - native.MNGC
                summary.append(
                    dict(
                        meta,
                        metric="native_vs_null",
                        control=c,
                        family="predictive",
                        **interval(x),
                    )
                )
    return adjust(summary)


def sleep(root, cohort):
    x = read(root, cohort)
    a = x.groupby("individual").mean(numeric_only=True)
    rows = []
    for name in ["slow_fraction", "correlation", "raw_pr", "corr_pr"]:
        before = a["before_" + name]
        matched = a["matched_" + name]
        for shift, values in [(False, matched), (True, matched - before)]:
            rows.append(dict(metric=name, shift=shift, **ci(values.dropna())))
    applyholm(rows)
    return pd.DataFrame(
        [
            dict(
                cohort=cohort,
                metric=q["metric"],
                independent=len(a),
                files=len(x),
                pairs=x.pairs.sum(),
                before=a["before_" + q["metric"]].mean(),
                matched=q["mean_effect"],
                ci95=q["ci95"],
                holm=q["holm"],
                change=h["mean_effect"],
                change_ci=h["ci95"],
                change_holm=h["holm"],
            )
            for q, h in zip(rows[::2], rows[1::2])
        ]
    )


def recovery(root):
    q = read(root, "recovery")
    require(
        (len(q), q.animal.nunique(), q.session.nunique()) == (849, 17, 18),
        "stimulus strata",
    )
    return raw(q, ["pre", "post", "net"])[0]


def training(root):
    x = read(root, "trained")
    cols = []
    for k in ["rho", "net", "across", "choice", "accuracy"]:
        x[k + "_gain"] = x[k + "_final"] - x[k + "_untrained"]
        cols.append(k + "_gain")
    u = x.groupby(["operation", "phase", "individual"])[cols].mean().reset_index()
    return effects(u, ["operation", "phase"], cols)


def language(root):
    x = read(root, "language")
    scores = []
    for (k, seed), w in x.groupby(["family", "adapter_seed"]):
        require(len(w) == 5 and w.operation.is_unique, "language operation set")
        scores.append(
            dict(
                model=k,
                seed=seed,
                gain=np.average(
                    (w.adapted_accuracy - w.frozen_accuracy) * 100, weights=w.choices
                ),
            )
        )
    return adjust(
        [
            dict(model=k, family="language", **interval(w.gain))
            for k, w in pd.DataFrame(scores).groupby("model")
        ]
    )


def interactions(root, later=False):
    features = ["content_A", "content_B", "coordination", "task_use"]
    group = ["family", "task", "seed"]
    if later:
        records = read(root, "later")
        base = records[records.arm == "none"].set_index(group)[
            ["sdref_" + k for k in features]
        ]
        bank = records.set_index(["arm"] + group)[
            ["refit_A", "refit_B", "coordination", "task_accuracy"]
        ]
        ctrl = "span"
    else:
        base = read(root, "base").set_index(group)[features]
        bank = read(root, "early").set_index(["intervention"] + group)[features]
        ctrl = "local"
    a = bank.xs("exchange").sort_index()
    b = bank.xs(ctrl).sort_index()
    sd = base.groupby(level=[0, 1]).std(ddof=1)
    require(
        a.index.equals(b.index)
        and a.index.equals(base.sort_index().index)
        and (sd > 0).all().all(),
        "calibration support",
    )
    z = (a - b).values / sd.reindex(a.index.droplevel("seed")).values
    return pd.DataFrame(
        {"interaction": z[:, 2:].mean(1) - z[:, :2].mean(1)}, index=a.index
    ).reset_index()


def interaction(root, later=False):
    s = interactions(root, later)
    rows = []
    for (model, task), x in s.groupby(["family", "task"]):
        require(
            len(x) == 20 and set(x.seed) == set(range(2000, 2020)), "intervention seeds"
        )
        q = ci(x.set_index("seed").interaction)
        rows.append(
            dict(
                family=model,
                task=task,
                n=20,
                mean=q["mean_effect"],
                lo=q["ci95"][0],
                hi=q["ci95"][1],
                p_uncorrected=q["p_signflip_two_sided"],
                positive=(x.interaction > 0).sum(),
            )
        )
    m = pd.DataFrame(rows)
    ps = m.p_uncorrected
    ix = ps.sort_values().index
    m.loc[ix, "holm_development_4"] = np.maximum.accumulate(
        ps[ix].to_numpy() * np.arange(4, 0, -1)
    ).clip(max=1)
    return m


def biological(root):
    x = read(root, "bio")
    cfg = json.loads((root / "ai.json").read_text())
    x["behavior"] = x.on - x.off
    x["fixed_shift"] = x.fixed - x.normal
    x["adapted_shift"] = x.adapted - x.normal
    x["gain"] = x.adapted - x.fixed
    x["gap"] = x.adapted_shift - x.behavior
    x["sham_gain"] = x.adapted - x.shuffle
    x["error_above"] = x.error - 50
    cols = ["behavior", "fixed_shift", "adapted_shift"]
    keys = ["area", "site", "code"]

    d = x.groupby(keys + ["individual"]).mean(numeric_only=True).reset_index()
    y = d[cols].to_numpy()

    pred = np.array([cfg["prediction"][k] for k in ["behavior", "fixed", "adapted"]])

    def mae(p):
        return abs(y - p).mean(1)

    d["ai_mae"] = mae(pred)
    d["zero"] = mae(0)
    d["generic"] = mae(pred[0])
    d["mismatch"] = mae(np.array(cfg["task_mismatch"]))
    d["scrambled"] = np.mean([mae(p) for p in list(permutations(pred))[1:]], axis=0)
    m = []
    for key in ["zero", "generic", "scrambled", "mismatch"]:
        d["vs_" + key] = d[key] - d.ai_mae
        m.append("vs_" + key)

    tab = effects(
        d,
        keys,
        cols
        + m
        + ["gain", "gap", "sham_gain", "error_above"]
        + [k for k in ["return_gain", "remaining_gap"] if k in d],
    )
    return tab


def ci(d):
    if len(d) < 2:
        return dict(
            n_individuals=len(d),
            mean_effect=float(d.mean()) if len(d) else None,
            ci95=None,
        )
    x = individual_effect_summary(
        d.to_numpy(dtype=float),
        individual_ids=d.index.to_numpy(),
        bootstrap=5000,
        permutations=9999,
        seed=0,
    )
    return {
        k: v
        for k, v in x.items()
        if k in ("n_individuals", "mean_effect", "ci95", "p_signflip_two_sided")
    }


def applyholm(rows):
    tests = sorted(
        [r for r in rows if "p_signflip_two_sided" in r],
        key=lambda r: r["p_signflip_two_sided"],
    )
    h = 0.0
    for i, x in enumerate(tests):
        h = max(h, min(1.0, (len(tests) - i) * x["p_signflip_two_sided"]))
        x["holm"] = h


def effects(d, keys, metrics):
    rows = []
    for k, g in d.groupby(keys, dropna=False):
        if not isinstance(k, tuple):
            k = (k,)
        for col in metrics:
            s = g.set_index("individual")[col].dropna()
            if len(s):
                require(s.index.is_unique, "duplicate independent unit")
                rows.append(dict(zip(keys, k), measure=col, **ci(s)))
    applyholm(rows)
    return pd.DataFrame(rows)


phases = ["awake", "isoflurane", "recovery"]
contrast = [(0, 1), (1, 2), (0, 2)]
white = ["alv", "ccb", "ccg", "cing", "fi", "or"]
thalamus = "AD CL Eth IGL LD LGd-ip LGd-sh LGv LP MGd MGm MGv PIL PO PoT RT SGN VAL VPL VPM".split()
common = ["MOs", "LD", "ACAd", "CA3", "CA1", "ACAv"]


def interval(x):
    x = np.asarray(x, float)
    n = len(x)
    require(n and np.isfinite(x).all(), "empty or nonfinite vector")
    mu = x.mean()
    r = dict(
        n=n,
        change=mu,
        up=int((x > 0).sum()),
        down=int((x < 0).sum()),
        tie=int((x == 0).sum()),
    )
    if n < 2:
        return r
    boot = np.random.default_rng(0).choice(x, (5000, n)).mean(1)
    loo = (x.sum() - x) / (n - 1)
    v = np.array([0.0])
    for y in x:
        v = np.r_[v + y, v - y]
    return dict(
        r,
        lo=np.quantile(boot, 0.025),
        hi=np.quantile(boot, 0.975),
        dz=mu / x.std(ddof=1) if x.std(ddof=1) > 0 else np.nan,
        p=float((abs(v) >= abs(x.sum()) - 1e-12).mean()),
        loo_min=loo.min(),
        loo_max=loo.max(),
    )


def adjust(x):
    x = pd.DataFrame(x)
    x["holm"] = np.nan
    if "p" in x:
        for _, z in x.dropna(subset=["p"]).groupby("family"):
            s = z.p.sort_values()
            x.loc[s.index, "holm"] = np.minimum(
                1, np.maximum.accumulate(s.values * np.arange(len(s), 0, -1))
            )
    return x


def collapse(q, cols):
    g = ["animal", "session", "target", "depth", "current"]
    a = q.groupby(g)[cols].mean()
    while len(g) > 1:
        g.pop()
        a = a.groupby(level=g).mean()
    return a


def groups(q):
    return (
        [
            ("overall", "gray", q[~q.area.isin(white)]),
            ("sensitivity", "all_labels", q),
            ("anatomy", "direct", q[q.local]),
            ("anatomy", "thalamic", q[q.area.isin(thalamus)]),
            (
                "anatomy",
                "SSp_subfield",
                q[q.target.eq("SSp") & q.area.str.startswith("SSp-")],
            ),
        ]
        + [("region", k, q[q.area == k]) for k in common]
        + [
            ("region", "MOs_at_" + k, q[(q.area == "MOs") & (q.target == k)])
            for k in ["MOs", "SSp"]
        ]
    )


def raw(q, metrics):
    result = []
    people = []
    loo = []
    for panel, base in [("pair", q), ("three", q[q.three])]:
        if base.empty:
            continue
        states = phases[: 2 if panel == "pair" else 3]
        for kind in metrics:
            v = base.copy()
            if kind in ("pre", "post"):
                for k in states:
                    v[k] = v[k + "_baseline"] + (v[k] if kind == "post" else 0.0)
            tests = groups(v)
            cell = ["animal", "session", "target", "depth", "current"]
            for name, tar, ref in [
                ("thalamic_minus_direct", v[v.area.isin(thalamus)], v[v.local])
            ] + [
                (k + "_minus_MOs", v[v.area == k], v[v.area == "MOs"])
                for k in common[1:]
            ]:
                left = tar.groupby(cell)[states].mean()
                right = ref.groupby(cell)[states].mean()
                u = (left - right).dropna().reset_index()
                tests.append(("regional_difference", name, u))
            for family, name, r in tests:
                if r.empty or (
                    family not in ["overall", "sensitivity"] and kind != "net"
                ):
                    continue
                a = collapse(r, states)
                meta = dict(panel=panel, metric=kind, scope=name, family=family)
                people.extend(
                    [dict(meta, animal=i, **z.to_dict()) for i, z in a.iterrows()]
                )
                for i, j in contrast[:1] if panel == "pair" else contrast:
                    p, b = states[i], states[j]
                    d = a[b] - a[p]
                    comparison = dict(meta, contrast=b + "-" + p)
                    result.append(
                        dict(
                            comparison,
                            before=a[p].mean(),
                            after=a[b].mean(),
                            percent=100 * d.mean() / a[p].mean()
                            if kind in ["pre", "post"] and a[p].mean() > 0
                            else np.nan,
                            **interval(d),
                        )
                    )
                    if len(d) > 1:
                        loo.extend(
                            [
                                dict(comparison, omit=k, mean=d.drop(k).mean())
                                for k in d.index
                            ]
                        )
    return adjust(result), pd.DataFrame(people), pd.DataFrame(loo)


def decoding(root):
    x = read(root, "draws")
    effects = []
    subjects = []
    folds = []

    def compare(z, metrics, scope, idx):
        z = z.copy()
        for panel, h in z.groupby("panel"):
            for m in metrics:
                g = h.groupby(idx + ["state"])[m].mean().unstack()
                if "thin" not in g:
                    continue
                for b, a in [
                    ("thin", "awake"),
                    ("isoflurane", "thin"),
                    ("isoflurane", "awake"),
                    ("recovery", "isoflurane"),
                    ("recovery", "awake"),
                ]:
                    if {a, b} - set(g):
                        continue
                    w = g[[a, b]].dropna()
                    while w.index.nlevels > 1:
                        w = w.groupby(level=list(range(w.index.nlevels - 1))).mean()
                    if not len(w):
                        continue
                    meta = dict(
                        panel=panel,
                        scope=scope,
                        contrast=b + "-" + a,
                        metric=m,
                        family="sync" if scope == "MOs-LD" else "local",
                    )
                    delta = w[b] - w[a]
                    effects.append(
                        dict(
                            meta,
                            before=w[a].mean(),
                            after=w[b].mean(),
                            **interval(delta),
                        )
                    )
                    subjects.extend(
                        [
                            dict(
                                meta,
                                animal=i,
                                before=w.loc[i, a],
                                after=w.loc[i, b],
                                change=y,
                            )
                            for i, y in delta.items()
                        ]
                    )

    for tg, v in x.groupby("target"):
        compare(
            v,
            ["pre", "post", "net", "refit", "fixed", "pr", "distance"],
            tg + " stimulation",
            ["individual", "session", "depth"],
        )

    h = read(root, "pulse")
    h["excess"] = h.native - h.swap
    compare(
        h,
        ["native", "swap", "excess", "ld", "local"],
        "MOs-LD",
        ["individual", "current"],
    )
    losses = read(root, "losses")
    losses["delta_C"] = losses.MNG - losses.MNGC
    losses["delta_G"] = losses.MNC - losses.MNGC
    for (p, c), v in losses.groupby(["panel", "contrast"]):
        g = v.groupby(["individual_id", "control"])[
            ["delta_C", "delta_G", "MNGC"]
        ].mean()
        for m in ["delta_C", "delta_G", "MNGC"]:
            w = g[m].unstack().dropna()
            for ctrl in ["native", "swap"] if m != "MNGC" else ["native_vs_swap"]:
                d = w[ctrl] if m != "MNGC" else w.swap - w.native
                meta = dict(
                    panel=p,
                    contrast=c,
                    metric=m if m != "MNGC" else "error_gain",
                    control=ctrl,
                    family="prediction",
                    draws=v.rep.nunique(),
                )
                effects.append(dict(meta, scope="LOAO", **interval(d)))
                folds.extend([dict(meta, animal=i, change=s) for i, s in d.items()])

    return adjust(effects)


def simulation(root):
    valid = json.loads((root / "sim.json").read_text())
    require(
        len(valid) == 4500
        and not any(q["failures"] for q in valid)
        and len({(q["scenario"], q["replicate"]) for q in valid}) == 4500,
        "simulation cohorts",
    )
    features = sorted(valid[0]["individual_metrics"][0]) if valid else []
    X = np.array(
        [
            [np.mean([m[k] for m in r["individual_metrics"]]) for k in features]
            for r in valid
        ]
    )
    labels = np.array([r["scenario"] for r in valid])
    rep = np.array([r["replicate"] for r in valid])
    confusion = {}
    if len(np.unique(rep)) >= 3 and len(np.unique(labels)) >= 2:
        from sklearn.linear_model import LogisticRegression
        from sklearn.preprocessing import StandardScaler
        from neural_manifolds.records import group_folds

        prediction = np.empty(len(labels), dtype=object)
        for train, test in group_folds(rep, 5):
            scale = StandardScaler().fit(X[train])
            fit = LogisticRegression(C=1.0, max_iter=1000).fit(
                scale.transform(X[train]), labels[train]
            )
            prediction[test] = fit.predict(scale.transform(X[test]))
        for actual in np.unique(labels):
            confusion[actual] = {
                pred: int(np.sum((labels == actual) & (prediction == pred)))
                for pred in np.unique(labels)
            }

    return pd.DataFrame(confusion).T.rename_axis("scenario").reset_index()


JOBS = {
    "01": atlas,
    "02": vision,
    "03": discrimination,
    "04": action,
    "05": accumulation,
    "06": maintenance,
    "07": updating,
    "08": human,
    "09": propagation,
    "10": lambda root: sleep(root, "MSSV"),
    "11": lambda root: sleep(root, "HMC"),
    "12": recovery,
    "14": training,
    "16": language,
    "17": interaction,
    "17b": lambda root: interaction(root, True),
    "18": biological,
    "19": decoding,
    "19b": simulation,
}


def main():
    import hashlib

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--only", choices=JOBS, nargs="+")
    args = parser.parse_args()
    catalog = json.loads(Path(__file__).with_name("input-contract.json").read_text())
    failures = []
    for k in args.only or JOBS:
        try:
            for name, rec in catalog[k].items():
                p = args.inputs / name
                require(
                    hashlib.sha256(p.read_bytes()).hexdigest() == rec["sha256"],
                    "Input identity mismatch: " + name,
                )
            table = JOBS[k](args.inputs)
            args.output.mkdir(parents=True, exist_ok=True)
            table.to_csv(args.output / (k + ".csv"), index=False)
            print(k, len(table), flush=True)
        except Exception as exc:
            failures.append(k)
            print(k, type(exc).__name__, str(exc), flush=True)
    if failures:
        raise SystemExit("Failed: " + ",".join(failures))


if __name__ == "__main__":
    main()
