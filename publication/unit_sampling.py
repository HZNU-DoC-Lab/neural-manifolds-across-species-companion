"""Rebuild S7 from derived animal-level predictions and regional scores."""
from pathlib import Path
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data" / "unit_sampling"


def inference(x):
    """Conditional animal bootstrap and exact paired sign flips."""
    x = np.asarray(x, float)
    b = np.random.default_rng(0).choice(x, (5000, len(x))).mean(1)
    t = np.array([0.])
    for z in x:
        t = np.r_[t+z, t-z]
    return dict(animal_lo=np.quantile(b, .025), animal_hi=np.quantile(b, .975),
                p_unadjusted=np.mean(abs(t) >= abs(x.sum()) - 1e-12))


def describe(g, key):
    s = g.set_index('draw')[key].sort_index()
    np.testing.assert_array_equal(s.loc[0:].index, np.arange(1001))
    assert s.index.is_unique and np.isfinite(s).all()
    x = s.loc[1:]
    return dict(original=s.get(-1, np.nan), full=s[0], median=x.median(),
                draw_lo=x.quantile(.025), draw_hi=x.quantile(.975),
                positive=int((x > 0).sum()), negative=int((x < 0).sum()), draws=len(x))


def inputs(name, n):
    g = pd.read_csv(DATA / (name + '.csv'))
    assert not g.duplicated(['draw', 'mouse']).any()
    assert len(g) == n*1002 and g.mouse.nunique() == n
    assert g.groupby('draw').size().eq(n).all()
    return g


def assemble():
    u = inputs('updating', 3)
    u['delta'] = u.same - u.best
    d = inputs('propagation', 8)
    d['delta'] = d.MNG - d.MNGC
    panels = {}
    for key, z, label, units in [('S7a', u, 'Updating', 539), ('S7c', d, 'Propagation', 1044)]:
        x = z[z.draw == 0].sort_values('mouse')
        row = dict(label=label, mice=len(x), original_units=len(x)*24, eligible_units=units)
        row.update(describe(z.groupby('draw', as_index=False).delta.mean(), 'delta'))
        row.update(inference(x.delta))
        if key == 'S7a':
            tests = [inference(x.same-x[col])['p_unadjusted']
                     for col in ['best', 'mean_other', 'shuffle', 'cue', 'rule', 'required_action']]
            order = np.argsort(tests)
            adjusted = np.minimum(1, np.maximum.accumulate(np.array(tests)[order]*np.arange(6,0,-1)))
            row['holm_six'] = adjusted[np.where(order == 0)[0][0]]
        panels[key] = pd.DataFrame([row])
    reg = pd.read_csv(DATA / 'discrimination.csv')
    reg['delta'] = reg.same - reg.best
    rows = []
    for area, g in reg.groupby('area'):
        assert g.loc[g.draw > 0, 'subset_n'].eq(12).all()
        x = g[g.draw == 0].iloc[0]
        rows.append(dict(label=area, mice=1, eligible_units=int(x.subset_n),
                         vs_mean=x.same-x.mean_other, **describe(g, 'delta')))
    panels['S7b'] = pd.DataFrame(rows)
    panels['S7d'] = d.loc[d.draw == 0, ['mouse','MNG','MNGC','delta']].rename(columns={'mouse':'label'})
    assert len(rows) == 8
    return panels


if __name__ == '__main__':
    panels = assemble()
    for name, table in panels.items():
        print(name, table.to_string(index=False))
