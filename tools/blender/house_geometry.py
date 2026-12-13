import math
import random

from mathutils import Matrix, Vector

PREVIEW_COLORS = {
    "Concrete": (0.42, 0.41, 0.38, 1),
    "TinGreen": (0.05, 0.13, 0.06, 1),
    "TinGreenInner": (0.04, 0.09, 0.05, 1),
    "TinBlue": (0.32, 0.5, 0.62, 1),
    "TinPatch": (0.75, 0.73, 0.68, 1),
    "RoofPale": (0.5, 0.52, 0.46, 1),
    "WoodDark": (0.16, 0.1, 0.06, 1),
    "WoodGrey": (0.26, 0.23, 0.19, 1),
    "WoodBleached": (0.45, 0.43, 0.39, 1),
    "WoodFloor": (0.13, 0.12, 0.11, 1),
    "WoodYellow": (0.55, 0.45, 0.12, 1),
    "WoodFurniture": (0.3, 0.15, 0.06, 1),
    "Log": (0.24, 0.17, 0.11, 1),
    "Ceiling": (0.08, 0.07, 0.06, 1),
    "DoorWhite": (0.72, 0.7, 0.65, 1),
    "FrameWhite": (0.8, 0.8, 0.76, 1),
    "SteelRust": (0.16, 0.1, 0.07, 1),
    "SteelDark": (0.08, 0.08, 0.08, 1),
    "SteelGrey": (0.4, 0.4, 0.4, 1),
    "Slot": (0.01, 0.01, 0.01, 1),
    "Switch": (0.82, 0.82, 0.8, 1),
    "OSB": (0.55, 0.42, 0.25, 1),
    "Plywood": (0.62, 0.6, 0.55, 1),
    "Blocks": (0.4, 0.39, 0.36, 1),
    "Mortar": (0.28, 0.27, 0.25, 1),
    "TarPaper": (0.1, 0.1, 0.1, 1),
    "Brick": (0.45, 0.16, 0.08, 1),
    "Quilt": (0.55, 0.3, 0.1, 1),
    "Mattress": (0.5, 0.45, 0.35, 1),
    "Pillow": (0.2, 0.3, 0.12, 1),
    "Sack": (0.62, 0.55, 0.42, 1),
    "Poster": (0.7, 0.55, 0.35, 1),
    "Paper": (0.85, 0.83, 0.78, 1),
    "Map": (0.55, 0.62, 0.5, 1),
    "FlagRed": (0.55, 0.03, 0.03, 1),
    "FlagWhite": (0.85, 0.85, 0.82, 1),
    "FlagBlue": (0.05, 0.1, 0.45, 1),
    "Postcard": (0.5, 0.55, 0.6, 1),
    "Bulb": (1.0, 0.98, 0.9, 1),
    "Cable": (0.02, 0.02, 0.02, 1),
    "MailBlue": (0.03, 0.15, 0.55, 1),
    "BagBlue": (0.03, 0.15, 0.5, 1),
    "Keypad": (0.62, 0.62, 0.6, 1),
    "Keys": (0.25, 0.3, 0.35, 1),
    "Screen": (0.4, 0.5, 0.35, 1),
}


def keep(b, face):
    if not hasattr(b, "keep"):
        b.keep = set()
    b.keep.add(face)
    return face


def finish(b, obj, resolve):
    import bmesh
    kept = getattr(b, "keep", set())
    others = [f for f in b.bm.faces if f not in kept]
    if others:
        bmesh.ops.recalc_face_normals(b.bm, faces=others)
    b.bm.normal_update()
    for face in b.bm.faces:
        n = face.normal
        axis = max(range(3), key=lambda i: abs(n[i]))
        for loop in face.loops:
            p = loop.vert.co
            loop[b.uv].uv = (p.y, p.z) if axis == 0 else (p.x, p.z) if axis == 1 else (p.x, p.y)
            loop[b.uv2].uv = (0.5, 0.5)
    mesh = obj.data
    mesh.materials.clear()
    for name in b.slots:
        mesh.materials.append(resolve(name))
    b.bm.to_mesh(mesh)
    b.bm.free()


def rng(*seed):
    return random.Random("/".join(str(s) for s in seed))


class Wall:
    def __init__(self, origin, right, out, length):
        self.o = Vector(origin)
        self.r = Vector(right).normalized()
        self.n = Vector(out).normalized()
        self.up = Vector((0, 0, 1))
        self.length = length

    def p(self, u, v, w=0.0):
        return self.o + self.r * u + self.up * v + self.n * w

    def rot(self):
        n = self.n if self.r.cross(self.n).dot(self.up) > 0 else -self.n
        return Matrix((self.r, n, self.up)).transposed()

    def box(self, b, u0, u1, v0, v1, w0, w1, material, tilt=0.0):
        c = self.p((u0 + u1) / 2, (v0 + v1) / 2, (w0 + w1) / 2)
        m = self.rot()
        if tilt:
            m = m @ Matrix.Rotation(tilt, 3, "Y")
        b.box(tuple(c), (abs(u1 - u0), abs(w1 - w0), abs(v1 - v0)), material, rot=m)


def corrugated(b, wall, u0, u1, v0, v1, w, pitch, amp, material, rows=None, material_at=None, phase=0.0, flip=False, seg=5):
    steps = max(2, int(round((u1 - u0) / pitch * seg)))
    rows = rows or [v0, v1]
    grid = []
    for v in rows:
        line = []
        for i in range(steps + 1):
            u = u0 + (u1 - u0) * i / steps
            off = amp * math.sin(2 * math.pi * (u - u0) / pitch + phase)
            line.append(b.bm.verts.new(wall.p(u, v, w + off)))
        grid.append(line)
    for j in range(len(rows) - 1):
        for i in range(steps):
            uc = u0 + (u1 - u0) * (i + 0.5) / steps
            vc = (rows[j] + rows[j + 1]) / 2
            mat = material_at(uc, vc) if material_at else material
            quad = [grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]]
            keep(b, b.face(list(reversed(quad)) if flip else quad, mat, True))


def flat(b, wall, u0, u1, v0, v1, w, material, flip=False):
    quad = [b.bm.verts.new(wall.p(u, v, w)) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))]
    keep(b, b.face(list(reversed(quad)) if flip else quad, material, False))


def plank_run(b, wall, u0, u1, v0, v1, w, thick, width, material, r, horizontal=True, gap=0.008, jitter=0.004):
    if horizontal:
        v = v0
        while v < v1 - 0.01:
            h = min(width * r.uniform(0.85, 1.1), v1 - v)
            dw = r.uniform(-jitter, jitter)
            wall.box(b, u0 + r.uniform(0, 0.01), u1 - r.uniform(0, 0.01), v, v + h - gap, w + dw, w + dw + thick, material, r.uniform(-0.004, 0.004))
            v += h
    else:
        u = u0
        while u < u1 - 0.01:
            wdt = min(width * r.uniform(0.85, 1.15), u1 - u)
            dw = r.uniform(-jitter, jitter)
            wall.box(b, u, u + wdt - gap, v0, v1 - r.uniform(0, 0.02), w + dw, w + dw + thick, material)
            u += wdt


def slab(b, d):
    sx, sy = d["slab"]
    top = d["floor"]
    r = rng("slab")
    ring_top, ring_bot = [], []
    corners = [(-sx / 2, -sy / 2), (sx / 2, -sy / 2), (sx / 2, sy / 2), (-sx / 2, sy / 2)]
    pts = []
    for (ax, ay), (bx, by) in zip(corners, corners[1:] + corners[:1]):
        n = 6
        for i in range(n):
            t = i / n
            x = ax + (bx - ax) * t
            y = ay + (by - ay) * t
            pts.append((x, y))
    for x, y in pts:
        inset = r.uniform(0.0, 0.03)
        cx, cy = x - math.copysign(inset, x), y - math.copysign(inset, y)
        ring_top.append(b.bm.verts.new((cx - math.copysign(0.03, x), cy - math.copysign(0.03, y), top + r.uniform(-0.006, 0.006))))
        ring_bot.append(b.bm.verts.new((x, y, -0.5)))
    keep(b, b.face(ring_top, "Concrete", False))
    for i in range(len(pts)):
        j = (i + 1) % len(pts)
        keep(b, b.face([ring_bot[i], ring_bot[j], ring_top[j], ring_top[i]], "Concrete", False))


def frame(origin, out, length, f):
    n = Vector(out).normalized()
    r = (-n).cross(Vector((0, 0, 1)))
    return Wall((origin[0], origin[1], f), r, n, length)


def walls(d):
    w, dp = d["width"] / 2, d["depth"] / 2
    f = d["floor"]
    return {
        "front": frame((w, dp), (0, 1, 0), 2 * w, f),
        "right": frame((w, -dp), (1, 0, 0), 2 * dp, f),
        "back": frame((-w, -dp), (0, -1, 0), 2 * w, f),
        "left": frame((-w, dp), (-1, 0, 0), 2 * dp, f),
    }


def inner(d):
    t = d["wall_thick"]
    w, dp = d["width"] / 2 - t, d["depth"] / 2 - t
    f = d["floor"]
    return {
        "front": frame((-w, dp), (0, -1, 0), 2 * w, f),
        "right": frame((w, dp), (-1, 0, 0), 2 * dp, f),
        "back": frame((w, -dp), (0, 1, 0), 2 * w, f),
        "left": frame((-w, -dp), (1, 0, 0), 2 * dp, f),
    }


def wall_x(d, u):
    return d["width"] / 2 - u


def door_span(d):
    return d["door_u"], d["door_u"] + d["door_w"], d["door_h"]


def openings(name, d):
    if name != "front":
        return []
    u0, u1, h = door_span(d)
    return [(u0, u1, 0.0, h)]


def wall_pieces(length, height, holes):
    pieces = []
    cuts = sorted(holes)
    u = 0.0
    for u0, u1, v0, v1 in cuts:
        if u0 > u:
            pieces.append((u, u0, 0.0, height))
        if v0 > 0:
            pieces.append((u0, u1, 0.0, v0))
        if v1 < height:
            pieces.append((u0, u1, v1, height))
        u = u1
    if u < length:
        pieces.append((u, length, 0.0, height))
    return pieces


def ragged(u, v, rect, r_seed):
    u0, u1, v0, v1 = rect
    du = 0.06 * math.sin(v * 23.0 + r_seed) + 0.04 * math.sin(v * 51.0 + 2 * r_seed)
    dv = 0.05 * math.sin(u * 19.0 + r_seed) + 0.03 * math.sin(u * 61.0)
    return u0 + du < u < u1 + du * 0.7 and v0 + dv < v < v1 - dv * 0.8


def hero_shell(b, d):
    H = d["wall_h"]
    pitch, amp = d["rib_pitch"], d["rib_amp"]
    rows = [i * 0.12 for i in range(int(H / 0.12) + 1)]
    if rows[-1] < H:
        rows.append(H)
    patch = d["patch"]
    for name, wall in walls(d).items():
        holes = openings(name, d)
        for u0, u1, v0, v1 in wall_pieces(wall.length, H, holes):
            rws = [v0] + ([v for v in rows if v0 < v < v1] if name == "front" else []) + [v1]

            def mat(u, v, name=name):
                if name == "front" and ragged(u, v, patch, 1.3):
                    return "TinPatch"
                return "TinGreen"

            corrugated(b, wall, u0, u1, v0, v1, 0.0, pitch, amp, "TinGreen", rws, mat)
    t = d["wall_thick"]
    inside = inner(d)
    for name, wall in inside.items():
        holes = []
        if name == "front":
            u0, u1, h = door_span(d)
            L = wall.length
            holes = [(L - (u1 - t), L - (u0 - t), 0.0, h)]
        mat = "TinBlue" if name == "back" else "TinGreenInner"
        for u0, u1, v0, v1 in wall_pieces(wall.length, H, holes):
            corrugated(b, wall, u0, u1, v0, v1, 0.0, pitch * 1.3, amp * 0.8, mat, [v0, v1], phase=0.7)
    corner_boards(b, d, "WoodDark", 0.11, 0.022, H + 0.02)
    door_frame(b, d, "FrameWhite")
    hero_roof(b, d)
    interior_floor(b, d)
    ceiling(b, d)


def corner_boards(b, d, material, width, thick, height):
    w0 = d["rib_amp"]
    for wall in walls(d).values():
        wall.box(b, -thick - w0, width, -0.02, height, w0, w0 + thick, material)
        wall.box(b, wall.length - width, wall.length + thick + w0, -0.02, height, w0, w0 + thick, material)


def door_frame(b, d, material):
    wall = walls(d)["front"]
    u0, u1, h = door_span(d)
    t = d["wall_thick"]
    fw, fd = 0.05, t + 0.04
    wall.box(b, u0 - fw, u0, -0.0, h + fw, -t - 0.01, 0.03, material)
    wall.box(b, u1, u1 + fw, -0.0, h + fw, -t - 0.01, 0.03, material)
    wall.box(b, u0 - fw, u1 + fw, h, h + fw, -t - 0.01, 0.03, material)
    wall.box(b, u0, u1, -0.02, 0.02, -t - 0.01, 0.02, "SteelGrey")


def interior_floor(b, d):
    t = d["wall_thick"]
    w, dp = d["width"] / 2 - t, d["depth"] / 2 - t
    f = d["floor"]
    r = rng("floor", d["name"])
    b.box((0, 0, f + 0.004), (2 * w, 2 * dp, 0.008), "Ceiling")
    x = -w
    while x < w - 0.01:
        pw = min(r.uniform(0.12, 0.17), w - x)
        b.box((x + pw / 2, 0, f + 0.015 + r.uniform(-0.002, 0.002)), (pw - 0.006, 2 * dp, 0.03), "WoodFloor")
        x += pw
    u0, u1, h = door_span(d)
    b.box((wall_x(d, (u0 + u1) / 2), d["depth"] / 2 - t / 2, f + 0.015), (u1 - u0, t, 0.03), "WoodFloor")


def ceiling(b, d):
    t = d["wall_thick"]
    w, dp = d["width"] / 2 - t, d["depth"] / 2 - t
    z = d["floor"] + d["wall_h"] - 0.01
    b.box((0, 0, z), (2 * w, 2 * dp, 0.02), "Ceiling")
    for i in range(5):
        x = -w + (i + 0.5) * 2 * w / 5
        b.box((x, 0, z - 0.06), (0.07, 2 * dp, 0.1), "WoodDark")


def hero_roof(b, d):
    W, D = d["width"] / 2 + d["overhang"], d["depth"] / 2 + d["overhang"]
    z0 = d["floor"] + d["wall_h"]
    slope = d["roof_slope"]

    def zf(y):
        return z0 + 0.06 + slope * (y + D) / (2 * D)

    pitch, amp = 0.1, 0.012
    steps = int(2 * W / pitch * 4)
    rows = [-D, D]
    grid = []
    for y in rows:
        grid.append([b.bm.verts.new((-W + 2 * W * i / steps, y, zf(y) + amp * math.sin(2 * math.pi * (2 * W * i / steps) / pitch))) for i in range(steps + 1)])
    for i in range(steps):
        keep(b, b.face([grid[0][i], grid[0][i + 1], grid[1][i + 1], grid[1][i]], "RoofPale", True))
    under = [b.bm.verts.new(p) for p in ((-W, -D, zf(-D) - 0.015), (W, -D, zf(-D) - 0.015), (W, D, zf(D) - 0.015), (-W, D, zf(D) - 0.015))]
    keep(b, b.face(list(reversed(under)), "RoofPale", False))
    for y in (-D, D):
        b.box((0, y - math.copysign(0.02, y), (zf(y) + z0) / 2 + 0.01), (2 * W, 0.04, zf(y) - z0 + 0.03), "WoodDark")
    for x in (-W, W):
        p0 = Vector((x - math.copysign(0.02, x), -D, z0))
        corners = [(x - 0.02, -D, z0 - 0.0), (x + 0.02, -D, z0), (x + 0.02, D, z0), (x - 0.02, D, z0),
                   (x - 0.02, -D, zf(-D) + 0.005), (x + 0.02, -D, zf(-D) + 0.005), (x + 0.02, D, zf(D) + 0.005), (x - 0.02, D, zf(D) + 0.005)]
        b.hexa(corners, "WoodDark")


def stovepipe(b, d, x, y, material="SteelRust"):
    z0 = d["floor"] + d["wall_h"] + 0.02
    top = z0 + 0.75
    b.lathe((x, y, z0), (0, 0, 1), [(0.11, 0.0), (0.11, 0.05), (0.068, 0.06), (0.065, 0.75 - 0.12)], material, 14, True, False, False)
    b.lathe((x, y, top - 0.12), (0, 0, 1), [(0.069, 0.0), (0.069, 0.06), (0.0, 0.06)], material, 14, True, False, False)
    b.lathe((x, y, top - 0.02), (0, 0, 1), [(0.0, 0.1), (0.17, 0.0), (0.165, -0.012), (0.0, 0.085)], material, 14, False, False, False)
    for a in range(3):
        ang = 2 * math.pi * a / 3
        b.tube((x + 0.06 * math.cos(ang), y + 0.06 * math.sin(ang), top - 0.07), (x + 0.12 * math.cos(ang), y + 0.12 * math.sin(ang), top - 0.005), 0.006, material, 5)


def switch_box(b, d, u, v):
    wall = walls(d)["front"]
    wall.box(b, u - 0.06, u + 0.06, v - 0.08, v + 0.08, 0.008, 0.05, "Switch")
    wall.box(b, u - 0.025, u + 0.025, v - 0.03, v + 0.01, 0.05, 0.058, "SteelGrey")
    b.tube(tuple(wall.p(u, v - 0.08, 0.03)), tuple(wall.p(u, v - 0.5, 0.03)), 0.007, "Cable", 5)


def bed(b, x, y, z, length, width, yaw, r):
    m = Matrix.Rotation(yaw, 3, "Z")

    def P(lx, ly, lz):
        return Vector((x, y, z)) + m @ Vector((lx, ly, lz))

    def box(c, s, mat):
        b.box(tuple(P(*c)), s, mat, rot=m)

    hw, hl = width / 2, length / 2
    for lx in (-hw + 0.03, hw - 0.03):
        for ly in (-hl + 0.03, hl - 0.03):
            box((lx, ly, 0.2), (0.05, 0.05, 0.4), "WoodFurniture")
    for lx in (-hw + 0.02, hw - 0.02):
        box((lx, 0, 0.3), (0.035, length, 0.12), "WoodFurniture")
    box((0, -hl + 0.02, 0.48), (width, 0.035, 0.5), "WoodFurniture")
    box((0, hl - 0.02, 0.34), (width, 0.035, 0.22), "WoodFurniture")
    box((0, 0, 0.37), (width - 0.06, length - 0.06, 0.03), "WoodFurniture")
    box((0, 0.02, 0.45), (width - 0.05, length - 0.1, 0.13), "Mattress")
    q = [P(lx, ly, 0.522) for lx, ly in ((-hw - 0.02, -hl + 0.42), (hw + 0.02, -hl + 0.42), (hw + 0.02, hl - 0.06), (-hw - 0.02, hl - 0.06))]
    qv = [b.bm.verts.new(p) for p in q]
    keep(b, b.face(qv, "Quilt", False))
    for i in range(4):
        j = (i + 1) % 4
        lower = [b.bm.verts.new(qv[k].co + Vector((0, 0, -0.2))) for k in (i, j)]
        keep(b, b.face([lower[0], lower[1], qv[j], qv[i]], "Quilt", False))
    pillow = (0, -hl + 0.22, 0.56)
    b.lathe(tuple(P(*pillow) - m @ Vector((width * 0.32, 0, 0))), tuple(m @ Vector((1, 0, 0))), [(0.0, 0.0), (0.06, 0.02), (0.09, 0.1), (0.09, width * 0.64 - 0.1), (0.06, width * 0.64 - 0.02), (0.0, width * 0.64)], "Pillow", 10)


def nightstand(b, x, y, z, yaw):
    m = Matrix.Rotation(yaw, 3, "Z")
    c = Vector((x, y, z))
    b.box(tuple(c + Vector((0, 0, 0.3))), (0.45, 0.38, 0.56), "WoodFurniture", rot=m)
    b.box(tuple(c + m @ Vector((0, 0.192, 0.44))), (0.4, 0.01, 0.14), "WoodDark", rot=m)
    b.box(tuple(c + m @ Vector((0, 0.192, 0.22))), (0.4, 0.01, 0.26), "WoodDark", rot=m)
    b.box(tuple(c + m @ Vector((0, 0.2, 0.44))), (0.08, 0.015, 0.02), "SteelGrey", rot=m)
    b.box(tuple(c + Vector((0, 0, 0.595))), (0.48, 0.4, 0.025), "WoodFurniture", rot=m)


def chair(b, x, y, z, yaw):
    m = Matrix.Rotation(yaw, 3, "Z")
    c = Vector((x, y, z))
    for lx in (-0.18, 0.18):
        for ly in (-0.18, 0.18):
            h = 0.92 if ly < 0 else 0.45
            b.box(tuple(c + m @ Vector((lx, ly, h / 2))), (0.035, 0.035, h), "WoodFurniture", rot=m)
    b.box(tuple(c + Vector((0, 0, 0.46))), (0.42, 0.42, 0.03), "WoodFurniture", rot=m)
    for z in (0.65, 0.85):
        b.box(tuple(c + m @ Vector((0, -0.18, z))), (0.36, 0.02, 0.07), "WoodFurniture", rot=m)
    b.box(tuple(c + m @ Vector((0, 0.18, 0.15))), (0.36, 0.02, 0.025), "WoodFurniture", rot=m)


def bulb(b, x, y, top, drop):
    b.box((x, y, top - 0.01), (0.07, 0.07, 0.02), "SteelGrey")
    b.tube((x, y, top - 0.01), (x, y, top - drop + 0.06), 0.004, "Cable", 5)
    b.lathe((x, y, top - drop + 0.06), (0, 0, -1), [(0.013, 0.0), (0.013, 0.03)], "SteelGrey", 10)
    b.lathe((x, y, top - drop + 0.03), (0, 0, -1), [(0.012, 0.0), (0.03, 0.03), (0.032, 0.05), (0.02, 0.075), (0.0, 0.08)], "Bulb", 12)


def pallet(b, x, y, z, yaw, r):
    m = Matrix.Rotation(yaw, 3, "Z")
    c = Vector((x, y, z))
    for ly in (-0.5, 0.0, 0.5):
        for lx in (-0.55, 0.0, 0.55):
            b.box(tuple(c + m @ Vector((lx, ly, 0.05))), (0.1, 0.14, 0.1), "WoodGrey", rot=m)
    for lx in (-0.55, 0.0, 0.55):
        b.box(tuple(c + m @ Vector((lx, 0, 0.115))), (0.1, 1.2, 0.022), "WoodGrey", rot=m)
    for i in range(7):
        ly = -0.54 + i * 0.18
        b.box(tuple(c + m @ Vector((0, ly, 0.137))), (1.2, 0.1, 0.022), "WoodGrey", rot=m)


def sack(b, x, y, z, yaw, length=0.62, width=0.4, height=0.14, material="Sack"):
    m = Matrix.Rotation(yaw, 3, "Z")
    c = Vector((x, y, z + height / 2))
    prof = [(0.0, 0.0), (height * 0.35, 0.01), (height * 0.5, 0.06), (height * 0.5, length - 0.06), (height * 0.35, length - 0.01), (0.0, length)]
    start = c + m @ Vector((0, -length / 2, 0))
    verts_before = len(b.bm.verts)
    b.lathe(tuple(start), tuple(m @ Vector((0, 1, 0))), prof, material, 10)
    sx = width / height
    for v in list(b.bm.verts)[verts_before:]:
        local = m.transposed() @ (v.co - c)
        local.x *= sx
        v.co = c + m @ local


def osb_board(b, wall, u, lean, material="OSB"):
    w, h, t = 1.22, 2.44, 0.018
    m = wall.rot() @ Matrix.Rotation(-lean, 3, "X")
    base = wall.p(u + w / 2, 0, 0.05 + h * math.sin(lean) + 0.03)
    c = base + m @ Vector((0, t / 2, h / 2))
    b.box(tuple(c), (w, t, h), material, rot=m)


def hero_details(b, d):
    f = d["floor"]
    H = d["wall_h"]
    switch_box(b, d, d["switch"][0], d["switch"][1])
    stovepipe(b, d, d["width"] / 2 - 0.55, -d["depth"] / 2 + 0.45)
    osb_board(b, walls(d)["right"], 0.7, math.radians(5))
    r = rng("hero_out")
    pallet(b, d["width"] / 2 + 0.85, d["depth"] / 2 + 0.6, 0.0, math.radians(4), r)
    for i, (sx, sy, sz, yaw) in enumerate([(-0.25, -0.3, 0.15, 3), (0.25, -0.3, 0.15, -2), (-0.25, 0.3, 0.15, 1), (0.25, 0.3, 0.15, 5), (0.0, 0.0, 0.29, 88), (0.05, 0.05, 0.43, 92)]):
        bx = d["width"] / 2 + 0.85
        by = d["depth"] / 2 + 0.6
        m = Matrix.Rotation(math.radians(4), 3, "Z")
        p = Vector((bx, by, 0)) + m @ Vector((sx, sy, 0))
        sack(b, p.x, p.y, sz, math.radians(90 + yaw))
    for i in range(3):
        u = 0.2 + i * 0.06
        wall = walls(d)["right"]
        wall.box(b, 2.2 + i * 0.13, 2.32 + i * 0.13, 0.0 - f, 1.9 - i * 0.2, 0.04 + i * 0.03, 0.065 + i * 0.03, "WoodGrey", math.radians(-8 + i * 4))
    t = d["wall_thick"]
    wi, di = d["width"] / 2 - t, d["depth"] / 2 - t
    floor = f + 0.03
    bed(b, wi - 0.47, -di + 1.05, floor, 2.0, 0.88, 0.0, r)
    bed(b, -wi + 1.05, -di + 0.47, floor, 2.0, 0.88, math.radians(-90), r)
    nightstand(b, wi - 1.2, -di + 0.22, floor, 0.0)
    chair(b, -wi + 0.45, di - 0.5, floor, math.radians(160))
    bulb(b, 0.0, -0.1, f + H - 0.02, 0.45)
    poster = inner(d)["left"]
    poster.box(b, 1.15, 1.75, 1.0, 1.85, 0.012, 0.016, "Poster")


def blocks(b, wall, u0, u1, v0, v1, w, r, bw=0.39, bh=0.19, gap=0.012):
    wall.box(b, u0, u1, v0, v1, w - 0.03, w - 0.004, "Mortar")
    row = 0
    v = v0
    while v < v1 - 0.02:
        h = min(bh, v1 - v)
        u = u0 - (bw / 2 if row % 2 else 0)
        while u < u1 - 0.02:
            a, c = max(u, u0), min(u + bw, u1)
            if c - a > 0.04:
                dw = r.uniform(-0.004, 0.004)
                wall.box(b, a + gap / 2, c - gap / 2, v + gap / 2, v + h - gap / 2, w - 0.006, w + 0.012 + dw, "Blocks")
            u += bw
        v += h
        row += 1


def bandit_shell(b, d):
    H = d["wall_h"]
    band = d["band_h"]
    r = rng("bandit_shell")
    W = d["width"]
    u0, u1, dh = door_span(d)
    ws = walls(d)
    front = ws["front"]
    blocks(b, front, 0.0, u0, 0.0, H - band, 0.0, r)
    plywood_grid(b, front, u1, W, 0.0, H - band, 0.0, 2, 2, r)
    if dh < H - band:
        front.box(b, u0, u1, dh, H - band, -0.004, 0.012, "WoodBleached")
    blocks(b, ws["right"], 0.0, ws["right"].length, 0.0, H - band, 0.0, r)
    blocks(b, ws["back"], 0.0, ws["back"].length, 0.0, H - band, 0.0, r)
    plywood_grid(b, ws["left"], 0.0, ws["left"].length, 0.0, H - band, 0.0, 2, 2, r)
    for name, wall in ws.items():
        plank_run(b, wall, 0.0, wall.length, H - band, H, 0.0, 0.03, band / 2, "WoodBleached", rng("band", name), True, 0.01, 0.006)
    t = d["wall_thick"]
    inside = inner(d)
    for name, wall in inside.items():
        holes = []
        if name == "front":
            L = wall.length
            holes = [(L - (u1 - t), L - (u0 - t), 0.0, dh)]
        for a, c, v0, v1 in wall_pieces(wall.length, H, holes):
            if name == "back":
                corrugated(b, wall, a, c, v0, v1, 0.0, d["rib_pitch"] * 1.3, d["rib_amp"] * 0.8, "TinBlue", [v0, v1], phase=0.3)
            elif name == "left":
                plank_run(b, wall, a, c, v0, v1, 0.0, 0.02, 0.16, "WoodYellow", rng("yellow", a, v0), True, 0.006, 0.003)
            elif name == "right":
                plank_run(b, wall, a, c, v0, v1, 0.0, 0.02, 0.18, "WoodGrey", rng("leftin", a, v0), True, 0.006, 0.003)
            else:
                flat(b, wall, a, c, v0, v1, 0.0, "Plywood")
    for wall in ws.values():
        for u in (0.0, wall.length):
            pass
    for x in (-W / 2, W / 2):
        for y in (-d["depth"] / 2, d["depth"] / 2):
            log(b, x, y, -0.1, d["floor"] + H + 0.12, 0.085, rng("log", x, y))
    door_frame(b, d, "WoodGrey")
    bandit_roof(b, d)
    interior_floor(b, d)
    ceiling(b, d)


def plywood_grid(b, wall, u0, u1, v0, v1, w, nu, nv, r):
    du, dv = (u1 - u0) / nu, (v1 - v0) / nv
    wall.box(b, u0, u1, v0, v1, w - 0.03, w - 0.004, "WoodGrey")
    for i in range(nu):
        for j in range(nv):
            a, c = u0 + i * du + 0.005, u0 + (i + 1) * du - 0.005
            e, f = v0 + j * dv + 0.005, v0 + (j + 1) * dv - 0.005
            wall.box(b, a, c, e, f, w + r.uniform(-0.003, 0.003), w + 0.02, "Plywood", r.uniform(-0.004, 0.004))
    for i in range(nu + 1):
        u = u0 + i * du
        wall.box(b, max(u0, u - 0.035), min(u1, u + 0.035), v0, v1, w + 0.02, w + 0.045, "WoodGrey")


def log(b, x, y, z0, z1, radius, r):
    n = 8
    prof = []
    for i in range(n + 1):
        t = i / n
        prof.append((radius * (1.05 - 0.15 * t) * r.uniform(0.94, 1.04), (z1 - z0) * t))
    prof = [(0.0, 0.0)] + prof + [(0.0, z1 - z0)]
    lean = Vector((r.uniform(-0.015, 0.015), r.uniform(-0.015, 0.015), 1)).normalized()
    b.lathe((x, y, z0), tuple(lean), prof, "Log", 10)


def bandit_roof(b, d):
    oh = d["overhang"]
    W0, W1 = -d["width"] / 2 - oh, d["width"] / 2 + oh
    D0, D1 = -d["depth"] / 2 - oh * 0.6, d["depth"] / 2 + oh
    z0 = d["floor"] + d["wall_h"]
    slope = d["roof_slope"]
    th = 0.12

    def zf(y):
        return z0 + th + slope * (y - D0) / (D1 - D0)

    r = rng("bandit_roof")
    top = [b.bm.verts.new((x, y, zf(y))) for x, y in ((W0, D0), (W1, D0), (W1, D1), (W0, D1))]
    keep(b, b.face(top, "TarPaper", False))
    under = [b.bm.verts.new((x, y, zf(y) - th)) for x, y in ((W0, D0), (W1, D0), (W1, D1), (W0, D1))]
    keep(b, b.face(list(reversed(under)), "WoodGrey", False))
    for i in range(4):
        j = (i + 1) % 4
        keep(b, b.face([under[i], under[j], top[j], top[i]], "WoodGrey", False))
    x = W0
    while x < W1 - 0.05:
        pw = r.uniform(0.18, 0.26)
        dl = r.uniform(0.0, 0.08)
        b.box((x + pw / 2, D1 + 0.012 - dl / 2, zf(D1) - th / 2 + 0.01), (pw - 0.01, 0.025 + dl * 0, th + 0.03), "WoodBleached")
        x += pw
    for side in (W0, W1):
        b.box((side + math.copysign(0.012, side), (D0 + D1) / 2, (zf(D0) + zf(D1)) / 2 - th / 2 + 0.01), (0.025, D1 - D0, th + 0.03 + (zf(D1) - zf(D0)) * 0), "WoodBleached")
    for i in range(13):
        bx = W0 + 0.2 + i * (W1 - W0 - 0.4) / 12 + r.uniform(-0.06, 0.06)
        by = D1 - 0.12 + r.uniform(-0.04, 0.04)
        yaw = r.uniform(-0.6, 0.6)
        half = r.random() < 0.5
        size = (0.125 if half else 0.25, 0.12, 0.065)
        m = Matrix.Rotation(yaw, 3, "Z") @ Matrix.Rotation(r.uniform(-0.15, 0.15), 3, "X")
        b.box((bx, by, zf(by) + 0.035), size, "Brick", rot=m)
    for i in range(4):
        bx = W0 + 0.6 + i * 1.3 + r.uniform(-0.2, 0.2)
        by = D0 + 0.4 + r.uniform(0, 0.6)
        b.box((bx, by, zf(by) + 0.035), (0.25, 0.12, 0.065), "Brick", rot=Matrix.Rotation(r.uniform(0, 3), 3, "Z"))
    for y in (D0 + 0.3, (D0 + D1) / 2, D1 - 0.35):
        b.box((0, y, zf(y) + 0.012), (W1 - W0 - 0.1, 0.04, 0.02), "WoodGrey")


def garbage_bag(b, x, y, z, size, r, material="BagBlue"):
    start = len(b.bm.verts)
    b.lathe((x, y, z), (0, 0, 1), [(0.0, 0.0), (size * 0.75, 0.02), (size, size * 0.45), (size * 0.85, size * 0.95), (size * 0.35, size * 1.2), (size * 0.08, size * 1.32), (0.0, size * 1.38)], material, 12)
    for v in list(b.bm.verts)[start:]:
        k = 1 + 0.12 * math.sin(v.co.x * 31 + v.co.y * 17) + 0.08 * math.sin(v.co.z * 41)
        v.co.x = x + (v.co.x - x) * k
        v.co.y = y + (v.co.y - y) * k


def cage(b, x, y, z, sx, sy, sz, yaw):
    m = Matrix.Rotation(yaw, 3, "Z")
    c = Vector((x, y, z))

    def P(lx, ly, lz):
        return tuple(c + m @ Vector((lx, ly, lz)))

    hx, hy = sx / 2, sy / 2
    edges = []
    for lz in (0.0, sz):
        edges += [((-hx, -hy, lz), (hx, -hy, lz)), ((hx, -hy, lz), (hx, hy, lz)), ((hx, hy, lz), (-hx, hy, lz)), ((-hx, hy, lz), (-hx, -hy, lz))]
    for lx in (-hx, hx):
        for ly in (-hy, hy):
            edges.append(((lx, ly, 0.0), (lx, ly, sz)))
    for a, e in edges:
        b.tube(P(*a), P(*e), 0.012, "SteelGrey", 5)
    n = int(sx / 0.08)
    for i in range(1, n):
        lx = -hx + i * sx / n
        for ly in (-hy, hy):
            b.tube(P(lx, ly, 0.0), P(lx, ly, sz), 0.004, "SteelGrey", 4)
    n = int(sy / 0.08)
    for i in range(1, n):
        ly = -hy + i * sy / n
        for lx in (-hx, hx):
            b.tube(P(lx, ly, 0.0), P(lx, ly, sz), 0.004, "SteelGrey", 4)
    for k in range(1, 4):
        lz = sz * k / 4
        for a, e in [((-hx, -hy, lz), (hx, -hy, lz)), ((hx, -hy, lz), (hx, hy, lz)), ((hx, hy, lz), (-hx, hy, lz)), ((-hx, hy, lz), (-hx, -hy, lz))]:
            b.tube(P(*a), P(*e), 0.004, "SteelGrey", 4)
    b.box(P(0, 0, 0.01), (sx - 0.02, sy - 0.02, 0.01), "SteelGrey", rot=m)


def chest(b, x, y, z, yaw):
    m = Matrix.Rotation(yaw, 3, "Z")
    c = Vector((x, y, z))
    b.box(tuple(c + Vector((0, 0, 0.21))), (0.85, 0.48, 0.42), "WoodFurniture", rot=m)
    b.box(tuple(c + Vector((0, 0, 0.46))), (0.87, 0.5, 0.08), "WoodFurniture", rot=m)
    for lx in (-0.3, 0.3):
        b.box(tuple(c + m @ Vector((lx, 0, 0.25))), (0.04, 0.51, 0.5), "SteelDark", rot=m)
    b.box(tuple(c + m @ Vector((0, 0.252, 0.37))), (0.07, 0.01, 0.09), "SteelDark", rot=m)


def desk(b, x, y, z, yaw, r):
    m = Matrix.Rotation(yaw, 3, "Z")
    c = Vector((x, y, z))
    for lx in (-0.42, 0.42):
        for ly in (-0.24, 0.24):
            b.box(tuple(c + m @ Vector((lx, ly, 0.36))), (0.045, 0.045, 0.72), "WoodFurniture", rot=m)
    b.box(tuple(c + Vector((0, 0, 0.74))), (0.95, 0.58, 0.035), "WoodFurniture", rot=m)
    b.box(tuple(c + m @ Vector((0, 0.0, 0.762))), (0.55, 0.4, 0.004), "Map", rot=m @ Matrix.Rotation(0.15, 3, "Z"))
    for i in range(5):
        b.box(tuple(c + m @ Vector((r.uniform(-0.35, 0.35), r.uniform(-0.2, 0.2), 0.764 + i * 0.002))), (0.21, 0.297, 0.002), "Paper", rot=m @ Matrix.Rotation(r.uniform(-0.5, 0.5), 3, "Z"))


def flag(b, wall, u0, v0, w, h):
    bands = [("FlagBlue", 0.18), ("FlagWhite", 0.1), ("FlagRed", 0.72)]
    steps = 12
    rows = [0.0]
    for _, frac in bands:
        rows.append(rows[-1] + frac * h)
    grid = []
    for v in rows:
        grid.append([b.bm.verts.new(wall.p(u0 + w * i / steps, v0 + v, 0.012 + 0.012 * math.sin(i * 1.4) + 0.004 * math.sin(v * 9))) for i in range(steps + 1)])
    for j, (mat, _) in enumerate(bands):
        for i in range(steps):
            keep(b, b.face([grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]], mat, True))
    for k in range(2):
        u = u0 + w * (0.05 + 0.9 * k)
        wall.box(b, u - 0.01, u + 0.01, v0 + h - 0.02, v0 + h + 0.02, 0.0, 0.03, "SteelGrey")


def postcards(b, wall, u0, u1, v0, v1, r):
    for i in range(14):
        u = r.uniform(u0, u1 - 0.15)
        v = r.uniform(v0, v1 - 0.1)
        pw, ph = (0.15, 0.1) if r.random() < 0.6 else (0.1, 0.15)
        wall.box(b, u, u + pw, v, v + ph, 0.002 + i * 0.0006, 0.004 + i * 0.0006, "Postcard", r.uniform(-0.12, 0.12))


def bandit_details(b, d):
    f = d["floor"]
    H = d["wall_h"]
    r = rng("bandit_out")
    stovepipe(b, dict(d, wall_h=H + 0.12), d["width"] / 2 - 0.55, -d["depth"] / 2 + 0.35)
    for i, (dx, dy, s) in enumerate([(0.0, 0.0, 0.32), (-0.4, 0.15, 0.28), (-0.15, 0.45, 0.25), (-0.2, 0.15, 0.22)]):
        garbage_bag(b, d["width"] / 2 + 0.55 + dx, d["depth"] / 2 - 0.2 - dy, 0.0 if i < 3 else 0.34, s, r, "BagBlue" if i != 1 else "SteelDark")
    cage(b, -d["width"] / 2 - 0.45, 0.35, 0.0, 0.7, 0.6, 0.55, math.radians(3))
    cage(b, -d["width"] / 2 - 0.45, 0.33, 0.56, 0.7, 0.6, 0.55, math.radians(-4))
    t = d["wall_thick"]
    wi, di = d["width"] / 2 - t, d["depth"] / 2 - t
    floor = f + 0.03
    bed(b, wi - 0.47, -di + 1.05, floor, 2.0, 0.88, 0.0, r)
    bed(b, -wi + 1.25, -di + 0.47, floor, 2.0, 0.88, math.radians(-90), r)
    chest(b, wi - 0.47, di - 0.45, floor, math.radians(180))
    desk(b, -wi + 0.33, di - 0.95, floor, math.radians(-90), r)
    bulb(b, 0.0, -0.1, f + H - 0.02, 0.5)
    back = inner(d)["back"]
    flag(b, back, 0.6, 1.25, 1.3, 0.85)
    side = inner(d)["left"]
    postcards(b, side, 1.3, 2.5, 1.3, 1.9, r)


def hedgehog(b, d=None, material="SteelRust"):
    L, fw, th = 1.85, 0.12, 0.012
    tilt = Vector((1, 1, 1)).normalized().rotation_difference(Vector((0, 0, 1))).to_matrix()
    for a in (Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))):
        p = Vector((0, 1, 0)) if abs(a.y) < 0.5 else Vector((0, 0, 1))
        p = (p - a * p.dot(a)).normalized()
        q = a.cross(p)
        for f1, f2 in ((p, q), (q, p)):
            m = tilt @ Matrix((f1, f2, a)).transposed()
            b.box(tuple(tilt @ (f1 * fw / 2 - f2 * th / 2)), (fw, th, L), material, rot=m)


def hedgehog_grounded(b, d=None):
    start = len(b.bm.verts)
    hedgehog(b)
    zmin = min(v.co.z for v in list(b.bm.verts)[start:])
    for v in list(b.bm.verts)[start:]:
        v.co.z -= zmin + 0.03


def door_leaf(b, d, material="DoorWhite"):
    w, h = d["door_w"] - 0.02, d["door_h"] - 0.02
    t = 0.045
    b.box((w / 2, 0, h / 2 + 0.01), (w, t, h), material)
    sw, sh = 0.3, 0.07
    sz = 1.55
    b.box((w / 2, t / 2 + 0.002, sz), (sw + 0.06, 0.006, sh + 0.06), "SteelDark")
    b.box((w / 2, t / 2 + 0.006, sz), (sw, 0.004, sh), "Slot")
    b.box((w / 2, -t / 2 - 0.002, sz), (sw + 0.06, 0.006, sh + 0.06), "SteelDark")
    b.box((w / 2, -t / 2 - 0.006, sz), (sw, 0.004, sh), "Slot")
    for z in (0.25, h - 0.25):
        b.lathe((0.0, 0.0, z - 0.07), (0, 0, 1), [(0.0, 0.0), (0.018, 0.0), (0.018, 0.14), (0.0, 0.14)], "SteelGrey", 8)
    hx = w - 0.09
    for sgn in (1, -1):
        b.box((hx, sgn * (t / 2 + 0.004), 1.05), (0.05, 0.008, 0.14), "SteelGrey")
        b.tube((hx, sgn * (t / 2 + 0.008), 1.08), (hx, sgn * (t / 2 + 0.05), 1.08), 0.009, "SteelGrey", 6)
        b.tube((hx, sgn * (t / 2 + 0.05), 1.08), (hx - 0.12, sgn * (t / 2 + 0.05), 1.08), 0.009, "SteelGrey", 6)
    for z in (0.3, h / 2, h - 0.3):
        b.box((w / 2, -t / 2 - 0.006, z), (w - 0.1, 0.012, 0.06), material)


def fence(b, d, r):
    x0, x1, y0, y1 = d["yard"]
    gx0, gx1 = d["gate"]
    posts = []
    sides = [((x0, y1), (gx0, y1)), ((gx1, y1), (x1, y1)), ((x1, y1), (x1, y0)), ((x1, y0), (x0, y0)), ((x0, y0), (x0, y1))]
    for (ax, ay), (bx, by) in sides:
        a, c = Vector((ax, ay, 0)), Vector((bx, by, 0))
        L = (c - a).length
        n = max(1, int(math.ceil(L / 2.1)))
        dirv = (c - a).normalized()
        out = Vector((dirv.y, -dirv.x, 0))
        if (a + c).dot(out) < 0:
            out = -out
        wall = Wall(a, dirv, out, L)
        for i in range(n + 1):
            u = L * i / n
            wall.box(b, u - 0.055, u + 0.055, -0.3, 1.32 + r.uniform(-0.05, 0.05), -0.12, -0.01, "WoodGrey", r.uniform(-0.02, 0.02))
        for v in (0.32 + r.uniform(-0.03, 0.03), 0.98 + r.uniform(-0.03, 0.03)):
            wall.box(b, 0.0, L, v, v + 0.07, -0.01, 0.03, "WoodGrey", r.uniform(-0.01, 0.01))
        u = 0.03
        while u < L - 0.06:
            pw = r.uniform(0.13, 0.22)
            if r.random() < 0.07:
                u += pw + r.uniform(0.0, 0.1)
                continue
            top = r.uniform(1.05, 1.3)
            pw = min(pw, L - u - 0.02)
            wall.box(b, u, u + pw - 0.01, r.uniform(0.02, 0.1), top, 0.03, 0.052, "WoodGrey" if r.random() < 0.7 else "WoodBleached", r.uniform(-0.03, 0.03))
            jag = top + r.uniform(0.0, 0.06)
            u += pw + r.uniform(0.0, 0.05)


def gate_leaf(b, d, rounded):
    gx0, gx1 = d["gate"]
    w = gx1 - gx0 - 0.04
    r = rng("gate", d["name"])
    u = 0.0
    n = 7
    pw = w / n
    for i in range(n):
        x = u + pw / 2
        if rounded:
            k = (x - w / 2) / (w / 2)
            top = 1.05 + 0.25 * math.sqrt(max(0.0, 1 - k * k))
        else:
            top = 1.25 + r.uniform(-0.03, 0.03)
        b.box((x, 0.0, (0.06 + top) / 2), (pw - 0.012, 0.025, top - 0.06), "WoodBleached" if rounded else "WoodGrey")
        u += pw
    for z in (0.25, 0.95):
        b.box((w / 2, -0.03, z), (w - 0.04, 0.035, 0.09), "WoodGrey")
    ang = math.atan2(0.7, w - 0.1)
    length = math.hypot(0.7, w - 0.1)
    b.box((w / 2, -0.03, 0.6), (length, 0.03, 0.08), "WoodGrey", rot=Matrix.Rotation(-ang, 3, "Y"))
    for z in (0.25, 0.95):
        b.box((0.06, -0.05, z), (0.16, 0.01, 0.04), "SteelDark")


def keypad(b, d):
    gx0 = d["gate"][0]
    y1 = d["yard"][3]
    x = gx0 - 0.02
    base = Vector((x, y1 + 0.02, 1.05))
    b.box(tuple(base + Vector((0, 0.03, 0))), (0.15, 0.05, 0.22), "Keypad")
    b.box(tuple(base + Vector((0, 0.056, 0.065))), (0.1, 0.004, 0.04), "Screen")
    for row in range(4):
        for col in range(3):
            b.box(tuple(base + Vector((-0.035 + col * 0.035, 0.057, 0.02 - row * 0.03))), (0.025, 0.006, 0.02), "Keys")


def mailbox(b, x, y, yaw):
    c = Vector((x, y, 0))
    b.box(tuple(c + Vector((0, -0.05, 0.5))), (0.07, 0.07, 1.0), "WoodGrey")
    body = c + Vector((0, 0, 1.12))
    b.box(tuple(body), (0.42, 0.3, 0.44), "MailBlue")
    arc = [(body.y + 0.15 * math.cos(math.pi * i / 8), body.z + 0.22 + 0.12 * math.sin(math.pi * i / 8)) for i in range(9)]
    b.prism(arc, body.x - 0.21, body.x + 0.21, "MailBlue", True)
    b.box(tuple(body + Vector((0, 0.152, 0.16))), (0.22, 0.01, 0.035), "SteelDark")
    b.box(tuple(body + Vector((0, 0.153, -0.02))), (0.26, 0.004, 0.06), "FlagWhite")


def yard(b, d, rounded):
    r = rng("yard", d["name"])
    fence(b, d, r)
    keypad(b, d)
    gx1 = d["gate"][1]
    mailbox(b, gx1 + 0.75, d["yard"][3] - 0.25, 0.0)


def house(b, d):
    import house_cottage
    if d["style"] == "hero":
        hero_shell(b, d)
        hero_details(b, d)
    elif d["style"] == "bandit":
        bandit_shell(b, d)
        bandit_details(b, d)
    elif d["style"] == "cottage":
        house_cottage.cottage(b, d)
    elif d["style"] == "aframe":
        house_cottage.aframe(b, d)
    yard(b, d, d.get("gate_rounded", d["style"] == "bandit"))


def hedgehog_ring(d):
    if "hedgehogs" in d:
        return d["hedgehogs"]
    x0, x1, y0, y1 = d["yard"]
    gx0, gx1 = d["gate"]
    r = rng("ring", d["name"])
    out = []
    m = 1.0
    for x in [x0 - m + i * (x1 - x0 + 2 * m) / 5 for i in range(6)]:
        out.append([round(x, 2), round(y0 - m, 2), r.randrange(0, 90)])
        if not (gx0 - 1.6 < x < gx1 + 1.6):
            out.append([round(x, 2), round(y1 + m, 2), r.randrange(0, 90)])
    for y in [y0 + i * (y1 - y0) / 4 for i in range(1, 4)]:
        out.append([round(x0 - m, 2), round(y, 2), r.randrange(0, 90)])
        out.append([round(x1 + m, 2), round(y, 2), r.randrange(0, 90)])
    return out


def gate_rounded(d):
    return d.get("gate_rounded", d["style"] == "bandit")


def foundation(b, d):
    slab(b, d)


def gate_for(d):
    return lambda b, dd: gate_leaf(b, dd, gate_rounded(dd))


def foundation_colliders(d):
    sx, sy = d["slab"]
    f = d["floor"]
    return [("UBX_Slab", lambda b: b.box((0, 0, (f - 0.5) / 2), (sx, sy, f + 0.5), "x"))]


def hedgehog_colliders():
    out = []
    probe = Builder_like()
    hedgehog_grounded(probe)
    beams = probe.beams
    for i, corners in enumerate(beams):
        out.append((f"UCX_Beam{i}", lambda b, corners=corners: b.hexa(corners, "x")))
    return out


class Builder_like:
    def __init__(self):
        import bmesh
        self.bm = bmesh.new()
        self.beams = []
        self.parts = []

    def box(self, center, size, material, rot=None):
        c = Vector(center)
        m = rot if rot is not None else Matrix.Identity(3)
        sx, sy, sz = size[0] / 2, size[1] / 2, size[2] / 2
        pts = []
        for z in (-sz, sz):
            for x, y in ((-sx, -sy), (sx, -sy), (sx, sy), (-sx, sy)):
                pts.append(c + m @ Vector((x, y, z)))
        self.parts.append(pts)
        if len(self.parts) % 2 == 0:
            a, b = self.parts[-2], self.parts[-1]
            allp = a + b
            axis = (m @ Vector((0, 0, 1))).normalized()
            mid = sum(allp, Vector()) / len(allp)
            u = (m @ Vector((1, 0, 0))).normalized()
            v = axis.cross(u)
            lo = [min((p - mid).dot(k) for p in allp) for k in (u, v, axis)]
            hi = [max((p - mid).dot(k) for p in allp) for k in (u, v, axis)]
            corners = []
            for z in (lo[2], hi[2]):
                for x, y in ((lo[0], lo[1]), (hi[0], lo[1]), (hi[0], hi[1]), (lo[0], hi[1])):
                    corners.append(tuple(mid + u * x + v * y + axis * z))
            self.beams.append(corners)
        for p in pts:
            self.bm.verts.new(p)


def door_colliders(d):
    w, h = d["door_w"] - 0.02, d["door_h"] - 0.02
    return [("UBX_Leaf", lambda b: b.box((w / 2, 0, h / 2 + 0.01), (w, 0.05, h), "x"))]


def gate_colliders(d):
    gx0, gx1 = d["gate"]
    w = gx1 - gx0 - 0.04
    return [("UBX_Leaf", lambda b: b.box((w / 2, -0.02, 0.68), (w, 0.08, 1.25), "x"))]


def house_colliders(d):
    if d["style"] in ("cottage", "aframe"):
        import house_cottage
        return house_cottage.colliders(d) + fence_colliders(d)
    return colliders(d)


def all_furniture_colliders(d):
    if d["style"] in ("cottage", "aframe"):
        import house_cottage
        return house_cottage.furniture_colliders(d)
    return furniture_colliders(d)


def furniture_colliders(d):
    t = d["wall_thick"]
    wi, di = d["width"] / 2 - t, d["depth"] / 2 - t
    f = d["floor"]
    floor = f + 0.03
    out = [("UBX_FloorInside", lambda b: b.box((0, 0, f + 0.015), (2 * wi, 2 * di, 0.03), "x"))]
    if d["style"] == "hero":
        out.append(("UBX_Bed1", lambda b: b.box((wi - 0.47, -di + 1.05, floor + 0.27), (0.9, 2.0, 0.54), "x")))
        out.append(("UBX_Bed2", lambda b: b.box((-wi + 1.05, -di + 0.47, floor + 0.27), (2.0, 0.9, 0.54), "x")))
        out.append(("UBX_Stand", lambda b: b.box((wi - 1.2, -di + 0.22, floor + 0.3), (0.48, 0.4, 0.6), "x")))
        out.append(("UBX_Pallet", lambda b: b.box((d["width"] / 2 + 0.85, d["depth"] / 2 + 0.6, 0.3), (1.25, 1.25, 0.6), "x")))
    else:
        out.append(("UBX_Bed1", lambda b: b.box((wi - 0.47, -di + 1.05, floor + 0.27), (0.9, 2.0, 0.54), "x")))
        out.append(("UBX_Bed2", lambda b: b.box((-wi + 1.25, -di + 0.47, floor + 0.27), (2.0, 0.9, 0.54), "x")))
        out.append(("UBX_Chest", lambda b: b.box((wi - 0.47, di - 0.45, floor + 0.25), (0.88, 0.52, 0.5), "x")))
        out.append(("UBX_Desk", lambda b: b.box((-wi + 0.33, di - 0.95, floor + 0.38), (0.6, 0.96, 0.76), "x")))
        out.append(("UBX_Cages", lambda b: b.box((-d["width"] / 2 - 0.45, 0.34, 0.56), (0.75, 0.65, 1.12), "x")))
        out.append(("UBX_Bags", lambda b: b.box((d["width"] / 2 + 0.35, d["depth"] / 2 - 0.35, 0.3), (0.95, 0.9, 0.6), "x")))
    out.append(("UBX_Mail", lambda b: b.box((d["gate"][1] + 0.75, d["yard"][3] - 0.25, 0.7), (0.45, 0.35, 1.4), "x")))
    return out


def colliders(d):
    out = []
    W, D = d["width"], d["depth"]
    f, H = d["floor"], d["wall_h"]
    t = d["wall_thick"]
    u0, u1, dh = door_span(d)
    z = f + H / 2
    out.append(("UBX_WallBack", lambda b: b.box((0, -D / 2 + t / 2, z), (W, t, H), "x")))
    out.append(("UBX_WallLeft", lambda b: b.box((-W / 2 + t / 2, 0, z), (t, D, H), "x")))
    out.append(("UBX_WallRight", lambda b: b.box((W / 2 - t / 2, 0, z), (t, D, H), "x")))
    a, c = W / 2 - u0, W / 2
    out.append(("UBX_WallFrontL", lambda b, a=a, c=c: b.box(((a + c) / 2, D / 2 - t / 2, z), (c - a, t, H), "x")))
    a, c = -W / 2, W / 2 - u1
    out.append(("UBX_WallFrontR", lambda b, a=a, c=c: b.box(((a + c) / 2, D / 2 - t / 2, z), (c - a, t, H), "x")))
    out.append(("UBX_WallFrontTop", lambda b: b.box((W / 2 - (u0 + u1) / 2, D / 2 - t / 2, f + (dh + H) / 2), (u1 - u0, t, H - dh), "x")))
    oh = d["overhang"]
    out.append(("UBX_Roof", lambda b: b.box((0, 0, f + H + 0.1), (W + 2 * oh, D + 2 * oh, 0.2), "x")))
    return out + fence_colliders(d)


def fence_colliders(d):
    out = []
    x0, x1, y0, y1 = d["yard"]
    gx0, gx1 = d["gate"]
    h = 1.3
    out.append(("UBX_FenceBack", lambda b: b.box(((x0 + x1) / 2, y0, h / 2), (x1 - x0 + 0.1, 0.12, h), "x")))
    out.append(("UBX_FenceLeft", lambda b: b.box((x0, (y0 + y1) / 2, h / 2), (0.12, y1 - y0, h), "x")))
    out.append(("UBX_FenceRight", lambda b: b.box((x1, (y0 + y1) / 2, h / 2), (0.12, y1 - y0, h), "x")))
    out.append(("UBX_FenceFrontL", lambda b: b.box(((x0 + gx0) / 2, y1, h / 2), (gx0 - x0, 0.12, h), "x")))
    out.append(("UBX_FenceFrontR", lambda b: b.box(((gx1 + x1) / 2, y1, h / 2), (x1 - gx1, 0.12, h), "x")))
    return out
