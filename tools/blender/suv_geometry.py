import math

from mathutils import Matrix, Vector

from mesh_kit import bake, bevel, cut, temp_object
from buggy_geometry import bucket_seat, plow_dozer, plow_ram, plow_ram_blade, reinforcing_material
from capri_geometry import PREVIEW_COLORS as CAPRI_COLORS
from capri_geometry import _arc
from buggy_origins_geometry import engine_plates

PREVIEW_COLORS = dict(CAPRI_COLORS)
PREVIEW_COLORS["SuvBlack"] = (0.025, 0.026, 0.03, 1)
PREVIEW_COLORS["Trim"] = (0.06, 0.06, 0.06, 1)
PREVIEW_COLORS["Gun"] = (0.1, 0.1, 0.095, 1)
PREVIEW_COLORS["Glass"] = (0.04, 0.05, 0.06, 1)

__all__ = ["body", "engine_plates", "offroad_wheel", "plow_ram", "plow_ram_blade", "plow_dozer", "reinforcing_material", "wheel_preview", "PREVIEW_COLORS"]


def offroad_wheel(b, d):
    r = d["wheel_radius"]
    w = d["wheel_width"]
    axis = (1, 0, 0)
    b.lathe((0, 0, 0), axis, [(0.66 * r, 0.02), (0.8 * r, 0.0), (r - 0.025, 0.01), (r, 0.05), (r, w - 0.05), (r - 0.025, w - 0.01), (0.8 * r, w), (0.66 * r, w - 0.02)], "Tire", 36)
    b.lathe((0.0, 0, 0), axis, [(0.66 * r, 0.02), (0.64 * r, 0.035), (0.16 * r, 0.05), (0.0, 0.05)], "Chrome", 30)
    for i in range(6):
        a = 2 * math.pi * i / 6
        rot = Matrix.Rotation(a, 3, "X")
        center = rot @ Vector((0.012, 0, 0.4 * r))
        b.box(tuple(center), (0.02, 0.07 * r * 2.2, 0.45 * r), "Chrome", rot=rot)
    b.lathe((-0.01, 0, 0), axis, [(0.0, 0.0), (0.14 * r, 0.0), (0.15 * r, 0.03), (0.0, 0.035)], "Chrome", 16)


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


def _lower_body(b, d):
    tail, nose = d["tail_y"], d["nose_y"]
    bottom, belt = d["rocker_z"], d["belt_z"]
    cowl_y, cowl_z, hood_z = d["cowl_y"], d["cowl_z"], d["hood_front_z"]
    outline = [
        (tail, bottom + 0.06), (tail + 0.05, bottom), (nose - 0.08, bottom), (nose, bottom + 0.1),
        (nose + 0.01, hood_z - 0.06), (nose - 0.04, hood_z), (cowl_y, cowl_z), (cowl_y - 0.05, belt),
        (tail + 0.02, belt), (tail, belt - 0.05),
    ]
    half = d["body_half"]
    shell = temp_object("lower", lambda c: c.prism(outline, -half, half, "SuvBlack", True))
    for y in (d["wheel_front_y"], d["wheel_rear_y"]):
        well = temp_object("well", lambda c, y=y: c.disc((0, y, d["wheel_radius"]), (1, 0, 0), d["well_radius"], 3.0, "SuvBlack", 40))
        cut(shell, well)
    bake(shell)
    bevel(shell, 0.045, 3, 40)
    b.absorb(bake(shell))
    for s in (-1, 1):
        x = s * (half + 0.012)
        for y in (d["wheel_front_y"], d["wheel_rear_y"]):
            arc = _arc(y, d["wheel_radius"], d["well_radius"] + 0.012, 180, 0, 16)
            arc = [p for p in arc if p[1] > bottom - 0.01]
            b.path([(x, py, pz) for py, pz in arc], 0.022, "Trim", 6)
        b.box((s * (half + 0.01), (d["wheel_front_y"] + d["wheel_rear_y"]) / 2, bottom + 0.06), (0.02, d["wheel_front_y"] - d["wheel_rear_y"] - 2 * d["well_radius"] - 0.05, 0.12), "Trim")
        step = temp_object("step", lambda c, s=s: c.box((s * (half + 0.07), (d["wheel_front_y"] + d["wheel_rear_y"]) / 2, bottom - 0.05), (0.14, d["wheel_front_y"] - d["wheel_rear_y"] - 2 * d["well_radius"] - 0.1, 0.035), "Trim"))
        bevel(step, 0.01, 2, 40)
        b.absorb(bake(step))
        b.box((s * (half + 0.004), (d["wheel_front_y"] + d["wheel_rear_y"]) / 2, belt - 0.12), (0.01, d["wheel_front_y"] - d["wheel_rear_y"], 0.01), "SuvBlack")
    b.box((0, d["tail_y"] + 0.05, bottom + 0.05), (2 * half - 0.05, 0.12, 0.1), "Trim")


def _greenhouse(b, d):
    belt, roof = d["belt_z"], d["roof_z"]
    yb0, yb1 = d["tail_y"] + 0.03, d["cowl_y"] - 0.05
    yt0, yt1 = d["tail_y"] + 0.06, d["windshield_top_y"]
    hb, ht = d["body_half"] - 0.04, d["roof_half"]
    glass = temp_object("glass", lambda c: c.hexa([
        (-hb, yb0, belt), (-hb, yb1, belt), (hb, yb1, belt), (hb, yb0, belt),
        (-ht, yt0, roof), (-ht, yt1, roof), (ht, yt1, roof), (ht, yt0, roof),
    ], "Glass"))
    bevel(glass, 0.03, 2, 40)
    b.absorb(bake(glass))
    roof_panel = temp_object("roof", lambda c: c.box((0, (yt0 + yt1) / 2 - 0.02, roof + 0.012), (2 * ht + 0.02, yt1 - yt0 + 0.04, 0.03), "SuvBlack"))
    bevel(roof_panel, 0.012, 2, 40)
    b.absorb(bake(roof_panel))

    def side_point(y, z, s):
        t = (z - belt) / (roof - belt)
        x = hb + (ht - hb) * t
        return (s * (x + 0.006), y, z)

    for s in (-1, 1):
        b.path([side_point(yb1, belt, s), side_point(yt1, roof, s)], 0.028, "SuvBlack", 6)
        for y in d["pillars_y"]:
            b.path([side_point(y, belt + 0.02, s), side_point(y, roof - 0.03, s)], 0.03, "SuvBlack", 6)
        b.path([side_point(yb1 - 0.02, belt + 0.035, s), side_point(yb0 + 0.04, belt + 0.035, s)], 0.008, "Chrome", 4)
        b.tube((s * (ht - 0.06), yt0 + 0.25, roof + 0.05), (s * (ht - 0.06), yt1 - 0.25, roof + 0.05), 0.014, "Trim", 6)
        for y in (yt0 + 0.25, yt1 - 0.25):
            b.box((s * (ht - 0.06), y, roof + 0.035), (0.03, 0.05, 0.03), "Trim")
        mirror = temp_object("mirror", lambda c, s=s: c.box((s * (d["body_half"] + 0.12), yb1 - 0.15, belt + 0.1), (0.2, 0.07, 0.15), "SuvBlack"))
        bevel(mirror, 0.02, 2, 40)
        b.absorb(bake(mirror))
        b.box((s * (d["body_half"] + 0.04), yb1 - 0.15, belt + 0.06), (0.08, 0.04, 0.04), "SuvBlack")
        for y in (d["pillars_y"][0] + 0.25, d["pillars_y"][1] + 0.25):
            b.box((s * (d["body_half"] + 0.01), y, belt - 0.07), (0.015, 0.16, 0.035), "Chrome")
    b.box((0, yb0 - 0.002, belt + 0.04), (2 * hb - 0.1, 0.012, 0.08), "SuvBlack")


def _front(b, d):
    y = d["nose_y"] + 0.012
    hood = d["hood_front_z"]
    gz = hood - 0.22
    frame = temp_object("grille", lambda c: c.box((0, y, gz), (0.9, 0.035, 0.36), "Chrome"))
    bevel(frame, 0.02, 2, 40)
    b.absorb(bake(frame))
    b.box((0, y + 0.012, gz + 0.09), (0.84, 0.01, 0.12), "Trim")
    b.box((0, y + 0.012, gz - 0.1), (0.84, 0.01, 0.12), "Trim")
    b.box((0, y + 0.02, gz), (0.92, 0.02, 0.07), "SuvBlack")
    b.box((0, y + 0.034, gz), (0.14, 0.01, 0.05), "Chrome")
    for s in (-1, 1):
        lamp = temp_object("lamp", lambda c, s=s: c.box((s * 0.6, y - 0.005, gz + 0.03), (0.28, 0.04, 0.28), "Chrome"))
        bevel(lamp, 0.02, 2, 40)
        b.absorb(bake(lamp))
        b.box((s * 0.6, y + 0.016, gz + 0.09), (0.24, 0.01, 0.1), "Lens")
        b.box((s * 0.6, y + 0.016, gz - 0.04), (0.24, 0.01, 0.1), "Lens")
    bumper = temp_object("bumper", lambda c: c.box((0, y + 0.03, d["rocker_z"] + 0.12), (2 * d["body_half"] + 0.02, 0.16, 0.24), "SuvBlack"))
    bevel(bumper, 0.04, 3, 40)
    b.absorb(bake(bumper))
    for s in (-1, 1):
        b.disc((s * 0.55, y + 0.115, d["rocker_z"] + 0.1), (0, 1, 0), 0.045, 0.02, "Lens", 14, rim_material="Chrome")
    b.box((0, y + 0.115, d["rocker_z"] + 0.04), (0.7, 0.02, 0.05), "Trim")
    by = y + 0.22
    for s in (-1, 1):
        b.tube((s * 0.42, y + 0.1, d["rocker_z"] + 0.12), (s * 0.42, by, d["rocker_z"] + 0.12), 0.03, "Trim", 8)
        b.bent([(s * 0.42, by, d["rocker_z"] + 0.02), (s * 0.42, by + 0.02, gz + 0.12), (s * 0.3, by - 0.02, gz + 0.2)], 0.03, "Trim", 0.05, 8)
    b.tube((-0.42, by, d["rocker_z"] + 0.3), (0.42, by, d["rocker_z"] + 0.3), 0.026, "Trim", 8)
    b.tube((-0.3, by - 0.02, gz + 0.2), (0.3, by - 0.02, gz + 0.2), 0.026, "Trim", 8)
    b.box((0, by + 0.01, d["rocker_z"] + 0.21), (0.6, 0.02, 0.16), "Trim")


def _rear(b, d):
    y = d["tail_y"] - 0.01
    for s in (-1, 1):
        lamp = temp_object("tail", lambda c, s=s: c.box((s * (d["body_half"] - 0.08), y, d["belt_z"] - 0.12), (0.14, 0.04, 0.36), "Red"))
        bevel(lamp, 0.015, 2, 40)
        b.absorb(bake(lamp))
    b.box((0, y - 0.005, d["belt_z"] - 0.22), (0.5, 0.01, 0.1), "Chrome")
    bumper = temp_object("rbumper", lambda c: c.box((0, y - 0.06, d["rocker_z"] + 0.1), (2 * d["body_half"] + 0.02, 0.18, 0.2), "SuvBlack"))
    bevel(bumper, 0.04, 3, 40)
    b.absorb(bake(bumper))
    b.box((0, y - 0.15, d["rocker_z"] + 0.04), (0.3, 0.06, 0.06), "Trim")


def _turret(b, d):
    cy, roof = d["turret_y"], d["roof_z"] + 0.025
    b.lathe((0, cy, roof), (0, 0, 1), [(0.36, 0.0), (0.45, 0.0), (0.45, 0.06), (0.36, 0.09)], "Gun", 28)
    b.tube((0, cy, roof + 0.05), (0, cy, roof + 0.42), 0.05, "Gun", 12)
    b.box((0, cy, roof + 0.44), (0.14, 0.16, 0.06), "Gun")
    gz, gy = roof + 0.52, cy + 0.08
    body = temp_object("m134", lambda c: c.box((0, gy, gz), (0.15, 0.36, 0.16), "Gun"))
    bevel(body, 0.02, 2, 40)
    b.absorb(bake(body))
    b.lathe((0, gy + 0.2, gz), (0, 1, 0), [(0.0, 0.0), (0.07, 0.0), (0.07, 0.08), (0.0, 0.08)], "Gun", 16)
    for i in range(6):
        a = math.radians(i * 60)
        x, z = math.cos(a) * 0.04, gz + math.sin(a) * 0.04
        b.tube((x, gy + 0.26, z), (x, gy + 0.98, z), 0.01, "Gun", 6)
    for yy in (gy + 0.58, gy + 0.94):
        b.lathe((0, yy, gz), (0, 1, 0), [(0.0, 0.0), (0.058, 0.0), (0.058, 0.025), (0.0, 0.025)], "Gun", 14)
    ammo = temp_object("ammo", lambda c: c.box((0.17, gy - 0.02, gz - 0.06), (0.14, 0.3, 0.2), "Plow"))
    bevel(ammo, 0.01, 2, 40)
    b.absorb(bake(ammo))
    b.bent([(0.1, gy + 0.05, gz + 0.02), (0.06, gy + 0.1, gz + 0.09), (0.0, gy + 0.12, gz + 0.06)], 0.02, "Gun", 0.04, 6)
    for s in (-1, 1):
        b.tube((s * 0.07, gy - 0.18, gz), (s * 0.07, gy - 0.3, gz - 0.03), 0.014, "Gun", 6)
    b.tube((-0.07, gy - 0.3, gz - 0.03), (0.07, gy - 0.3, gz - 0.03), 0.016, "Gun", 6)
    for s in (-1, 1):
        rot = Matrix.Rotation(math.radians(s * 32), 3, "Y") @ Matrix.Rotation(math.radians(-s * 12), 3, "Z")
        segments = 4
        for j in range(segments):
            a = math.radians(-30 + 60 * (j + 0.5) / segments)
            local = Vector((math.sin(a) * 0.4, math.cos(a) * 0.4 - 0.4, 0.0))
            center = Vector((s * 0.42, cy + 0.2, roof + 0.62)) + rot @ local
            seg_rot = rot @ Matrix.Rotation(-a, 3, "Z")
            b.box(tuple(center), (0.215, 0.025, 0.78), "Gun", rot=seg_rot)
        b.tube((s * 0.08, cy, roof + 0.3), (s * 0.3, cy + 0.12, roof + 0.36), 0.022, "Gun", 6)
        b.tube((s * 0.08, cy, roof + 0.62), (s * 0.3, cy + 0.12, roof + 0.7), 0.022, "Gun", 6)


def _interior(b, d):
    floor = d["rocker_z"] + 0.08
    bucket_seat(b, -d["seat_x"], d["seat_y"], floor)
    bucket_seat(b, d["seat_x"], d["seat_y"], floor)
    for row_y in (d["seat_y"] - 0.85, d["seat_y"] - 1.6):
        b.box((0, row_y, floor + 0.28), (2 * d["body_half"] - 0.25, 0.5, 0.12), "Seat")
        b.box((0, row_y - 0.24, floor + 0.6), (2 * d["body_half"] - 0.25, 0.1, 0.55), "Seat")
    dash = temp_object("dash", lambda c: c.box((0, d["cowl_y"] - 0.2, d["belt_z"] - 0.02), (2 * d["body_half"] - 0.12, 0.34, 0.18), "Trim"))
    bevel(dash, 0.03, 2, 40)
    b.absorb(bake(dash))
    sx, sy, sz = d["steering"]
    b.tube((sx, d["cowl_y"] - 0.3, d["belt_z"] - 0.08), (sx, sy + 0.06, sz - 0.03), 0.02, "Trim", 8)


def body(b, d):
    _lower_body(b, d)
    _greenhouse(b, d)
    _front(b, d)
    _rear(b, d)
    _interior(b, d)
    _turret(b, d)
