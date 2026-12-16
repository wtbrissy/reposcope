import tempfile
import unittest
from pathlib import Path

from reposcope import analyze, impact
from reposcope.report import render


class ScopeTest(unittest.TestCase):
    def test_imports_and_impact(self):
        report = analyze("examples")
        impact_result = impact(report, "sample_app/validation.py")
        self.assertEqual([x["module"] for x in impact_result["affected"]],
                         ["sample_app.repository", "sample_app.service", "sample_app.api"])
        self.assertEqual(report["summary"]["edges"], 3)
        self.assertIn("Dependency map", render(report))

    def test_cycles(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "a.py").write_text("import b\n", encoding="utf-8")
            (root / "b.py").write_text("import a\n", encoding="utf-8")
            result = analyze(root)
            self.assertEqual(result["cycles"], [["a", "b"]])
            self.assertEqual(impact(result, "a")["affected"], [{"module": "b", "distance": 1}])

    def test_parse_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "bad.py").write_text("def broken(:", encoding="utf-8")
            self.assertEqual(analyze(tmp)["summary"]["warnings"], 1)

    def test_src_layout(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "src" / "pkg").mkdir(parents=True)
            (root / "src" / "pkg" / "__init__.py").write_text("", encoding="utf-8")
            (root / "src" / "pkg" / "a.py").write_text("from . import b\n", encoding="utf-8")
            (root / "src" / "pkg" / "b.py").write_text("", encoding="utf-8")
            self.assertIn({"source": "pkg.a", "target": "pkg.b"}, analyze(root)["edges"])
