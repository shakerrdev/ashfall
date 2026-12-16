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
    "Console": (0.11, 0.13, 0.12, 1),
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
    materials = ["BarrelB","Cab","CabDark","BarrelB","BarrelA","BarrelA","CabDark","Cab","BarrelA","BarrelB"]
    k = 0
    for x in (-d["pontoon_x"], d["pontoon_x"]):
        n = d["barrels_per_side"]
        total = n * d["barrel_length"] + (n - 1) * gap
        start = d["pontoon_center_y"] - total / 2 + d["barrel_length"] / 2
        for i in range(n):
            y = start + i * (d["barrel_length"] + gap)
            barrel(b, (x, y, r), (0, 1, 0), d, materials[k])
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
    for x in (-.72,.72):
        b.tube((x,-2.81,.64),(x,.91,.64),.034,"Steel",10)
        for y in (-.365,.734):
            b.box((x,y,.691),(.136,.17,.106),"CabDark")
    for x in (-1.05,1.05):
        b.tube((x,-3.04,.615),(x,1.29,.615),.019,"Truss",8)
    for y in (-3.04,1.29):
        b.tube((-1.05,y,.615),(1.05,y,.615),.019,"Truss",8)


def cab_profile(d):
    floor = deck_top(d)
    back = d["cab_back"]
    front = d["cab_front"]
    nose = d["nose_front"]
    roof = floor + d["cab_height"]
    belt = floor + d["belt_height"]
    return [
        (back, floor), (front-.02, floor), (front + 0.04, belt + 0.05), (front - 0.22, roof - 0.12), (front - 0.38, roof), (back + 0.1, roof), (back, roof - 0.1),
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
        [(back + 0.05, floor + 0.04), (front-.08,floor+.04),(front-.015,belt+.04), (front - 0.25, roof - 0.16), (front - 0.38, roof - 0.05), (back + 0.12, roof - 0.05), (back + 0.05, roof - 0.12)],
        -w + 0.045, w - 0.045, "Interior"))
    cut(shell, inner_obj)

    tilt = math.atan2(0.26, roof - 0.12 - belt - 0.05)
    shield_center_y = (front + 0.04 + front - 0.22) / 2 - 0.02
    shield_center_z = (belt + 0.05 + roof - 0.12) / 2
    for x in (-w * 0.48, w * 0.48):
        win = temp_object("shield", lambda b, x=x: b.box((x, shield_center_y, shield_center_z), (w * 0.9, 0.4, roof - belt - 0.3), "Cab", rot=Matrix.Rotation(tilt, 3, "X")))
        bevel(win, 0.08, 4, 60)
        cut(shell, bake(win))
    for s in (-1, 1):
        side = temp_object("side_window", lambda b, s=s: b.box((s * w, 0.205, 1.842), (0.4, 0.91, 0.59), "Cab"))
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

    from praga_finish import truck
    truck(b,d)
    b.box((0, (back + front) / 2, floor + 0.02), (w * 2 - 0.1, front - back - 0.1, 0.04), "Interior")
    seat_y = d["seat_y"]
    for s in (-1, 1):
        x = s * d["seat_x"]
        b.box((x, seat_y - 0.05, floor + 0.2), (0.48, 0.46, 0.36), "Interior")
        cushion = temp_object("cushion", lambda c, x=x: c.box((x, seat_y + 0.02, floor + 0.43), (0.5, 0.52, 0.12), "Seat"))
        bevel(cushion, 0.04, 3, 40)
        b.absorb(bake(cushion))
        backrest = temp_object("backrest", lambda c, x=x: c.box((x, seat_y - 0.27, floor + 0.85), (0.5, 0.12, 0.72), "Seat", tilt_x=10))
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


def body(b, d):
    from praga_finish import fittings
    from praga_airframe import structure, salvage
    pontoons(b,d)
    frame(b,d)
    start=len(b.bm.verts)
    b.absorb(cab_shell(d))
    cab_details(b,d)
    fittings(b,d)
    for v in list(b.bm.verts)[start:]:
        v.co.z=1.21+.884*(v.co.z-1.21)
    salvage(b)
    structure(b,d)


def main_rotor(b, d):
    hub = Vector(d["rotor_hub"])
    radius = d["rotor_diameter"] / 2
    blades = d["rotor_blades"]
    b.lathe(hub - Vector((0, 0, 0.12)), (0, 0, 1), [(0.001, 0), (0.09, 0), (0.1, 0.04), (0.1, 0.16), (0.07, 0.2), (0.001, 0.21)], "Steel", 18)
    from praga_finish import hub_detail
    hub_detail(b,hub)
    for k in range(blades):
        a = 2 * math.pi * k / blades + math.radians(-9)
        dvec = Vector((math.cos(a), math.sin(a), 0))
        side = Vector((-dvec.y, dvec.x, 0))
        b.box(tuple(hub + dvec * 0.2), (0.12, 0.12, 0.07), "Steel", rot=Matrix.Rotation(a, 3, "Z"))
        b.tube(hub + dvec * 0.1, hub + dvec * 0.36, 0.025, "Steel", 8)
        chord = d["blade_chord"]
        stations = [0.36, 0.5, radius * 0.75, radius - 0.32, radius]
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

def tail_rotor(b, d):
    t = Vector(d["tail_rotor"])
    radius = d["tail_rotor_diameter"] / 2
    b.lathe(t - Vector((0.06, 0, 0)), (1, 0, 0), [(0.001, 0), (0.05, 0), (0.06, 0.03), (0.05, 0.1), (0.001, 0.12)], "Steel", 12)
    b.disc(t+Vector((-.069,0,0)),(1,0,0),.044,.019,"Alloy",12)
    for k in range(3):
        a = math.tau/3 * k + math.radians(20)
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
                b.face([r0[j], r0[jj], r1[jj], r1[j]], "Blade", True)
        b.face(list(reversed(verts[0])), "Blade", False)
        b.face(verts[-1], "Blade", False)
