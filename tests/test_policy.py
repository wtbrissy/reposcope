import tempfile
import unittest
from pathlib import Path
from reposcope import analyze
from reposcope.policy import check_policy, compare
from reposcope.cli import main


class PolicyTest(unittest.TestCase):
    def test_policy_and_diff(self):
        before = analyze("examples")
        self.assertTrue(check_policy(before, {"no_cycles":True})["passed"])
        p = {"forbidden_imports":[{"source":"sample_app.api","target":"sample_app.service"}]}
        self.assertFalse(check_policy(before, p)["passed"])
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "report.json"
            self.assertEqual(main(["examples","--json",str(out),"--policy","examples/policy.json"]),0)
        after = analyze("examples", exclude=["*validation.py"])
        self.assertEqual(compare(before, after)["removed_modules"], ["sample_app.validation"])

    def test_scan_limit(self):
        with self.assertRaises(ValueError):
            analyze("examples", max_modules=1)
