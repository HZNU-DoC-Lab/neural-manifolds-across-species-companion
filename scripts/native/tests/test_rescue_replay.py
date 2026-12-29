"""Integration checks. Inference sees only seed keys, bank sizes and arm scores."""
import unittest

import pandas as pd

import rescue_statistics as rs


class RescueReplay(unittest.TestCase):
    def test_bad_pairs(self):
        d = rs.inputs()
        for col, value in (("seed", 3000), ("n", 3), ("E", 0), ("A", 99.999)):
            changed = d.copy()
            changed.loc[d.task.eq("accumulation").idxmax(), col] = value
            with self.assertRaises(ValueError):
                rs.locked(changed)
        with self.assertRaises(ValueError):
            rs.locked(pd.concat([d, d.iloc[:1]]))
        moved = d.copy()
        moved["A"] = moved["A"].iloc[::-1].to_numpy()
        with self.assertRaises(ValueError):
            rs.locked(moved)

    def test_blind_shuffle(self):
        arms = rs.inputs()[rs.FIELDS].sample(frac=1, random_state=42)
        self.assertFalse({"holm", "p", "mean_pp", "lo", "hi"}.intersection(arms))
        effects, pairs = rs.calculate(arms)
        self.assertEqual(len(pairs), 1440)
        self.assertFalse(pairs.duplicated(rs.KEY + ["seed"]).any())
        self.assertTrue(pairs.groupby(rs.KEY).size().eq(20).all())
        missing = effects.status.eq("no original E")
        self.assertEqual(missing.sum(), 8)
        self.assertTrue(effects.loc[missing, ["p", "holm", "mean_pp", "lo", "hi"]].isna().all().all())
        for path in ["publication/tables/Table3.csv", "data/checks/rescue-effects.csv"]:
            rs.compare(effects, pd.read_csv(rs.ROOT / path).sample(frac=1, random_state=3))
