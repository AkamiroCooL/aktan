import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import install


class Installation(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dest = Path(tmp.name) / "skills"

    def test_preview_is_read_only(self):
        install.install(self.dest, dry=True)
        self.assertFalse(self.dest.exists())

    def test_missing(self):
        with self.assertRaisesRegex(ValueError, "Missing"):
            install.install(self.dest, check=True)

    def test_repeat_preserves_local_state(self):
        install.install(self.dest)
        self.assertEqual(len(list(self.dest.glob("*/SKILL.md"))), 43)
        note = self.dest / "aktan-story" / "notes.txt"
        note.write_text("keep")
        install.install(self.dest)
        install.install(self.dest, check=True)
        self.assertEqual(note.read_text(), "keep")

    def test_conflict_stops_before_first_copy(self):
        path = self.dest / "youtube-publish" / "SKILL.md"
        path.parent.mkdir(parents=True)
        path.write_text("edited")
        with self.assertRaisesRegex(ValueError, "youtube-publish"):
            install.install(self.dest)
        self.assertEqual(path.read_text(), "edited")
        self.assertEqual(list(self.dest.iterdir()), [path.parent])

    def test_changed_input(self):
        with patch.object(install, "SOURCE", self.dest):
            with self.assertRaisesRegex(ValueError, "manifest"):
                install.install(self.dest)
        self.assertFalse(self.dest.exists())
