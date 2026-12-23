"""Render paper figures in an isolated output directory using the authors' scripts."""
import csv
from pathlib import Path
import shutil
import subprocess
import sys

from PIL import Image, ImageChops
import pandas as pd

here = Path(__file__).resolve().parent
out = here.parent / 'outputs' / 'manuscript'
code = out / 'Code'


def run(script, *args):
    subprocess.run([sys.executable, '-B', code / script, *args], check=True, cwd=out)


def main():
    if not __debug__:
        raise RuntimeError("Run without -O to preserve data checks.")
    with (here/'Code/panels.csv').open(encoding='utf8', newline='') as f:
        rows = list(csv.DictReader(f))
    if len(rows) != 83 or len({r['panel'] for r in rows}) != 83:
        raise ValueError('Expected 83 unique manuscript panels')
    for row in rows:
        if row['file'] != 'source/' + row['panel'] + '.csv':
            raise ValueError(row['panel'])
    shutil.copytree(here/'Code', code, dirs_exist_ok=True)
    run('checkpoints.py')
    for folder in (here/'Code', code):
        if not (folder/'source/S3f.csv').is_file():
            raise FileNotFoundError(folder)
    pd.testing.assert_frame_equal(pd.read_csv(here/'Code/source/S3f.csv'),
                                  pd.read_csv(code/'source/S3f.csv'),
                                  check_exact=False, atol=1e-10, rtol=1e-10)
    run('check.py')
    if '--check-only' in sys.argv:
        return
    run('draw.py')
    for group, prefix, n in [('Main','F',4), ('Supplement','S',7)]:
        for i in range(1, n+1):
            base = Path(group) / (prefix + str(i))
            for ext in ['.png','.pdf','.svg']:
                if not (out/base.with_suffix(ext)).stat().st_size:
                    raise ValueError(base)
            file = base.with_suffix('.png')
            with Image.open(here/file) as ref, Image.open(out/file) as im:
                if im.size != ref.size or im.convert('L').getextrema()[0] >= 120:
                    raise ValueError(file)
                delta = ImageChops.difference(ref.convert('RGB'), im.convert('RGB'))
                print(file, 'rendered with local font or raster differences' if delta.getbbox()
                      else 'identical pixels')


if __name__ == '__main__':
    main()
