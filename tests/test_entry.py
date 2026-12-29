import hashlib
import zipfile
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class EntryTest(unittest.TestCase):
    def test_prepare(self):
        with tempfile.TemporaryDirectory() as temp:
            target = Path(temp) / 'native'
            subprocess.run([sys.executable, str(Path(__file__).resolve().parents[1] / 'run.py'),
                            'prepare', '--out', str(target)], check=True)
            self.assertTrue((target / 'README.md').is_file())

            subprocess.run([sys.executable, str(target / 'source_data/build.py')], check=True)
            with zipfile.ZipFile(target / 'outputs/NMAS-Source-Data.zip') as archive:
                entries = archive.read('SHA256SUMS.txt').decode('utf-8').splitlines()
                self.assertEqual(len(entries), 16)
                self.assertEqual(archive.namelist()[0], '00_README.txt')
                self.assertEqual(len(archive.namelist()), 17)
                self.assertEqual(sum(n.endswith('.csv') for n in archive.namelist()), 15)
                for name, entry in zip(archive.namelist(), entries):
                    digest = hashlib.sha256(archive.read(name)).hexdigest()
                    self.assertEqual(entry, f'{digest}  {name}')
