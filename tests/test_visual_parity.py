import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "skills/swiftui/scripts/compare_screenshots.py"


@unittest.skipUnless(importlib.util.find_spec("PIL"), "include Pillow to test screenshot comparisons")
class VisualParityTests(unittest.TestCase):
    def setUp(self):
        from PIL import Image

        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.reference = Path(folder.name) / "reference.png"
        self.candidate = Path(folder.name) / "candidate.png"
        self.image = Image.new("RGBA", (10, 20), "white")
        self.image.save(self.reference)

    def check_pair(self, code):
        inputs = (self.reference, self.candidate)
        before = [p.read_bytes() for p in inputs]
        result = subprocess.run(
            [sys.executable, SCRIPT, *inputs], capture_output=True, text=True, timeout=15
        )
        self.assertEqual(code, result.returncode, result.stderr)
        self.assertEqual(before, [p.read_bytes() for p in inputs])
        return json.loads(result.stdout)

    def test_equal_images_and_independent_rgb_and_alpha_changes(self):
        self.image.save(self.candidate)
        self.assertEqual(self.check_pair(0)["changed"], 0)
        self.image.putpixel((3, 4), (20, 30, 40, 255))
        self.image.putpixel((6, 10), (255, 255, 255, 0))
        self.image.save(self.candidate)
        result = self.check_pair(1)
        self.assertEqual(result["pixels"], 200)
        self.assertEqual(result["changed"], 2)
        self.assertEqual(result["bounds"], [3, 4, 7, 11])

    def test_incompatible_captures_are_rejected(self):
        self.image.crop((0, 0, 9, 20)).save(self.candidate)
        self.assertEqual(self.check_pair(2)["error"], "size mismatch")
        self.image.save(self.candidate, icc_profile=b"fixture-profile")
        self.assertEqual(self.check_pair(2)["error"], "color profile mismatch")
