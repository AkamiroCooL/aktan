"""Run in the tools directory after installing Wan2GP and the desktop image model."""
from pathlib import Path
import json
root = Path(__file__).resolve().parent
models = root.parent / "data/models"
if not models.is_dir():
    raise SystemExit("Missing data/models directory")
(root / "models.yaml").write_text("aktan:\n  checkpoints: " + json.dumps(models.as_posix()) + "\n", encoding="utf8")
handler = root / "Wan2GP/models/wan/wan_handler.py"
if handler.exists():
    source = handler.read_text(encoding="utf8")
    anchor = '        if base_model_type == "wearact":\n            from .wearact import vae_files'
    patch = '''        # Local AKTAN T2V profile has no CLIP image encoder or image upscaler.
        if base_model_type == "t2v_1.3B" and not (model_def or {}).get("VAE_URLs"):
            return download_def + [{"repoId": "DeepBeepMeep/Wan2.1", "sourceFolderList": [""], "fileList": [["Wan2.1_VAE.safetensors"]]}]
'''
    if patch not in source:
        if source.count(anchor) != 1:
            raise SystemExit("Unexpected Wan2GP revision, handler unchanged")
        backup = handler.with_suffix(".py.pre-aktan")
        with backup.open("xb") as dst:
            dst.write(handler.read_bytes())
        handler.write_text(source.replace(anchor, patch + anchor), encoding="utf8", newline="\n")
