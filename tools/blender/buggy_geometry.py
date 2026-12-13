import math

from mathutils import Matrix, Vector

from mesh_kit import bake, bevel, temp_object

PREVIEW_COLORS = {
    "Frame": (0.33, 0.17, 0.08, 1),
    "Plow": (0.42, 0.2, 0.09, 1),
    "Seat": (0.5, 0.04, 0.03, 1),
    "SeatDark": (0.05, 0.04, 0.04, 1),
    "Engine": (0.07, 0.07, 0.07, 1),
    "Floor": (0.3, 0.29, 0.27, 1),
    "Tire": (0.02, 0.02, 0.02, 1),
    "Lens": (1.0, 0.95, 0.8, 1),
    "Crate": (0.2, 0.24, 0.12, 1),
    "Gauge": (0.85, 0.84, 0.78, 1),
    "Red": (0.6, 0.02, 0.02, 1),
}


def bucket_seat(b, x, y, z):
    cushion = temp_object("cushion", lambda c: c.box((x, y + 0.04, z + 0.06), (0.44, 0.46, 0.11), "Seat"))
    bevel(cushion, 0.045, 3, 40)
    b.absorb(bake(cushion))
    for s in (-1, 1):
        bolster = temp_object("bolster", lambda c, s=s: c.box((x + s * 0.2, y + 0.06, z + 0.11), (0.08, 0.42, 0.12), "Seat"))
        bevel(bolster, 0.035, 3, 40)
        b.absorb(bake(bolster))
    tilt = Matrix.Rotation(math.radians(-14), 3, "X")
    back_center = Vector((x, y - 0.22, z + 0.48))
    backrest = temp_object("backrest", lambda c: c.box(tuple(back_center), (0.44, 0.1, 0.72), "Seat", rot=tilt))
    bevel(backrest, 0.045, 3, 40)
    b.absorb(bake(backrest))
    for s in (-1, 1):
        wing = temp_object("wing", lambda c, s=s: c.box(tuple(back_center + tilt @ Vector((s * 0.2, 0.05, -0.05))), (0.08, 0.14, 0.58), "Seat", rot=tilt))
        bevel(wing, 0.035, 3, 40)
        b.absorb(bake(wing))
    head = temp_object("head", lambda c: c.box(tuple(back_center + tilt @ Vector((0, 0.01, 0.46))), (0.28, 0.1, 0.2), "Seat", rot=tilt))
    bevel(head, 0.04, 3, 40)
    b.absorb(bake(head))
    b.box(tuple(back_center + tilt @ Vector((0, -0.06, 0.0))), (0.4, 0.02, 0.65), "SeatDark", rot=tilt)
    for dx in (-0.16, 0.16):
        b.tube((x + dx, y - 0.15, z - 0.02), (x + dx, y + 0.2, z - 0.02), 0.015, "Engine", 6)
        b.tube((x + dx, y + 0.2, z - 0.02), (x + dx, y + 0.2, z - 0.1), 0.015, "Engine", 6)
        b.tube((x + dx, y - 0.15, z - 0.02), (x + dx, y - 0.15, z - 0.1), 0.015, "Engine", 6)


def plow_dozer(b, d):
    y0 = d["plow_y"]
    w = d["plow_width"] / 2
    h = d["plow_height"]
    depth = d["plow_depth"]
    z0 = 0.07
    steps = 14
    radius = h * 0.75
    cy = y0 + depth + radius * math.cos(math.radians(42)) - depth
    cz = z0 + h / 2
    curve = []
    for i in range(steps + 1):
        a = math.radians(-42 + 84 * i / steps)
        curve.append((cy - radius * math.cos(a) + depth * 0.5 + 0.02 * math.sin(a * 2), cz + radius * math.sin(a) * (h / 2) / (radius * math.sin(math.radians(42)))))
    thickness = 0.025
    outer = [(y, z) for y, z in curve]
    inner = [(y - thickness, z) for y, z in reversed(curve)]
    outline = outer + inner
    blade = temp_object("plow", lambda c: c.prism(outline, -w, w, "Plow", smooth=True))
    bevel(blade, 0.008, 1, 50)
    b.absorb(bake(blade))
    for x in (-w, w):
        side = [(y, z) for y, z in curve] + [(min(c[0] for c in curve) - 0.12, curve[-1][1] - 0.05), (min(c[0] for c in curve) - 0.12, curve[0][1] + 0.05)]
        b.prism(side, x - (0.012 if x > 0 else -0.012) - 0.006, x - (0.012 if x > 0 else -0.012) + 0.006, "Plow")
    for i in range(5):
        x = -w + 0.15 + i * (2 * w - 0.3) / 4
        back = min(c[0] for c in curve) - thickness - 0.13
        rib = [(y - thickness + 0.002, z) for y, z in curve[1:-1]] + [(back, curve[-2][1]), (back, curve[1][1])]
        b.prism(rib, x - 0.012, x + 0.012, "Plow")
    b.box((0, curve[0][0] + 0.02, z0 + 0.02), (2 * w, 0.05, 0.04), "Engine")
    b.box((0, curve[-1][0] - 0.03, z0 + h + 0.01), (2 * w, 0.06, 0.03), "Plow")
    for x in (-0.45, 0.45):
        b.tube((x, d["front_y"] - 0.05, d["rail_z"]), (x * 0.9, curve[3][0] - 0.12, z0 + h * 0.3), 0.04, "Frame", 10)
        b.tube((x, d["front_y"] - 0.35, d["rail_z"] + 0.35), (x * 0.9, curve[8][0] - 0.12, z0 + h * 0.62), 0.03, "Frame", 10)
        b.disc((x * 0.9, curve[3][0] - 0.12, z0 + h * 0.3), (1, 0, 0), 0.05, 0.06, "Engine", 10)
    for i in range(10):
        x = -w + 0.12 + i * (2 * w - 0.24) / 9
        b.disc((x, curve[6][0] + 0.004, curve[6][1]), (0, 1, 0.3), 0.012, 0.01, "Engine", 6)


def _plate(b, bottom_a, bottom_b, top_a, top_b, thickness, material):
    a0, b0, a1, b1 = (Vector(p) for p in (bottom_a, bottom_b, top_a, top_b))
    along = b0 - a0
    up = a1 - a0
    normal = along.cross(up).normalized()
    if normal.y < 0:
        normal = -normal
    back = -normal * thickness
    bottom = [a0, b0, b0 + back, a0 + back]
    top = [a1, b1, b1 + back, a1 + back]
    area = sum(bottom[i].x * bottom[(i + 1) % 4].y - bottom[(i + 1) % 4].x * bottom[i].y for i in range(4))
    if area < 0:
        bottom = [bottom[0], bottom[3], bottom[2], bottom[1]]
        top = [top[0], top[3], top[2], top[1]]
    b.hexa([tuple(v) for v in bottom + top], material)


def ram_outline(d):
    nose_y = d["ram_nose_y"]
    wing_y = d["ram_wing_y"]
    w = d["ram_width"] / 2
    h = d["ram_height"]
    lean = d["ram_lean"]
    z0 = 0.08
    cup = 0.04
    points = []
    for i in range(5):
        t = i / 4
        x = w * t
        y = nose_y + (wing_y - nose_y) * t - cup * math.sin(math.pi * t)
        points.append((x, y))
    return points, z0, h, lean


def plow_ram_blade(b, d):
    points, z0, h, lean = ram_outline(d)
    t = 0.022
    for s in (-1, 1):
        for (x0, y0), (x1, y1) in zip(points, points[1:]):
            _plate(b, (s * x0, y0, z0), (s * x1, y1, z0), (s * x0, y0 - lean, z0 + h), (s * x1, y1 - lean, z0 + h), t, "Plow")


def plow_ram(b, d):
    points, z0, h, lean = ram_outline(d)
    nose_y = points[0][1]
    plow_ram_blade(b, d)
    b.hexa([(-0.03, nose_y + 0.03, z0 - 0.01), (0.03, nose_y + 0.03, z0 - 0.01), (0.03, nose_y - 0.06, z0 - 0.01), (-0.03, nose_y - 0.06, z0 - 0.01),
            (-0.03, nose_y + 0.03 - lean, z0 + h + 0.02), (0.03, nose_y + 0.03 - lean, z0 + h + 0.02), (0.03, nose_y - 0.06 - lean, z0 + h + 0.02), (-0.03, nose_y - 0.06 - lean, z0 + h + 0.02)], "Engine")
    for i, f in enumerate((0.2, 0.45, 0.7)):
        z = z0 + h * f
        base = Vector((0, nose_y + 0.03 - lean * f, z))
        length = 0.2 if i != 1 else 0.26
        b.lathe(base, (0, 1, 0), [(0.035, 0), (0.03, length * 0.3), (0.008, length), (0.0, length + 0.005)], "Engine", 8)
    for s in (-1, 1):
        for k, ((x0, y0), (x1, y1)) in enumerate(zip(points, points[1:])):
            for f in (0.35, 0.7):
                z = z0 + h * f
                pa = Vector((s * x1, y1 - lean * f, z))
                pb = Vector((s * x0, y0 - lean * f, z))
                tangent = (pa - pb).normalized()
                normal = Vector((-tangent.y, tangent.x, 0)) * (1 if s > 0 else -1)
                if normal.y < 0:
                    normal = -normal
                mid = (pa + pb) / 2
                if k in (1, 3) and f == 0.35:
                    b.lathe(mid + normal * 0.005, normal, [(0.025, 0), (0.02, 0.05), (0.004, 0.13), (0.0, 0.135)], "Engine", 6)
            x, y = points[k + 1]
            top = Vector((s * x, y - lean * 0.9 - 0.03, z0 + h * 0.9))
            bottom = Vector((s * x, y - 0.03, z0 + 0.02))
            b.prism([(bottom.y, bottom.z), (bottom.y - 0.16, bottom.z + 0.05), (top.y - 0.12, top.z - 0.05), (top.y, top.z)], s * x - 0.01, s * x + 0.01, "Plow")
        top_path = [(s * x, y - lean - 0.012, z0 + h + 0.012) for x, y in points]
        b.path(top_path, 0.018, "Frame", 8)
        bottom_path = [(s * x, y + 0.004, z0 + 0.01) for x, y in points]
        b.path(bottom_path, 0.02, "Engine", 8)
        ox, oy = points[-1]
        b.prism([(oy - 0.01, z0), (oy - 0.01 - lean, z0 + h), (oy - 0.25, z0 + h * 0.8), (oy - 0.2, z0 + 0.1)], s * ox - 0.006, s * ox + 0.006, "Plow")
        for f in (0.3, 0.62):
            strip = [(s * x, y + 0.012 - lean * f, z0 + h * f) for x, y in points]
            b.path(strip, 0.012, "Plow", 6)
    rail_z = d["rail_z"]
    fy = d["front_y"]
    mount_y = points[2][1] - lean * 0.35 - 0.06
    for x in (-0.45, 0.45):
        b.tube((x, fy + 0.03, rail_z), (x * 0.95, mount_y, z0 + h * 0.35), 0.04, "Frame", 10)
        b.tube((x, fy + 0.03, rail_z + 0.05), (x * 0.55, points[1][1] - lean * 0.75 - 0.06, z0 + h * 0.75), 0.028, "Frame", 10)
        b.box((x, fy + 0.04, rail_z), (0.12, 0.025, 0.13), "Engine")
    b.tube((-0.43, mount_y + 0.02, z0 + h * 0.35), (0.43, mount_y + 0.02, z0 + h * 0.35), 0.03, "Frame", 10)


def wheel_preview(b, d):
    for x in (-d["wheel_x"], d["wheel_x"]):
        for y in (d["wheel_front_y"], d["wheel_rear_y"]):
            r = d["wheel_radius"]
            b.lathe((x - 0.12, y, r), (1, 0, 0), [(r * 0.55, 0), (r * 0.92, 0), (r, 0.03), (r, 0.21), (r * 0.92, 0.24), (r * 0.55, 0.24)], "Tire", 24)
            b.disc((x, y, r), (1, 0, 0), r * 0.55, 0.18, "Gauge", 16)


def body(b, d):
    rz = d["rail_z"]
    rx = d["rail_x"]
    fy = d["front_y"]
    ry = d["rear_y"]
    hf = d["hoop_front_y"]
    hr = d["hoop_rear_y"]
    top = d["roof_z"]
    cw = d["cage_half"]
    fz = d["floor_z"]

    for s in (-1, 1):
        b.bent([(s * rx * 0.75, fy, rz + 0.05), (s * rx, fy - 0.45, rz), (s * rx, ry + 0.4, rz), (s * rx * 0.8, ry, rz + 0.12)], 0.04, "Frame", 0.2, 12)
    for y in (fy, fy - 0.45, hf, 0.0, hr, ry + 0.4, ry):
        x = rx * (0.75 if y == fy else 0.8 if y == ry else 1)
        b.tube((-x, y, rz + (0.05 if y == fy else 0.12 if y == ry else 0)), (x, y, rz + (0.05 if y == fy else 0.12 if y == ry else 0)), 0.032, "Frame", 10)

    for s in (-1, 1):
        b.bent([(s * rx, hf + 0.1, rz), (s * cw, hf, 0.75), (s * (cw - 0.04), hf - 0.32, top), (s * 0.45, hr + 0.1, top), (s * (cw - 0.02), hr, top - 0.05), (s * cw, hr, 0.62), (s * rx, hr - 0.05, rz)], 0.035, "Frame", 0.16, 12)
        b.bent([(s * cw, hf, 0.75), (s * 0.42, fy - 0.45, 0.82), (s * 0.35, fy - 0.05, 0.62), (s * 0.3, fy, rz + 0.05)], 0.03, "Frame", 0.14, 10)
        b.bent([(s * cw, hr, 0.95), (s * 0.5, ry + 0.35, 0.95), (s * 0.45, ry + 0.05, 0.6), (s * rx * 0.8, ry, rz + 0.12)], 0.03, "Frame", 0.12, 10)
        b.tube((s * cw, hf - 0.05, 0.7), (s * cw, hr + 0.05, 0.66), 0.03, "Frame", 10)
        b.tube((s * rx, 0.0, rz), (s * cw, hf - 0.05, 0.7), 0.022, "Frame", 8)
        b.tube((s * rx, 0.0, rz), (s * cw, hr + 0.05, 0.66), 0.022, "Frame", 8)
    b.bent([(-(cw - 0.04), hf - 0.32, top), (0, hf - 0.36, top + 0.04), (cw - 0.04, hf - 0.32, top)], 0.035, "Frame", 0.4, 12)
    b.bent([(-(cw - 0.02), hr, top - 0.05), (0, hr, top), (cw - 0.02, hr, top - 0.05)], 0.035, "Frame", 0.4, 12)
    b.tube((-cw, hr, 0.95), (cw, hr, 0.95), 0.03, "Frame", 10)
    b.tube((-cw, hr, 0.95), (cw - 0.02, hr, top - 0.05), 0.024, "Frame", 8)
    b.tube((-cw, hf, 0.75), (cw, hf, 0.75), 0.03, "Frame", 10)
    for x in (-0.25, 0.25):
        b.tube((x, hf - 0.33, top + 0.03), (x, hr, top), 0.02, "Frame", 8)
    for y in (hf - 0.6, hr + 0.3):
        b.tube((-0.45, y, top + 0.01), (0.45, y, top + 0.01), 0.018, "Frame", 8)

    for s in (-1, 1):
        x = s * 0.28
        y = hf - 0.3
        b.lathe((x, y - 0.04, top + 0.14), (0, 1, 0), [(0.0, -0.08), (0.07, -0.07), (0.1, -0.02), (0.11, 0.04), (0.1, 0.06)], "Engine", 20)
        b.disc((x, y + 0.065, top + 0.14), (0, 1, 0), 0.095, 0.015, "Lens", 20)
        b.tube((x, y - 0.06, top + 0.03), (x, y - 0.06, top + 0.08), 0.015, "Engine", 6)

    crate = temp_object("crate", lambda c: c.box((-0.12, hr + 0.38, top + 0.14), (0.62, 0.36, 0.24), "Crate"))
    bevel(crate, 0.012, 2, 40)
    b.absorb(bake(crate))
    b.box((-0.12, hr + 0.38, top + 0.265), (0.64, 0.38, 0.015), "Crate")
    for dx in (-0.25, 0.25):
        b.box((-0.12 + dx, hr + 0.56, top + 0.18), (0.08, 0.02, 0.04), "Engine")
    r = 0.3
    b.lathe((0.32, hr + 0.15, top + 0.04), (0, 0, 1), [(r * 0.5, 0), (r * 0.9, 0), (r, 0.03), (r, 0.18), (r * 0.9, 0.21), (r * 0.5, 0.21)], "Tire", 24)
    b.disc((0.32, hr + 0.15, top + 0.11), (0, 0, 1), r * 0.5, 0.12, "Engine", 16)
    for y in (hr + 0.05, hr + 0.25):
        b.strip([(0.0, y, top + 0.02), (0.3, y, top + 0.26), (0.62, y, top + 0.02)], 0.03, 0.004, "SeatDark", (0, 1, 0))

    b.box((0, -0.1, fz), (2 * rx + 0.06, 1.7, 0.02), "Floor")
    b.box((0, fy - 0.3, rz + 0.06), (2 * rx * 0.85, 0.5, 0.02), "Floor")
    for s in (-1, 1):
        bucket_seat(b, s * d["seat_x"], d["seat_y"], fz + 0.08)

    b.tube((-cw + 0.02, hf - 0.02, 0.76), (cw - 0.02, hf - 0.02, 0.76), 0.022, "Frame", 8)
    plate = temp_object("dash", lambda c: c.box((-0.32, hf - 0.04, 0.8), (0.46, 0.03, 0.13), "Engine"))
    bevel(plate, 0.01, 2, 40)
    b.absorb(bake(plate))
    for i, gx in enumerate((-0.47, -0.32, -0.17)):
        b.disc((gx, hf - 0.06, 0.81), (0, 1, 0), 0.04, 0.012, "Gauge", 14, "Engine")
    b.tube((-0.33, hf - 0.05, 0.82), (-0.33, 0.34, 0.89), 0.022, "Engine", 8)

    ey = ry + 0.4
    block = temp_object("engine", lambda c: c.box((0, ey + 0.05, rz + 0.25), (0.5, 0.55, 0.38), "Engine"))
    bevel(block, 0.03, 2, 40)
    b.absorb(bake(block))
    for i in range(6):
        b.box((0, ey - 0.18 + i * 0.09, rz + 0.46), (0.42, 0.03, 0.05), "Engine")
    b.lathe((0.22, ey + 0.12, rz + 0.5), (0, 0, 1), [(0.0, 0), (0.12, 0), (0.12, 0.09), (0.0, 0.09)], "Frame", 16)
    b.disc((-0.18, ey - 0.25, rz + 0.3), (0, 1, 0), 0.13, 0.05, "Engine", 16)
    b.bent([(0.18, ey - 0.1, rz + 0.2), (0.42, ey - 0.25, rz + 0.18), (0.42, ry - 0.05, rz + 0.25), (0.42, ry - 0.1, rz + 0.45)], 0.03, "Engine", 0.1, 8)
    for s in (-1, 1):
        b.box((s * 0.45, ry + 0.02, rz + 0.2), (0.12, 0.03, 0.06), "Red")
    b.bent([(-0.5, ry - 0.05, rz + 0.12), (-0.55, ry - 0.12, rz + 0.12), (0.55, ry - 0.12, rz + 0.12), (0.5, ry - 0.05, rz + 0.12)], 0.035, "Frame", 0.06, 10)

    for s in (-1, 1):
        x = s * d["wheel_x"]
        for y in (d["wheel_front_y"], d["wheel_rear_y"]):
            b.bent([(s * rx, y - 0.15, rz), (x * 0.85, y - 0.15, 0.32), (x * 0.85, y + 0.15, 0.32), (s * rx, y + 0.15, rz)], 0.02, "Engine", 0.05, 8)
    for s in (-1, 1):
        b.disc((s * 0.2, fy - 0.1, rz + 0.12), (0, 1, 0), 0.05, 0.06, "Lens", 12, "Engine")

    for x in (-0.45, 0.45):
        b.box((x, fy + 0.01, rz), (0.14, 0.03, 0.16), "Engine")
        for z in (rz - 0.045, rz + 0.045):
            b.disc((x, fy + 0.03, z), (0, 1, 0), 0.016, 0.012, "Frame", 8)


def reinforcing_material(b, d=None):
    plates = [((0.0, 0.0), 0.0, 0.0), ((0.02, -0.015), 0.01, 4.0), ((-0.015, 0.01), 0.02, -6.0)]
    for i, ((dx, dy), dz, angle) in enumerate(plates):
        rot = Matrix.Rotation(math.radians(angle), 3, "Z")
        b.box((dx, dy, 0.006 + i * 0.011), (0.56, 0.36, 0.009), "Plow", rot=rot)
        for sx, sy in ((-0.24, -0.14), (0.24, -0.14), (-0.24, 0.14), (0.24, 0.14)):
            p = rot @ Vector((sx, sy, 0))
            b.disc((dx + p.x, dy + p.y, 0.012 + i * 0.011), (0, 0, 1), 0.012, 0.004, "Engine", 8)
    for x in (-0.16, 0.16):
        b.path([(x, -0.19, 0.0), (x, -0.19, 0.04), (x, 0.0, 0.043), (x, 0.19, 0.04), (x, 0.19, 0.0), (x, 0.0, -0.004), (x, -0.19, 0.0)], 0.004, "Engine", 5)
    b.box((0.0, 0.0, 0.045), (0.08, 0.04, 0.012), "Engine")
