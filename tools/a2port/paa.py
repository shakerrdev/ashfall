import struct
import sys

import lzo
from PIL import Image

FORMATS = {0xFF01: 1, 0xFF03: 2, 0xFF05: 3}


def read(path):
    b = open(path, "rb").read()
    kind = struct.unpack_from("<H", b, 0)[0]
    p = 2
    while b[p:p + 4] == b"GGAT":
        size = struct.unpack_from("<I", b, p + 8)[0]
        p += 12 + size
    npal = struct.unpack_from("<H", b, p)[0]
    p += 2 + npal * 3
    w, h = struct.unpack_from("<HH", b, p)
    size = int.from_bytes(b[p + 4:p + 7], "little")
    data = b[p + 7:p + 7 + size]
    compressed = bool(w & 0x8000)
    w &= 0x7FFF
    n = FORMATS[kind]
    expected = w * h // (2 if n == 1 else 1)
    if compressed:
        data = lzo.decompress(data, False, expected)
    return Image.frombytes("RGBA", (w, h), data, "bcn", n)


if __name__ == "__main__":
    for src in sys.argv[1:]:
        img = read(src)
        out = src.rsplit(".", 1)[0] + ".png"
        img.save(out)
        print(out, img.size)
