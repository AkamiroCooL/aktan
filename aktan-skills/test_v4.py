import hashlib
import json
from pathlib import Path
import runpy
from tempfile import TemporaryDirectory
import unittest

import tools_v4

ROOT = Path(__file__).resolve().parent
SKILLS = ROOT / "skills"


class DirectorTests(unittest.TestCase):
    def test_routes(self):
        director = (SKILLS/"aktan-director/SKILL.md").read_text(encoding="utf8")
        for suffix in ("series-memory", "meme-director", "meme-trends", "meme-visual",
                       "comedy-timing", "meme-sounds", "knowledge-graph", "code-efficiency"):
            name = "aktan-" + suffix
            self.assertIn(name, director)
            self.assertTrue((SKILLS/name/"SKILL.md").is_file())

    def test_pins(self):
        lock = json.loads((ROOT/"tools-v4.lock.json").read_text(encoding="utf8"))
        self.assertEqual(set(lock), set(tools_v4.NOTES).union(tools_v4.GRILL))
        for tool in lock.values():
            self.assertRegex(tool["rev"], "^[0-9a-f]{40}$")
            self.assertIn("SKILL.md", tool["files"])
            for digest in tool["files"].values():
                self.assertRegex(digest, "^[0-9a-f]{64}$")
        with self.assertRaises(ValueError):
            tools_v4.checked(b"changed", Path("test.py"), "0"*64)

    def test_journal(self):
        record = runpy.run_path(str(SKILLS/"aktan-series-memory/scripts/continuity.py"))["record"]
        with TemporaryDirectory() as d:
            item = dict(episode=1, status="released", facts=["bus"], open=[], sources=["ep1"])
            path = record(Path(d), item)
            with self.assertRaises(FileExistsError):
                record(Path(d), dict(item, facts=["changed"]))
            self.assertEqual(json.loads(path.read_text()), item)
            with self.assertRaises(ValueError):
                record(Path(d), dict(item, sources=[]))

    def test_catalog(self):
        mod = runpy.run_path(str(SKILLS/"aktan-meme-sounds/scripts/catalog.py"))
        lock = json.loads((ROOT/"tools-v4.lock.json").read_text(encoding="utf8"))
        for row in mod["ORIGINALS"]:
            self.assertEqual(row["sha256"], lock["meme-sounds"]["files"][row["audio_path"]])
        with TemporaryDirectory() as d:
            for tool in ("meme-sounds", "fun-sfx"):
                home = Path(d)/tool
                home.mkdir()
                row = dict(id="test", audio_path="sample.wav", sha256=hashlib.sha256(b"ok").hexdigest())
                (home/"catalog.json").write_text(json.dumps(dict(sounds=[row])))
                (home/"sample.wav").write_bytes(b"ok" if tool=="fun-sfx" else b"bad")
            results = list(mod["search"]("TEST", Path(d)))
            self.assertTrue(results[0]["verified_file"])
            self.assertIsNone(results[1]["verified_file"])

    def test_grill_integration(self):
        from unittest.mock import patch

        director = (SKILLS/"aktan-director/SKILL.md").read_text(encoding="utf8")
        self.assertIn("открой навык grilling", director)
        lock = json.loads((ROOT/"tools-v4.lock.json").read_text(encoding="utf8"))
        self.assertEqual(lock["grilling"]["rev"], lock["grill-me"]["rev"])
        with TemporaryDirectory() as d:
            root = Path(d)
            cache, dest = root/"cache", root/"skills"
            for name in tools_v4.GRILL:
                entry = lock[name]
                for file in entry["files"]:
                    source = cache/"skills"/entry["folder"]/file
                    source.parent.mkdir(parents=True, exist_ok=True)
                    data = ("---\nname: " + name + "\n---\n").encode()
                    source.write_bytes(data)
                    entry["files"][file] = hashlib.sha256(data).hexdigest()
            (root/"tools-v4.lock.json").write_text(json.dumps(lock))
            with patch.object(tools_v4, "ROOT", root):
                tools_v4.install(dest, cache, grill_only=True)
                tools_v4.install(dest, cache, grill_only=True)
                self.assertEqual({p.name for p in dest.iterdir()}, {"grilling", "grill-me"})
                custom = dest/"grilling/SKILL.md"
                custom.write_text("custom")
                with self.assertRaisesRegex(ValueError, "Existing skill differs"):
                    tools_v4.install(dest, cache, grill_only=True)
                self.assertEqual(custom.read_text(), "custom")
