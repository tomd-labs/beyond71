import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree

from project71.report import build_benchmarks, paired_summary, render_html, render_overview_svg


class ReportTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.benchmarks = build_benchmarks(seed=11, trials=6, steps=12, long_steps=18)

    def test_each_scenario_has_paired_seeds_and_honest_control(self):
        self.assertEqual(len(self.benchmarks), 3)
        for b in self.benchmarks:
            result = b["result"]
            self.assertEqual(result["configuration"]["seeds"], list(range(11, 17)))
            stats = paired_summary(result)
            self.assertEqual(stats["wins"] + stats["ties"] + stats["losses"], 6)
            self.assertEqual(stats["pairs"], [(e["seed"], round(e["adaptive"]["mean_utility"] -
                e["fixed"]["mean_utility"], 5)) for e in result["episodes"]])
        self.assertFalse(self.benchmarks[1]["result"]["configuration"]["drift"])

    def test_paired_ties_and_losses(self):
        trials = [{"seed": 1, "fixed": {"mean_utility": .4}, "adaptive": {"mean_utility": .6}},
                  {"seed": 2, "fixed": {"mean_utility": .7}, "adaptive": {"mean_utility": .5}},
                  {"seed": 3, "fixed": {"mean_utility": .5}, "adaptive": {"mean_utility": .5}}]
        stats = paired_summary({"episodes": trials})
        self.assertEqual((stats["wins"], stats["losses"], stats["ties"]), (1, 1, 1))
        self.assertAlmostEqual(stats["mean"], 0)
        self.assertEqual(stats["median"], 0)

    def test_report_is_standalone_and_shows_limitations(self):
        html = render_html(self.benchmarks)
        self.assertTrue(html.startswith("<!doctype html>"))
        for fragment in ("Beyond71", "Intelligence Through Experience", "stationary control",
                         "Mean paired delta", "View all paired trials", "not generalizable claims", "Contextual intuition", "imagined hypotheses excluded"):
            self.assertIn(fragment, html)
        self.assertNotIn("<script", html)
        self.assertNotIn("https://", html)
        self.assertEqual(html.count("<section class=\"panel\""), 3)

    def test_svg_is_valid_xml_and_bounded(self):
        svg = render_overview_svg(self.benchmarks)
        root = ElementTree.fromstring(svg)
        self.assertEqual(root.tag, "{http://www.w3.org/2000/svg}svg")
        widths = [float(el.get("width")) for el in root.findall(".//{*}rect") if el.get("width") != "100%"]
        self.assertTrue(all(0 <= width <= 660 for width in widths))

    def test_invalid_configuration(self):
        with self.assertRaises(ValueError):
            build_benchmarks(trials=0)
        with self.assertRaises(ValueError):
            build_benchmarks(exploration=float("nan"))
        with self.assertRaises(ValueError):
            paired_summary({"episodes":[]})

    def test_cli_generates_both_outputs(self):
        with tempfile.TemporaryDirectory() as folder:
            html = Path(folder) / "benchmark.html"
            svg = Path(folder) / "benchmark.svg"
            completed = subprocess.run([sys.executable, "-m", "project71.report", "--trials", "3",
                "--steps", "8", "--long-steps", "12", "--output", str(html), "--svg", str(svg)],
                capture_output=True, text=True, check=True)
            self.assertIn("HTML report:", completed.stdout)
            self.assertTrue(html.is_file() and svg.is_file())
            self.assertIn("8-step stationary control", html.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
