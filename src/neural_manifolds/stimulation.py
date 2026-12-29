"""Read original stimulation trials and reproduce the developmental decoding scores."""

from pathlib import Path
import argparse
import hashlib
import io
import numpy as np
import pandas as pd
import h5py


def rate(dec, indices):
    return [
        np.mean((dec[i] * v > 0) + 0.5 * (dec[i] == 0))
        for i, v in zip(indices, [-1, 1])
    ]


def split(g):
    return [[i[: len(i) // 2] for i in g], [i[len(i) // 2 :] for i in g]]


def fit(X, g, y, method, rng=None):
    ids = np.concatenate(g)
    target = y[ids]
    if rng is not None:
        target = rng.permutation(target)
    if method == "centroid":
        x1, x2 = [X[ids[target == v]].mean(0) for v in [-1, 1]]
        return (X - (x1 + x2) / 2) @ (x2 - x1)


def record(p):
    with h5py.File(p, "r") as h:
        name = h["general/subject/subject_id"][()].decode()

        v = h["intervals/trials"]

        def g(k):
            return v[k][:]

        codes = np.char.decode(g("photo_stim_id").astype("S"))
        out = np.char.decode(g("response").astype("S"))
        st = g("pole_out_time")
        end = g("cue_time")
        clock = (
            (end > st)
            & (st >= g("start_time"))
            & (end <= g("stop_time"))
            & np.isfinite(st + end)
        )
        y = np.where(
            np.isin(out, ["ErrR", "HitR"]),
            1,
            np.where(np.isin(out, ["ErrL", "HitL"]), -1, 0),
        )
        ok = clock & (y != 0) & (g("lick_early") == 0)
        hit = np.isin(out, ["HitR", "HitL"])
        site = list(h.get("general/optogenetics", {}))
        reg = sorted(
            {str(q) for q in h["general/extracellular_ephys/electrodes/location"][:]}
        )
        u = h["units"]
        z = u["spike_times"][:]
        idx = u["spike_times_index"][:]
        if idx[-1] != len(z):
            raise ValueError("Spike index")
        spikes = [z[i:j] for i, j in zip(np.r_[0, idx[:-1]], idx)]
        if not all(np.all(np.diff(w) >= 0) for w in spikes):
            raise ValueError("Spike times")

    def window(lo, hi):
        return np.stack(
            [
                (np.searchsorted(w, hi) - np.searchsorted(w, lo))
                / np.where(hi > lo, hi - lo, 1)
                for w in spikes
            ],
            1,
        )

    X = window(st, end)

    def groups(code):
        return [np.where(ok & (codes == code) & (y == i))[0] for i in [-1, 1]]

    rows = []
    for code in sorted(set(codes) - {"0", "NaN", "nan"}):
        off = groups("0")
        on = groups(code)
        count = [len(i) for i in off + on]
        if code not in list("123456") or min(count) < 4 or len(site) != 1:
            continue
        learn, test = split(off)
        learnon, teston = split(on)
        if set(np.concatenate(learn + learnon)) & set(np.concatenate(test + teston)):
            raise ValueError("Overlapping halves")
        d0 = fit(X, learn, y, "centroid")
        d1 = fit(X, learnon, y, "centroid")
        sham = fit(X, learnon, y, "centroid", np.random.default_rng(0))

        def acc(dec, g):
            if min(map(len, g)) == 0:
                return np.nan
            return 100 * np.mean(rate(dec, g))

        def behavior(g):
            return 100 * np.mean([hit[i].mean() for i in g])

        row = dict(
            individual=name,
            site=site[0],
            area="|".join(reg),
            code=str(code),
            file=p.name,
            n_units=len(idx),
            off=behavior(test),
            on=behavior(teston),
            normal=acc(d0, test),
            fixed=acc(d0, teston),
            adapted=acc(d1, teston),
            shuffle=acc(sham, teston),
            error=acc(d1, [i[~hit[i]] for i in teston]),
            evaluation_n=sum(map(len, teston)),
        )
        if code in "2456" and np.min((end - st)[np.concatenate(test + teston)]) > 0.5:
            mid = (end + st + 0.5) / 2
            for win, lo, hi in [
                ("during", st, st + 0.5),
                ("early", st + 0.5, mid),
                ("late", mid, end),
            ]:
                W = window(lo, hi)
                left, right = [X[ids].mean(0) for ids in learn]
                dec = (W - (left + right) / 2) @ (right - left)
                row[win] = acc(dec, teston)
                row[win + "_off"] = acc(dec, test)
            row["return_gain"] = row["late"] - row["during"]
            row["remaining_gap"] = row["late"] - row["late_off"]
        rows.append(row)
    return rows


def score_gao(files):
    rows = []
    for p, digest in files:
        with p.open("rb") as handle:
            if hashlib.file_digest(handle, "sha256").hexdigest() != digest:
                raise ValueError("Unexpected NWB identity")
        # Preserve the original per-session CSV boundary and the source stage order.
        # At near-zero paired differences, rounding can affect exact sign-flip ties.
        records = record(p)
        if records:
            rows.append(
                pd.read_csv(io.StringIO(pd.DataFrame(records).to_csv(index=False)))
            )
    d = pd.concat(rows, ignore_index=True)
    if len(d) != 96 or d.individual.nunique() != 13:
        raise ValueError("Unexpected stimulation support")
    d.individual = pd.factorize(d.individual, sort=True)[0] + 10001
    return d[
        [
            "individual",
            "area",
            "site",
            "code",
            "off",
            "on",
            "normal",
            "fixed",
            "adapted",
            "shuffle",
            "error",
            "return_gain",
            "remaining_gap",
        ]
    ].reset_index(drop=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    scores = score_gao(
        [
            (args.root / (s + ".nwb"), s)
            for s in Path(__file__)
            .with_name("stimulation-bank.txt")
            .read_text()
            .splitlines()
        ]
    )
    scores.to_csv(args.output, index=False)
