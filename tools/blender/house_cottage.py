import math

from mathutils import Matrix, Vector

import house_geometry as g
from house_geometry import Wall, keep, rng

COLORS = {
    "BrickWall": (0.42, 0.17, 0.11, 1),
    "Whitewash": (0.78, 0.76, 0.72, 1),
    "Plaster": (0.6, 0.58, 0.54, 1),
    "Stone": (0.45, 0.42, 0.36, 1),
    "RoofGrey": (0.42, 0.43, 0.42, 1),
    "RoofRust": (0.3, 0.16, 0.08, 1),
    "TinRed": (0.38, 0.06, 0.04, 1),
    "TinOrange": (0.5, 0.26, 0.08, 1),
    "TinYellowBoard": (0.62, 0.52, 0.2, 1),
    "TinLightBlue": (0.45, 0.62, 0.72, 1),
    "WoodGreen": (0.06, 0.16, 0.08, 1),
    "FloorTile": (0.42, 0.2, 0.09, 1),
    "Tire": (0.03, 0.03, 0.03, 1),
    "Gutter": (0.35, 0.5, 0.44, 1),
}
g.PREVIEW_COLORS.update(COLORS)


class Slope(Wall):
    def __init__(self, origin, right, up, out, length):
        super().__init__(origin, right, out, length)
        self.up = Vector(up).normalized()


def eave_z(d):
    return d["floor"] + d["wall_h"]


def ridge_rise(d):
    return d["depth"] / 2 * math.tan(math.radians(d["pitch"]))


def gable_top(d, along):
    return d["wall_h"] + max(0.0, d["depth"] / 2 - abs(along - d["depth"] / 2)) * math.tan(math.radians(d["pitch"]))


def holes_for(name, d):
    out = []
    if name == "front":
        u0, u1, h = g.door_span(d)
        out.append((u0, u1, 0.0, h))
    for wname, u0, u1, v0, v1 in d.get("windows", []):
        if wname == name:
            out.append((u0, u1, v0, v1))
    return out


def pieces(length, height, holes):
    cuts_u = sorted({0.0, length} | {h[0] for h in holes} | {h[1] for h in holes})
    out = []
    for a, c in zip(cuts_u, cuts_u[1:]):
        if c - a < 1e-4:
            continue
        mid = (a + c) / 2
        spans = sorted((h[2], h[3]) for h in holes if h[0] <= mid <= h[1])
        v = 0.0
        for v0, v1 in spans:
            if v0 > v:
                out.append((a, c, v, v0))
            v = max(v, v1)
        if v < height:
            out.append((a, c, v, height))
    return out


def brick_face(b, wall, u0, u1, v0, v1, r, patchy):
    cell = 0.11
    nu = max(1, int(math.ceil((u1 - u0) / cell)))
    nv = max(1, int(math.ceil((v1 - v0) / cell)))
    grid = [[b.bm.verts.new(wall.p(u0 + (u1 - u0) * i / nu, v0 + (v1 - v0) * j / nv, 0.0)) for i in range(nu + 1)] for j in range(nv + 1)]
    for j in range(nv):
        for i in range(nu):
            uc = u0 + (u1 - u0) * (i + 0.5) / nu
            vc = v0 + (v1 - v0) * (j + 0.5) / nv
            n = math.sin(uc * 2.1 + wall.o.x * 3) * math.cos(vc * 2.7 + wall.o.y) + 0.6 * math.sin(uc * 5.3 + vc * 4.1) + 0.3 * math.sin(uc * 11 - vc * 9)
            mat = "Whitewash" if patchy and n > 0.25 else "BrickWall"
            keep(b, b.face([grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]], mat, False))


def board_siding(b, wall, u0, u1, v0, v1, top_fn, material, r, width=0.13):
    u = u0
    while u < u1 - 0.01:
        wd = min(width, u1 - u)
        top = min(v1, top_fn(u), top_fn(u + wd)) if top_fn else v1
        if top - v0 > 0.02:
            wall.box(b, u + 0.004, u + wd - 0.004, v0, top, -0.005, 0.022 + r.uniform(-0.003, 0.003), material)
        u += wd
    wall.box(b, u0, u1, v0, v1 if not top_fn else v0 + 0.02, -0.02, -0.004, material)


def shell_wall(b, d, name, wall, H, style, r):
    holes = holes_for(name, d)
    for u0, u1, v0, v1 in pieces(wall.length, H, holes):
        if style == "brick":
            brick_face(b, wall, u0, u1, v0, v1, r, True)
        elif style == "boards":
            board_siding(b, wall, u0, u1, v0, v1, None, "WoodGreen", r)
        elif style == "blocks":
            g.blocks(b, wall, u0, u1, v0, v1, 0.0, r)
        elif style == "planks":
            board_siding(b, wall, u0, u1, v0, v1, None, "WoodGrey", r, 0.17)


def gable(b, d, wall, style, r):
    H = d["wall_h"]
    rise = ridge_rise(d)
    L = wall.length

    def top(u):
        return H + max(0.0, L / 2 - abs(u - L / 2)) * rise / (L / 2)

    if style in ("brick",):
        n = 10
        for i in range(n):
            a, c = L * i / n, L * (i + 1) / n
            ta, tc = top(a), top(c)
            verts = [b.bm.verts.new(wall.p(a, H, 0)), b.bm.verts.new(wall.p(c, H, 0)), b.bm.verts.new(wall.p(c, tc, 0)), b.bm.verts.new(wall.p(a, ta, 0))]
            keep(b, b.face(verts, "BrickWall" if i % 3 else "Whitewash", False))
    else:
        mat = {"boards": "WoodGreen", "yellow": "WoodYellow", "planks": "WoodGrey"}.get(style, "WoodGrey")
        board_siding(b, wall, 0.0, L, H, H + rise, top, mat, r, 0.14)
        wall.box(b, 0.0, L, H - 0.04, H + 0.04, 0.0, 0.035, "WoodDark")


def interior_lining(b, d, H, material):
    t = d["wall_thick"]
    for name, wall in g.inner(d).items():
        holes = []
        L = wall.length
        for hu0, hu1, hv0, hv1 in holes_for(name, d):
            holes.append((L - (hu1 - t), L - (hu0 - t), hv0, hv1))
        for u0, u1, v0, v1 in pieces(L, H, holes):
            g.flat(b, wall, u0, u1, v0, v1, 0.0, material)


def opening_trim(b, d, name, wall, material, arched=False):
    t = d["wall_thick"]
    for u0, u1, v0, v1 in holes_for(name, d):
        is_door = name == "front" and abs(u0 - d["door_u"]) < 1e-6
        fw = 0.07
        wall.box(b, u0 - fw, u0, v0 if is_door else v0 - fw, v1 + fw, -t - 0.005, 0.035, material)
        wall.box(b, u1, u1 + fw, v0 if is_door else v0 - fw, v1 + fw, -t - 0.005, 0.035, material)
        wall.box(b, u0 - fw, u1 + fw, v1, v1 + fw, -t - 0.005, 0.035, material)
        if arched and not is_door:
            n = 8
            span = u1 - u0
            for i in range(n):
                a = math.pi * i / n
                c = math.pi * (i + 1) / n
                pa = (u0 + span / 2 - math.cos(a) * span / 2, v1 + fw + math.sin(a) * 0.14)
                pc = (u0 + span / 2 - math.cos(c) * span / 2, v1 + fw + math.sin(c) * 0.14)
                mid_u, mid_v = (pa[0] + pc[0]) / 2, (pa[1] + pc[1]) / 2
                ang = math.atan2(pc[1] - pa[1], pc[0] - pa[0])
                length = math.hypot(pc[0] - pa[0], pc[1] - pa[1]) + 0.01
                wall.box(b, mid_u - length / 2, mid_u + length / 2, mid_v - 0.035, mid_v + 0.035, 0.0, 0.035, material, -ang)
        if not is_door:
            wall.box(b, u0 - fw - 0.03, u1 + fw + 0.03, v0 - fw - 0.04, v0 - fw, -0.01, 0.07, material)
            wall.box(b, u0, u1, v0, v1, -t + 0.02, -t + 0.03, "Slot")
            rr = rng("boards", name, u0)
            n = max(3, int((v1 - v0) / 0.2))
            for k in range(n):
                v = v0 + (k + 0.5) * (v1 - v0) / n
                wall.box(b, u0 - 0.06, u1 + 0.06, v - 0.075, v + 0.075, 0.04, 0.065, "WoodBleached" if k % 2 else "WoodGrey", rr.uniform(-0.06, 0.06))
            for uu in (u0 + 0.1, u1 - 0.1):
                for k in range(n):
                    v = v0 + (k + 0.5) * (v1 - v0) / n
                    b.ball(tuple(wall.p(uu, v, 0.068)), 0.008, "SteelDark")


def plinth(b, d, material="Stone"):
    W, D = d["width"] / 2 + 0.06, d["depth"] / 2 + 0.06
    f = d["floor"]
    b.box((0, 0, (f - 0.4) / 2), (2 * W, 2 * D, f + 0.4), material)
    r = rng("plinth", d["name"])
    for side in (-1, 1):
        for i in range(int(2 * W / 0.45)):
            x = -W + 0.2 + i * 0.45
            b.box((x + r.uniform(-0.05, 0.05), side * (D + 0.01), f * r.uniform(0.3, 0.7)), (r.uniform(0.25, 0.4), 0.03, r.uniform(0.12, 0.2)), material)


def step(b, d, material="Concrete"):
    u0, u1, _ = g.door_span(d)
    x = g.wall_x(d, (u0 + u1) / 2)
    f = d["floor"]
    b.box((x, d["depth"] / 2 + 0.3, (f - 0.02) / 2), (u1 - u0 + 0.35, 0.6, f + 0.02), material)


def gable_roof(b, d, material="RoofGrey", patch=None):
    W = d["width"] / 2 + d["gable_overhang"]
    Dh = d["depth"] / 2
    oh = d["overhang"]
    tan = math.tan(math.radians(d["pitch"]))
    z_eave = eave_z(d) + 0.08
    rise = Dh * tan
    pitch, amp = 0.15, 0.022
    slope_len = (Dh + oh) / math.cos(math.radians(d["pitch"]))
    for side in (1, -1):
        y0 = side * (Dh + oh)
        z0 = z_eave - oh * tan
        up = Vector((0, -side * math.cos(math.radians(d["pitch"])), math.sin(math.radians(d["pitch"]))))
        right = Vector((-side, 0, 0))
        normal = right.cross(up)
        origin = Vector((side * W, y0, z0))
        plane = Slope(origin, right, up, normal, 2 * W)

        def mat(u, v, side=side):
            if patch and side == patch[0] and patch[1] < u < patch[2] and patch[3] < v < patch[4]:
                return "RoofRust"
            return material

        rows = [0.0, slope_len * 0.33, slope_len * 0.66, slope_len + 0.02]
        g.corrugated(b, plane, 0.0, 2 * W, 0.0, slope_len + 0.02, 0.0, pitch, amp, material, rows, mat, seg=4)
        under = [b.bm.verts.new(plane.p(u, v, -0.03)) for u, v in ((0, 0), (2 * W, 0), (2 * W, slope_len), (0, slope_len))]
        keep(b, b.face(list(reversed(under)), "WoodDark", False))
        plane.box(b, -0.02, 2 * W + 0.02, -0.02, 0.06, -0.06, -0.025, "WoodDark")
        for u in (0.0, 2 * W):
            plane.box(b, u - 0.03, u + 0.03, 0.0, slope_len, -0.2, -0.03, "WoodDark")
    rz = z_eave + rise
    for side in (1, -1):
        m = Matrix.Rotation(-side * math.radians(d["pitch"]), 3, "X")
        b.box((0, side * 0.1, rz + 0.04), (2 * W + 0.04, 0.24, 0.012), material, rot=m)


def gutter(b, d, x_pipe):
    W = d["width"] / 2 + d["gable_overhang"]
    y = d["depth"] / 2 + d["overhang"] + 0.06
    tan = math.tan(math.radians(d["pitch"]))
    z = eave_z(d) + 0.08 - d["overhang"] * tan - 0.08
    prof = [(math.cos(math.pi * i / 8) * 0.06, -math.sin(math.pi * i / 8) * 0.06) for i in range(9)]
    b.prism([(y + py, z + pz) for py, pz in prof], -W, W, "Gutter")
    b.bent([(x_pipe, y, z), (x_pipe, y, z - 0.15), (x_pipe, d["depth"] / 2 + 0.06, z - 0.4), (x_pipe, d["depth"] / 2 + 0.06, 0.15), (x_pipe, d["depth"] / 2 + 0.25, 0.04)], 0.035, "Gutter", 0.08, 8)
    for zz in (0.8, 1.8):
        b.box((x_pipe, d["depth"] / 2 + 0.03, zz), (0.1, 0.03, 0.025), "SteelDark")


def vent(b, wall, u, v):
    wall.box(b, u - 0.25, u + 0.25, v - 0.12, v + 0.12, 0.0, 0.03, "WoodDark")
    for k in range(4):
        vv = v - 0.09 + k * 0.06
        wall.box(b, u - 0.22, u + 0.22, vv - 0.02, vv + 0.02, 0.03, 0.05, "SteelDark", math.radians(30))


def log_beam(b, a, c, radius, r):
    a, c = Vector(a), Vector(c)
    axis = c - a
    n = 6
    prof = [(0.0, 0.0)] + [(radius * r.uniform(0.92, 1.05), axis.length * i / n) for i in range(n + 1)] + [(0.0, axis.length)]
    b.lathe(tuple(a), tuple(axis.normalized()), prof, "Log", 10)


def tire(b, x, y, z, yaw, R=0.36, r=0.12):
    m = Matrix.Rotation(yaw, 3, "Z") @ Matrix.Rotation(math.radians(80), 3, "X")
    c = Vector((x, y, z))
    seg, ring = 20, 8
    rings = []
    for i in range(seg):
        a = 2 * math.pi * i / seg
        center = Vector((math.cos(a) * R, math.sin(a) * R, 0))
        out = Vector((math.cos(a), math.sin(a), 0))
        rings.append([b.bm.verts.new(c + m @ (center + out * math.cos(2 * math.pi * k / ring) * r + Vector((0, 0, 1)) * math.sin(2 * math.pi * k / ring) * r * 0.8)) for k in range(ring)])
    for i in range(seg):
        j = (i + 1) % seg
        for k in range(ring):
            l = (k + 1) % ring
            b.face([rings[i][k], rings[j][k], rings[j][l], rings[i][l]], "Tire", True)


def wheelbarrow(b, x, y, yaw, lean):
    m = Matrix.Rotation(yaw, 3, "Z") @ Matrix.Rotation(lean, 3, "X")
    c = Vector((x, y, 0))

    def P(lx, ly, lz):
        return tuple(c + m @ Vector((lx, ly, lz)))

    b.lathe(P(-0.06, 0.55, 0.2), tuple(m @ Vector((1, 0, 0))), [(0.0, 0.0), (0.2, 0.0), (0.2, 0.12), (0.0, 0.12)], "Tire", 14)
    tub = [(-0.3, -0.25, 0.55), (0.3, -0.25, 0.55), (0.3, 0.35, 0.55), (-0.3, 0.35, 0.55), (-0.18, -0.12, 0.3), (0.18, -0.12, 0.3), (0.18, 0.22, 0.3), (-0.18, 0.22, 0.3)]
    pts = [P(*p) for p in tub]
    b.hexa([pts[4], pts[5], pts[6], pts[7], pts[0], pts[1], pts[2], pts[3]], "Gutter")
    for s in (-1, 1):
        b.tube(P(s * 0.22, 0.55, 0.26), P(s * 0.27, -0.85, 0.5), 0.02, "SteelDark", 6)
        b.tube(P(s * 0.2, -0.35, 0.45), P(s * 0.2, -0.4, 0.0), 0.015, "SteelDark", 6)


def lean_to(b, d, r):
    x0 = -d["width"] / 2
    depth = 1.5
    D = d["depth"] / 2 - 0.3
    h0, h1 = 2.3, 1.9
    x1 = x0 - depth
    for y in (-D, D):
        b.box((x1, y, (h1) / 2), (0.1, 0.1, h1), "WoodGrey")
    wall = Wall((x1, D, 0), (0, -1, 0), (-1, 0, 0), 2 * D)
    board_siding(b, wall, 0.0, 2 * D, 0.05, h1 - 0.05, None, "WoodGrey", r, 0.16)
    front = Wall((x0, D, 0), (-1, 0, 0), (0, 1, 0), depth)
    board_siding(b, front, 0.0, depth, 0.05, h1, lambda u: h0 + (h1 - h0) * u / depth, "WoodGrey", r, 0.16)
    back = Wall((x1, -D, 0), (1, 0, 0), (0, -1, 0), depth)
    board_siding(b, back, 0.0, depth, 0.05, h0, lambda u: h1 + (h0 - h1) * u / depth, "WoodGrey", r, 0.16)
    ang = math.atan2(h0 - h1, depth)
    m = Matrix.Rotation(-ang, 3, "Y")
    b.box((x0 - depth / 2 - 0.1, 0, (h0 + h1) / 2 + 0.05), (depth + 0.4, 2 * D + 0.4, 0.03), "RoofGrey", rot=m)
    door = Wall((x1, 0.45, 0), (0, -1, 0), (-1, 0, 0), 0.9)
    door.box(b, 0.0, 0.9, 0.08, 1.75, 0.025, 0.05, "WoodBleached")
    door.box(b, 0.05, 0.85, 0.4, 0.48, 0.05, 0.07, "WoodGrey")
    door.box(b, 0.05, 0.85, 1.3, 1.38, 0.05, 0.07, "WoodGrey")


def cottage_interior(b, d, r, floor_mat="WoodFloor"):
    t = d["wall_thick"]
    wi, di = d["width"] / 2 - t, d["depth"] / 2 - t
    f = d["floor"]
    H = d["wall_h"]
    if floor_mat == "FloorTile":
        b.box((0, 0, f + 0.01), (2 * wi, 2 * di, 0.02), "FloorTile")
    else:
        g.interior_floor(b, d)
    b.box((0, 0, f + H - 0.01), (2 * wi, 2 * di, 0.02), "Ceiling")
    floor = f + 0.03
    g.bed(b, wi - 0.47, -di + 1.05, floor, 2.0, 0.88, 0.0, r)
    g.bed(b, wi - 1.45, -di + 1.05, floor, 2.0, 0.88, 0.0, r)
    g.nightstand(b, -wi + 0.3, -di + 0.25, floor, 0.0)
    table_x, table_y = -wi + 1.2, 0.1
    for lx in (-0.5, 0.5):
        for ly in (-0.3, 0.3):
            b.box((table_x + lx, table_y + ly, floor + 0.37), (0.05, 0.05, 0.74), "WoodFurniture")
    b.box((table_x, table_y, floor + 0.76), (1.15, 0.75, 0.04), "WoodFurniture")
    g.chair(b, table_x - 0.3, table_y - 0.6, floor, math.radians(0))
    g.chair(b, table_x + 0.35, table_y + 0.6, floor, math.radians(190))
    g.chest(b, -wi + 0.45, di - 0.35, floor, 0.0)
    g.bulb(b, 0.0, 0.0, f + H - 0.02, 0.5)
    shelf = g.inner(d)["back"]
    for k, v in enumerate((1.2, 1.6)):
        shelf.box(b, 0.3, 1.3, v, v + 0.025, 0.0, 0.25, "WoodFurniture")
        for i in range(3):
            shelf.box(b, 0.35 + i * 0.3, 0.58 + i * 0.3, v + 0.025, v + 0.2 - k * 0.04, 0.03, 0.22, "Sack" if i % 2 else "WoodGrey")


def cottage(b, d):
    r = rng("cottage", d["name"])
    H = d["wall_h"]
    style = d["wall_style"]
    ws = g.walls(d)
    plinth(b, d)
    step(b, d)
    for name, wall in ws.items():
        wstyle = d.get("side_styles", {}).get(name, style)
        shell_wall(b, d, name, wall, H, wstyle, r)
        opening_trim(b, d, name, wall, d.get("trim", "WoodDark"), d.get("arched", False))
    for name in ("left", "right"):
        gable(b, d, ws[name], d.get("gable_style", style), r)
    interior_lining(b, d, H, d.get("lining", "Plaster"))
    t = d["wall_thick"]
    wall = ws["front"]
    u0, u1, h = g.door_span(d)
    wall.box(b, u0, u1, -0.02, 0.02, -t - 0.01, 0.02, "SteelGrey")
    if style == "boards":
        for w in ws.values():
            w.box(b, -0.03, 0.1, -0.02, H, 0.0, 0.05, "WoodDark")
            w.box(b, w.length - 0.1, w.length + 0.03, -0.02, H, 0.0, 0.05, "WoodDark")
    if d.get("log_corners"):
        f = d["floor"]
        W, D = d["width"] / 2, d["depth"] / 2
        for x in (-W, W):
            for y in (-D, D):
                g.log(b, x, y, f - 0.2, f + H + 0.05, 0.11, rng("corner", x, y))
        for z in (f + 0.05, f + H - 0.05):
            for y in (-D, D):
                log_beam(b, (-W - 0.35, y + 0.05 * (1 if y > 0 else -1), z), (W + 0.35, y + 0.05 * (1 if y > 0 else -1), z), 0.11, rng("beam", y, z))
            for x in (-W, W):
                log_beam(b, (x + 0.05 * (1 if x > 0 else -1), -D - 0.35, z + 0.12), (x + 0.05 * (1 if x > 0 else -1), D + 0.35, z + 0.12), 0.1, rng("beam", x, z))
    gable_roof(b, d, "RoofGrey", d.get("roof_patch"))
    if d.get("gutter"):
        gutter(b, d, -d["width"] / 2 + 0.08)
    if d.get("vent"):
        vent(b, wall, d["vent"][0], d["vent"][1])
    if d.get("switch"):
        g.switch_box(b, d, d["switch"][0], d["switch"][1])
    cottage_interior(b, d, r, d.get("floor_mat", "WoodFloor"))
    extras(b, d, r)


def extras(b, d, r):
    W, D = d["width"] / 2, d["depth"] / 2
    if d.get("lean_to"):
        lean_to(b, d, r)
        wheelbarrow(b, -W - 0.35, D + 0.15, math.radians(80), math.radians(-55))
        for i, (dx, dy, z, yaw) in enumerate([(0.0, 0.0, 0.0, 10), (0.45, 0.1, 0.0, -20), (0.2, 0.05, 0.14, 40)]):
            g.sack(b, -W - 0.6 + dx, D - 0.5 + dy, z, math.radians(yaw))
    if d.get("tire"):
        tire(b, -W - 0.35, 0.9, 0.38, math.radians(90))
        g.cage(b, -W - 0.5, 0.0, 0.0, 0.7, 0.6, 0.5, math.radians(5))
        g.cage(b, -W - 0.5, 0.02, 0.51, 0.7, 0.6, 0.5, math.radians(-3))


def aframe(b, d):
    r = rng("aframe", d["name"])
    W = d["width"] / 2
    D = d["depth"] / 2
    f = d["floor"]
    apex = d["apex"]
    lower = d["lower_h"]

    def half_at(v):
        return W * (1 - v / apex)

    front = Wall((W, D, f), (-1, 0, 0), (0, 1, 0), 2 * W)
    back = Wall((-W, -D, f), (1, 0, 0), (0, -1, 0), 2 * W)
    u0, u1, dh = g.door_span(d)

    def clip(v):
        h = half_at(v)
        return W - h, W + h

    v = 0.0
    row = 0
    while v < lower - 0.02:
        bh = min(0.19, lower - v)
        a, c = clip(v + bh)
        u = a - (0.195 if row % 2 else 0)
        while u < u0 - 0.02:
            s, e = max(u, a), min(u + 0.39, u0)
            if e - s > 0.04:
                front.box(b, s + 0.006, e - 0.006, v + 0.006, v + bh - 0.006, -0.006, 0.014, "Blocks")
            u += 0.39
        v += bh
        row += 1
    a, _ = clip(lower)
    front.box(b, a, u0, 0.0, lower, -0.03, -0.004, "Mortar")
    _, c = clip(lower)
    brick_face(b, front, u1, c, 0.0, lower, r, True)
    if dh < lower:
        brick_face(b, front, u0, u1, dh, lower, r, False)
    for wall, lo in ((front, lower), (back, 0.0)):
        hl = half_at(lo)
        steps = int(2 * hl / 0.072 * 4)
        for i in range(steps):
            ua = W - hl + 2 * hl * i / steps
            uc = W - hl + 2 * hl * (i + 1) / steps
            ta = lo + (apex - lo) * (1 - abs(ua - W) / hl)
            tc = lo + (apex - lo) * (1 - abs(uc - W) / hl)
            wa = 0.01 * math.sin(2 * math.pi * ua / 0.072)
            wc = 0.01 * math.sin(2 * math.pi * uc / 0.072)
            quad = [b.bm.verts.new(wall.p(ua, lo, wa)), b.bm.verts.new(wall.p(uc, lo, wc)), b.bm.verts.new(wall.p(uc, tc, wc)), b.bm.verts.new(wall.p(ua, ta, wa))]
            keep(b, b.face(quad, "RoofGrey", True))
        wall.box(b, W - hl, W + hl, lo - 0.03, lo + 0.03, 0.0, 0.03, "WoodGrey")
    front.box(b, u0 - 0.07, u0, 0.0, dh + 0.07, -0.12, 0.04, "WoodGrey")
    front.box(b, u1, u1 + 0.07, 0.0, dh + 0.07, -0.12, 0.04, "WoodGrey")
    front.box(b, u0 - 0.07, u1 + 0.07, dh, dh + 0.07, -0.12, 0.04, "WoodGrey")
    front.box(b, u0, u1, -0.02, 0.02, -0.12, 0.02, "SteelGrey")
    g.switch_box(b, dict(d, width=2 * W), u1 + 0.25, 1.2)
    ang = math.atan2(apex, W)
    slope_len = math.hypot(apex, W) + 0.15
    palette = ["RoofGrey", "RoofGrey", "TinRed", "TinOrange", "TinYellowBoard", "TinLightBlue", "louvre", "RoofGrey"]
    for side in (1, -1):
        up = Vector((-side * math.cos(ang), 0, math.sin(ang)))
        right = Vector((0, side, 0))
        normal = right.cross(up)
        origin = Vector((side * (W + 0.15 * math.cos(ang)), -side * (D + 0.25), f - 0.15 * math.sin(ang)))
        plane = Slope(origin, right, up, normal, 2 * D + 0.5)
        under = [b.bm.verts.new(plane.p(u, v, -0.04)) for u, v in ((0, 0), (2 * D + 0.5, 0), (2 * D + 0.5, slope_len), (0, slope_len))]
        keep(b, b.face(list(reversed(under)), "WoodGrey", False))
        cols, rows = 4, 3
        cw, rh = (2 * D + 0.5) / cols, slope_len / rows
        for i in range(cols):
            for j in range(rows):
                kind = palette[r.randrange(len(palette))] if (i + j * 2 + (side > 0)) % 3 else "RoofGrey"
                a = i * cw - r.uniform(0, 0.08)
                c = (i + 1) * cw + r.uniform(0, 0.08)
                lo = j * rh - r.uniform(0, 0.06)
                hi = min(slope_len, (j + 1) * rh + 0.08)
                w = 0.005 + 0.012 * ((i + j) % 3)
                if kind == "louvre":
                    plane.box(b, a, c, lo, hi, w, w + 0.02, "WoodBleached")
                    k = 0
                    vv = lo + 0.08
                    while vv < hi - 0.08:
                        plane.box(b, a + 0.06, c - 0.06, vv, vv + 0.05, w + 0.02, w + 0.035, "WoodGrey", math.radians(20))
                        vv += 0.11
                elif kind == "TinYellowBoard":
                    plane.box(b, a, c, lo, hi, w, w + 0.025, "TinYellowBoard")
                else:
                    g.corrugated(b, plane, a, c, lo, hi, w + 0.012, 0.075, 0.01, kind, seg=3)
    for y in (D + 0.12, -D - 0.12):
        for s in (1, -1):
            base = Vector((s * (W + 0.25), y, f - 0.1))
            top = Vector((-s * 0.55, y, f + apex + 0.55 * apex / W + 0.1))
            log_beam(b, tuple(base), tuple(top), 0.12, rng("raft", y, s))
    log_beam(b, (0, -D - 0.7, f + apex + 0.22), (0, D + 0.7, f + apex + 0.22), 0.12, rng("ridge"))
    b.box((0, 0, f + 0.015), (2 * W - 0.6, 2 * D - 0.1, 0.03), "WoodFloor")
    floor = f + 0.03
    g.bed(b, W - 1.2, 0.2, floor, 2.0, 0.88, 0.0, r)
    g.bed(b, -W + 1.2, 0.2, floor, 2.0, 0.88, 0.0, r)
    g.chest(b, 0.0, -D + 0.5, floor, 0.0)
    g.bulb(b, 0.0, 0.0, f + apex - 0.3, 0.6)
    g.flag(b, Wall((-0.65, -D + 0.05, f), (1, 0, 0), (0, 1, 0), 1.3), 0.0, 1.4, 1.3, 0.85)
    for i, (dx, dy, s, mat) in enumerate([(0.0, 0.0, 0.32, "SteelDark"), (0.45, 0.1, 0.3, "BagBlue"), (0.2, 0.45, 0.28, "SteelDark"), (0.7, 0.4, 0.27, "BagBlue"), (0.3, 0.2, 0.25, "SteelDark"), (-0.25, 0.35, 0.26, "BagBlue")]):
        g.garbage_bag(b, -W * 0.45 + dx - 0.6, D + 0.55 + dy * 0.6, 0.0 if i < 4 else 0.35, s, r, mat)
    g.cage(b, W + 0.1, D + 0.4, 0.0, 0.7, 0.6, 0.55, math.radians(3))
    g.cage(b, W + 0.1, D + 0.38, 0.56, 0.7, 0.6, 0.55, math.radians(-4))


def colliders(d):
    out = []
    f = d["floor"]
    if d["style"] == "aframe":
        W, D, apex = d["width"] / 2, d["depth"] / 2, d["apex"]
        for side, name in ((1, "Left"), (-1, "Right")):
            def hull(b, side=side):
                pts = []
                for y in (-D - 0.2, D + 0.2):
                    for k in (0.0, 0.15):
                        pts.append((side * (W - k), y, f))
                        pts.append((side * k * 0.3, y, f + apex - k))
                corners = [pts[0], pts[4], pts[6], pts[2], pts[1], pts[5], pts[7], pts[3]]
                b.hexa(corners, "x")
            out.append((f"UCX_Roof{name}", hull))
        u0, u1, dh = g.door_span(d)
        xa, xb = W - u0, W - u1
        lower = d["lower_h"]
        out.append(("UBX_FrontL", lambda b: b.box(((xa + W * (1 - lower / apex)) / 2, D - 0.06, f + lower / 2), (W * (1 - lower / apex) - xa, 0.12, lower), "x")))
        out.append(("UBX_FrontR", lambda b: b.box(((xb - W * (1 - lower / apex)) / 2, D - 0.06, f + lower / 2), (xb + W * (1 - lower / apex), 0.12, lower), "x")))
        out.append(("UBX_FrontTop", lambda b: b.box(((xa + xb) / 2, D - 0.06, f + (dh + lower) / 2 + 0.2), (u1 - u0, 0.12, lower - dh + 0.4), "x")))
        out.append(("UBX_Back", lambda b: b.box((0, -D + 0.06, f + 1.2), (2 * W * 0.7, 0.12, 2.4), "x")))
        return out
    W, D = d["width"], d["depth"]
    H, t = d["wall_h"], d["wall_thick"]
    z = f + H / 2
    u0, u1, dh = g.door_span(d)
    out.append(("UBX_WallBack", lambda b: b.box((0, -D / 2 + t / 2, z), (W, t, H), "x")))
    out.append(("UBX_WallLeft", lambda b: b.box((-W / 2 + t / 2, 0, z), (t, D, H), "x")))
    out.append(("UBX_WallRight", lambda b: b.box((W / 2 - t / 2, 0, z), (t, D, H), "x")))
    a, c = W / 2 - u0, W / 2
    out.append(("UBX_WallFrontL", lambda b, a=a, c=c: b.box(((a + c) / 2, D / 2 - t / 2, z), (c - a, t, H), "x")))
    a, c = -W / 2, W / 2 - u1
    out.append(("UBX_WallFrontR", lambda b, a=a, c=c: b.box(((a + c) / 2, D / 2 - t / 2, z), (c - a, t, H), "x")))
    out.append(("UBX_WallFrontTop", lambda b: b.box((W / 2 - (u0 + u1) / 2, D / 2 - t / 2, f + (dh + H) / 2), (u1 - u0, t, H - dh), "x")))
    tan = math.tan(math.radians(d["pitch"]))
    rise = D / 2 * tan
    Wr = W / 2 + d["gable_overhang"]
    zt = f + H + 0.08
    for side, name in ((1, "Front"), (-1, "Back")):
        def hull(b, side=side):
            pts = []
            for x in (-Wr, Wr):
                pts += [(x, side * (D / 2 + d["overhang"]), zt - d["overhang"] * tan), (x, 0.0, zt + rise)]
            lowp = [(p[0], p[1], p[2] - 0.15) for p in pts]
            b.hexa([lowp[0], lowp[2], lowp[3], lowp[1], pts[0], pts[2], pts[3], pts[1]], "x")
        out.append((f"UCX_Roof{name}", hull))
    out.append(("UCX_GableL", lambda b: b.hexa([(-W / 2, -D / 2, f + H), (-W / 2 + t, -D / 2, f + H), (-W / 2 + t, D / 2, f + H), (-W / 2, D / 2, f + H), (-W / 2, -0.01, f + H + rise), (-W / 2 + t, -0.01, f + H + rise), (-W / 2 + t, 0.01, f + H + rise), (-W / 2, 0.01, f + H + rise)], "x")))
    out.append(("UCX_GableR", lambda b: b.hexa([(W / 2 - t, -D / 2, f + H), (W / 2, -D / 2, f + H), (W / 2, D / 2, f + H), (W / 2 - t, D / 2, f + H), (W / 2 - t, -0.01, f + H + rise), (W / 2, -0.01, f + H + rise), (W / 2, 0.01, f + H + rise), (W / 2 - t, 0.01, f + H + rise)], "x")))
    return out


def furniture_colliders(d):
    f = d["floor"]
    floor = f + 0.03
    out = []
    if d["style"] == "aframe":
        W, D = d["width"] / 2, d["depth"] / 2
        out.append(("UBX_FloorInside", lambda b: b.box((0, 0, f + 0.015), (2 * W - 0.6, 2 * D - 0.1, 0.03), "x")))
        out.append(("UBX_Bed1", lambda b: b.box((W - 1.2, 0.2, floor + 0.27), (0.9, 2.0, 0.54), "x")))
        out.append(("UBX_Bed2", lambda b: b.box((-W + 1.2, 0.2, floor + 0.27), (0.9, 2.0, 0.54), "x")))
        out.append(("UBX_Bags", lambda b: b.box((-W * 0.45 - 0.35, D + 0.75, 0.35), (1.4, 0.9, 0.7), "x")))
        out.append(("UBX_Cages", lambda b: b.box((W + 0.1, D + 0.39, 0.56), (0.75, 0.65, 1.12), "x")))
    else:
        t = d["wall_thick"]
        wi, di = d["width"] / 2 - t, d["depth"] / 2 - t
        out.append(("UBX_FloorInside", lambda b: b.box((0, 0, f + 0.015), (2 * wi, 2 * di, 0.03), "x")))
        out.append(("UBX_Beds", lambda b: b.box((wi - 0.96, -di + 1.05, floor + 0.27), (1.9, 2.0, 0.54), "x")))
        out.append(("UBX_Table", lambda b: b.box((-wi + 1.2, 0.1, floor + 0.39), (1.15, 0.75, 0.78), "x")))
        out.append(("UBX_Chest", lambda b: b.box((-wi + 0.45, di - 0.35, floor + 0.25), (0.88, 0.52, 0.5), "x")))
        out.append(("UBX_Step", lambda b: b.box((g.wall_x(d, d["door_u"] + d["door_w"] / 2), d["depth"] / 2 + 0.3, f / 2), (d["door_w"] + 0.35, 0.6, f), "x")))
        if d.get("lean_to"):
            out.append(("UBX_LeanTo", lambda b: b.box((-d["width"] / 2 - 0.75, 0, 1.05), (1.5, d["depth"] - 0.6, 2.1), "x")))
        if d.get("tire"):
            out.append(("UBX_Cages", lambda b: b.box((-d["width"] / 2 - 0.5, 0.0, 0.5), (0.75, 0.65, 1.0), "x")))
    out.append(("UBX_Mail", lambda b: b.box((d["gate"][1] + 0.75, d["yard"][3] - 0.25, 0.7), (0.45, 0.35, 1.4), "x")))
    return out
