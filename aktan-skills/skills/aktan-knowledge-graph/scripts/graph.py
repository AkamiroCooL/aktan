"""Local Graphify code snapshot, without a model, shell hooks or background indexer."""
import json
import os
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from graphify.extract import extract


def snapshot(folder, output):
    root = folder.resolve(strict=True)
    paths = []
    for base, dirs, files in os.walk(root):
        dirs[:] = sorted(d for d in dirs if not d.startswith(".")
                         and d not in {"env", "venv", "runtime", "node_modules", "build", "dist", "site-packages", "__pycache__"}
                         and not (Path(base) / d).is_symlink())
        paths.extend(Path(base) / f for f in sorted(files)
                     if f.endswith(".py") and not (Path(base) / f).is_symlink())
    if not paths:
        raise ValueError("No Python files found")
    with TemporaryDirectory() as tmp:
        graph = extract(paths, root=root, cache_root=Path(tmp), parallel=False)
    data = {key: graph[key] for key in ("nodes", "edges")}
    with output.open("x", encoding="utf8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2, default=str)
    print(len(paths), "files,", len(data["nodes"]), "nodes,", len(data["edges"]), "edges")


if __name__ == "__main__":
    snapshot(*map(Path, sys.argv[1:]))
