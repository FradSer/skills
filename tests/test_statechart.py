import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


STATECHART = Path(__file__).resolve().parents[1] / "skills/statechart/scripts/statechart"
MODEL = """---- MODULE Counter ----
EXTENDS Naturals
VARIABLE n
Init == n = 0
Toggle == n' = 1 - n
Next == Toggle
WithinBounds == n <= 1
StaysZero == n = 0
====
"""


@unittest.skipUnless(shutil.which("node"), "requires Node")
class StatechartTests(unittest.TestCase):
    def setUp(self) -> None:
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.spec = self.root / "Counter.tla"
        self.spec.write_text(MODEL)
        self.config = self.root / "Counter.cfg"
        self.config.write_text("INIT Init\nNEXT Next\nINVARIANT WithinBounds\n")

    def run_statechart(self, *args: str | Path, env: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [str(STATECHART), *map(str, args)],
            cwd=self.root,
            env=env,
            text=True,
            capture_output=True,
            timeout=45,
        )

    def test_missing_tlc_reports_how_to_supply_existing_jar(self) -> None:
        env = {key: value for key, value in os.environ.items() if key not in {"TLA2TOOLS_JAR", "TLA2TOOLS"}}
        output = self.root / "result"
        result = self.run_statechart(self.spec, "--out", output, env=env)
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn("Set TLA2TOOLS_JAR to an existing", result.stderr)
        self.assertFalse(output.exists())

    def test_preserves_existing_output(self) -> None:
        output = self.root / "result"
        output.mkdir()
        existing = output / "chart.mmd"
        existing.write_text("existing chart")
        result = self.run_statechart(self.spec, "--out", output)
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertEqual(existing.read_text(), "existing chart")

    @unittest.skipUnless(os.environ.get("TLA2TOOLS_JAR"), "set TLA2TOOLS_JAR to exercise TLC")
    def test_tlc_distinguishes_a_hold_from_a_shortest_counterexample(self) -> None:
        for invariant, status in [("WithinBounds", 0), ("StaysZero", 1)]:
            with self.subTest(invariant=invariant):
                self.config.write_text(f"INIT Init\nNEXT Next\nINVARIANT {invariant}\n")
                output = self.root / invariant
                result = self.run_statechart(self.spec, "--out", output)
                self.assertEqual(result.returncode, status, result.stderr)
                self.assertIn("Toggle", (output / "chart.mmd").read_text())
                report = (output / "report.md").read_text()
                if status == 0:
                    self.assertIn("## Rules that hold\nWithinBounds", report)
                else:
                    self.assertIn("## StaysZero breaks", report)
                    self.assertIn("shortest path has 1 step", report)

    @unittest.skipUnless(os.environ.get("LEAN_SYSROOT"), "set LEAN_SYSROOT to exercise Lean")
    def test_lean_distinguishes_a_proof_from_a_gap(self) -> None:
        claims = self.root / "Claims.lean"
        claims.write_text("theorem holds : True := by trivial\ntheorem gap : False := by sorry\n")
        env = {key: value for key, value in os.environ.items() if not key.startswith("STATECHART_LEAN_")}
        for theorem, status in [("holds", 0), ("gap", 1)]:
            with self.subTest(theorem=theorem):
                output = self.root / theorem
                result = self.run_statechart(claims, theorem, "--out", output, env=env)
                self.assertEqual(result.returncode, status, result.stderr)
                self.assertTrue((output / "lemmas.mmd").is_file())
                self.assertTrue((output / "proof.mmd").is_file())
                report = (output / "report.md").read_text()
                self.assertIn("no axioms" if status == 0 else "sorryAx", report)
