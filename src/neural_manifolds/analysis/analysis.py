"""Recompute NMAS summaries from shareable V11 tables, with no network or raw-data access."""
import hashlib
import json
import rescue_statistics as rs
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "outputs"


def source(i):
    return pd.read_csv(scientific_input(f"data/figures/F{i}.csv"), keep_default_na=False, na_values=[""])


def check(name):
    return pd.read_csv(scientific_input(f"data/checks/{name}.csv"))


def require(condition, label):
    if not condition:
        raise ValueError(label)


def scientific_input(name):
    path = ROOT / name
    require(path.resolve().is_relative_to(ROOT) and path.is_file(), name)
    if name not in rs.SEED_FILES:
        digests = json.loads((ROOT / "manifest.json").read_text(encoding="utf8"))["sha256"]
        require(hashlib.sha256(path.read_bytes()).hexdigest() == digests[name], name)
    return path


def verify():
    """Preflight just the 21 tables read by the standalone diagnostic plots."""
    for number in range(1, 22):
        name = f"data/figures/F{number}.csv"
        if number == 19:
            frame = pd.read_csv(ROOT / name, usecols=rs.FIELDS, float_precision="round_trip")
            rs.check_primary(frame)
        else:
            scientific_input(name)


def full_dose():
    d = source(13)
    mask = (d.dose == 1) & ~d.released & d.arm.isin(["span", "random", "exchange"])
    return d[mask | (d.arm == "none")].copy()


def animals():
    tables = []
    for i in (1, 2):
        d = source(i)
        states = ["awake", "isoflurane", "recovery"][:i+1]
        x = d.pivot(index="animal", columns="metric", values=states)
        require(len(x) == (17 if i == 1 else 9), "mouse count")
        for state in states:
            a = x[state]
            np.testing.assert_allclose(a.post - a.pre, a.net, atol=1e-9)
        for before, after in [("awake", "isoflurane"), ("isoflurane", "recovery"), ("awake", "recovery")][:2*i-1]:
            delta = (x[after] - x[before]).mean()
            if i == 2:
                ref = source(6).set_index("contrast").loc[after+"-"+before]
                np.testing.assert_allclose(delta.post, ref.change)
            tables.append(dict(figure=i, mice=len(x), contrast=after+"-"+before, **delta.to_dict()))
    frame = pd.DataFrame(tables)
    frame.to_csv(OUT / "rates.csv", index=False)
    return frame.iloc[0][["pre","post","net"]].to_dict()


def controls():
    d = source(7).dropna(subset=["target", "held"])
    require(d.individual.nunique() == len(d) == 12, "action pairs")
    delta = (d.target-d.held).mean()
    np.testing.assert_allclose(delta, source(10).set_index("label").loc["Best on other mice", "change"])
    sim = source(9).set_index("scenario")
    confusion = sim.filter(regex="^to_")
    np.testing.assert_array_equal(confusion.sum(axis=1), sim.datasets)
    require(all(row["to_"+key] == row.correct for key, row in sim.iterrows()), "scenario labels")
    confusion.div(sim.datasets, axis=0).to_csv(OUT / "simulation_rates.csv")
    return delta


def verify_holm(table):
    """Reconstruct the adjustment separately for each original family."""
    for _, family in table.groupby("family"):
        ordered = family.dropna(subset=["p"]).sort_values("p")
        adjusted = np.maximum.accumulate(ordered.p.to_numpy() * (len(family) - np.arange(len(ordered))))
        np.testing.assert_allclose(np.minimum(adjusted, 1), ordered.holm, atol=1e-12)


def architecture():
    a = check("comparability")
    same = a[a.accuracy_gap == 0].reset_index(drop=True)
    keys = ["task", "seed", "left", "right"]
    ordered = lambda d: d.sort_values(keys).reset_index(drop=True)
    pd.testing.assert_frame_equal(ordered(same), ordered(check("equal-performance")))
    require(len(source(12)) == 299 and len(a) == 745 and len(same) == 477, "architecture pairs")
    tests = check("architecture")
    require(len(tests) == 210 and tests.holm.notna().all() and tests.holm.min() > .05, "architecture tests")
    verify_holm(tests)
    return [len(same), len(a)]


def interventions():
    d = full_dose()
    require(len(d) == 320, "full-dose model arms")
    paired = check("paired")
    np.testing.assert_allclose(paired.after - paired.before, paired.change, atol=1e-10)
    key = ["model", "task", "metric", "contrast"]
    require(not paired.duplicated(key+["seed"]).any(), "seed reused")
    effects = check("effects").set_index(key)
    verify_holm(effects.reset_index())
    means = paired.groupby(key).change.agg(["mean", "size"])
    require(len(means) == 134, "paired endpoints")
    np.testing.assert_allclose(means["mean"], effects.loc[means.index, "change"], atol=1e-10)
    np.testing.assert_array_equal(means["size"], effects.loc[means.index, "n"])
    inter = check("interaction").groupby(["model","task"]).interaction.mean().sort_index()
    np.testing.assert_allclose(inter, effects.xs("interaction", level="metric").sort_index().change)
    means.to_csv(OUT / "paired_effects.csv")
    # Independently derive Figure 15 from the condition rows used for Figure 13.
    rows = []
    for metric in ("task_accuracy", "readable", "coordination"):
        x = d.pivot(index=["family","task","seed"], columns="arm", values=metric)
        for (model, task), y in x.groupby(level=[0,1]):
            diff = y.span - y.random
            require(len(diff) == diff.count() == 20, "missing seed pair")
            rows.append(dict(model=model, task=task, metric=metric, change=diff.mean(), n=len(diff)))
    rebuilt = pd.DataFrame(rows).set_index(key[:3]).sort_index()
    ref = source(15).set_index(key[:3]).sort_index()
    np.testing.assert_allclose(rebuilt.change, ref.change, atol=1e-10)
    np.testing.assert_array_equal(rebuilt.n, ref.n)
    require((ref.xs("readable", level="metric").holm < .05).sum() == 4, "local readouts")
    rebuilt.to_csv(OUT / "local_minus_random.csv")
    cal = check("calibration")
    require(len(cal) == 80 and cal.candidates.sum() == 11520 and cal.exact.sum() == 0, "dose matching")
    old = source(14).query("panel == 'A'").groupby(["family","task"])[["A","B","C1","C2","E"]].mean()
    np.testing.assert_allclose(old.loc[("modular_gru","maintenance")], source(6).iloc[-1][old.columns].astype(float))
    old.to_csv(OUT / "rescue_percent.csv")
    return len(rebuilt)


def paired_statistics(x, ref):
    """V11 paired inference. Preserve the archived seed/animal order."""
    x = np.asarray(x, dtype=float)
    n = len(x)
    require(2 <= n <= 12 and np.isfinite(x).all(), "incomplete or unexpected pairs")
    boot = np.random.default_rng(0).choice(x, (5000, n)).mean(axis=1)
    sums = np.zeros(1)
    for val in x:
        sums = np.r_[sums + val, sums - val]
    p = np.mean(abs(sums) >= abs(x.sum()) - 1e-12)
    lo, hi = np.quantile(boot, [.025, .975])
    np.testing.assert_allclose([n, x.mean(), lo, hi, p],
                               [ref.n, ref.change, ref.lo, ref.hi, ref.p], atol=1e-10)
    return dict(n=n, change=x.mean(), lo=lo, hi=hi, p=p)


def v11():
    # Each seed contributes once to each endpoint within its operation.
    tcn, estimates = check("tcn-seeds"), source(21)
    require(len(tcn) == 50 and not tcn.duplicated(["operation", "seed"]).any(), "TCN identity")
    metrics = {"accuracy": ("final_accuracy", "untrained_accuracy"),
               "task geometry": ("final_rho", "untrained_rho"),
               "transfer change": ("final_from_final", "untrained_from_final"),
               "trained vs random reference": ("final_from_final", "final_from_untrained")}
    rows = []
    for op, d in tcn.groupby("operation"):
        require(set(d.seed) == set(range(1000, 1010)), op)
        d = d.sort_values("seed")
        onsets = 256 if op == "updating" else 32
        require((d[["untrained_n", "early_n", "final_n"]] == onsets).all().all(), op)
        for metric, (left, right) in metrics.items():
            ref = estimates[(estimates.operation == op) & (estimates.metric == metric)]
            require(len(ref) == 1, (op, metric))
            r = ref.iloc[0]
            np.testing.assert_allclose([d[left].mean(), d[right].mean()], [r.after, r.before])
            rows.append(dict(operation=op, metric=metric, **paired_statistics(d[left]-d[right], r)))
    require(len(rows) == len(estimates) == 20, "F21 coverage")
    actual = pd.DataFrame(rows).merge(estimates[["operation", "metric", "family", "holm"]],
                                      on=["operation", "metric"], validate="1:1")
    verify_holm(actual)
    pd.DataFrame(rows).to_csv(OUT / "tcn-contrasts.csv", index=False)

    visual = source(17)
    for r in visual.itertuples():
        if r.measure in ("gain", "specific"):
            base = r.base_mean if r.measure == "gain" else r.shuffled_mean
            np.testing.assert_allclose(base-r.joint_mean, r.mean_effect, atol=1e-12)
    lip = check("lip-controls")
    np.testing.assert_allclose(lip.same-lip.external_other, lip.difference)
    actions, effects = check("action-pairs"), check("matched-actions")
    require(not actions.duplicated(["individual", "panel", "mode"]).any(), "mouse reused")
    require(len(effects) == actions.groupby(["panel", "mode"]).ngroups == 13, "F18 coverage")
    for r in effects.itertuples():
        g = actions[(actions.panel == r.panel) & (actions["mode"] == r.mode)]
        np.testing.assert_allclose(g.action_selection - g.alt, g["diff"], atol=1e-12)
        paired_statistics(g["diff"], r)
    verify_holm(effects)
    audit = source(20)
    np.testing.assert_array_equal(audit.passes, audit.max_gap <= .10)
    np.testing.assert_array_equal(audit.retained, audit.passes & (audit.held_max <= .10))
    matched = check("operating-seeds")
    ids = ["model", "task", "seed"]
    selected = audit[audit.passes].rename(columns={"family": "model"})
    require(set(map(tuple, selected[ids].values)) == set(map(tuple, matched[ids].values)), "calibration inclusion")
    contrasts = check("operating-effects")
    for r in contrasts.itertuples():
        left, right = r.contrast.split("-")
        piv = matched.pivot(index=ids, columns="arm", values=r.metric)
        paired_statistics(piv[left]-piv[right], r)
    verify_holm(contrasts)

    # Check the arm label as well as the estimate: span is local removal.
    ref = check("cut-summary").set_index(["family", "task"])
    arm = full_dose().pivot(index=["family", "task", "seed"], columns="arm", values="coordination")
    per_seed = source(19).set_index(["family", "task", "seed"]).loc[arm.index]
    diff = arm.exchange - arm.none
    np.testing.assert_allclose(diff, per_seed.parent_coordination_B - per_seed.parent_coordination_A, atol=1e-10)
    means = diff.groupby(level=[0,1]).mean()
    np.testing.assert_allclose(means, ref.loc[means.index, "coordination_cut_minus_before"], atol=1e-10)
    span = (arm.span - arm.none).groupby(level=[0,1]).mean()
    local = check("effects").query("metric == 'coordination' and contrast == 'span-none'").set_index(["model","task"])
    np.testing.assert_allclose(span, local.loc[span.index, "change"], atol=1e-10)
    pd.DataFrame({"exchange_minus_none": diff, "span_minus_none": arm.span-arm.none}).to_csv(OUT / "coordination.csv")
    original = check("action-original")
    verify_holm(original)
    np.testing.assert_allclose(original.loc[original.measure == "diff","change"], source(7)["diff"].dropna().mean())
    rescue = rs.write_outputs(rs.inputs(), OUT)
    rs.compare(rescue, check("rescue-effects"))
    rs.compare(rescue, pd.read_csv(ROOT / "publication/tables/Table3.csv"))
    return dict(tcn_seeds=len(tcn), tcn_tests=len(rows), action_contrasts=len(effects),
                balanced_calibration=int(audit.passes.sum()), balanced_evaluation=int(audit.retained.sum()),
                rescue_estimates=int(rescue.status.eq("estimated").sum()), operating_contrasts=len(contrasts))


def run():
    OUT.mkdir(exist_ok=True)
    a = pd.read_csv(scientific_input("data/comparisons.csv"))
    require(len(a) == a.id.nunique() == 18, "comparison IDs")
    require(set(a[a.id.str.startswith("S2_")].id) == set(source(11).comparison_id), "operation map")
    require(not a.protocol_complete.any() and not a.independent.any(), "eligibility")
    counts = a.scope.value_counts().to_dict()
    require(set(counts) <= {"development", "descriptive"}, "unknown status")
    report = dict(comparisons=counts, anaesthesia_minus_awake_Hz=animals(),
                  action_minus_control=controls(), equal_accuracy=architecture(),
                  figure15_contrasts=interventions(), v11=v11())
    s = json.dumps(report, indent=2)
    (OUT / "checks.json").write_text(s+"\n", encoding="utf8")
    print(s)


if __name__ == "__main__":
    run()
