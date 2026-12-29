"""AKTAN local bridge for Open Generative AI Desktop 2.1.0 on Windows."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import struct
import subprocess
import tempfile

MODEL = "DreamShaper_8_pruned.safetensors"
DEFAULT = Path.home() / "Documents" / "Codex" / "AKTAN-Studio"
CHECKS = {
    "app/Open Generative AI.exe": "5773adb5bd4df3902822a3141a73019fbdab3ad13563445fd7e152ef25273929",
    "app/resources/app.asar": "45d82c7b65cdb4144d1875a47aff384a40c8c02b9f05ffbb8e301bd12bc0df31",
    "data/models/" + MODEL: "879db523c30d3b9017143d56705015e15a2cb5628762c11d086fed9538abd7fd",
    "data/bin/ggml-base.dll": "77b0b429323b1544f4e1316a4d57e1120147c066ea419c42b795de0a9ceba2e1",
    "data/bin/ggml-cpu-alderlake.dll": "4c6aa8b0e107acdbf72f9b9d17b0196b8711bddb5d158103174b3baf579afebc",
    "data/bin/ggml-cpu-cannonlake.dll": "6371e74786c6bf50c8cfec9aa5634be1470338b4200dc357f4143f808ff38af3",
    "data/bin/ggml-cpu-cascadelake.dll": "ebe98e18779c9ab3e74757ad7128b0791ebb4d78aeaff4ffe451f2e9a5a5ee9e",
    "data/bin/ggml-cpu-haswell.dll": "f9b7d650be847b8f16135e988d923d06e2cf7f6203e62e5020cd27fb9cb8cb4b",
    "data/bin/ggml-cpu-icelake.dll": "4c3a5be067170887cddd2996b0493112173d2c2dcdaab6e1837152b75dab84a5",
    "data/bin/ggml-cpu-sandybridge.dll": "885dc158914fe309570f457b84ca23669e6bb21523766a6bb01dd2daf896f473",
    "data/bin/ggml-cpu-skylakex.dll": "7270b448ffa0dcaffac26245fc9a6dc763659102265027e1a07767f9e73ee6f5",
    "data/bin/ggml-cpu-sse42.dll": "fb4f0ba82d8d0e674a39bf2b9f1e2eadb1f2d4094e5a935a1fbd6c71b1396ab5",
    "data/bin/ggml-cpu-x64.dll": "d41e4cb202d35bde54b4c0d09241177cfc573e9764cb074095ab8e9ff004a783",
    "data/bin/ggml-vulkan.dll": "df35fd4e10e40f3724030324c8d3d9d5ab42d01446174b0d25d8391355a4dade",
    "data/bin/ggml.dll": "acc806a58e33680e8049d2d28bb9046b3ab9f58428ba74bdd400a0c35a2c8b0e",
    "data/bin/sd-cli.exe": "4739d81ab59563f6cef35824aee8aced35e9168d122191e0a692a86e2f8e849b",
    "data/bin/stable-diffusion.dll": "50b8e0bc964d4f3ee9029a31de6c88ee488a152a38b235e69f2e799e8fadb884",
}


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(4 * 1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def inspect(root, verify):
    result = {}
    for name, checksum in CHECKS.items():
        path = root / name
        if not path.is_file():
            result[name] = "missing"
        elif not verify:
            result[name] = "present"
        else:
            result[name] = "verified" if digest(path) == checksum else "mismatch"
    return result


def options(root):
    return dict(OPEN_GENERATIVE_AI_LOCAL_AI_DIR=str(root / "data"),
                OPEN_GENERATIVE_AI_SD_CLI=str(root / "data/bin/sd-cli.exe"))


def render(root, args):
    output = args.output.expanduser().absolute()
    if output.suffix.lower() != ".png" or output.exists() or output.is_symlink():
        raise ValueError("Choose a new PNG path")
    if any(n < 128 or n > 1024 or n % 64 for n in (args.width, args.height)):
        raise ValueError("Use multiples of 64 between 128 and 1024")
    if not args.prompt.strip():
        raise ValueError("Empty prompt")
    output.parent.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        frame = Path(tmp) / "frame.png"
        cmd = [options(root)["OPEN_GENERATIVE_AI_SD_CLI"], "-m",
               str(root / "data/models" / MODEL), "-p", args.prompt, "-o", str(frame),
               "-W", str(args.width), "-H", str(args.height), "--steps", str(args.steps),
               "--seed", str(args.seed), "--sampling-method", "euler"]
        subprocess.run(cmd, cwd=tmp, check=True, timeout=900)
        with frame.open("rb") as f:
            header = f.read(24)
        if (header[:8] != bytes.fromhex("89504e470d0a1a0a") or
                header[16:24] != struct.pack(">II", args.width, args.height)):
            raise ValueError("Unexpected PNG or dimensions")
        with output.open("xb") as dest:
            dest.write(frame.read_bytes())
    print(output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=os.getenv("AKTAN_STUDIO_HOME") or DEFAULT)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("status").add_argument("--verify", action="store_true")
    commands.add_parser("open")
    gen = commands.add_parser("render")
    gen.add_argument("--output", required=True, type=Path)
    gen.add_argument("--prompt", required=True)
    gen.add_argument("--seed", type=int, default=17)
    gen.add_argument("--width", type=int, default=512)
    gen.add_argument("--height", type=int, default=512)
    gen.add_argument("--steps", type=int, choices=range(1, 61), default=20, metavar="1..60")
    args = parser.parse_args()
    root = args.root.expanduser().resolve()
    result = inspect(root, args.command != "status" or args.verify)
    if args.command == "status":
        print(json.dumps(result, indent=2))
    if set(result.values()) - {"verified", "present"}:
        parser.error("Missing or mismatched studio files. Run status --verify.")
    if args.command == "open":
        app = root / "app/Open Generative AI.exe"
        subprocess.Popen([str(app)], cwd=app.parent, env={**os.environ, **options(root)})
    if args.command == "render":
        render(root, args)


if __name__ == "__main__":
    main()
