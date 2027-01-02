import runpy
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent


class AfterEffectsTests(unittest.TestCase):
    def test_routing(self):
        director, motion = [(ROOT/"skills"/name/"SKILL.md").read_text(encoding="utf8")
                            for name in ("aktan-director","aktan-motion-design")]
        for token in ("after_effects", "aktan-motion-design", "Grill Me", "Blender", "aktan-quality-control"):
            self.assertIn(token, director)
        for token in ("Remotion", "HyperFrames", "after_effects", "project_info",
                      "composition_info", "create_composition", "add_text", "fade_in"):
            self.assertIn(token, motion)

    @unittest.skipUnless(sys.platform == "win32", "Windows After Effects MCP")
    def test_stdio(self):
        check = runpy.run_path(str(ROOT/"after-effects"/"check.py"))["check"]
        self.assertEqual(len(check()), 5)
