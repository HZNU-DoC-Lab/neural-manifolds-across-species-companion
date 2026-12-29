"""Recompute Supplementary Table 3 from accuracy percentages alone."""
from pathlib import Path
import argparse
import hashlib

import numpy as np
import pandas as pd

from neural_manifolds.statistics import individual_effect_summary, holm_adjust

ROOT = Path(__file__).resolve().parent
ID = ['bank', 'family', 'task', 'seed']
KEY = ID[:3] + ['method', 'contrast']
ARMS = 'A B C1 C2 D1 D2 E F1 F2'.split()
FIELDS = ID + ['n'] + ARMS
CELLS = [(f'modular_{f}', t) for t in ('maintenance', 'accumulation') for f in ('gru', 'rnn')]
SIZES = {'primary': 32, 'check': 512}
FAMILIES = {'primary': 5, 'secondary': 35, 'sensitivity': 40}


SEED_FILES = ['data/figures/F19.csv', 'data/checks/rescue-check.csv']


def inputs(root=ROOT):
    frames = []
    for bank, file in zip(SIZES, SEED_FILES):
        d = pd.read_csv(root / file, usecols=FIELDS, float_precision='round_trip')
        if not d.bank.eq(bank).all():
            raise ValueError(f'Wrong bank for {file}')
        frames.append(d)
    return locked(pd.concat(frames, ignore_index=True)[FIELDS])


def check_primary(frame):
    """Validate the primary arms when the additional probe bank is not needed."""
    canonical = frame[FIELDS].sort_values(ID).to_csv(index=False, lineterminator='\n', float_format='%.12g')
    if hashlib.sha256(canonical.encode()).hexdigest() != '391604005d9cb7d5ec13ae638d6878053e3c7f9e366ab5b79e14cab5d527cf34':
        raise ValueError('Incorrect primary arm identities or values')


def locked(frame):
    d = validate(frame)
    canonical = d.to_csv(index=False, lineterminator='\n', float_format='%.12g')
    if hashlib.sha256(canonical.encode()).hexdigest() != 'a524ed3ffcb89a9c8822e3b7f872908d27013c6dfded275ccae1272e9a1344d4':
        raise ValueError('Accuracy cells differ from the released banks')
    return d


def validate(frame):
    d = frame[FIELDS].copy()
    expected = {(bank, f, t, s) for bank in SIZES for f, t in CELLS for s in range(2000, 2020)}
    if d.duplicated(ID).any() or set(d[ID].itertuples(index=False, name=None)) != expected:
        raise ValueError('Expected exactly seeds 2000–2019 per bank, family and task')
    if not d.n.eq(d.bank.map(SIZES)).all():
        raise ValueError('Incorrect bank size')
    if not d.E.isna().equals(d.task.eq('accumulation')):
        raise ValueError('Restoration E exists only in maintenance')
    for arm in ARMS:
        sub = d[d.task == 'maintenance'] if arm == 'E' else d
        counts = sub[arm].to_numpy(float) * sub.n.to_numpy() / 100
        if not (sub[arm].between(0, 100).all() and np.allclose(counts, counts.round(), rtol=0, atol=1e-10)):
            raise ValueError(f'Invalid accuracy for {arm}')
    return d.sort_values(ID).reset_index(drop=True)


def calculate(frame):
    data = locked(frame)
    records, pairs = [], []
    for bank in SIZES:
        for f, t in CELLS:
            sub = data[(data.bank == bank) & (data.family == f) & (data.task == t)]
            ids = sub.seed.to_numpy(int)
            for m in (1, 2):
                family = 'sensitivity' if bank == 'check' else (
                    'primary' if (f, t) == CELLS[0] and m == 1 else 'secondary')
                c = sub[f'C{m}']
                gain = c - sub.B
                tests = {'cut': sub.B - sub.A, 'gain': gain, 'sham_diff': c - sub[f'D{m}'],
                         'gap': c - sub.E, 'selectivity': gain - (sub[f'F{m}'] - sub.A)}
                for name, delta in tests.items():
                    key = dict(zip(KEY, [bank, f, t, m, name]))
                    row = dict(**key, holm_family=family)
                    if name == 'gap' and t == 'accumulation':
                        records.append(dict(**row, status='no original E'))
                        continue
                    x = delta.to_numpy(float)
                    pairs.extend(dict(**key, seed=s, delta_pp=value) for s, value in zip(ids, x))
                    if m == 2 and name == 'cut':
                        # Same A and B. Keep both planned slots, adjust separately below.
                        stats = cut
                    else:
                        e = individual_effect_summary(x, individual_ids=ids, bootstrap=5000,
                                                      permutations=9999, seed=0)
                        stats = dict(status='estimated', mean_pp=e['mean_effect'], lo=e['ci95'][0],
                                     hi=e['ci95'][1], p=e['p_signflip_two_sided'],
                                     positive=sum(x > 0), tied=sum(x == 0), negative=sum(x < 0))
                        if name == 'cut':
                            cut = stats
                    records.append(dict(**row, **stats))
    table = pd.DataFrame(records)
    for family, size in FAMILIES.items():
        mask = table.holm_family == family
        if mask.sum() != size:
            raise ValueError(f'Invalid Holm family {family}')
        table.loc[mask, 'holm'] = holm_adjust(table.loc[mask, 'p'].to_numpy())
    return table, pd.DataFrame(pairs)


def compare(actual, reference):
    """Audit only after inference. No inner joins or missing-value imputation."""
    a = actual.set_index(KEY, verify_integrity=True).sort_index()
    b = reference.set_index(KEY, verify_integrity=True).sort_index()
    pd.testing.assert_frame_equal(a, b, check_dtype=False, rtol=0, atol=1e-12)


def write_outputs(frame, out):
    table, pairs = calculate(frame)
    out.mkdir(parents=True, exist_ok=True)
    pairs.to_csv(out / 'rescue-deltas.csv', index=False)
    table.to_csv(out / 'rescue-effects.csv', index=False)
    return table


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', type=Path, help='Combined accuracy CSV without inferential results')
    parser.add_argument('--out', type=Path, default=ROOT / 'outputs')
    args = parser.parse_args()
    seeds = inputs() if args.input is None else pd.read_csv(args.input, float_precision='round_trip')
    print(write_outputs(seeds, args.out).groupby(['holm_family', 'status']).size())
