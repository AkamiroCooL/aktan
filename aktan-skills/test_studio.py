import runpy
import tempfile
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

ROOT = Path(__file__).resolve().parent
studio = SimpleNamespace(**runpy.run_path(str(ROOT / "skills/aktan-ai-studio/scripts/studio.py")))


class StudioTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def test_shared_engine(self):
        env = studio.options(self.root)
        self.assertEqual(Path(env["OPEN_GENERATIVE_AI_LOCAL_AI_DIR"]), self.root / "data")
        self.assertEqual(Path(env["OPEN_GENERATIVE_AI_SD_CLI"]), self.root / "data/bin/sd-cli.exe")

    def test_no_cloud_fallback(self):
        with patch.object(studio.subprocess, "run") as run, patch.object(
            sys, "argv",
            ["studio", "--root", str(self.root), "render", "--prompt", "blue", "--output", "test.png"]
        ), patch("sys.stderr"):
            with self.assertRaises(SystemExit):
                studio.main()
            run.assert_not_called()

    def test_mismatch(self):
        path = self.root / "data/models" / studio.MODEL
        path.parent.mkdir(parents=True)
        path.write_bytes(b"broken")
        self.assertEqual(studio.inspect(self.root, True)["data/models/" + studio.MODEL], "mismatch")

    def test_no_overwrite(self):
        path = self.root / "keep.png"
        path.write_bytes(b"keep")
        with self.assertRaises(ValueError):
            studio.render(self.root, SimpleNamespace(output=path))
        self.assertEqual(path.read_bytes(), b"keep")
