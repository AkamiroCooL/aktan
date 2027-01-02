"""Install optional Director tools from pinned files, never overwriting skills."""
import argparse
import concurrent.futures
import hashlib
import json
import os
from pathlib import Path
import shutil
import tempfile
import urllib.parse
import urllib.request

ROOT = Path(__file__).resolve().parent
GRILL = ("grilling", "grill-me")
NOTES = {
    "fun-sfx": "This AKTAN profile contains 28 selected effects, with 71 searchable entries. For file availability run aktan-meme-sounds/scripts/catalog.py. Do not assume every path exists. Upstream verify expects the full collection. Audio permissions are unverified.",
    "meme-sounds": "Offline AKTAN profile. Never bulk fetch. Use only cleared non-musical audio and local effects. The four originals in sounds/ are available offline.",
    "meme-maker": "Prefer local classic, caption or label with a supplied image. Do not upload images or fetch remote templates without a request.",
    "graphify": "Prefer the local Python AST workflow in aktan-knowledge-graph. Do not install hooks, run cloud models or launch services automatically.",
    "ponytail": "When routed by aktan-code-efficiency, apply lite only to the current change. Preserve validation, tests and existing protections."
}


def checked(data, path, expected):
    if path.name == "LICENSE" or path.suffix in {".py", ".md", ".yaml", ".json", ".txt"}:
        data = data.replace(b"\r\n", b"\n")
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError(f"Unexpected file: {path}")
    return data


def prepare(name, entry, folder, cache):
    def copy(item):
        rel, sha = item
        out = folder / rel
        if Path(rel).anchor or ".." in Path(rel).parts or ":" in rel:
            raise ValueError(rel)
        subpath = Path(entry["folder"]) / rel
        if cache:
            repo = cache / entry["repo"].split("/")[1]
            if name == "graphify":
                repo = cache / "source" / ("graphify-" + entry["rev"])
            data = (repo / subpath).read_bytes()
        else:
            url = "https://raw.githubusercontent.com/{}/{}/{}".format(
                entry["repo"], entry["rev"], urllib.parse.quote(subpath.as_posix()))
            with urllib.request.urlopen(url, timeout=60) as result:
                data = result.read()
        data = checked(data, out, sha)
        if rel == "SKILL.md" and name in NOTES:
            head, sep, rest = data.decode("utf8").partition("\n---\n")
            if not sep:
                raise ValueError(name)
            if name == "ponytail":
                head = "---\nname: ponytail\ndescription: Use for explicit Ponytail requests or via aktan-code-efficiency for minimal code changes.\nlicense: MIT"
            data = (head + sep + "\n" + NOTES[name] + "\n" + rest).encode()
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(data)

    with concurrent.futures.ThreadPoolExecutor(5) as workers:
        list(workers.map(copy, entry["files"].items()))


def identical(existing, staged):
    if staged.name == "LICENSE":
        return existing.read_text(encoding="utf8") == staged.read_text(encoding="utf8")
    return existing.read_bytes() == staged.read_bytes()


def install(home, cache=None, grill_only=False):
    lock = json.loads((ROOT / "tools-v4.lock.json").read_text(encoding="utf8"))
    if set(lock) != set(NOTES).union(GRILL):
        raise ValueError("Check dependency list")
    if grill_only:
        lock = {name: lock[name] for name in GRILL}
    home = home.expanduser().resolve()
    home.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=home.parent) as td:
        stage = Path(td).resolve()
        for name, entry in lock.items():
            prepare(name, entry, stage / name, cache)
        for name, entry in lock.items():
            target = home / name
            if target.is_symlink() or (target.exists() and any(
                not (target / f).is_file() or not identical(target / f, stage / name / f)
                for f in entry["files"])):
                raise ValueError(f"Existing skill differs: {target}")
        for name in lock:
            if not (home / name).exists():
                shutil.copytree(stage / name, home / name)
            print("Verified", name)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--dest", type=Path, default=Path(os.getenv("CODEX_HOME", Path.home()/".codex"))/"skills")
    p.add_argument("--cache", type=Path, help="Optional checked-out AKTAN4 dependency cache")
    p.add_argument("--grill-only", action="store_true", help="Install only Grill Me and grilling")
    args = p.parse_args()
    install(args.dest, args.cache, args.grill_only)
