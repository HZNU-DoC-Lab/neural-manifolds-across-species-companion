"""Build the v0.1.0 Source Data ZIP using released inputs only (Python 3.12)."""
import csv
import hashlib
import io
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parents[1]
PANELS = ROOT / 'paper_figures' / 'Code'
TABLES = ROOT / 'publication' / 'tables'
OUTPUT = ROOT / 'outputs' / 'NMAS-Source-Data.zip'


def read(path):
    with path.open(encoding='utf-8-sig', newline='') as stream:
        rows = list(csv.DictReader(stream))
    if not rows or any(None in row or None in row.values() for row in rows):
        raise ValueError(path)
    return rows


def csv_bytes(rows):
    columns = list(dict.fromkeys(key for item in rows for key in item))
    out = io.StringIO(newline='')
    writer = csv.DictWriter(out, columns, lineterminator='\r\n')
    writer.writeheader()
    writer.writerows(rows)
    return out.getvalue().encode('utf-8-sig')


def figure_rows(code, panels):
    output = []
    for panel in panels:
        name = panel['panel']
        data = read(PANELS / panel['file'])
        if len(data) != int(panel['rows']) or panel['file'] != f'source/{name}.csv':
            raise ValueError(name)
        for i, row in enumerate(data, 1):
            entry = dict(panel=name, title=panel['title'], source_row=i, **row)
            if name == 'S2f':
                metric = {'Baseline': 'pre', 'Net': 'net'}[row['label']]
                estimate, = [v for v in read(ROOT / 'data/figures/F4.csv')
                             if v['panel'] == 'pair' and v['metric'] == metric
                             and v['term'] == 'intercept']
                for key in ('change', 'lo', 'hi', 'p', 'holm'):
                    entry['full_' + key] = estimate[key]
            output.append(entry)
    if code in ('F2', 'S2'):
        for file in (['F1', 'F2'] if code == 'F2' else ['F2']):
            for i, record in enumerate(read(ROOT / f'data/figures/{file}.csv'), 1):
                metric = record['metric']
                if code == 'F2' and file == 'F2' and metric != 'pre':
                    continue
                panel = ('F2b,c' if metric != 'net' else 'F2c') if file == 'F1' else 'F2d,e'
                if code == 'S2':
                    panel = {'pre': 'S2a', 'post': 'S2b', 'net': 'S2c'}[metric]
                output.append(dict(panel=panel, title='Within-mouse rates', source_row=i,
                                   label=metric, subject=record['animal'], kind='mouse_input',
                                   unit='Hz', source=f'data/figures/{file}.csv',
                                   awake=record['awake'], iso=record['isoflurane'],
                                   recovery=record['recovery']))
    return output


def build():
    panels = read(PANELS / 'panels.csv')
    groups = {}
    for field in panels:
        groups.setdefault(field['panel'][:-1], []).append(field)
    if len({v['panel'] for v in panels}) != 83 or len(panels) != 83 or len(groups) != 11:
        raise ValueError('Check figure index')
    files = {'00_README.txt': (ROOT / 'source_data/Guide.txt').read_bytes()}
    for code, group in groups.items():
        prefix = 'Figure' if code.startswith('F') else 'Supplementary_Figure'
        files[f'{prefix}_{code[1:]}.csv'] = csv_bytes(figure_rows(code, group))
    table1 = []
    for name in ['Table1', 'Table1_species', 'Table1_cohorts']:
        for i, row in enumerate(read(TABLES / (name + '.csv')), 1):
            if name == 'Table1':
                part = 'A' if i <= 13 else 'B'
            elif name == 'Table1_species':
                part = 'C'
            else:
                part = 'D' if i <= 9 else 'E'
            table1.append(dict(section=part, input_table=name, source_row=i, **row))
    files['Supplementary_Table_1.csv'] = csv_bytes(table1)
    for i in (2, 3, 4):
        files[f'Supplementary_Table_{i}.csv'] = csv_bytes(read(TABLES / f'Table{i}.csv'))
    files['SHA256SUMS.txt'] = ''.join(
        f'{hashlib.sha256(data).hexdigest()}  {name}\n'
        for name, data in files.items()
    ).encode('utf-8')
    OUTPUT.parent.mkdir(exist_ok=True, parents=True)
    with zipfile.ZipFile(OUTPUT, 'w') as archive:
        for name, data in files.items():
            # Preserve the published v0.1.0 ZIP member metadata on every platform.
            info = zipfile.ZipInfo(name, (2026, 12, 28, 23, 19, 18))
            info.create_system = 0
            info.external_attr = 0o600 << 16
            archive.writestr(info, data, compress_type=zipfile.ZIP_DEFLATED, compresslevel=6)
    with zipfile.ZipFile(OUTPUT) as archive:
        if archive.namelist() != list(files) or any(
            archive.read(name) != data for name, data in files.items()
        ):
            raise ValueError('Source Data archive does not match its inputs')
    print(f'{OUTPUT.name}: 11 figures, 83 panels, 4 supplementary tables')


if __name__ == '__main__':
    build()
