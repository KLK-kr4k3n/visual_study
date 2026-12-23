"""Exercise geometry, reflow and shipped assets without browser dependencies."""
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import unittest
from xml.etree import ElementTree

SKILL = Path(__file__).resolve().parents[1] / "skills" / "visual-study"
SCRIPT = SKILL / "scripts" / "resolve.py"
ASSETS = SKILL / "assets"
spec = importlib.util.spec_from_file_location("resolve", SCRIPT)
resolver = importlib.util.module_from_spec(spec)
spec.loader.exec_module(resolver)


class Relations(unittest.TestCase):
    def setUp(self):
        self.tokens = resolver.read()
        self.sizes = dict(base=20, width=900, code_min=500, preview_min=360, label=100)

    def measure(self, **overrides):
        return resolver.resolve(self.tokens, **{**self.sizes, **overrides})

    def test_single_line_and_multiline(self):
        result = self.measure()
        node = result["node"]
        self.assertEqual((node["width"], node["height"]), (142, 53))
        self.assertAlmostEqual(node["radius"], 10.4)
        self.assertAlmostEqual(node["shell_radius"], 24)
        self.assertAlmostEqual(result["dimensions"]["link"], 3.2)
        two = self.measure(lines=2)["node"]
        self.assertEqual(two["height"], 80)
        self.assertEqual(two["radius"], node["radius"])

    def test_radius_capped_by_shorter_side(self):
        self.tokens["b"].update({"node-r": 10, "pad-x": 0})
        for label in (10, 100):
            node = self.measure(label=label)["node"]
            self.assertEqual(node["radius"], min(label, node["height"]) / 2)
            self.assertAlmostEqual(node["shell_radius"] - node["radius"], 13.6)

    def test_scale_changes_lengths_only(self):
        original = self.measure()
        for factor in (0.5, 1.75):
            scaled = self.measure(**{k: v * factor for k, v in self.sizes.items()})
            self.assertEqual(scaled["ratio"], original["ratio"])
            self.assertEqual(scaled["columns"]["mode"], original["columns"]["mode"])
            for group, keys in (("dimensions", original["dimensions"]),
                                ("node", ("width", "height", "radius", "shell_radius")),
                                ("columns", ("code", "preview"))):
                for k in keys:
                    self.assertAlmostEqual(scaled[group][k], factor * original[group][k])

    def test_local_width_does_not_change_column_layout(self):
        default = self.measure(label=330)
        self.assertEqual(default["node"]["available"], 900)
        self.assertFalse(default["node"]["too_wide"])
        for width, expected in ((360, True), (372, False), (380, False)):
            local = self.measure(label=330, node_available=width)
            self.assertEqual(local["node"]["width"], 372)
            self.assertEqual(local["node"]["too_wide"], expected)
            self.assertEqual(local["columns"], default["columns"])

    def test_column_minima_and_balance(self):
        for width, minimum, code in ((1000, 500, 640), (1000, 640, 640),
                                     (900, 500, 540), (860, 500, 500), (1200, 800, 800)):
            cols = self.measure(width=width, code_min=minimum)["columns"]
            self.assertEqual(cols["mode"], "split")
            self.assertEqual((cols["code"], cols["preview"]), (code, width - code))
            self.assertEqual(cols["needs_reflow"], [])

    def test_decimal_boundary(self):
        cols = self.measure(width=0.3, code_min=0.1, preview_min=0.2)["columns"]
        self.assertEqual(cols["mode"], "split")
        self.assertEqual(cols["needs_reflow"], [])

    def test_reflow_after_stacking(self):
        for width, reflow in ((859, []), (500, []), (360, ["code"]), (359, ["code", "preview"])):
            cols = self.measure(width=width)["columns"]
            self.assertEqual(cols["mode"], "stack")
            self.assertEqual((cols["code"], cols["preview"]), (width, width))
            self.assertEqual(cols["needs_reflow"], reflow)

    def test_invalid_arguments(self):
        for key in (*self.sizes, "node_available", "lines"):
            for value in (0, -2, True, "14", float("nan"), float("inf")):
                with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                    self.measure(**{key: value})
        with self.assertRaises(ValueError):
            self.measure(lines=1.5)
        with self.assertRaises(ValueError):
            self.measure(base=1e308)

    def test_invalid_tokens(self):
        for group, key, value in (("b", "link", -1), ("b", "inset", False),
                                  ("b", "gap", float("nan")), ("ratio", "spill", 1.1),
                                  ("ratio", "code-share", 0), ("ratio", "code-share", 1),
                                  ("ratio", "code-leading", 0), ("ratio", "label-leading", None)):
            tokens = resolver.read()
            tokens[group][key] = value
            with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                resolver.css(tokens)


class Assets(unittest.TestCase):
    def cli(self, *args):
        return subprocess.check_output([sys.executable, "-B", str(SCRIPT), *args], text=True)

    def test_css_matches_tokens(self):
        tokens = resolver.read()
        self.assertEqual(set(tokens), {"version", "b", "ratio"})
        css = self.cli("--css")
        self.assertEqual(css, (ASSETS / "relations.css").read_text(encoding="utf-8"))
        self.assertIn("--b: 1rem;", css)
        for k, v in tokens["b"].items():
            self.assertIn(f"--{k}: calc(var(--b) * {v});", css)
        for k, v in tokens["ratio"].items():
            self.assertIn(f"--{k}: {v};", css)
        self.assertNotIn("#", css)

    def test_cli_optional_width(self):
        args = ("--base", "20", "--width", "900", "--code-min", "500",
                "--preview-min", "360", "--label", "330")
        for extra, expected in (((), False), (("--node-available", "360"), True)):
            result = json.loads(self.cli(*args, *extra))
            self.assertEqual(result["node"]["too_wide"], expected)
            self.assertNotIn("color", result)

    def test_glyphs_reference_valid_symbols_and_inherit_ink(self):
        svg = ElementTree.parse(ASSETS / "glyphs.svg").getroot()
        ns = "{http://www.w3.org/2000/svg}"
        symbols = svg.findall(f"{ns}defs/{ns}symbol")
        names = [s.get("id") for s in symbols]
        self.assertEqual(len(names), 8)
        self.assertEqual(len(set(names)), len(names))
        self.assertEqual([u.get("href") for u in svg.findall(ns + "use")],
                         ["#" + name for name in names])
        for symbol in symbols:
            self.assertEqual(symbol.get("viewBox"), "0 0 48 48")
            group = symbol.find(ns + "g")
            self.assertEqual(group.get("stroke"), "currentColor")
            self.assertEqual(group.get("stroke-linecap"), "round")
            self.assertEqual(group.get("stroke-linejoin"), "round")
            self.assertGreater(float(group.get("stroke-width")), 0)
        for element in svg.iter():
            for prop in ("color", "stroke", "fill"):
                self.assertIn(element.get(prop), (None, "currentColor", "none"))


if __name__ == "__main__":
    unittest.main()
