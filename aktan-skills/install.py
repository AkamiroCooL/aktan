"""Install a local AKTAN snapshot. Python 3.9+, standard library only."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import sys

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "skills"


def inventory(folder):
    files = {}
    for p in sorted(folder.rglob("*")):
        if p.is_symlink():
            raise ValueError(f"Unexpected link: {p}")
        if p.is_file():
            data = p.read_bytes().replace(b"\r\n", b"\n")
            files[p.relative_to(folder).as_posix()] = hashlib.sha256(data).hexdigest()
    return files


def install(dest, dry=False, check=False):
    manifest = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))
    if SOURCE.is_symlink() or inventory(SOURCE) != manifest:
        raise ValueError("Source differs from manifest.json. Review changes before installing.")
    names = sorted({p.split("/")[0] for p in manifest})
    dest = dest.expanduser().resolve()
    if SOURCE == dest or SOURCE in dest.parents:
        raise ValueError("Choose a destination outside the source skills folder.")
    missing = []
    conflicts = []
    for name in names:
        src, target = SOURCE / name, dest / name
        if not (src / "SKILL.md").is_file():
            raise ValueError(f"No SKILL.md in {name}")
        if target.is_symlink():
            conflicts.append(name)
        elif not target.exists():
            missing.append(name)
        elif not target.is_dir() or any(
            t.is_symlink() or not t.is_file() or
            t.read_bytes().replace(b"\r\n",b"\n") != f.read_bytes().replace(b"\r\n",b"\n")
            for f in src.rglob("*") if f.is_file()
            for t in [target / f.relative_to(src)]
        ):
            conflicts.append(name)
    if conflicts:
        raise ValueError("Existing versions differ. No changes made: " + ", ".join(conflicts))
    if check and missing:
        raise ValueError("Missing: " + ", ".join(missing))
    if check:
        print(f"Verified {len(names)} skills.")
    elif dry:
        print(f"Ready to install {len(missing)} of {len(names)} skills.")
        print(" ".join(missing))
    else:
        for name in missing:
            shutil.copytree(SOURCE / name, dest / name)
        print(f"Installed {len(missing)} skills. Unchanged: {len(names)-len(missing)}.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dest", type=Path, default=Path(os.getenv("CODEX_HOME") or Path.home()/".codex")/"skills")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--dry-run", action="store_true")
    mode.add_argument("--check", action="store_true")
    args = parser.parse_args()
    try:
        install(args.dest, args.dry_run, args.check)
    except (OSError, ValueError) as exc:
        sys.exit(str(exc))
