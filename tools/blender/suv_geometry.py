import math

from mesh_kit import bake, bevel, temp_object
from buggy_geometry import bucket_seat, plow_dozer, plow_ram, plow_ram_blade, reinforcing_material
from capri_geometry import PREVIEW_COLORS as CAPRI_COLORS
from capri_geometry import _arc
from buggy_origins_geometry import engine_plates, offroad_wheel, wheel_preview

PREVIEW_COLORS = dict(CAPRI_COLORS)
PREVIEW_COLORS["SuvBlack"] = (0.03, 0.03, 0.035, 1)
PREVIEW_COLORS["Gun"] = (0.12, 0.12, 0.11, 1)

__all__ = ["body", "engine_plates", "offroad_wheel", "plow_ram", "plow_ram_blade", "plow_dozer", "reinforcing_material", "wheel_preview", "PREVIEW_COLORS"]


def _shell(b, d):
    y0, y1 = d["rear_y"], d["nose_y"]
    z0 = d["sill_z"]
    hood = d["hood_z"]
    belt = d["belt_z"]
    roof = d["roof_z"]
    ws = d["windshield_y"]
    outline = [(y0, z0 + 0.05), (y1 - 0.05, z0 + 0.05), (y1, z0 + 0.2), (y1, hood - 0.05), (y1 - 0.12, hood), (ws, hood + 0.04), (ws - 0.55, roof), (y0 + 0.06, roof), (y0, roof - 0.06)]
    piece = temp_object("shell", lambda c: c.prism(outline, -d["body_half"], d["body_half"], "SuvBlack", True))
    bevel(piece, 0.05, 3, 35)
    b.absorb(bake(piece))
    for s in (-1, 1):
        for wy, front in ((d["wheel_front_y"], True), (d["wheel_rear_y"], False)):
            r = d["wheel_radius"] + 0.09
            arch = [(wy - r - 0.08, z0 - 0.02)] + _arc(wy, d["wheel_radius"], r + 0.05, 170, 10, 10) + [(wy + r + 0.08, z0 - 0.02)] + _arc(wy, d["wheel_radius"], r, 10, 170, 10)
            x0, x1 = s * (d["body_half"] + 0.03), s * (d["body_half"] - 0.12)
            flare = temp_object("flare", lambda c, x0=x0, x1=x1: c.prism(arch, min(x0, x1), max(x0, x1), "Engine", True))
            bevel(flare, 0.015, 2, 35)
            b.absorb(bake(flare))


def _glass(b, d):
    belt, roof, ws = d["belt_z"], d["roof_z"], d["windshield_y"]
    half = d["body_half"]
    b.prism([(ws + 0.01, d["hood_z"] + 0.06), (ws - 0.53, roof - 0.04), (ws - 0.52, roof - 0.04), (ws + 0.02, d["hood_z"] + 0.06)], -half + 0.08, half - 0.08, "Glass")
    pillars = [ws - 0.62, ws - 1.55, ws - 2.45, d["rear_y"] + 0.25]
    for s in (-1, 1):
        x = s * (half + 0.004)
        for a, c in zip(pillars, pillars[1:]):
            b.box((x, (a + c) / 2, (belt + roof) / 2), (0.01, abs(a - c) - 0.12, roof - belt - 0.1), "Glass")
        b.box((x * 1.02, ws - 0.6, belt + 0.02), (0.05, 0.12, 0.09), "SuvBlack")
        for y in (ws - 1.0, ws - 1.9):
            b.box((x * 1.005, y, belt - 0.15), (0.012, 0.14, 0.025), "Chrome")
    b.box((0, d["rear_y"] - 0.004, (belt + roof) / 2), (2 * half - 0.25, 0.01, roof - belt - 0.12), "Glass")


def _front(b, d):
    y = d["nose_y"]
    z0 = d["sill_z"]
    grille = temp_object("grille", lambda c: c.box((0, y + 0.005, z0 + 0.45), (1.0, 0.04, 0.26), "Chrome"))
    bevel(grille, 0.02, 2, 40)
    b.absorb(bake(grille))
    for i in range(3):
        b.box((0, y + 0.03, z0 + 0.36 + i * 0.09), (0.94, 0.01, 0.025), "Engine")
    for s in (-1, 1):
        lamp = temp_object("lamp", lambda c, s=s: c.box((s * 0.72, y - 0.01, z0 + 0.47), (0.3, 0.05, 0.18), "Lens"))
        bevel(lamp, 0.02, 2, 40)
        b.absorb(bake(lamp))
        b.box((s * 0.72, d["rear_y"] - 0.01, d["belt_z"] - 0.1), (0.12, 0.04, 0.42), "Red")
    b.box((0, y + 0.06, z0 + 0.1), (2 * d["body_half"], 0.14, 0.16), "Engine")
    b.box((0, d["rear_y"] - 0.06, z0 + 0.12), (2 * d["body_half"], 0.12, 0.14), "Engine")
    bar_y = y + 0.22
    for s in (-1, 1):
        b.tube((s * 0.45, y + 0.05, z0 + 0.15), (s * 0.45, bar_y, z0 + 0.15), 0.035, "Engine", 8)
        b.bent([(s * 0.45, bar_y, z0 + 0.05), (s * 0.45, bar_y + 0.02, z0 + 0.62), (s * 0.3, bar_y, z0 + 0.72)], 0.032, "Engine", 0.06, 8)
    b.tube((-0.45, bar_y, z0 + 0.35), (0.45, bar_y, z0 + 0.35), 0.03, "Engine", 8)
    b.tube((-0.3, bar_y, z0 + 0.72), (0.3, bar_y, z0 + 0.72), 0.03, "Engine", 8)
    for s in (-1, 1):
        b.box((s * (d["body_half"] - 0.05), 0, z0 - 0.06), (0.16, d["wheel_front_y"] - d["wheel_rear_y"] - 1.1, 0.04), "Chrome")


def _turret(b, d):
    cx, cy, roof = 0.0, d["turret_y"], d["roof_z"]
    ring_r = 0.42
    b.lathe((cx, cy, roof), (0, 0, 1), [(ring_r - 0.05, 0.0), (ring_r + 0.03, 0.0), (ring_r + 0.03, 0.1), (ring_r - 0.05, 0.1)], "Gun", 24)
    b.tube((cx, cy + 0.1, roof + 0.1), (cx, cy + 0.1, roof + 0.62), 0.045, "Gun", 10)
    gz = roof + 0.7
    gy = cy + 0.15
    body = temp_object("gunbody", lambda c: c.box((cx, gy, gz), (0.16, 0.42, 0.18), "Gun"))
    bevel(body, 0.02, 2, 40)
    b.absorb(bake(body))
    for i in range(6):
        a = math.radians(i * 60)
        x = cx + math.cos(a) * 0.04
        z = gz + 0.01 + math.sin(a) * 0.04
        b.tube((x, gy + 0.2, z), (x, gy + 0.95, z), 0.011, "Gun", 6)
    for yy in (gy + 0.5, gy + 0.9):
        b.disc((cx, yy, gz + 0.01), (0, 1, 0), 0.065, 0.025, "Gun", 12)
    ammo = temp_object("ammo", lambda c: c.box((cx + 0.17, gy - 0.05, gz - 0.05), (0.16, 0.26, 0.2), "Plow"))
    bevel(ammo, 0.01, 2, 40)
    b.absorb(bake(ammo))
    b.bent([(cx + 0.1, gy - 0.05, gz + 0.03), (cx + 0.06, gy, gz + 0.08), (cx + 0.02, gy + 0.08, gz + 0.04)], 0.018, "Gun", 0.04, 6)
    for s in (-1, 1):
        b.tube((cx + s * 0.06, gy - 0.22, gz), (cx + s * 0.06, gy - 0.32, gz - 0.02), 0.014, "Gun", 6)
    b.tube((cx - 0.06, gy - 0.32, gz - 0.02), (cx + 0.06, gy - 0.32, gz - 0.02), 0.014, "Gun", 6)
    for s in (-1, 1):
        pts = []
        for i in range(9):
            a = math.radians(-50 + 100 * i / 8)
            pts.append((math.sin(a) * 0.55 + s * 0.35, math.cos(a) * 0.55 - 0.35))
        for j in range(len(pts) - 1):
            x0, y0 = pts[j]
            x1, y1 = pts[j + 1]
            tilt = s * 0.35
            plate = temp_object("shield", lambda c, x0=x0, y0=y0, x1=x1, y1=y1, tilt=tilt: c.hexa([
                (cx + x0, cy + y0, roof + 0.25), (cx + x1, cy + y1, roof + 0.25), (cx + x1 * 0.97, cy + y1 * 0.97, roof + 0.25), (cx + x0 * 0.97, cy + y0 * 0.97, roof + 0.25),
                (cx + x0 + tilt, cy + y0, roof + 0.95), (cx + x1 + tilt, cy + y1, roof + 0.95), (cx + x1 * 0.97 + tilt, cy + y1 * 0.97, roof + 0.95), (cx + x0 * 0.97 + tilt, cy + y0 * 0.97, roof + 0.95),
            ], "Gun"))
            b.absorb(bake(plate))
        b.tube((cx + s * 0.32, cy - 0.1, roof + 0.1), (cx + s * 0.5, cy + 0.1, roof + 0.3), 0.025, "Gun", 6)


def _interior(b, d):
    bucket_seat(b, -d["seat_x"], d["seat_y"], d["floor_z"])
    bucket_seat(b, d["seat_x"], d["seat_y"], d["floor_z"])
    b.box((0, d["seat_y"] - 0.95, d["floor_z"] + 0.22), (2 * d["body_half"] - 0.2, 0.55, 0.12), "Seat")
    b.box((0, d["seat_y"] - 1.2, d["floor_z"] + 0.55), (2 * d["body_half"] - 0.2, 0.1, 0.55), "Seat")
    dash = temp_object("dash", lambda c: c.box((0, d["windshield_y"] - 0.12, d["belt_z"] - 0.02), (2 * d["body_half"] - 0.12, 0.3, 0.16), "Engine"))
    bevel(dash, 0.02, 2, 40)
    b.absorb(bake(dash))
    sx, sy, sz = d["steering"]
    b.tube((sx, d["windshield_y"] - 0.2, d["belt_z"] - 0.05), (sx, sy + 0.06, sz - 0.03), 0.02, "Engine", 8)


def body(b, d):
    _shell(b, d)
    _glass(b, d)
    _front(b, d)
    _interior(b, d)
    _turret(b, d)
