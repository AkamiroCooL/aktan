"""Keep a local episode journal. Never overwrite a prior release."""
import json
import sys
from pathlib import Path


def record(folder, item):
    number, state = item["episode"], item["status"]
    if type(number) is not int or number < 1 or state not in ("draft", "released"):
        raise ValueError("Expected positive episode and draft or released")
    for field in ("facts", "open", "sources"):
        values = item[field]
        if not isinstance(values, list) or not all(isinstance(v, str) and v.strip() for v in values):
            raise ValueError(field)
    if not item["sources"] or not item["facts"]:
        raise ValueError("Include evidence and facts")
    folder.mkdir(parents=True, exist_ok=True)
    target = folder / f"ep-{number:04}-{state}.json"
    with target.open("x", encoding="utf8") as stream:
        json.dump(item, stream, ensure_ascii=False, indent=2)
    return target


if __name__ == "__main__":
    op, folder, *args = sys.argv[1:]
    folder = Path(folder)
    if op == "show":
        for path in sorted(folder.glob("ep-*.json")):
            print(path.name, path.read_text(encoding="utf8"))
    elif op == "add":
        print(record(folder, json.loads(Path(args[0]).read_text(encoding="utf-8-sig"))))
    else:
        raise SystemExit("Expected add or show")
