import json
import unittest
from decimal import Decimal as D
from pathlib import Path
from audit import audit
from lens import compare, BASE, DELTA

EXAMPLES = Path(__file__).parent / "examples"


class Research(unittest.TestCase):
    def setUp(self):
        self.fx = (EXAMPLES / "parallax.jsonl").read_text().splitlines()
        self.coin = (EXAMPLES / "orbital.jsonl").read_text().splitlines()

    def test_same_close_reversal(self):
        out = audit(self.fx, "parallax", D(1), D(".5"))
        self.assertEqual((out["closed"], out["mismatches"], out["stressed_sum"]), (2, 0, -6))

    def test_add_and_pct_cost(self):
        out = audit(self.coin, "orbital", D(".1"), D(".05"))
        self.assertEqual(out["mismatches"], 0)
        self.assertEqual(out["cycles"][1]["units"], 2)
        self.assertAlmostEqual(out["stressed_sum"], -3.584264)

    def test_duplicate(self):
        with self.assertRaises(ValueError):
            audit(self.fx[:1]*2, "parallax", D(1))

    def test_incomplete(self):
        out = audit(self.coin[:-1], "orbital", D(".1"))
        self.assertEqual((out["closed"], out["open_units_excluded"]), (1, 2))

    def test_wrong_cost(self):
        self.assertEqual(audit(self.fx, "parallax", D(2))["mismatches"], 2)

    def test_wrong_units(self):
        self.coin[-1] = json.dumps(dict(json.loads(self.coin[-1]), units=1))
        with self.assertRaises(ValueError):
            audit(self.coin, "orbital", D(".1"))

    def test_reversed_events(self):
        self.fx[1], self.fx[2] = self.fx[2], self.fx[1]
        with self.assertRaises(ValueError):
            audit(self.fx, "parallax", D(1))

    def test_bad_ticket(self):
        self.fx[1] = json.dumps(dict(json.loads(self.fx[1]), trade_id=7))
        with self.assertRaises(ValueError):
            audit(self.fx, "parallax", D(1))

    def test_lens(self):
        rows = [{BASE: a, DELTA: b} for a, b in [(-11,11),(9,-9),("",""),(5,0),(0,0)]]
        self.assertEqual(compare(rows), dict(cycles=4, original=3, session=5, avoided_losses=11, missed_gains=9, delta=2))

    def test_lens_unpaired(self):
        for bad in ["", "NaN", "4"]:
            with self.assertRaises(ValueError):
                compare([{BASE:"5", DELTA:bad}])
