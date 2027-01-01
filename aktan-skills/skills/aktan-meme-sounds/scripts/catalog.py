"""Offline lookup. Print only verified paths as available."""
import hashlib
import json
from pathlib import Path
import sys


ORIGINALS = [
    {
        "id": "chime",
        "audio_path": "sounds/chime.mp3",
        "sha256": "ad964d419b0c89767ae99097158b9bef0a42e805de552a33712187cc745374e0"
    },
    {
        "id": "dogs",
        "audio_path": "sounds/dogs.mp3",
        "sha256": "f8e047ac1baabde3f8f7e96d49ac37b07d40997f79837d7fc27f0f647befc117"
    },
    {
        "id": "notice-tone",
        "audio_path": "sounds/notice-tone.mp3",
        "sha256": "270c1232fff75ff9fd9704b860f0fdcfce97d758de7fc9ab699a4c32e6d50e61"
    },
    {
        "id": "train",
        "audio_path": "sounds/train.mp3",
        "sha256": "5b5ed8a222009d3fe45579b088076191779804a4e4d05d23bcda0c51185085ed"
    }
]


def search(query, home=Path(__file__).resolve().parents[2]):
    for name in ("fun-sfx", "meme-sounds"):
        root = home / name
        cat = root / "catalog.json"
        if not cat.is_file():
            print(f"Missing {name}", file=sys.stderr)
            continue
        rows = json.loads(cat.read_text(encoding="utf8"))["sounds"]
        if name == "meme-sounds":
            rows.extend(ORIGINALS)
        for row in rows:
            text = " ".join(str(row.get(k, "")) for k in
                            ("id", "title", "tags", "category", "common_use", "usage")).casefold()
            if not all(token in text for token in query.casefold().split()):
                continue
            file = (root / row.get("audio_path", "fetched/" + row["id"] + ".mp3")).resolve()
            ok = (file.is_relative_to(root.resolve()) and file.is_file()
                  and hashlib.sha256(file.read_bytes()).hexdigest() == row.get("audio_sha256", row.get("sha256")))
            yield dict(tool=name, sound=row["id"], hit=row.get("hit_sec"),
                       verified_file=str(file) if ok else None)


if __name__ == "__main__":
    print(json.dumps(list(search(" ".join(sys.argv[1:]))), indent=2, ensure_ascii=False))
