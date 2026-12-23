"""Verify the released data, recompute contrasts, rebuild panel tables and render figures."""
from pathlib import Path
import argparse
import csv
import subprocess
import sys
import xml.etree.ElementTree as ET

import numpy as np
import pandas as pd
from PIL import Image
import analysis

root = Path(__file__).resolve().parent
out = root / 'outputs'


def check(ok, what):
    if not ok:
        raise ValueError(what)


def inputs():
    with (root / 'MANIFEST.csv').open(encoding='utf8', newline='') as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        path = root / r['path']
        check(path.resolve().is_relative_to(root), path)
        check(path.is_file(), path)
    print(f'{len(rows)} listed files found.')


def compare(a, b):
    def load(x):
        return pd.read_csv(x, keep_default_na=False, float_precision='round_trip')
    pd.testing.assert_frame_equal(load(a), load(b), check_dtype=False, check_exact=False,
                                  atol=1e-10, rtol=1e-10, obj=str(a))


def signs(d):
    totals = np.zeros(1)
    for x in d:
        totals = np.r_[totals+x, totals-x]
    return np.mean(np.abs(totals) >= abs(d.sum())-1e-12)


def panels():
    subprocess.run([sys.executable, '-B', 'publication/panels.py'], check=True, cwd=root)
    pub = out / 'publication'
    index = pd.read_csv(root / 'publication/panels.csv')
    check(len(index) == index.panel.nunique() == 83, 'panel coverage')
    for r in index.itertuples():
        check(len(pd.read_csv(pub/r.file)) == r.rows, r.panel)
        compare(root/'publication'/r.file, pub/r.file)
    for path in (root/'publication/tables').glob('*.csv'):
        if path.name == 'Source_keys.csv':
            # Compare the source mapping independently of archived file digests.
            keys = ['key', 'repo_path']
            pd.testing.assert_frame_equal(pd.read_csv(path)[keys], pd.read_csv(pub/'tables'/path.name)[keys])
        else:
            compare(path, pub/'tables'/path.name)

    def panel(k):
        return pd.read_csv(pub/'source'/(k+'.csv'))
    gains = np.stack([panel(k).value.to_numpy()/1000 for k in ('S1b','S1c')])
    gains_ref = panel('F1b').query("group == 'Image'")
    np.testing.assert_allclose(gains.mean(1)*1000, gains_ref.value)
    np.testing.assert_allclose([signs(x) for x in gains], gains_ref.p)
    np.testing.assert_array_equal((gains > 0).sum(1), [9, 9])
    check(((gains > 0).all(0)).sum() == 8, 'paired visual gains')
    # The held mouse never enters the criterion used to choose its alternative.
    a = pd.read_csv(root/'publication/frozen/action.csv')
    columns = ['accumulation','discrimination','maintenance','updating']
    check(not a.duplicated(['panel','anchor','individual']).any(), 'duplicate mouse')
    grouped = a.groupby(['panel','anchor'])
    check(grouped.size().eq(12).all(), 'fold sizes')
    other = (grouped[columns].transform('sum') - a[columns])/11
    chosen = a[columns].to_numpy()[np.arange(len(a)), [columns.index(k) for k in a.selected]]
    np.testing.assert_allclose(chosen, a.outside)
    np.testing.assert_allclose(other.max(axis=1), other.to_numpy()[np.arange(len(a)), [columns.index(k) for k in a.selected]])
    print(f'{len(a)} leave-one-mouse-out comparator selections verified.')
    actions = panel('F1f').value.to_numpy()
    selected = panel('F1g').iloc[0]
    np.testing.assert_allclose([actions.mean(), signs(actions)], [selected.value, selected.p])
    check((actions < 0).sum() == 11, 'animal signs')
    for i, k in enumerate('abcde'):
        rows = panel('S3'+k)
        x = rows.pivot(index='subject', columns='label', values='value')
        ref = panel('F3h')
        ref = ref.loc[ref.group == rows.group.iloc[0]].set_index('label')
        np.testing.assert_allclose(x.mean(), ref.loc[x.columns,'value'])
        np.testing.assert_allclose((x.Final-x.Initial).mean(), panel('F3g').value.iloc[i])
        diff = panel('S3f')
        diff = diff[diff.label == rows.group.iloc[0]].set_index('subject').loc[x.index]
        np.testing.assert_allclose(x.Final-x.Early, diff.value, atol=1e-12)
        check(np.array_equal(diff.group=='Equal', diff.early_accuracy==diff.final_accuracy), k)
    pre = analysis.source(1).query("metric=='pre'")
    delta = pre.isoflurane - pre.awake
    check((delta < 0).sum()==17, 'baseline signs')
    np.testing.assert_allclose(signs(delta.to_numpy()), panel('F2c').p.iloc[0])
    x = panel('F4g').pivot(index='subject',columns='label',values='value')
    check((x.Linear > x.Cut).sum()==18, 'linear readout')
    np.testing.assert_allclose([np.mean(x.Align-x.Cut),np.mean(x.Linear-x.Cut),np.mean(x.Linear-x.Rejoin)],
                               panel('F4h').value.iloc[[0,1,3]])
    for letter in 'abcd':
        p = 'S7'+letter+'.csv'
        compare(root/'paper_figures/Code/source'/p, pub/'source'/p)
    print('83 panels, supplementary tables and cross-panel checks passed.')


def figures():
    subprocess.run([sys.executable,'-B','publication/draw.py'], check=True, cwd=root)
    subprocess.run([sys.executable,'-B','plots.py'], check=True, cwd=root)
    for d, archive, keys in [(out/'paper',root/'publication/figures',list('F'+str(i) for i in range(1,5))+
                              ['S'+str(i) for i in range(1,7)]),
                             (out/'figures',root/'figures/analysis',['F'+str(i) for i in range(1,22)])]:
        for k in keys:
            with Image.open(d/(k+'.png')) as im, Image.open(archive/(k+'.png')) as ref:
                im.load()
                check(im.size == ref.size and im.convert('L').getextrema()[0]<120, k)
            check(ET.parse(d/(k+'.svg')).getroot().tag.endswith('svg'), k)
            if d == out/'paper':
                pdf = (d/(k+'.pdf')).read_bytes()
                check(pdf.startswith(b'%PDF-') and pdf.rstrip().endswith(b'%%EOF'), k)
    print('10 paper and 21 analysis figures rendered.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--tables-only', action='store_true', help='Skip figure rendering')
    args = parser.parse_args()
    check(__debug__, 'Run without -O to enable panel assertions.')
    inputs()
    analysis.run()
    for f in (root/'results').glob('*.csv'):
        compare(f, out/f.name)
    panels()
    if not args.tables_only:
        figures()
