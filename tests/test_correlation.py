"""Run with: python -m unittest discover -s tests -v"""
import copy
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from correlation_engine import compare  # noqa: E402
from report_generator import markdown  # noqa: E402
from statistical_analysis import difference_interval, poisson_interval, wilson  # noqa: E402


def sample(name):
    return json.loads((ROOT / "sample_data" / name).read_text(encoding="utf-8"))


class Stats(unittest.TestCase):
    def test_wilson_with_zero_events(self):
        lo, hi = wilson(0, 100)
        self.assertEqual(lo, 0)
        self.assertAlmostEqual(hi, 0.0370, places=4)

    def test_poisson_matches_published_values(self):
        for k, lo, hi in ((0, 0, 3.689), (1, 0.025, 5.572), (10, 4.795, 18.390)):
            a, b = poisson_interval(k)
            self.assertAlmostEqual(a, lo, places=3)
            self.assertAlmostEqual(b, hi, places=3)

    def test_newcombe_published_example(self):
        lo, hi = difference_interval(56, 70, 48, 80)  # Newcombe 1998, case (a), method 10
        self.assertAlmostEqual(lo, 0.0524, places=4)
        self.assertAlmostEqual(hi, 0.3339, places=4)


class Engine(unittest.TestCase):
    def setUp(self):
        self.inj, self.beam = sample("simulated_results.json"), sample("radiation_results.json")

    def test_three_possible_results(self):
        r = compare(self.inj, self.beam)
        self.assertEqual([d["result"] for d in r["designs"]],
                         ["EQUIVALENT_WITHIN_MARGIN", "INCONCLUSIVE", "DIFFERENT"])
        self.assertEqual(r["overall"], "DIFFERENT")

    def test_synthetic_data_is_always_flagged(self):
        r = compare(self.inj, self.beam)
        self.assertTrue(r["demonstration_only"])
        self.assertIn("Demonstration only", markdown(r))
        self.inj["data_origin"], self.beam["data_origin"] = "hardware_injection", "beam_test"
        self.assertFalse(compare(self.inj, self.beam)["demonstration_only"])

    def test_bad_input_is_rejected(self):
        for change in ({"failures": 99999}, {"upsets": 0}, {"fluence_per_cm2": 0}, {"design": ""}):
            bad = copy.deepcopy(self.beam)
            bad["designs"][0].update(change)
            with self.assertRaises(ValueError):
                compare(self.inj, bad)
        with self.assertRaises(ValueError):
            compare(self.beam, self.inj)
        del self.beam["data_origin"]
        with self.assertRaises(ValueError):
            compare(self.inj, self.beam)

    def test_designs_are_paired_by_name(self):
        self.beam["designs"].reverse()
        self.beam["designs"][0]["design"] = "other"
        r = compare(self.inj, self.beam)
        self.assertEqual([d["design"] for d in r["designs"]], ["example-a", "example-b"])
        self.assertEqual(r["unmatched_designs"], ["example-c", "other"])


if __name__ == "__main__":
    unittest.main()
