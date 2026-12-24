from html.parser import HTMLParser
from pathlib import Path
import json
import re
import unittest


class DemoParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = []
        self.assets = []
        self.texts = []
        self.links = []

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        if "id" in attrs:
            self.ids.append(attrs["id"])
        if tag == "script" and "src" in attrs:
            self.assets.append(attrs["src"])
        if tag == "link" and attrs.get("rel") == "stylesheet":
            self.assets.append(attrs["href"])
        if tag == "a" and attrs.get("href", "").startswith("#"):
            self.links.append(attrs["href"][1:])

    def handle_data(self, data):
        self.texts.append(data)


class DemoAssetsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(__file__).parent.parent
        cls.demo = cls.root / "docs" / "demo"
        cls.html = (cls.demo / "index.html").read_text(encoding="utf-8")
        cls.parsed = DemoParser()
        cls.parsed.feed(cls.html)

    def test_ui_ids_links_and_assets(self):
        self.assertEqual(len(self.parsed.ids), len(set(self.parsed.ids)))
        script = (self.demo / "app.js").read_text(encoding="utf-8")
        ids = re.findall(r'\$\("([^"]+)"\)', script)
        self.assertTrue(ids)
        self.assertTrue(set(ids).issubset(self.parsed.ids))
        self.assertTrue(set(self.parsed.links).issubset(self.parsed.ids))
        self.assertEqual(set(self.parsed.assets), {"style.css", "engine.js", "app.js"})
        self.assertTrue(all((self.demo / asset).is_file() for asset in self.parsed.assets))

    def test_static_benchmark_figures_match_versioned_results(self):
        benchmark = json.loads((self.root / "examples" / "benchmark.json").read_text())
        visible = "".join(self.parsed.texts)
        for result in benchmark.values():
            summary = result["summary"]
            for policy in ("fixed", "adaptive"):
                self.assertIn(f'{summary[policy]["mean_utility"]:.5f}', visible)
            trials = len(result["configuration"]["seeds"])
            wins = round(summary["adaptive_win_fraction"] * trials)
            self.assertIn(f"{wins} / {trials}", visible)
        self.assertIn("Stationary world", visible)
        self.assertIn("not identical to Python", visible)


if __name__ == "__main__":
    unittest.main()
