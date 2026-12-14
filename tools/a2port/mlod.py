import struct


class Lod:
    def __init__(self):
        self.points = []
        self.normals = []
        self.faces = []
        self.selections = {}
        self.properties = {}
        self.resolution = 0.0


def _cstr(b, p):
    e = b.index(b"\0", p)
    return b[p:e].decode("latin1"), e + 1


def read(path):
    b = open(path, "rb").read()
    assert b[:4] == b"MLOD", b[:4]
    _, nlods = struct.unpack_from("<II", b, 4)
    p = 12
    lods = []
    for _ in range(nlods):
        assert b[p:p + 4] == b"P3DM", (p, b[p:p + 4])
        _, _, npts, nnorm, nfaces, _ = struct.unpack_from("<6I", b, p + 4)
        p += 28
        lod = Lod()
        for i in range(npts):
            x, y, z, _ = struct.unpack_from("<3fI", b, p)
            lod.points.append((x, y, z))
            p += 16
        for i in range(nnorm):
            lod.normals.append(struct.unpack_from("<3f", b, p))
            p += 12
        for i in range(nfaces):
            nv = struct.unpack_from("<I", b, p)[0]
            p += 4
            verts = []
            for k in range(4):
                pi, ni, u, v = struct.unpack_from("<IIff", b, p)
                p += 16
                if k < nv:
                    verts.append((pi, ni, u, v))
            p += 4
            tex, p = _cstr(b, p)
            mat, p = _cstr(b, p)
            lod.faces.append((verts, tex, mat))
        assert b[p:p + 4] == b"TAGG", (p, b[p:p + 4])
        p += 4
        while True:
            p += 1
            name, p = _cstr(b, p)
            size = struct.unpack_from("<I", b, p)[0]
            p += 4
            data = b[p:p + size]
            p += size
            if name == "#EndOfFile#":
                break
            if name == "#Property#":
                k = data[:64].split(b"\0")[0].decode("latin1")
                v = data[64:].split(b"\0")[0].decode("latin1")
                lod.properties[k] = v
            elif not name.startswith("#"):
                lod.selections[name] = (data[:npts], data[npts:npts + nfaces])
        lod.resolution = struct.unpack_from("<f", b, p)[0]
        p += 4
        lods.append(lod)
    return lods


if __name__ == "__main__":
    import sys
    for i, l in enumerate(read(sys.argv[1])):
        texs = sorted({f[1] for f in l.faces})
        print(i, "%g" % l.resolution, len(l.points), len(l.faces), len(l.selections), texs[:6])
