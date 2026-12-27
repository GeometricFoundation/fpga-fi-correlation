"""The transcribed numbers must add up and reproduce the article's own results."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "trikarenos")]

from analyse import analyse, events_needed, load, markdown, two_sided  # noqa: E402
from statistical_analysis import difference_interval  # noqa: E402


class Trikarenos(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = load()
        cls.result = analyse(cls.data)
        cls.beams = {b["beam"]: b for b in cls.result["beams"]}

    def test_tables_add_up(self):
        i = self.data["injection"]
        correct = i["correct"] + i["tcls"] + i["latent_non_propagating"] + i["latent_propagating"]
        failures = i["timeout"] + i["exception"] + i["incorrect"]
        self.assertEqual((correct, failures), (99096, 904))
        self.assertEqual(correct + failures, i["injected"])
        self.assertEqual(sum(m["injected"] for m in i["modules"].values()), i["injected"])
        self.assertEqual(sum(m["functional_errors"] for m in i["modules"].values()), failures)

    def test_published_upper_bounds(self):
        for name, beam in self.data["beams"].items():
            for kind, published in beam["published_upper_bounds_cm2"].items():
                upper = self.beams[name]["cross_sections_cm2"][kind][2]
                self.assertLess(abs(upper / published - 1), 0.005, (name, kind, upper))

    def test_published_failure_limits(self):
        neutrons = self.beams["neutrons"]["cross_sections_cm2"]["crashes"][2]
        self.assertAlmostEqual(1 / (neutrons * 20) / 8766 / 1e6, 1.06, delta=0.01)  # million years, New York flux
        protons = self.beams["protons"]["cross_sections_cm2"]["crashes"][2]
        self.assertAlmostEqual(1 / protons / 1e11, 5.23, delta=0.02)  # mean fluence to failure

    def test_exact_binomial(self):
        self.assertAlmostEqual(two_sided(0, 5, 0.5), 2 / 32)
        self.assertAlmostEqual(two_sided(2, 4, 0.5), 1)

    def test_events_needed_is_the_threshold(self):
        n = events_needed(904, 13187, 0.05)

        def shown(n):
            lo, hi = difference_interval(904, 13187, round(n * 904 / 13187), n)
            return -0.05 < lo and hi < 0.05
        self.assertFalse(shown(n - 1))
        self.assertTrue(all(shown(m) for m in range(n, n + 200)))

    def test_few_events_never_count_as_agreement(self):
        self.assertEqual({b["result"] for b in self.result["beams"]}, {"INCONCLUSIVE"})
        self.assertIn("not certification evidence", markdown(self.result))


if __name__ == "__main__":
    unittest.main()
