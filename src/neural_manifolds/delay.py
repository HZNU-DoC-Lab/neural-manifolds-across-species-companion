"""Sample and delay decoders on the original unstimulated trials."""

import argparse
import hashlib
from pathlib import Path
import numpy as np
import pandas as pd
import h5py


def delay(p):

    with h5py.File(p, "r") as h:
        a = h["intervals/trials"]

        def get(k):
            return a[k][:]

        y = np.where(
            get("type") == b"lick left",
            -1,
            np.where(get("type") == b"lick right", 1, 0),
        )
        resp = get("response")
        b = get("pole_in_time")
        z = get("pole_out_time")
        cue = get("cue_start_time")
        allowed = (
            (get("is_good") == 1)
            & (get("stim_present") == 0)
            & (y != 0)
            & np.isin(resp, [b"correct", b"incorrect"])
        )
        ok = (
            allowed
            & np.isfinite(b + z + cue)
            & (b < z)
            & (z < cue)
            & (b >= get("start_time"))
            & (cue <= get("stop_time"))
        )
        ids = [np.flatnonzero(ok & (y == v)) for v in [-1, 1]]
        u = h["units"]
        ix = u["spike_times_index"][:]
        meta = dict(
            cells=len(ix),
            eligible=int(ok.sum()),
            raw=int(allowed.sum()),
            left=len(ids[0]),
            right=len(ids[1]),
        )
        if min(map(len, ids)) < 4:
            return dict(
                **meta, reason="fewer than four complete unstimulated trials per plan"
            )
        sp = u["spike_times"][:]
        train = [i[: len(i) // 2] for i in ids]
        test = [i[len(i) // 2 :] for i in ids]

        def feature(s, e):
            m = []
            for i, j in zip(np.r_[0, ix[:-1]], ix):
                times = sp[int(i) : int(j)]
                if not np.all(np.diff(times) >= 0):
                    raise ValueError("Spike order")
                m.append(
                    (np.searchsorted(times, e) - np.searchsorted(times, s))
                    / np.where(ok, e - s, 1)
                )
            return np.stack(m, axis=1)

        def decode(x, q):
            a, b = [x[v].mean(0) for v in train]
            d = (q - (a + b) / 2) @ (b - a)
            w = [d[i] * lab for lab, i in zip((-1, 1), test)]
            return np.mean([np.mean((v > 0) + 0.5 * (v == 0)) for v in w])

        visible = feature(b, z)
        delay = feature(z, cue)
        meta.update(
            sample=decode(visible, visible),
            delay=decode(delay, delay),
            fixed=decode(visible, delay),
            later_use=np.mean([np.mean(resp[i] == b"correct") for i in test]),
            min_delay_s=np.min((cue - z)[ok]),
            max_delay_s=np.max((cue - z)[ok]),
        )
        return meta


def extract(paths, roster):
    rows = []
    for path, item in zip(paths, roster.itertuples(), strict=True):
        with path.open("rb") as handle:
            if hashlib.file_digest(handle, "sha256").hexdigest() != item.sha256:
                raise ValueError("Mismatched NWB")
        row = delay(path)
        rows.append(dict(row, individual=item.unit))
    return pd.DataFrame(rows)[["individual", "sample", "delay", "fixed", "later_use"]]


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    roster = pd.read_csv(Path(__file__).with_name("delay-bank.csv"))
    extract(
        [args.root / (item.asset + ".nwb") for item in roster.itertuples()], roster
    ).to_csv(args.output, index=False)
