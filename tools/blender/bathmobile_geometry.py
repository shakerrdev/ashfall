import math

from mathutils import Matrix

from mesh_kit import bake, bevel, temp_object
from buggy_geometry import bucket_seat, plow_dozer, plow_ram, plow_ram_blade, reinforcing_material
from buggy_origins_geometry import PREVIEW_COLORS as BUGGY_COLORS
from buggy_origins_geometry import _engine, _front, engine_plates, offroad_wheel, wheel_preview

PREVIEW_COLORS = dict(BUGGY_COLORS)
PREVIEW_COLORS["Bath"] = (0.86, 0.85, 0.8, 1)
PREVIEW_COLORS["BathInside"] = (0.7, 0.68, 0.62, 1)

__all__ = ["body", "engine_plates", "offroad_wheel", "plow_ram", "plow_ram_blade", "plow_dozer", "reinforcing_material", "wheel_preview", "PREVIEW_COLORS"]


def _rounded_outline(half_w, y0, y1, r, steps=5):
    pts = []
    corners = [
        (half_w - r, y1 - r, 0),
        (-(half_w - r), y1 - r, 90),
        (-(half_w - r), y0 + r, 180),
        (half_w - r, y0 + r, 270),
    ]
    for cx, cy, start in corners:
        for i in range(steps + 1):
            a = math.radians(start + 90 * i / steps)
            pts.append((cx + math.cos(a) * r, cy + math.sin(a) * r))
    return pts


def _tub(b, d):
    y0 = d["tub_rear_y"]
    y1 = d["tub_front_y"]
    w = d["tub_half"]
    z0 = d["tub_bottom_z"]
    z1 = d["tub_rim_z"]
    taper = d["tub_taper"]
    cy = (y0 + y1) / 2
    outer = _rounded_outline(w, y0, y1, 0.22)
    inner = _rounded_outline(w - 0.045, y0 + 0.045, y1 - 0.045, 0.18)
    bottom = _rounded_outline(w - taper, y0 + taper * 1.6, y1 - taper, 0.16)
    floor = [(x * 0.9, cy + (y - cy) * 0.94) for x, y in bottom]

    def ring(points, z):
        return [b.bm.verts.new((x, y, z)) for x, y in points]

    r_bottom = ring(bottom, z0)
    r_outer = ring(outer, z1)
    r_inner = ring(inner, z1 - 0.01)
    r_floor = ring(floor, z0 + 0.05)
    n = len(outer)
    for i in range(n):
        j = (i + 1) % n
        b.face([r_bottom[i], r_bottom[j], r_outer[j], r_outer[i]], "Bath", True)
        b.face([r_outer[i], r_outer[j], r_inner[j], r_inner[i]], "Bath", True)
        b.face([r_inner[i], r_inner[j], r_floor[j], r_floor[i]], "BathInside", True)
    b.face(list(reversed(r_bottom)), "Bath", False)
    b.face(r_floor, "BathInside", False)
    rim = [(p[0], p[1], z1) for p in outer]
    rim.append(rim[0])
    b.path(rim, 0.03, "Bath", 8)
    b.lathe((-w + 0.25, y0 + 0.2, z0 + 0.06), (0, 0, 1), [(0.0, 0.0), (0.035, 0.0), (0.035, 0.01), (0.0, 0.012)], "FrameGrey", 12)
    for sx in (-1, 1):
        for y in (y0 + 0.25, y1 - 0.25):
            x = sx * (w - taper - 0.06)
            b.bent([(x, y, z0 + 0.02), (x * 1.05, y, z0 - 0.06), (x * 1.08, y + 0.04, z0 - 0.12)], 0.028, "FrameGrey", 0.03, 8)
            b.ball((x * 1.08, y + 0.05, z0 - 0.14), 0.04, "FrameGrey")
    tap_y = y0 + 0.06
    b.tube((0, tap_y, z1), (0, tap_y, z1 + 0.14), 0.016, "FrameGrey", 8)
    b.tube((0, tap_y, z1 + 0.14), (0, tap_y + 0.12, z1 + 0.14), 0.014, "FrameGrey", 8)
    for x in (-0.07, 0.07):
        b.tube((x, tap_y, z1 + 0.08), (x, tap_y, z1 + 0.11), 0.012, "FrameGrey", 6)
        b.disc((x, tap_y, z1 + 0.115), (0, 0, 1), 0.028, 0.012, "Red", 8)


def _chassis(b, d):
    rx = d["rail_x"]
    rz = d["rail_z"]
    y_rear = d["rear_y"] + 0.1
    y_front = d["cowl_end_y"]
    for s in (-1, 1):
        b.tube((s * rx, y_rear, rz), (s * rx, y_front, rz), 0.035, "FrameGrey", 10)
        b.tube((s * rx, d["tub_rear_y"] + 0.15, rz), (s * (d["tub_half"] - d["tub_taper"]), d["tub_rear_y"] + 0.25, d["tub_bottom_z"] - 0.02), 0.022, "FrameGrey", 8)
        b.tube((s * rx, d["tub_front_y"] - 0.15, rz), (s * (d["tub_half"] - d["tub_taper"]), d["tub_front_y"] - 0.25, d["tub_bottom_z"] - 0.02), 0.022, "FrameGrey", 8)
        y = d["wheel_rear_y"]
        b.bent([(s * rx, y - 0.2, rz), (s * d["wheel_x"] * 0.8, y - 0.2, 0.36), (s * d["wheel_x"] * 0.8, y + 0.2, 0.36), (s * rx, y + 0.2, rz)], 0.022, "Engine", 0.05, 8)
    for y in (y_rear, d["wheel_rear_y"], d["tub_front_y"] - 0.1, y_front):
        b.tube((-rx, y, rz), (rx, y, rz), 0.026, "FrameGrey", 8)
    b.box((0, y_rear + 0.06, rz + 0.12), (2 * rx + 0.2, 0.04, 0.2), "Plow")
    for x in (-0.3, 0.3):
        b.box((x, y_rear + 0.03, rz + 0.16), (0.12, 0.02, 0.06), "Lens")


def _cockpit(b, d):
    seat_y = d["seat_y"]
    bucket_seat(b, -d["seat_x"], seat_y, d["tub_bottom_z"] + 0.06)
    sx, sy, sz = d["steering"]
    b.tube((sx, d["tub_front_y"] - 0.02, d["tub_rim_z"] - 0.05), (sx, sy + 0.06, sz - 0.03), 0.022, "Engine", 8)
    b.tube((sx, d["tub_front_y"] + 0.1, d["rail_z"] + 0.1), (sx, d["tub_front_y"] - 0.02, d["tub_rim_z"] - 0.05), 0.022, "Engine", 8)
    dash = temp_object("dash", lambda c: c.box((-d["seat_x"], d["tub_front_y"] + 0.01, d["tub_rim_z"] + 0.04), (0.42, 0.03, 0.14), "Engine"))
    bevel(dash, 0.01, 2, 40)
    b.absorb(bake(dash))
    for i, x in enumerate((-0.48, -0.35, -0.22)):
        b.disc((x, d["tub_front_y"] - 0.006, d["tub_rim_z"] + 0.04), (0, -1, 0), 0.035, 0.01, "Gauge", 12, rim_material="Engine")


def _exhaust(b, d):
    rz = d["rail_z"]
    for s in (-1, 1):
        start = (s * 0.3, d["engine_y"] - 0.05, rz + 0.3)
        b.bent([start, (s * 0.46, d["engine_y"] - 0.2, rz + 0.25), (s * 0.5, d["tub_front_y"], rz + 0.2), (s * 0.52, d["tub_front_y"] + 0.2, d["tub_rim_z"] + 0.35)], 0.03, "Engine", 0.08, 8)
        b.lathe((s * 0.52, d["tub_front_y"] + 0.2, d["tub_rim_z"] + 0.35), (0, 0, 1), [(0.0, 0.0), (0.04, 0.0), (0.045, 0.06), (0.0, 0.06)], "Engine", 10, cap_start=False)


def body(b, d):
    _chassis(b, d)
    _tub(b, d)
    _front(b, d)
    _engine(b, d)
    _exhaust(b, d)
    _cockpit(b, d)
