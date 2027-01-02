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
        self.assertEqual(len(check()), 12)

    @unittest.skipUnless(sys.platform=="win32","Windows After Effects MCP")
    def test_montage_guards(self):
        from tempfile import TemporaryDirectory
        api=runpy.run_path(str(ROOT/"after-effects"/"server.py"))
        validate=api["validate"]
        with TemporaryDirectory() as folder:
            p=Path(folder)
            video=p/"input.mp4"
            video.touch()
            clip=dict(path=str(video),offset=0,duration=1,freeze=False,zoom=8,shake=4,blur=1)
            args=dict(clips=[clip],name="demo",width=1080,height=1920,fps=30,path=str(p/"new.aep"))
            validate("assemble_edit",args)
            for invalid in ({"duration":-1},{"freeze":"yes"},{"zoom":999},{"path":"bad.jsx"},{"shake":float("nan")}):
                with self.assertRaises(ValueError):
                    validate("assemble_edit",dict(args,clips=[dict(clip,**invalid)]))
            (p/"new.aep").touch()
            with self.assertRaises(ValueError):
                validate("save_project",dict(path=args["path"]))
            with self.assertRaises(ValueError):
                validate("render_mp4",dict(project=args["path"],composition="demo",output=str(video)))
            with self.assertRaises(ValueError):
                validate("render_status",dict(job="../"+"a"*29))
