import os
import struct
import sys


def _cstr(f):
    b = b""
    while (c := f.read(1)) != b"\0":
        b += c
    return b.decode("latin1")


def read(path):
    f = open(path, "rb")
    entries = []
    props = {}
    while True:
        name = _cstr(f)
        mime, _, _, _, size = struct.unpack("<5I", f.read(20))
        if mime == 0x56657273 and not name:
            while key := _cstr(f):
                props[key] = _cstr(f)
            continue
        if not name:
            break
        entries.append((name, size))
    return f, entries, props


def extract(path, out):
    f, entries, props = read(path)
    prefix = props.get("prefix", "").replace("\\", "/")
    written = []
    for name, size in entries:
        data = f.read(size)
        target = os.path.join(out, prefix, name.replace("\\", "/"))
        os.makedirs(os.path.dirname(target), exist_ok=True)
        with open(target, "wb") as handle:
            handle.write(data)
        written.append(target)
    return written


if __name__ == "__main__":
    if len(sys.argv) > 2:
        for p in extract(sys.argv[1], sys.argv[2]):
            print(p)
    else:
        _, entries, props = read(sys.argv[1])
        print(props)
        for name, size in entries:
            print(size, name)
