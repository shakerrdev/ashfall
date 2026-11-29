#!/usr/bin/env python3
import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from refpak import Pak

TEXT_EXTENSIONS = {".c", ".et", ".conf", ".layout", ".meta", ".gproj", ".ct", ".st", ".styles", ".emat", ".ent"}
META_NAME = re.compile(r'Name\s+"\{([0-9A-Fa-f]{16})\}([^"]+)"')


def extract(data_dir, out_dir, include_worlds):
    paks = [p for p in sorted(Path(data_dir).glob("*.pak")) if include_worlds or not p.name.startswith("worlds")]
    if not paks:
        raise SystemExit(f"no .pak files in {data_dir}")

    root = out_dir.resolve()
    written = 0
    for pak_path in paks:
        pak = Pak(str(pak_path))
        for entry in pak.entries:
            vpath = entry[0].strip("/")
            if Path(vpath).suffix.lower() not in TEXT_EXTENSIONS:
                continue
            dest = (out_dir / vpath).resolve()
            if root not in dest.parents:
                continue
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(pak._payload(entry))
            written += 1
        print(f"{pak_path.name}: done", file=sys.stderr)
    return written


def build_index(out_dir, index_path):
    rows = []
    for meta in out_dir.rglob("*.meta"):
        match = META_NAME.search(meta.read_text(encoding="utf-8", errors="replace"))
        if match:
            rows.append(f"{{{match.group(1).upper()}}}{match.group(2)}")
    rows.sort(key=lambda r: r[18:].lower())
    index_path.write_text("\n".join(rows) + "\n", encoding="utf-8")
    return len(rows)


def main():
    parser = argparse.ArgumentParser(description="Extract vanilla text resources and build a GUID index")
    parser.add_argument("data_dir", help="the game's addons/data folder")
    parser.add_argument("out_dir", nargs="?", default="../ashfall-vanilla/files", help="where to write extracted files; keep it outside the mod folder or Workbench will scan it")
    parser.add_argument("--include-worlds", action="store_true", help="also read the large worlds*.pak archives")
    args = parser.parse_args()

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    count = extract(args.data_dir, out_dir, args.include_worlds)
    index_path = out_dir.parent / "vanilla-index.txt"
    resources = build_index(out_dir, index_path)
    print(f"extracted {count} text files, indexed {resources} resources in {index_path}")


if __name__ == "__main__":
    main()
