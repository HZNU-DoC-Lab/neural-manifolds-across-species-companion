import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class TestReplay(unittest.TestCase):
    def test_identity_and_isolation(self):
        with tempfile.TemporaryDirectory() as tmp:
            loc = Path(tmp)
            for name in ["worm.csv", "maintenance.csv"]:
                (loc / name).write_bytes((ROOT / "data/upstream" / name).read_bytes())
            with (loc / "worm.csv").open("ab") as f:
                f.write(b"0")
            out = loc / "out"
            result = subprocess.run(
                [sys.executable, "-B", "-m", "neural_manifolds.upstream",
                 str(loc), str(out), "--only", "01", "06"],
                cwd=ROOT, capture_output=True, text=True
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("Input identity mismatch", result.stdout)
            self.assertFalse((out / "01.csv").exists())
            self.assertEqual(len((out / "06.csv").read_text().splitlines()), 4)

    def test_distributed_scope(self):
        contract = json.loads((ROOT / "neural_manifolds/input-contract.json").read_text())
        bundled = {p.name for p in (ROOT / "data/upstream").iterdir()}
        required = {f for items in contract.values() for f in items}
        self.assertEqual(required, bundled)
        import csv
        import hashlib

        for key, name, count in [("02", "visual.csv", 10), ("08", "human.csv", 11),
                                 ("11", "HMC.csv", 142)]:
            path = ROOT / "data/upstream" / name
            record = contract[key][name]
            self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), record["sha256"])
            with path.open(encoding="utf-8", newline="") as stream:
                data = csv.DictReader(stream)
                self.assertEqual(data.fieldnames, record["columns"])
                rows = list(data)
            self.assertEqual(len(rows), record["rows"])
            self.assertEqual(len({r["individual"] for r in rows}), count)
