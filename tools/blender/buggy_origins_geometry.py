import math

from mathutils import Matrix, Vector

from mesh_kit import bake, bevel, temp_object
from buggy_geometry import bucket_seat, plow_dozer, plow_ram, plow_ram_blade, reinforcing_material

PREVIEW_COLORS = {
    "FrameGrey": (0.42, 0.38, 0.32, 1),
    "Plow": (0.42, 0.2, 0.09, 1),
    "Seat": (0.42, 0.05, 0.05, 1),
    "SeatDark": (0.05, 0.04, 0.04, 1),
    "Engine": (0.06, 0.06, 0.06, 1),
    "Floor": (0.3, 0.29, 0.27, 1),
    "Tire": (0.02, 0.02, 0.02, 1),
    "Lens": (1.0, 0.95, 0.8, 1),
    "Crate": (0.2, 0.24, 0.12, 1),
    "Gauge": (0.85, 0.84, 0.78, 1),
    "Red": (0.6, 0.02, 0.02, 1),
    "Barrel": (0.32, 0.07, 0.04, 1),
    "Wood": (0.55, 0.42, 0.28, 1),
    "Canister": (0.35, 0.36, 0.35, 1),
    "Frame": (0.33, 0.17, 0.08, 1),
}

__all__ = ["body", "engine_plates", "offroad_wheel", "plow_ram", "plow_ram_blade", "plow_dozer", "reinforcing_material", "wheel_preview", "PREVIEW_COLORS"]


def _engine(b, d):
    y0 = d["engine_y"]
    z0 = d["rail_z"] - 0.04
    block = temp_object("block", lambda c: c.box((0, y0, z0 + 0.16), (0.34, 0.58, 0.26), "Engine"))
    bevel(block, 0.02, 2, 40)
    b.absorb(bake(block))
    b.box((0, y0 - 0.02, z0 + 0.02), (0.36, 0.5, 0.06), "Engine")
    for s in (-1, 1):
        rot = Matrix.Rotation(math.radians(-s * 40), 3, "Y")
        head_center = Vector((s * 0.19, y0, z0 + 0.36))
        head = temp_object("head", lambda c, rot=rot, hc=head_center: c.box(tuple(hc), (0.14, 0.56, 0.12), "Engine", rot=rot))
        bevel(head, 0.015, 2, 40)
        b.absorb(bake(head))
        cover = rot @ Vector((0, 0, 0.075))
        b.box(tuple(head_center + cover), (0.1, 0.5, 0.03), "Red", rot=rot)
        for i in range(4):
            y = y0 - 0.2 + i * 0.135
            port = head_center + rot @ Vector((s * 0.07, 0, -0.01))
            b.bent([(port.x, y, port.z), (s * 0.34, y + 0.03, port.z - 0.06), (s * 0.4, y + 0.06, z0 + 0.05)], 0.018, "Engine", 0.04, 6)
        b.bent([(s * 0.4, y0 - 0.25, z0 + 0.05), (s * 0.42, y0 - 0.45, z0 + 0.02), (s * 0.44, d["cowl_y"] - 0.2, z0 - 0.02), (s * 0.46, d["seat_y"] + 0.1, z0 - 0.04)], 0.028, "Engine", 0.08, 8)
    b.box((0, y0, z0 + 0.42), (0.16, 0.42, 0.08), "Engine")
    b.lathe((0, y0 - 0.02, z0 + 0.46), (0, 0, 1), [(0.0, 0.0), (0.17, 0.0), (0.17, 0.045), (0.15, 0.055), (0.0, 0.06)], "Canister", 20)
    b.disc((0, y0 + 0.34, z0 + 0.18), (0, 1, 0), 0.14, 0.03, "Engine", 16)
    for i in range(6):
        a = math.radians(i * 60)
        b.box((math.cos(a) * 0.07, y0 + 0.36, z0 + 0.18 + math.sin(a) * 0.07), (0.05, 0.008, 0.12), "Engine", rot=Matrix.Rotation(a, 3, "Y"))
    b.lathe((0.17, y0 + 0.24, z0 + 0.3), (0, 1, 0), [(0.0, 0), (0.05, 0), (0.05, 0.1), (0.0, 0.1)], "Canister", 12)
    for s in (-1, 1):
        b.box((s * 0.24, y0 + 0.05, d["rail_z"] - 0.02), (0.1, 0.12, 0.08), "Wood")


def _radiator(b, d):
    y = d["engine_y"] + 0.5
    rz = d["rail_z"]
    b.box((0, y, rz + 0.17), (0.56, 0.08, 0.32), "Engine")
    for i in range(9):
        b.box((-0.24 + i * 0.06, y + 0.045, rz + 0.17), (0.012, 0.01, 0.28), "Canister")
    b.lathe((0.18, y - 0.02, rz + 0.33), (0, 0, 1), [(0.0, 0), (0.03, 0), (0.03, 0.05), (0.0, 0.05)], "Canister", 10)
    b.bent([(0, y - 0.04, rz + 0.28), (0, y - 0.25, rz + 0.28), (0, d["engine_y"] + 0.3, d["rail_z"] + 0.24)], 0.025, "SeatDark", 0.08, 8)
    for s in (-1, 1):
        b.tube((s * 0.28, y, rz + 0.04), (s * d["front_half"], y, rz + 0.02), 0.015, "Engine", 6)


def _hood_line(d):
    return [(d["cowl_y"], d["cowl_z"] + 0.03), (d["cowl_end_y"], d["front_top_z"] + 0.08), (d["frame_front_y"], d["front_top_z"] + 0.035)]


def _hood_z(d, y):
    line = _hood_line(d)
    for (y0, z0), (y1, z1) in zip(line, line[1:]):
        if y <= y1:
            return z0 + (z1 - z0) * (y - y0) / (y1 - y0)
    return line[-1][1]


def engine_plates(b, d):
    rz = d["rail_z"]
    fx = d["front_half"] + 0.035
    cowl = d["cowl_y"]
    front = d["frame_front_y"]
    line = _hood_line(d)
    for s in (-1, 1):
        outline = [(cowl + 0.02, rz - 0.04), (front - 0.2, rz - 0.04), (front - 0.04, rz + 0.1)] + [(y, z - 0.01) for y, z in reversed(line)]
        outline[3] = (front - 0.04, outline[3][1])
        outline[-1] = (cowl + 0.02, outline[-1][1])
        b.prism(outline, s * fx - 0.006, s * fx + 0.006, "Plow")
        for k in range(7):
            y = cowl + 0.08 + k * (front - cowl - 0.2) / 6
            b.disc((s * (fx + 0.008), y, _hood_z(d, y) - 0.05), (1, 0, 0), 0.012, 0.006, "Engine", 6)
            b.disc((s * (fx + 0.008), y, rz + 0.01), (1, 0, 0), 0.012, 0.006, "Engine", 6)
        patch_y = (cowl + front) / 2 + 0.12
        b.box((s * (fx + 0.008), patch_y, (rz + _hood_z(d, patch_y)) / 2), (0.006, 0.32, 0.2), "Frame")
        for k in range(4):
            y = d["engine_y"] - 0.15 + k * 0.1
            b.box((s * (fx + 0.004), y, (rz + _hood_z(d, y)) / 2 + 0.1), (0.01, 0.05, 0.03), "Engine")
    for (y0, z0), (y1, z1) in zip(line, line[1:]):
        corners = [Vector((-fx - 0.01, y0, z0)), Vector((fx + 0.01, y0, z0)), Vector((fx + 0.01, y1, z1)), Vector((-fx - 0.01, y1, z1))]
        b.hexa([tuple(c) for c in corners] + [tuple(c + Vector((0, 0, 0.012))) for c in corners], "FrameGrey")
    scoop_y = d["engine_y"] - 0.02
    scoop_z = _hood_z(d, scoop_y)
    slope = math.atan2(_hood_z(d, scoop_y - 0.2) - _hood_z(d, scoop_y + 0.2), 0.4)
    scoop = temp_object("scoop", lambda c: c.box((0, scoop_y, scoop_z + 0.045), (0.44, 0.46, 0.08), "FrameGrey", rot=Matrix.Rotation(slope, 3, "X")))
    bevel(scoop, 0.02, 2, 40)
    b.absorb(bake(scoop))
    b.box((0, scoop_y + 0.235, scoop_z + 0.035), (0.36, 0.012, 0.05), "Engine", rot=Matrix.Rotation(slope, 3, "X"))
    for k in range(2):
        y = d["engine_y"] - 0.42 + k * 0.1
        b.box((0, y, _hood_z(d, y) + 0.016), (0.36, 0.05, 0.012), "Engine")
    patch_y = d["engine_y"] + 0.4
    b.box((0.2, patch_y, _hood_z(d, patch_y) + 0.016), (0.3, 0.26, 0.006), "Plow")
    top = line[-1][1]
    b.box((0, front - 0.02, (rz + top) / 2), (2 * fx, 0.012, top - rz + 0.02), "Plow")
    for k in range(5):
        b.box((0, front - 0.012, rz + 0.1 + k * 0.08), (2 * fx - 0.16, 0.008, 0.025), "Engine")


def _seat_frames(b, d):
    for s in (-1, 1):
        bucket_seat(b, s * d["seat_x"], d["seat_y"] + 0.07, d["floor_z"] + 0.075)


def _rack(b, d):
    top = d["roof_z"]
    y0, y1 = d["rear_post_y"] + 0.05, d["roof_front_y"] - 0.02
    w = d["cage_half"] - 0.02
    for x in (-w + 0.05, 0.0, w - 0.05):
        b.box((x, (y0 + y1) / 2, top + 0.06), (0.1, y1 - y0, 0.08), "Wood")
    for i in range(5):
        y = y0 + 0.08 + i * (y1 - y0 - 0.16) / 4
        b.box((0, y, top + 0.115), (2 * w, 0.14, 0.022), "Wood")
    for i in range(3):
        y = y0 + 0.05 + i * (y1 - y0 - 0.1) / 2
        b.box((0, y, top + 0.012), (2 * w, 0.1, 0.022), "Wood")
    deck = top + 0.127
    crate = temp_object("crate", lambda c: c.box((-0.3, (y0 + y1) / 2 + 0.05, deck + 0.17), (0.52, 0.8, 0.34), "Crate"))
    bevel(crate, 0.012, 2, 40)
    b.absorb(bake(crate))
    b.box((-0.3, (y0 + y1) / 2 + 0.05, deck + 0.345), (0.54, 0.82, 0.015), "Crate")
    for dy in (-0.3, 0.3):
        b.box((-0.3, (y0 + y1) / 2 + 0.05 + dy, deck + 0.24), (0.545, 0.04, 0.03), "Engine")
    r = 0.3
    tire_center = (0.3, (y0 + y1) / 2 + 0.08, deck)
    b.lathe(tire_center, (0, 0, 1), [(r * 0.5, 0), (r * 0.9, 0), (r, 0.03), (r, 0.19), (r * 0.9, 0.22), (r * 0.5, 0.22)], "Tire", 24)
    b.disc((tire_center[0], tire_center[1], deck + 0.11), (0, 0, 1), r * 0.5, 0.12, "Canister", 16)
    can = Vector((0.3, tire_center[1] - 0.02, deck + 0.22))
    jerry = temp_object("jerry", lambda c: c.box(tuple(can + Vector((0, 0, 0.085))), (0.34, 0.46, 0.17), "Canister"))
    bevel(jerry, 0.02, 2, 40)
    b.absorb(bake(jerry))
    b.box(tuple(can + Vector((-0.1, 0.0, 0.18))), (0.03, 0.16, 0.03), "Canister")
    b.lathe(tuple(can + Vector((0.12, -0.17, 0.17))), (0, 0, 1), [(0.025, 0), (0.025, 0.04), (0.0, 0.04)], "Red", 10)
    b.box(tuple(can + Vector((0.0, 0.0, 0.172))), (0.06, 0.38, 0.004), "Red")
    for s in (-1, 1):
        x = s * (w - 0.04)
        y = y1 - 0.02
        b.lathe((x, y - 0.06, deck + 0.04), (0, 1, 0), [(0.0, -0.06), (0.07, -0.05), (0.1, 0.0), (0.105, 0.05), (0.095, 0.07)], "Engine", 20)
        b.disc((x, y + 0.075, deck + 0.04), (0, 1, 0), 0.09, 0.012, "Lens", 20)
        b.tube((x, y - 0.06, deck - 0.12), (x, y - 0.06, deck - 0.02), 0.012, "Engine", 6)


def _rear(b, d):
    rz = d["rail_z"]
    post = d["rear_post_y"]
    back = d["rear_y"]
    w = d["cage_half"]
    for s in (-1, 1):
        b.tube((s * (w - 0.04), post, 0.55), (s * (w - 0.08), back, 0.55), 0.022, "FrameGrey", 8)
        b.tube((s * (w - 0.04), post, 1.05), (s * (w - 0.08), back, 1.0), 0.02, "FrameGrey", 8)
        b.tube((s * (w - 0.08), back, 0.55), (s * (w - 0.08), back, 1.0), 0.022, "FrameGrey", 8)
        b.tube((s * d["rail_x"], post + 0.05, rz), (s * (w - 0.08), back, 0.55), 0.02, "FrameGrey", 8)
    b.tube((-(w - 0.08), back, 0.55), (w - 0.08, back, 0.55), 0.022, "FrameGrey", 8)
    b.tube((-(w - 0.08), back, 1.0), (w - 0.08, back, 1.0), 0.022, "FrameGrey", 8)
    for x in (-0.25, 0.0, 0.25):
        b.box((x, (post + back) / 2, 0.57), (0.05, abs(back - post), 0.02), "FrameGrey")
    r = 0.33
    ty = back - 0.12
    b.lathe((0, ty + 0.11, 0.62 + r * 0.25), (0, 1, 0), [(r * 0.5, 0), (r * 0.9, 0), (r, 0.03), (r, 0.2), (r * 0.9, 0.23), (r * 0.5, 0.23)], "Tire", 24)
    b.disc((0, ty, 0.62 + r * 0.25), (0, 1, 0), r * 0.5, 0.12, "Canister", 16)
    for dz in (-0.2, 0.2):
        b.strip([(-0.36, back + 0.01, 0.62 + r * 0.25 + dz), (0.0, back - 0.13, 0.62 + r * 0.25 + dz), (0.36, back + 0.01, 0.62 + r * 0.25 + dz)], 0.04, 0.004, "SeatDark", (0, 0, 1))
    roll_z = 1.13
    b.lathe((-0.42, back + 0.12, roll_z), (1, 0, 0), [(0.0, 0.0), (0.1, 0.0), (0.12, 0.03), (0.12, 0.81), (0.1, 0.84), (0.0, 0.84)], "Wood", 16)
    for x in (-0.25, 0.25):
        b.lathe((x - 0.02, back + 0.12, roll_z), (1, 0, 0), [(0.124, 0), (0.124, 0.04)], "SeatDark", 16, True, False, False)
    b.lathe((0.0, d["barrel_y"], d["floor_z"] + 0.02), (0, 0, 1), [(0.0, 0.0), (0.27, 0.0), (0.28, 0.02), (0.28, 0.27), (0.29, 0.29), (0.28, 0.31), (0.28, 0.58), (0.29, 0.6), (0.28, 0.62), (0.28, 0.84), (0.26, 0.86), (0.0, 0.86)], "Barrel", 24)
    b.disc((0.12, d["barrel_y"] + 0.05, d["floor_z"] + 0.885), (0, 0, 1), 0.03, 0.02, "Barrel", 8)
    b.strip([(-0.3, d["barrel_y"] - 0.29, d["floor_z"] + 0.5), (0.3, d["barrel_y"] - 0.29, d["floor_z"] + 0.5)], 0.04, 0.004, "SeatDark", (0, 1, 0))
    for s in (-1, 1):
        b.box((s * 0.45, back + 0.02, 0.48), (0.1, 0.03, 0.05), "Red")


def _front(b, d):
    rz = d["rail_z"]
    fx = d["front_half"]
    cowl = d["cowl_y"]
    cowl_end = d["cowl_end_y"]
    front = d["frame_front_y"]
    top = d["front_top_z"]
    cz = d["cowl_z"]
    for s in (-1, 1):
        b.tube((s * fx, cowl_end, top + 0.05), (s * fx, front, top), 0.025, "FrameGrey", 8)
        b.tube((s * fx, cowl_end, rz + 0.02), (s * fx, front, rz + 0.04), 0.03, "FrameGrey", 8)
        b.tube((s * fx, front, rz + 0.04), (s * fx, front, top), 0.028, "FrameGrey", 8)
        b.tube((s * fx, cowl_end + 0.02, rz + 0.02), (s * fx, cowl_end + 0.02, top + 0.05), 0.025, "FrameGrey", 8)
        b.tube((s * fx, d["wheel_front_y"] - 0.3, rz + 0.02), (s * fx, d["wheel_front_y"] - 0.3, top + 0.03), 0.02, "FrameGrey", 8)
        b.tube((s * (fx + 0.06), front + 0.12, rz - 0.02), (s * (fx + 0.06), front + 0.12, top - 0.02), 0.028, "FrameGrey", 8)
        b.tube((s * fx, front, rz + 0.04), (s * (fx + 0.06), front + 0.12, rz - 0.02), 0.022, "FrameGrey", 8)
        b.tube((s * fx, front, top), (s * (fx + 0.06), front + 0.12, top - 0.02), 0.022, "FrameGrey", 8)
        b.bent([(s * fx, d["wheel_front_y"] - 0.15, rz + 0.02), (s * 0.62, d["wheel_front_y"] - 0.05, 0.36), (s * 0.62, d["wheel_front_y"] + 0.05, 0.36), (s * fx, d["wheel_front_y"] + 0.15, rz + 0.02)], 0.02, "Engine", 0.05, 8)
    for z in (rz + 0.04, top):
        b.tube((-fx, front, z), (fx, front, z), 0.028, "FrameGrey", 8)
    b.tube((-(fx + 0.06), front + 0.12, rz - 0.02), (fx + 0.06, front + 0.12, rz - 0.02), 0.028, "FrameGrey", 8)
    b.tube((-(fx + 0.06), front + 0.12, top - 0.02), (fx + 0.06, front + 0.12, top - 0.02), 0.028, "FrameGrey", 8)
    b.tube((-fx, front, rz + 0.06), (fx, front, top - 0.02), 0.018, "FrameGrey", 6)
    b.tube((fx, front, rz + 0.06), (-fx, front, top - 0.02), 0.018, "FrameGrey", 6)
    b.tube((-fx, cowl_end + 0.02, top + 0.05), (fx, cowl_end + 0.02, top + 0.05), 0.025, "FrameGrey", 8)
    for x in (-0.45, 0.45):
        b.box((x, d["front_y"] + 0.01, rz), (0.14, 0.03, 0.16), "Engine")
        for z in (rz - 0.045, rz + 0.045):
            b.disc((x, d["front_y"] + 0.03, z), (0, 1, 0), 0.016, 0.012, "FrameGrey", 8)

    for s in (-1, 1):
        b.tube((s * fx, cowl + 0.06, cz + 0.02), (s * fx, cowl_end, top + 0.05), 0.025, "FrameGrey", 8)
        b.tube((s * fx, cowl + 0.08, rz + 0.04), (s * fx, cowl_end, rz + 0.02), 0.03, "FrameGrey", 8)
        b.tube((s * fx, cowl + 0.3, rz + 0.04), (s * fx, cowl_end, top + 0.04), 0.018, "FrameGrey", 6)
    b.tube((-fx, cowl_end, rz + 0.02), (fx, cowl_end, rz + 0.02), 0.024, "FrameGrey", 8)
    b.box((0, cowl + 0.01, cz - 0.2), (2 * fx, 0.012, 0.16), "Plow")
    _radiator(b, d)
    gauge_plate = temp_object("dash", lambda c: c.box((-d["seat_x"], cowl - 0.02, cz - 0.12), (0.42, 0.03, 0.14), "Engine"))
    bevel(gauge_plate, 0.01, 2, 40)
    b.absorb(bake(gauge_plate))
    for gx in (-0.48, -0.36, -0.24):
        b.disc((gx + (0.36 - d["seat_x"]), cowl - 0.04, cz - 0.11), (0, 1, 0), 0.04, 0.012, "Gauge", 14, "Engine")
    _engine(b, d)


def body(b, d):
    rx = d["rail_x"]
    rz = d["rail_z"]
    w = d["cage_half"]
    top = d["roof_z"]
    post = d["rear_post_y"]
    roof_front = d["roof_front_y"]
    cowl = d["cowl_y"]
    cz = d["cowl_z"]
    fz = d["floor_z"]
    fx = d["front_half"]

    for s in (-1, 1):
        b.bent([(s * (w - 0.04), d["rear_y"], 0.55), (s * rx, post, rz), (s * rx, cowl, rz), (s * fx, d["cowl_end_y"], rz + 0.02)], 0.035, "FrameGrey", 0.15, 10)
        b.bent([(s * rx, post, rz), (s * (w - 0.02), post, 1.0), (s * (w - 0.04), post + 0.05, top), (s * (w - 0.04), roof_front, top), (s * (w - 0.02), roof_front + 0.18, top - 0.08), (s * rx, cowl + 0.06, cz + 0.02), (s * rx, cowl + 0.08, rz + 0.02)], 0.03, "FrameGrey", 0.12, 10)
        b.tube((s * rx, roof_front - 0.02, rz), (s * (w - 0.04), roof_front, top - 0.02), 0.026, "FrameGrey", 8)
        b.tube((s * (w - 0.02), post, 0.95), (s * (w - 0.02), roof_front, 0.95), 0.024, "FrameGrey", 8)
        b.tube((s * rx, post + 0.08, rz), (s * (w - 0.04), (post + roof_front) / 2, top - 0.02), 0.02, "FrameGrey", 8)
        b.tube((s * rx, roof_front, rz), (s * fx, cowl + 0.08, rz + 0.04), 0.024, "FrameGrey", 8)
    for y, z in ((post, top), (roof_front, top), (post, 1.0), (post, rz)):
        b.tube((-(w - 0.04), y, z), (w - 0.04, y, z), 0.028, "FrameGrey", 8)
    b.tube((-(w - 0.04), post, rz + 0.02), (w - 0.04, post + 0.02, top - 0.02), 0.022, "FrameGrey", 8)
    b.tube((-rx, cowl + 0.06, cz + 0.02), (rx, cowl + 0.06, cz + 0.02), 0.026, "FrameGrey", 8)
    for x in (-0.3, 0.3):
        b.tube((x, post, top + 0.01), (x, roof_front, top + 0.01), 0.018, "FrameGrey", 8)
    for y in (post, roof_front, (post + d["cowl_end_y"]) / 2):
        b.tube((-rx, y, rz), (rx, y, rz), 0.024, "FrameGrey", 8)

    b.box((0, (post + cowl) / 2, fz), (2 * rx + 0.06, cowl - post, 0.02), "Floor")
    b.box((0, cowl + 0.18, fz - 0.03), (2 * rx * 0.85, 0.38, 0.02), "Floor")
    _seat_frames(b, d)
    _front(b, d)
    _rack(b, d)
    _rear(b, d)
    for s in (-1, 1):
        x = s * d["wheel_x"]
        y = d["wheel_rear_y"]
        b.bent([(s * rx, y - 0.15, rz), (x * 0.85, y - 0.15, 0.32), (x * 0.85, y + 0.15, 0.32), (s * rx, y + 0.15, rz)], 0.02, "Engine", 0.05, 8)
    sx, sy, sz = d["steering"]
    b.tube((sx, cowl - 0.02, cz - 0.12), (sx, sy + 0.06, sz - 0.03), 0.022, "Engine", 8)


def offroad_wheel(b, d):
    r = d["wheel_radius"]
    w = d["wheel_width"]
    axis = (1, 0, 0)
    b.lathe((0, 0, 0), axis, [(0.6 * r, 0.035), (0.86 * r, 0.0), (r - 0.03, 0.012), (r - 0.03, w - 0.012), (0.86 * r, w), (0.6 * r, w - 0.035)], "Tire", 32)
    blocks = 22
    for i in range(blocks):
        a = 2 * math.pi * i / blocks
        rot = Matrix.Rotation(a, 3, "X")
        for k, (x0, x1) in enumerate(((0.01, w * 0.48), (w * 0.52, w - 0.01))):
            shift = (0.5 * math.pi / blocks) if k else 0.0
            rk = Matrix.Rotation(a + shift, 3, "X")
            center = rk @ Vector(((x0 + x1) / 2, 0, r - 0.017))
            b.box(tuple(center), (x1 - x0, 2 * math.pi * r / blocks * 0.55, 0.036), "Tire", rot=rk)
    b.lathe((0.0, 0, 0), axis, [(0.6 * r, 0.035), (0.58 * r, 0.05), (0.2 * r, 0.06), (0.0, 0.06)], "Canister", 24)
    b.lathe((-0.005, 0, 0), axis, [(0.0, 0.0), (0.1 * r, 0.0), (0.12 * r, 0.03), (0.0, 0.03)], "Canister", 12)
    for i in range(6):
        a = 2 * math.pi * i / 6
        p = Matrix.Rotation(a, 3, "X") @ Vector((0.045, 0, 0.3 * r))
        b.disc(tuple(p), axis, 0.015, 0.02, "Engine", 6)
    for i in range(8):
        a = 2 * math.pi * (i + 0.5) / 8
        p = Matrix.Rotation(a, 3, "X") @ Vector((0.05, 0, 0.45 * r))
        b.disc(tuple(p), axis, 0.03, 0.012, "Engine", 10)


def wheel_preview(b, d):
    import bmesh
    for side in (-1, 1):
        for y in (d["wheel_front_y"], d["wheel_rear_y"]):
            before = set(b.bm.verts)
            offroad_wheel(b, d)
            new = [v for v in b.bm.verts if v not in before]
            matrix = Matrix.Translation((side * d["wheel_x"], y, d["wheel_radius"]))
            if side > 0:
                matrix = matrix @ Matrix.Rotation(math.pi, 4, "Z")
            bmesh.ops.transform(b.bm, matrix=matrix, verts=new)
