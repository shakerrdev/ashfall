#!/usr/bin/env python3
import argparse
import re
import struct
from pathlib import Path

ENTRY = re.compile(rb"([A-Za-z0-9_][A-Za-z0-9_./ ()&+,-]*\.[A-Za-z0-9]{1,10})\x00(.{6})(.{8})", re.S)


def read_index(rdb_path):
    data = Path(rdb_path).read_bytes()
    rows = {}
    for match in ENTRY.finditer(data):
        path = match.group(1).decode("latin1")
        guid = struct.unpack("<Q", match.group(3))[0]
        rows[path] = f"{{{guid:016X}}}{path}"
    return sorted(rows.values(), key=lambda row: row[18:].lower())


def main():
    parser = argparse.ArgumentParser(description="List every resource GUID and path in a resourceDatabase.rdb")
    parser.add_argument("rdb", help="path to resourceDatabase.rdb, e.g. the game's addons/data/resourceDatabase.rdb")
    parser.add_argument("out", nargs="?", default="../ashfall-vanilla/rdb-index.txt", help="output text file")
    args = parser.parse_args()

    rows = read_index(args.rdb)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(rows) + "\n", encoding="utf-8")
    print(f"{len(rows)} resources written to {out}")


if __name__ == "__main__":
    main()
