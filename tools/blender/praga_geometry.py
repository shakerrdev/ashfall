import math

from mathutils import Matrix, Vector

from mesh_kit import bake, basis, bevel, cut, temp_object

PREVIEW_COLORS = {
    "Cab": (0.33, 0.27, 0.08, 1),
    "CabDark": (0.05, 0.05, 0.045, 1),
    "BarrelA": (0.45, 0.08, 0.04, 1),
    "BarrelB": (0.55, 0.42, 0.06, 1),
    "BarrelC": (0.12, 0.2, 0.32, 1),
    "Truss": (0.5, 0.12, 0.05, 1),
    "Wood": (0.42, 0.3, 0.18, 1),
    "Steel": (0.08, 0.08, 0.08, 1),
    "Seat": (0.1, 0.07, 0.04, 1),
    "Interior": (0.07, 0.08, 0.06, 1),
    "Console": (0.18, 0.45, 0.4, 1),
    "Gauge": (0.9, 0.88, 0.8, 1),
    "Glass": (0.6, 0.7, 0.75, 1),
    "Lens": (1.0, 0.95, 0.8, 1),
    "Blade": (0.06, 0.06, 0.06, 1),
    "TailBlade": (0.2, 0.4, 0.6, 1),
    "Rubber": (0.02, 0.02, 0.02, 1),
}


def deck_top(d):
    return 2 * d["barrel_radius"] + d["frame_height"]


def barrel(b, center, axis, d, material):
    r = d["barrel_radius"]
    half = d["barrel_length"] / 2
    profile = [
        (r - 0.035, -half + 0.012), (r - 0.012, -half), (r, -half + 0.012), (r, -half + 0.03),
        (r - 0.006, -half + 0.05), (r - 0.006, -half * 0.36 - 0.03), (r + 0.012, -half * 0.36 - 0.012),
        (r + 0.012, -half * 0.36 + 0.012), (r - 0.006, -half * 0.36 + 0.03), (r - 0.006, half * 0.36 - 0.03),
        (r + 0.012, half * 0.36 - 0.012), (r + 0.012, half * 0.36 + 0.012), (r - 0.006, half * 0.36 + 0.03),
        (r - 0.006, half - 0.05), (r, half - 0.03), (r, half - 0.012), (r - 0.012, half), (r - 0.035, half - 0.012),
    ]
    b.lathe(center, axis, profile, material, 28)
    ax = Vector(axis).normalized()
    c = Vector(center)
    _, u, v = basis(ax)
    for sign in (-1, 1):
        b.disc(c + ax * sign * (half - 0.02), ax, r - 0.03, 0.012, material, 28)
        b.disc(c + ax * sign * (half - 0.005) + u * r * 0.55, ax, 0.035, 0.02, "Steel", 10)
        b.disc(c + ax * sign * (half - 0.005) - u * r * 0.55 + v * 0.05, ax, 0.022, 0.016, "Steel", 8)


def pontoons(b, d):
    r = d["barrel_radius"]
    gap = 0.025
    materials = ["BarrelA", "BarrelB", "BarrelC", "BarrelB"]
    k = 0
    for x in (-d["pontoon_x"], d["pontoon_x"]):
        n = d["barrels_per_side"]
        total = n * d["barrel_length"] + (n - 1) * gap
        start = d["pontoon_center_y"] - total / 2 + d["barrel_length"] / 2
        for i in range(n):
            y = start + i * (d["barrel_length"] + gap)
            barrel(b, (x, y, r), (0, 1, 0), d, materials[k % len(materials)])
            k += 1
        for i in range(n):
            y = start + i * (d["barrel_length"] + gap)
            for t in (-0.22, 0.22):
                b.lathe((x, y + t, r), (0, 1, 0), [(r + 0.016, -0.02), (r + 0.016, 0.02)], "Steel", 28, True, False, False)
        b.tube((x, start - d["barrel_length"] / 2 - 0.05, r), (x, start + (n - 1) * (d["barrel_length"] + gap) + d["barrel_length"] / 2 + 0.05, r), 0.02, "Steel", 6)


def frame(b, d):
    r = d["barrel_radius"]
    top = 2 * r
    deck = deck_top(d)
    px = d["pontoon_x"]
    for y in d["cross_beams"]:
        b.box((0, y, top + 0.05), (2 * px + 0.25, 0.1, 0.1), "Steel")
        for x in (-px, px):
            b.path([(x - 0.18, y, top + 0.02), (x - r * 0.75, y, r * 0.75), (x, y, -0.005), (x + r * 0.75, y, r * 0.75), (x + 0.18, y, top + 0.02)], 0.012, "Steel", 6)
            b.box((x, y, top + 0.005), (0.3, 0.12, 0.02), "Steel")
    for x in (-0.72, 0.72):
        b.box((x, (d["cross_beams"][0] + d["cross_beams"][-1]) / 2, deck - 0.05), (0.09, d["cross_beams"][-1] - d["cross_beams"][0] + 0.3, 0.1), "Steel")
    for x in (-px + 0.1, px - 0.1):
        b.tube((x, d["cross_beams"][0], top + 0.1), (x * 0.6, d["cross_beams"][1], deck - 0.02), 0.025, "Truss", 6)


def cab_profile(d):
    floor = deck_top(d)
    back = d["cab_back"]
    front = d["cab_front"]
    nose = d["nose_front"]
    roof = floor + d["cab_height"]
    belt = floor + d["belt_height"]
    return [
        (back, floor), (nose - 0.08, floor), (nose, floor + 0.12), (nose, belt - 0.15), (nose - 0.12, belt - 0.02),
        (front + 0.04, belt + 0.05), (front - 0.22, roof - 0.12), (front - 0.38, roof), (back + 0.1, roof), (back, roof - 0.1),
    ]


def cab_shell(d):
    w = d["cab_width"] / 2
    floor = deck_top(d)
    roof = floor + d["cab_height"]
    belt = floor + d["belt_height"]
    back = d["cab_back"]
    front = d["cab_front"]
    nose = d["nose_front"]
    outline = cab_profile(d)
    shell = temp_object("cab_shell", lambda b: b.prism(outline, -w, w, "Cab"))
    bevel(shell, 0.09, 4, 25)
    shell = bake(shell)

    inner_obj = temp_object("cab_inner", lambda b: b.prism(
        [(back + 0.05, floor + 0.04), (nose - 0.15, floor + 0.04), (nose - 0.07, belt - 0.2), (front - 0.02, belt), (front - 0.25, roof - 0.16), (front - 0.38, roof - 0.05), (back + 0.12, roof - 0.05), (back + 0.05, roof - 0.12)],
        -w + 0.045, w - 0.045, "Interior"))
    cut(shell, inner_obj)

    tilt = math.atan2(0.26, roof - 0.12 - belt - 0.05)
    shield_center_y = (front + 0.04 + front - 0.22) / 2 - 0.02
    shield_center_z = (belt + 0.05 + roof - 0.12) / 2
    for x in (-w * 0.48, w * 0.48):
        win = temp_object("shield", lambda b, x=x: b.box((x, shield_center_y, shield_center_z), (w * 0.9, 0.4, roof - belt - 0.3), "Cab", rot=Matrix.Rotation(-tilt, 3, "X")))
        bevel(win, 0.08, 4, 60)
        cut(shell, bake(win))
    for s in (-1, 1):
        side = temp_object("side_window", lambda b, s=s: b.box((s * w, (back + front) / 2 + 0.05, (belt + roof) / 2 + 0.04), (0.4, front - back - 0.42, roof - belt - 0.24), "Cab"))
        bevel(side, 0.1, 4, 60)
        cut(shell, bake(side))
    rear = temp_object("rear_window", lambda b: b.box((0, back, (belt + roof) / 2 + 0.05), (w * 1.2, 0.4, roof - belt - 0.32), "Cab"))
    bevel(rear, 0.06, 3, 60)
    cut(shell, bake(rear))
    return bake(shell)


def cab_details(b, d):
    w = d["cab_width"] / 2
    floor = deck_top(d)
    roof = floor + d["cab_height"]
    belt = floor + d["belt_height"]
    back = d["cab_back"]
    front = d["cab_front"]
    nose = d["nose_front"]

    for i in range(7):
        x = -0.42 + i * 0.14
        b.box((x, nose + 0.005, floor + 0.28 + 0.2), (0.05, 0.03, 0.5), "CabDark")
    b.box((0, nose + 0.01, floor + 0.23), (0.98, 0.03, 0.04), "Cab")
    b.box((0, nose + 0.01, floor + 0.73), (0.98, 0.03, 0.04), "Cab")
    for s in (-1, 1):
        b.lathe((s * (w - 0.24), nose - 0.02, floor + 0.55), (0, 1, 0), [(0.0, 0.1), (0.1, 0.1), (0.13, 0.06), (0.13, -0.02), (0.11, -0.08)], "Steel", 20)
        b.disc((s * (w - 0.24), nose + 0.075, floor + 0.55), (0, 1, 0), 0.1, 0.02, "Lens", 20)
        b.bent([(s * (w - 0.05), front - 0.02, roof - 0.3), (s * (w + 0.22), front + 0.08, roof - 0.32), (s * (w + 0.26), front + 0.05, roof - 0.5)], 0.012, "Steel", 0.04, 6)
        b.box((s * (w + 0.27), front + 0.04, roof - 0.6), (0.06, 0.18, 0.24), "CabDark")
        b.box((s * (w + 0.004), (back + front) / 2 - 0.02, belt - 0.03), (0.03, 0.16, 0.035), "Steel")
        for z in (belt - 0.35, roof - 0.35):
            b.box((s * (w + 0.01), front - 0.06, z), (0.035, 0.06, 0.12), "Steel")
        b.box((s * (w + 0.01), (back + front) / 2 - 0.02, (floor + roof) / 2 - 0.1), (0.015, front - back - 0.18, 0.012), "CabDark")
        b.box((s * (w + 0.01), front - 0.04, (floor + roof) / 2 - 0.1), (0.015, 0.012, roof - floor - 0.25), "CabDark")
        b.box((s * (w + 0.01), back + 0.12, (floor + roof) / 2 - 0.1), (0.015, 0.012, roof - floor - 0.25), "CabDark")
        b.box((s * (w - 0.05), (back + front) / 2, floor - 0.06), (0.32, front - back - 0.2, 0.025), "Steel")
        b.box((s * (w + 0.06), (back + front) / 2 + 0.1, floor - 0.25), (0.22, 0.4, 0.02), "Steel")
        b.tube((s * (w - 0.02), (back + front) / 2 + 0.1 - 0.15, floor - 0.06), (s * (w + 0.12), (back + front) / 2 + 0.1 - 0.15, floor - 0.25), 0.012, "Steel", 6)
        b.tube((s * (w - 0.02), (back + front) / 2 + 0.1 + 0.15, floor - 0.06), (s * (w + 0.12), (back + front) / 2 + 0.1 + 0.15, floor - 0.25), 0.012, "Steel", 6)
    for x in (-w * 0.48, w * 0.48):
        b.bent([(x + 0.2, front + 0.05, belt + 0.08), (x - 0.05, front - 0.05, belt + 0.45)], 0.008, "Steel", 0.0, 6)
    b.box((0, front + 0.02, belt + 0.03), (w * 2 - 0.1, 0.06, 0.05), "Cab")
    b.box((0, nose + 0.03, floor + 0.08), (w * 2 + 0.05, 0.1, 0.12), "Steel")

    for i in range(9):
        z = floor + 0.85 + i * 0.1
        if z > roof - 0.15:
            break
        b.box((0, back + 0.02, z), (w * 2 - 0.12, 0.03, 0.09), "Wood")
    for x in (-w + 0.15, 0, w - 0.15):
        b.box((x, back - 0.005, floor + 0.85 + 0.4), (0.07, 0.03, 0.85), "Wood")

    b.box((0, (back + front) / 2, floor + 0.02), (w * 2 - 0.1, front - back - 0.1, 0.04), "Interior")
    seat_y = d["seat_y"]
    for s in (-1, 1):
        x = s * d["seat_x"]
        b.box((x, seat_y - 0.05, floor + 0.2), (0.48, 0.46, 0.36), "Interior")
        cushion = temp_object("cushion", lambda c, x=x: c.box((x, seat_y + 0.02, floor + 0.43), (0.5, 0.52, 0.12), "Seat"))
        bevel(cushion, 0.04, 3, 40)
        b.absorb(bake(cushion))
        backrest = temp_object("backrest", lambda c, x=x: c.box((x, seat_y - 0.27, floor + 0.85), (0.5, 0.12, 0.72), "Seat", tilt_x=-12))
        bevel(backrest, 0.05, 3, 40)
        b.absorb(bake(backrest))

    console_y = front - 0.1
    console = temp_object("console", lambda c: c.hexa([
        (-0.36, console_y - 0.28, floor + 0.5), (0.36, console_y - 0.28, floor + 0.5), (0.36, console_y, floor + 0.5), (-0.36, console_y, floor + 0.5),
        (-0.36, console_y - 0.2, floor + 0.78), (0.36, console_y - 0.2, floor + 0.78), (0.36, console_y, floor + 0.82), (-0.36, console_y, floor + 0.82)], "Console"))
    bevel(console, 0.02, 2, 40)
    b.absorb(bake(console))
    b.box((0, console_y - 0.1, floor + 0.25), (0.26, 0.2, 0.5), "Console")
    slope = Vector((0, 0.08, 0.28)).normalized()
    face_normal = Vector((0, -0.28, 0.08)).normalized()
    for i, (gx, gz) in enumerate([(-0.24, 0.19), (-0.08, 0.19), (0.08, 0.19), (0.24, 0.19), (-0.16, 0.07), (0.0, 0.07), (0.16, 0.07)]):
        center = Vector((gx, console_y - 0.28, floor + 0.5)) + slope * gz * 1.0 + face_normal * 0.005
        b.disc(center, face_normal, 0.05 if i < 4 else 0.036, 0.02, "Gauge", 16, "Steel")
    for s in (-1, 1):
        x = s * d["seat_x"]
        b.tube((x, d["seat_y"] + 0.05, floor + 0.05), (x, d["seat_y"] + 0.42, floor + 0.62), 0.018, "Steel", 8)
        b.ball((x, d["seat_y"] + 0.43, floor + 0.64), 0.035, "Rubber")


def mast(b, d):
    floor = deck_top(d)
    roof = floor + d["cab_height"]
    hub = Vector(d["rotor_hub"])
    base_z = hub.z - 0.55
    legs = [(-0.75, d["cab_back"] + 0.2), (0.75, d["cab_back"] + 0.2), (-0.65, d["cab_back"] - 0.9), (0.65, d["cab_back"] - 0.9)]
    tops = [(hub.x + sx * 0.12, hub.y + sy * 0.12) for sx, sy in ((-1, 1), (1, 1), (-1, -1), (1, -1))]
    for (x, y), (tx, ty) in zip(legs, tops):
        z0 = roof + 0.02 if y > d["cab_back"] else floor + 0.65
        b.tube((x, y, z0), (tx, ty, base_z), 0.035, "Truss", 8)
    for f in (0.35, 0.7):
        ring = []
        for (x, y), (tx, ty) in zip(legs, tops):
            z0 = roof + 0.02 if y > d["cab_back"] else floor + 0.65
            ring.append(Vector((x, y, z0)).lerp(Vector((tx, ty, base_z)), f))
        for a, c in ((0, 1), (1, 3), (3, 2), (2, 0)):
            b.tube(ring[a], ring[c], 0.018, "Truss", 6)
        if f == 0.35:
            low = ring
    for a, c in ((0, 1), (1, 3), (3, 2), (2, 0)):
        x0, y0 = legs[a]
        z0 = roof + 0.02 if y0 > d["cab_back"] else floor + 0.65
        b.tube((x0, y0, z0), low[c], 0.014, "Truss", 6)
    b.box((hub.x, hub.y, base_z + 0.02), (0.36, 0.36, 0.05), "Steel")
    b.lathe((hub.x, hub.y, base_z + 0.04), (0, 0, 1), [(0.0, 0), (0.17, 0), (0.17, 0.05), (0.15, 0.07), (0.15, 0.24), (0.11, 0.28), (0.06, 0.3)], "Steel", 18)
    b.tube((hub.x, hub.y, base_z + 0.3), (hub.x, hub.y, hub.z - 0.1), 0.045, "Steel", 12)
    b.lathe((hub.x, hub.y, hub.z - 0.22), (0, 0, 1), [(0.0, 0), (0.14, 0), (0.14, 0.025), (0.0, 0.025)], "Steel", 18)
    for k in range(3):
        a = 2 * math.pi * k / 3
        p = Vector((hub.x + math.cos(a) * 0.12, hub.y + math.sin(a) * 0.12, hub.z - 0.2))
        b.tube(p, p + Vector((0, 0, 0.12)), 0.01, "Steel", 6)

    eng_y = d["cab_back"] - 0.55
    eng_z = floor + 0.55
    b.lathe((0, eng_y - 0.42, eng_z), (0, 1, 0), [(0.28, 0), (0.29, 0.02), (0.29, 0.82), (0.28, 0.84)], "CabDark", 24)
    for sign in (0, 1):
        b.disc((0, eng_y - 0.42 + sign * 0.84, eng_z), (0, 1, 0), 0.26, 0.015, "CabDark", 24)
    for y in (eng_y - 0.3, eng_y + 0.3):
        b.bent([(-0.55, y, floor - 0.02), (-0.32, y, eng_z - 0.18), (0.32, y, eng_z - 0.18), (0.55, y, floor - 0.02)], 0.03, "Truss", 0.06, 8)
        b.lathe((0, y, eng_z), (0, 1, 0), [(0.3, -0.025), (0.3, 0.025)], "Steel", 24, True, False, False)
    block = temp_object("engine", lambda c: c.box((0, eng_y + 0.05, eng_z + 0.48), (0.46, 0.5, 0.36), "Steel"))
    bevel(block, 0.04, 2, 40)
    b.absorb(bake(block))
    for s in (-1, 1):
        for i in range(3):
            b.box((s * 0.3, eng_y - 0.1 + i * 0.15, eng_z + 0.5), (0.12, 0.1, 0.2), "Steel")
            for f in range(4):
                b.box((s * 0.37, eng_y - 0.1 + i * 0.15, eng_z + 0.42 + f * 0.05), (0.03, 0.11, 0.015), "Steel")
    b.disc((0, eng_y + 0.34, eng_z + 0.48), (0, 1, 0), 0.24, 0.04, "CabDark", 20)
    b.bent([(0.25, eng_y - 0.1, eng_z + 0.5), (0.45, eng_y - 0.35, eng_z + 0.55), (0.45, eng_y - 0.8, eng_z + 0.95)], 0.035, "Steel", 0.15, 10)
    b.tube((0, eng_y + 0.05, eng_z + 0.66), (hub.x, hub.y, base_z + 0.04), 0.03, "Steel", 8)

    side_y = d["cab_back"] - 0.35
    for i in range(4):
        b.box((d["cab_width"] / 2 - 0.05, side_y - 0.3 + i * 0.13 + 0.06, floor + 0.55), (0.04, 0.11, 0.9), "Wood")


def tail(b, d):
    floor = deck_top(d)
    t = Vector(d["tail_rotor"])
    start_y = d["cab_back"] - 0.9
    top_z = floor + 1.15
    low_z = floor + 0.2
    end = Vector((0, t.y + 0.3, t.z))
    segments = d["tail_segments"]
    nodes = []
    for i in range(segments + 1):
        f = i / segments
        half = 0.42 * (1 - f) + 0.07 * f
        top = Vector((0, start_y, top_z)).lerp(end + Vector((0, 0, 0.05)), f)
        low = Vector((0, start_y, low_z)).lerp(end - Vector((0, 0, 0.05)), f)
        nodes.append((top + Vector((-half, 0, 0)), top + Vector((half, 0, 0)), low))
    for a, c in zip(nodes, nodes[1:]):
        for k in range(3):
            b.tube(a[k], c[k], 0.03, "Truss", 6)
        b.tube(a[0], c[2], 0.016, "Truss", 5)
        b.tube(a[1], c[2], 0.016, "Truss", 5)
        b.tube(a[2], c[0], 0.016, "Truss", 5)
        b.tube(a[0], c[1], 0.014, "Truss", 5)
    for n in nodes:
        b.tube(n[0], n[1], 0.016, "Truss", 5)
        b.tube(n[0], n[2], 0.016, "Truss", 5)
        b.tube(n[1], n[2], 0.016, "Truss", 5)
    b.tube(Vector((0, start_y + 0.4, floor + 0.65)), nodes[0][2], 0.03, "Truss", 6)
    b.tube((0, start_y + 0.6, floor + 1.25), (0, t.y + 0.5, t.z + 0.03), 0.012, "Steel", 6)
    gear = t + Vector((0.12, 0.05, 0))
    b.lathe(gear - Vector((0.12, 0, 0)), (1, 0, 0), [(0.0, 0), (0.07, 0), (0.08, 0.06), (0.06, 0.16), (0.0, 0.17)], "Steel", 14)
    b.tube(end, gear, 0.03, "Steel", 8)
    fin = temp_object("fin", lambda c: c.prism([(t.y + 0.55, t.z - 0.05), (t.y - 0.05, t.z + 0.05), (t.y - 0.25, t.z + 0.7), (t.y + 0.05, t.z + 0.72)], -0.012, 0.012, "Truss"))
    bevel(fin, 0.008, 1, 40)
    b.absorb(bake(fin))
    b.bent([(0, t.y + 0.4, t.z - 0.05), (0, t.y + 0.2, t.z - 0.7), (0, t.y - 0.15, t.z - 0.85)], 0.015, "Steel", 0.1, 6)


def body(b, d):
    pontoons(b, d)
    frame(b, d)
    b.absorb(cab_shell(d))
    cab_details(b, d)
    mast(b, d)
    tail(b, d)


def main_rotor(b, d):
    hub = Vector(d["rotor_hub"])
    radius = d["rotor_diameter"] / 2
    blades = d["rotor_blades"]
    b.lathe(hub - Vector((0, 0, 0.12)), (0, 0, 1), [(0.0, 0), (0.09, 0), (0.1, 0.04), (0.1, 0.16), (0.07, 0.2), (0.0, 0.21)], "Steel", 18)
    for k in range(blades):
        a = 2 * math.pi * k / blades + math.radians(15)
        dvec = Vector((math.cos(a), math.sin(a), 0))
        side = Vector((-dvec.y, dvec.x, 0))
        b.box(tuple(hub + dvec * 0.2), (0.12, 0.12, 0.07), "Steel", rot=Matrix.Rotation(a, 3, "Z"))
        b.tube(hub + dvec * 0.1, hub + dvec * 0.36, 0.025, "Steel", 8)
        chord = d["blade_chord"]
        stations = [0.36, 0.5, radius * 0.75, radius - 0.08, radius]
        rows = []
        for i, s in enumerate(stations):
            c = chord * (0.6 if i == 0 else 1.0 if s < radius - 0.1 else 0.85)
            droop = 0.06 * (s / radius) ** 2
            center = hub + dvec * s - Vector((0, 0, droop))
            th = 0.035 * (1 - 0.5 * s / radius)
            rows.append([center - side * c * 0.35, center + side * c * 0.65 + Vector((0, 0, th * 0.2)), center + side * c * 0.15 + Vector((0, 0, th)), center - side * c * 0.3 + Vector((0, 0, th * 0.6))])
        verts = [[b.bm.verts.new(p) for p in row] for row in rows]
        for r0, r1 in zip(verts, verts[1:]):
            for j in range(4):
                jj = (j + 1) % 4
                b.face([r0[j], r0[jj], r1[jj], r1[j]], "Blade", True)
        b.face(list(reversed(verts[0])), "Blade", False)
        b.face(verts[-1], "Blade", False)
        tip = hub + dvec * (radius - 0.3) - Vector((0, 0, 0.05))
        b.box(tuple(tip + Vector((0, 0, 0.02))), (0.3, chord * 0.9, 0.005), "BarrelB", rot=Matrix.Rotation(a, 3, "Z"))


def tail_rotor(b, d):
    t = Vector(d["tail_rotor"])
    radius = d["tail_rotor_diameter"] / 2
    b.lathe(t - Vector((0.06, 0, 0)), (1, 0, 0), [(0.0, 0), (0.05, 0), (0.06, 0.03), (0.05, 0.1), (0.0, 0.12)], "Steel", 12)
    for k in range(2):
        a = math.pi * k + math.radians(20)
        dvec = Vector((0, math.cos(a), math.sin(a)))
        side = Vector((0, -dvec.z, dvec.y))
        rows = []
        for s, c in ((0.05, 0.08), (0.12, 0.13), (radius * 0.85, 0.14), (radius, 0.1)):
            center = t + dvec * s + Vector((0.02, 0, 0))
            rows.append([center - side * c * 0.4, center + side * c * 0.6, center + side * c * 0.1 + Vector((0.018, 0, 0)), center - side * c * 0.3 + Vector((0.012, 0, 0))])
        verts = [[b.bm.verts.new(p) for p in row] for row in rows]
        for r0, r1 in zip(verts, verts[1:]):
            for j in range(4):
                jj = (j + 1) % 4
                b.face([r0[j], r0[jj], r1[jj], r1[j]], "TailBlade", True)
        b.face(list(reversed(verts[0])), "TailBlade", False)
        b.face(verts[-1], "TailBlade", False)


def colliders(d):
    r = d["barrel_radius"]
    floor = deck_top(d)
    w = d["cab_width"] / 2
    t = Vector(d["tail_rotor"])
    hub = Vector(d["rotor_hub"])
    out = []
    n = d["barrels_per_side"]
    length = n * d["barrel_length"] + (n - 1) * 0.025
    for i, x in enumerate((-d["pontoon_x"], d["pontoon_x"])):
        out.append((f"UCX_Pontoon_{i + 1:02d}", "Vehicle", "metal", lambda b, x=x: b.lathe((x, d["pontoon_center_y"] - length / 2, r), (0, 1, 0), [(r, 0), (r, length)], "Steel", 12)))
    out.append(("UBX_Frame", "Vehicle", "metal", lambda b: b.box((0, (d["cross_beams"][0] + d["cross_beams"][-1]) / 2, 2 * r + 0.05), (2 * d["pontoon_x"] + 0.2, d["cross_beams"][-1] - d["cross_beams"][0] + 0.2, 0.12), "Steel")))
    out.append(("UBX_Cab", "Vehicle", "metal", lambda b: b.box((0, (d["cab_back"] + d["cab_front"]) / 2, floor + d["cab_height"] / 2), (2 * w, d["cab_front"] - d["cab_back"], d["cab_height"]), "Cab")))
    out.append(("UBX_Nose", "Vehicle", "metal", lambda b: b.box((0, (d["cab_front"] + d["nose_front"]) / 2, floor + d["belt_height"] / 2), (2 * w, d["nose_front"] - d["cab_front"], d["belt_height"]), "Cab")))
    out.append(("UBX_Engine", "Vehicle", "metal", lambda b: b.box((0, d["cab_back"] - 0.55, floor + 0.75), (1.0, 1.0, 1.0), "Steel")))
    out.append(("UBX_Mast", "Vehicle", "metal", lambda b: b.box((hub.x, hub.y - 0.2, (floor + d["cab_height"] + hub.z) / 2), (0.9, 1.0, hub.z - floor - d["cab_height"]), "Steel")))
    out.append(("UCX_Tail", "Vehicle", "metal", lambda b: b.hexa([
        (-0.42, d["cab_back"] - 0.9, floor + 0.2), (0.42, d["cab_back"] - 0.9, floor + 0.2), (0.07, t.y + 0.3, t.z - 0.05), (-0.07, t.y + 0.3, t.z - 0.05),
        (-0.42, d["cab_back"] - 0.9, floor + 1.15), (0.42, d["cab_back"] - 0.9, floor + 1.15), (0.07, t.y + 0.3, t.z + 0.05), (-0.07, t.y + 0.3, t.z + 0.05)], "Truss")))
    out.append(("UCX_FG_Engine", "FireGeo", "engine", lambda b: b.box((0, d["cab_back"] - 0.5, floor + 1.03), (0.5, 0.55, 0.4), "Steel")))
    out.append(("UCX_FG_FuelTank", "FireGeo", "fuel", lambda b: b.lathe((0, d["cab_back"] - 0.97, floor + 0.55), (0, 1, 0), [(0.29, 0), (0.29, 0.84)], "Steel", 12)))
    return out
