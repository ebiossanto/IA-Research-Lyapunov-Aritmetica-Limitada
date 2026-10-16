import json, tempfile, unittest
from dataclasses import replace
from pathlib import Path
from eccr import SimulationConfig, ECCRSimulation
from eccr.monte_carlo import run_monte_carlo

class TestECCR(unittest.TestCase):
    def test_determinism(self):
        c = SimulationConfig(nodes=30, steps=20, seed=7)
        a = ECCRSimulation(c).run()
        b = ECCRSimulation(c).run()
        self.assertEqual(a.summary, b.summary)
        self.assertEqual(a.timeseries, b.timeseries)

    def test_bounds_and_series(self):
        c = SimulationConfig(nodes=25, steps=15, topology="grid")
        r = ECCRSimulation(c).run()
        self.assertEqual(len(r.timeseries), 15)
        for row in r.timeseries:
            self.assertTrue(0 <= row["mean_health"] <= 1)
            self.assertTrue(0 <= row["functional_fraction"] <= 1)
            self.assertGreaterEqual(row["resource"], 0)

    def test_damage_without_adaptation(self):
        c = SimulationConfig(nodes=20, steps=10, damage_probability=1,
                             adaptation_probability=0, damage_intensity=.2)
        r = ECCRSimulation(c).run()
        self.assertEqual(r.summary["lambda_adapt"], 0)
        self.assertLess(r.summary["final_mean_health"], 1)

    def test_monte_carlo(self):
        c = SimulationConfig(nodes=20, steps=10)
        r = run_monte_carlo(c, 3)
        self.assertEqual(r["runs"], 3)
        self.assertEqual(len(r["individual"]), 3)
        self.assertTrue(0 <= r["collapse_probability"] <= 1)

    def test_json_export(self):
        r = ECCRSimulation(SimulationConfig(nodes=12, steps=4)).run()
        with tempfile.TemporaryDirectory() as td:
            p = Path(td)/"r.json"; r.save_json(p)
            data = json.loads(p.read_text(encoding="utf-8"))
            self.assertIn("summary", data)

if __name__ == "__main__": unittest.main()
