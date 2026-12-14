import math

from mesh_kit import bake, bevel, temp_object
from buggy_geometry import bucket_seat, plow_dozer, plow_ram, plow_ram_blade, reinforcing_material
from buggy_origins_geometry import PREVIEW_COLORS as BUGGY_COLORS
from buggy_origins_geometry import engine_plates, offroad_wheel, wheel_preview

PREVIEW_COLORS = dict(BUGGY_COLORS)
PREVIEW_COLORS["Rust"] = (0.36, 0.17, 0.08, 1)
PREVIEW_COLORS["Glass"] = (0.08, 0.1, 0.11, 1)
PREVIEW_COLORS["Chrome"] = (0.6, 0.6, 0.58, 1)

__all__ = ["body", "engine_plates", "offroad_wheel", "plow_ram", "plow_ram_blade", "plow_dozer", "reinforcing_material", "wheel_preview", "PREVIEW_COLORS"]


def _arc(cy, cz, r, a0, a1, steps):
    return [(cy + math.cos(math.radians(a0 + (a1 - a0) * i / steps)) * r, cz + math.sin(math.radians(a0 + (a1 - a0) * i / steps)) * r) for i in range(steps + 1)]


def _solid(b, outline, half, material, inset=0.0):
    piece = temp_object("solid", lambda c: c.prism(outline, -half + inset, half - inset, material, True))
    bevel(piece, 0.03, 3, 35)
    b.absorb(bake(piece))


def _hood(b, d):
    y0 = d["cab_front_y"]
    y1 = d["nose_y"]
    z0 = d["sill_z"]
    top = d["hood_z"]
    outline = [(y0, z0), (y0, top)]
    outline += [(y0 + (y1 - 0.35 - y0) * t, top - 0.04 * t) for t in (0.5, 1.0)]
    outline += _arc(y1 - 0.35, top - 0.39, 0.35, 90, 0, 6)[1:]
    outline += [(y1, z0 + 0.1), (y1 - 0.08, z0)]
    _solid(b, outline, d["hood_half"], "Rust")


def _fender(b, d, wheel_y, front):
    r = d["wheel_radius"] + 0.12
    z = d["wheel_radius"]
    length = 0.55 if front else 0.5
    outline = [(wheel_y - length, d["sill_z"] - 0.05)]
    outline += _arc(wheel_y, z, r + 0.08, 160, 20, 10)
    outline += [(wheel_y + length, d["sill_z"] - 0.05)]
    outline += _arc(wheel_y, z, r, 20, 160, 10)
    for s in (-1, 1):
        x0 = s * d["body_half"]
        x1 = s * (d["body_half"] - 0.26)
        piece = temp_object("fender", lambda c, x0=x0, x1=x1: c.prism(outline, min(x0, x1), max(x0, x1), "Rust", True))
        bevel(piece, 0.025, 2, 35)
        b.absorb(bake(piece))


def _cab(b, d):
    y0 = d["cab_rear_y"]
    y1 = d["cab_front_y"]
    z0 = d["sill_z"]
    belt = d["belt_z"]
    roof = d["roof_z"]
    outline = [(y0, z0), (y1, z0), (y1, belt), (y1 - 0.42, roof - 0.04), (y1 - 0.52, roof), (y0 + 0.12, roof), (y0, roof - 0.08), (y0, belt)]
    shell = temp_object("cab", lambda c: c.prism(outline, -d["cab_half"], d["cab_half"], "Rust", True))
    bevel(shell, 0.05, 3, 35)
    b.absorb(bake(shell))
    glass = [(y1 + 0.005, belt + 0.03), (y1 - 0.4, roof - 0.07), (y1 - 0.5, roof - 0.03)]
    b.prism([(y1 + 0.006, belt + 0.03), (y1 - 0.39, roof - 0.08), (y1 - 0.385, roof - 0.08), (y1 + 0.011, belt + 0.03)], -d["cab_half"] + 0.08, d["cab_half"] - 0.08, "Glass")
    for s in (-1, 1):
        x = s * (d["cab_half"] + 0.004)
        b.box((x, (y0 + y1) / 2 + 0.05, (belt + roof) / 2 - 0.02), (0.01, (y1 - y0) - 0.55, roof - belt - 0.12), "Glass")
        b.box((x, (y0 + y1) / 2, belt - 0.25), (0.012, 0.012, 0.02), "Chrome")
    b.box((0, y0 - 0.004, (belt + roof) / 2), (d["cab_half"] * 1.2, 0.01, roof - belt - 0.16), "Glass")


def _bed(b, d):
    y0 = d["rear_y"]
    y1 = d["cab_rear_y"] - 0.03
    z0 = d["bed_floor_z"]
    top = d["bed_top_z"]
    w = d["cab_half"] - 0.02
    b.box((0, (y0 + y1) / 2, z0), (2 * w, y1 - y0, 0.04), "Wood")
    for s in (-1, 1):
        side = temp_object("side", lambda c, s=s: c.box((s * w, (y0 + y1) / 2, (z0 + top) / 2), (0.05, y1 - y0, top - z0), "Rust"))
        bevel(side, 0.012, 2, 40)
        b.absorb(bake(side))
        b.box((s * (w + 0.03), (y0 + y1) / 2, top), (0.03, y1 - y0, 0.03), "Rust")
    gate = temp_object("gate", lambda c: c.box((0, y0, (z0 + top) / 2), (2 * w, 0.05, top - z0), "Rust"))
    bevel(gate, 0.012, 2, 40)
    b.absorb(bake(gate))
    b.box((0, y1, top + 0.15), (2 * w, 0.03, 0.3), "FrameGrey")
    for x in (-w * 0.6, 0, w * 0.6):
        b.tube((x, y1 + 0.01, top), (x, y1 + 0.01, top + 0.3), 0.012, "FrameGrey", 6)
    for s in (-1, 1):
        b.box((s * (w - 0.22), y0 + 0.01, z0 + 0.2), (0.12, 0.02, 0.06), "Red")


def _front(b, d):
    y = d["nose_y"]
    z0 = d["sill_z"]
    grille = temp_object("grille", lambda c: c.box((0, y + 0.01, z0 + 0.22), (0.62, 0.05, 0.3), "Engine"))
    bevel(grille, 0.02, 2, 40)
    b.absorb(bake(grille))
    for i in range(7):
        b.box((-0.27 + i * 0.09, y + 0.04, z0 + 0.22), (0.02, 0.01, 0.26), "Chrome")
    b.box((0, y + 0.14, z0 - 0.02), (2 * d["body_half"] - 0.1, 0.1, 0.1), "Chrome")
    for s in (-1, 1):
        x = s * (d["body_half"] - 0.13)
        b.lathe((x, y - 0.2, d["hood_z"] - 0.12), (0, 1, 0), [(0.0, 0.0), (0.09, 0.0), (0.095, 0.08), (0.0, 0.1)], "Chrome", 16)
        b.disc((x, y - 0.1, d["hood_z"] - 0.12), (0, 1, 0), 0.08, 0.01, "Lens", 16)
    b.box((0, d["rear_y"] - 0.07, z0 - 0.02), (2 * d["body_half"] - 0.1, 0.08, 0.08), "Chrome")


def _underbody(b, d):
    for s in (-1, 1):
        b.tube((s * d["rail_x"], d["rear_y"], d["rail_z"]), (s * d["rail_x"], d["nose_y"] - 0.1, d["rail_z"]), 0.04, "Engine", 8)
        step = temp_object("step", lambda c, s=s: c.box((s * (d["body_half"] - 0.12), (d["wheel_front_y"] + d["wheel_rear_y"]) / 2, d["sill_z"] - 0.06), (0.24, d["wheel_front_y"] - d["wheel_rear_y"] - 1.0, 0.04), "Engine"))
        bevel(step, 0.01, 2, 40)
        b.absorb(bake(step))
    b.box((0, (d["cab_rear_y"] + d["cab_front_y"]) / 2, d["sill_z"] + 0.03), (2 * d["cab_half"] - 0.06, d["cab_front_y"] - d["cab_rear_y"], 0.03), "Floor")


def _interior(b, d):
    bucket_seat(b, -d["seat_x"], d["seat_y"], d["floor_z"])
    bucket_seat(b, d["seat_x"], d["seat_y"], d["floor_z"])
    dash = temp_object("dash", lambda c: c.box((0, d["cab_front_y"] - 0.08, d["belt_z"] - 0.05), (2 * d["cab_half"] - 0.1, 0.16, 0.14), "Engine"))
    bevel(dash, 0.02, 2, 40)
    b.absorb(bake(dash))
    sx, sy, sz = d["steering"]
    b.tube((sx, d["cab_front_y"] - 0.1, d["belt_z"] - 0.1), (sx, sy + 0.06, sz - 0.03), 0.02, "Engine", 8)
    for x in (-0.48, -0.36):
        b.disc((x, d["cab_front_y"] - 0.165, d["belt_z"] - 0.03), (0, -1, 0), 0.035, 0.01, "Gauge", 12, rim_material="Chrome")


def _extras(b, d):
    z = d["hood_z"]
    blower = temp_object("blower", lambda c: c.box((0, d["cab_front_y"] + 0.55, z + 0.1), (0.3, 0.4, 0.2), "Chrome"))
    bevel(blower, 0.03, 2, 40)
    b.absorb(bake(blower))
    b.box((0, d["cab_front_y"] + 0.6, z + 0.24), (0.22, 0.14, 0.08), "Engine")
    for s in (-1, 1):
        for i in range(3):
            y = d["cab_front_y"] + 0.15 + i * 0.12
            b.bent([(s * (d["hood_half"] - 0.02), y, z - 0.2), (s * (d["hood_half"] + 0.05), y - 0.05, z - 0.25), (s * (d["hood_half"] + 0.07), y - 0.2, d["sill_z"] - 0.05)], 0.02, "Engine", 0.04, 6)


def body(b, d):
    _underbody(b, d)
    _hood(b, d)
    _cab(b, d)
    _bed(b, d)
    _fender(b, d, d["wheel_front_y"], True)
    _fender(b, d, d["wheel_rear_y"], False)
    _front(b, d)
    _interior(b, d)
    _extras(b, d)
