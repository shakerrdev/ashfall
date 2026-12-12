import json
import math
import pathlib
import sys
import traceback

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from mesh_kit import Builder

REPO = pathlib.Path(__file__).resolve().parents[2]
REFERENCE = REPO / "tools" / "blender" / "uh1h_bones.txt"
FOLDER = REPO / "Assets" / "Vehicles" / "Helicopters" / "ASH_PragaCopter"
TARGET = FOLDER / "ASH_PragaCopter.fbx"
ROTOR_MAIN = FOLDER / "ASH_PragaCopter_RotorMain.fbx"
ROTOR_TAIL = FOLDER / "ASH_PragaCopter_RotorTail.fbx"
PREVIEW = REPO / "work" / "praga"

DIMENSIONS = json.loads((pathlib.Path(__file__).resolve().parent / "praga_dimensions.json").read_text())

MATERIALS = {
    "Cab": "{05D9F37F45618F0B}Assets/Vehicles/Helicopters/ASH_PragaCopter/Data/ASH_PragaCopter_Cab.emat",
    "Barrel": "{A6A97EB5A1ECABBA}Assets/Vehicles/Helicopters/ASH_PragaCopter/Data/ASH_PragaCopter_Barrel.emat",
    "Truss": "{EEC599D5DEBADE04}Assets/Vehicles/Helicopters/ASH_PragaCopter/Data/ASH_PragaCopter_Truss.emat",
    "Wood": "{B0A118B650520238}Assets/Vehicles/Helicopters/ASH_PragaCopter/Data/ASH_PragaCopter_Wood.emat",
    "Steel": "{233BD33C2455B9E7}Assets/Vehicles/Helicopters/ASH_PragaCopter/Data/ASH_PragaCopter_Steel.emat",
    "Seat": "{CA3F77DE6CDF546A}Assets/Vehicles/Helicopters/ASH_PragaCopter/Data/ASH_PragaCopter_Seat.emat",
    "Interior": "{A6CA3F774B8C0A0F}Assets/Vehicles/Helicopters/ASH_PragaCopter/Data/ASH_PragaCopter_Interior.emat",
}

PREVIEW_COLORS = {
    "Cab": (0.2, 0.25, 0.12, 1),
    "Barrel": (0.15, 0.25, 0.45, 1),
    "Truss": (0.5, 0.15, 0.08, 1),
    "Wood": (0.45, 0.32, 0.2, 1),
    "Steel": (0.1, 0.1, 0.1, 1),
    "Seat": (0.15, 0.1, 0.06, 1),
    "Interior": (0.08, 0.09, 0.07, 1),
}

COLLIDER_MATERIALS = {
    "metal": "Metal_CE9253778DD8FBDE",
    "metal_3mm": "Metal_3mm_EDB153DC99889624",
    "engine": "Engine_0B9EB7B9C8DCC6A5",
    "fuel": "Fuel_tank_2E934203697527B6",
}

PLACED = {"v_root", "v_body", "v_rotor", "v_tail_rotor", "rotor_fx", "COM_UH1", "v_exhaus"}


def material(name):
    full = "ASH_PragaCopter_" + name
    if full in bpy.data.materials:
        return bpy.data.materials[full]
    mat = bpy.data.materials.new(full)
    mat.ebt_enfusion_shader_type = "MatPBRBasic"
    mat.ebt_resource_name = MATERIALS[name]
    mat.diffuse_color = PREVIEW_COLORS[name]
    return mat


def collider_material(key):
    name = COLLIDER_MATERIALS[key]
    return bpy.data.materials.get(name) or bpy.data.materials.new(name)


def enfusion_to_blender(vec):
    return Vector((vec[0], vec[2], vec[1]))


def parse_vector(text):
    return [float(v) for v in text.strip("<>").split(",")]


def read_reference():
    bones = {}
    for line in REFERENCE.read_text().splitlines():
        parts = line.split()
        if len(parts) != 7:
            continue
        name = parts[0]
        position = Vector([float(v) for v in parts[1:4]])
        axes = [Vector(parse_vector(p)) for p in parts[4:7]]
        bones[name] = (position, axes)
    return bones


def blender_matrix(position, axes):
    x = enfusion_to_blender(axes[0]).normalized()
    y = enfusion_to_blender(axes[2]).normalized()
    z = enfusion_to_blender(axes[1]).normalized()
    m = Matrix((x, y, z)).transposed().to_4x4()
    m.translation = enfusion_to_blender(position)
    return m


def layout(reference):
    d = DIMENSIONS
    pilot_ref = enfusion_to_blender(reference["pilot_idle"][0])
    pilot = Vector((d["seat_x"], d["seat_y"], d["deck_top"] + d["seat_height"]))
    shift = pilot - Vector((abs(pilot_ref.x), pilot_ref.y, pilot_ref.z))
    hub = Vector(d["rotor_hub"])
    tail = Vector(d["tail_rotor"])
    placed = {
        "v_root": Vector((0, 0, 0)),
        "v_body": Vector((0, 0, 0.53)),
        "v_rotor": hub,
        "v_tail_rotor": tail,
        "rotor_fx": hub + Vector((0, 0, 1.1)),
        "COM_UH1": Vector((0, 0.1, 1.05)),
        "v_exhaus": Vector((0.45, d["cab_back"] - 0.1, d["deck_top"] + d["cab_height"] - 0.2)),
        "stepIn_pilot": Vector((1.75, d["seat_y"] - 0.4, 0.0)),
        "stepIn_copilot": Vector((-1.75, d["seat_y"] - 0.4, 0.0)),
    }
    contacts = {"L01": (-0.95, 0.75), "L02": (-0.95, -0.25), "R01": (0.95, 0.75), "R02": (0.95, -0.25)}
    for key, (x, y) in contacts.items():
        placed[f"v_ground_contact_{key}"] = Vector((x, y, 0.0))
    matrices = {}
    for name, (position, axes) in reference.items():
        m = blender_matrix(position, axes)
        if name in placed:
            m.translation = placed[name]
        else:
            m.translation = m.translation + shift
        matrices[name] = m
    return matrices


def build_skeleton(matrices):
    from EnfusionBlenderTools.core import skeleton_utils

    collection = bpy.data.collections["ASH_PragaCopter"]
    root = bpy.data.objects.new("Armature", None)
    root.ebt_fbx_type = skeleton_utils.FBX_TYPE_LOCATOR
    collection.objects.link(root)

    bones = {}
    root_bone = skeleton_utils.create_bone_empty("v_root", matrices["v_root"])
    collection.objects.link(root_bone)
    root_bone.parent = root
    bones["v_root"] = root_bone
    body_bone = skeleton_utils.create_bone_empty("v_body", matrices["v_root"].inverted() @ matrices["v_body"])
    collection.objects.link(body_bone)
    body_bone.parent = root_bone
    bones["v_body"] = body_bone

    body_world = matrices["v_body"]
    for name, m in matrices.items():
        if name in bones or name.startswith("COM_"):
            continue
        if name.startswith("v_"):
            obj = skeleton_utils.create_bone_empty(name, body_world.inverted() @ m)
            collection.objects.link(obj)
            obj.parent = body_bone
            bones[name] = obj
        else:
            obj = bpy.data.objects.new(name, None)
            obj.ebt_fbx_type = skeleton_utils.FBX_TYPE_LOCATOR
            collection.objects.link(obj)
            obj.parent = root
            obj.matrix_world = m
    bpy.context.view_layer.update()
    armature = skeleton_utils.build_armature_from_bones(list(bones.values()))
    for c in list(armature.users_collection):
        c.objects.unlink(armature)
    collection.objects.link(armature)
    return armature


def barrel(b, x, y):
    d = DIMENSIONS
    r = d["barrel_radius"]
    half = d["barrel_length"] / 2
    b.disc((x, y, r), (0, 1, 0), r, d["barrel_length"], "Barrel", 18)
    for t in (-0.32, 0.0, 0.32):
        b.tube((x, y + t * half * 2 - 0.02, r), (x, y + t * half * 2 + 0.02, r), r + 0.012, "Barrel", 18)
    b.disc((x + 0.12, y + half + 0.005, r + 0.12), (0, 1, 0), 0.03, 0.02, "Steel", 8)


def build_body(b):
    d = DIMENSIONS
    r = d["barrel_radius"]
    for x, y in d["barrels"]:
        barrel(b, x, y)

    deck_w, deck_l, deck_t = d["deck"]
    deck_z = 2 * r + 0.04
    for x in (-0.95, 0.95):
        b.box((x, d["deck_center_y"], deck_z - 0.02), (0.12, deck_l, 0.1), "Wood")
    b.box((0, -1.35, deck_z - 0.02), (0.6, 0.6, 0.1), "Wood")
    plank_w = 0.16
    count = int(deck_w / (plank_w + 0.02))
    for i in range(count):
        x = -deck_w / 2 + plank_w / 2 + i * (plank_w + 0.02)
        b.box((x, d["deck_center_y"], deck_z + deck_t / 2 + 0.03), (plank_w, deck_l, deck_t), "Wood")
    for x, y in d["barrels"]:
        for s in (-1, 1):
            b.tube((x - 0.25, y + s * 0.3, r + 0.05), (x + 0.25, y + s * 0.3, r + 0.05), 0.012, "Steel", 6)
            b.path([(x - 0.3, y + s * 0.3, deck_z), (x - r - 0.02, y + s * 0.3, r), (x, y + s * 0.3, -0.01), (x + r + 0.02, y + s * 0.3, r), (x + 0.3, y + s * 0.3, deck_z)], 0.012, "Steel", 6)

    top = d["deck_top"]
    front = d["cab_front"]
    back = d["cab_back"]
    w = d["cab_width"] / 2
    h = d["cab_height"]
    belt = top + 0.95
    roof = top + h
    t = 0.04

    b.box((0, (front + back) / 2, top + 0.02), (w * 2, front - back, 0.04), "Interior")
    for s in (-1, 1):
        b.hexa([(s * w, back, top), (s * (w - t), back, top), (s * (w - t), front - 0.35, top), (s * w, front - 0.35, top),
                (s * w, back, belt), (s * (w - t), back, belt), (s * (w - t), front - 0.35, belt), (s * w, front - 0.35, belt)], "Cab")
        b.hexa([(s * w, back, belt), (s * (w - t), back, belt), (s * (w - t), back + 0.12, belt), (s * w, back + 0.12, belt),
                (s * w, back, roof - 0.12), (s * (w - t), back, roof - 0.12), (s * (w - t), back + 0.12, roof - 0.12), (s * w, back + 0.12, roof - 0.12)], "Cab")
        b.hexa([(s * w, front - 0.5, belt), (s * (w - t), front - 0.5, belt), (s * (w - t), front - 0.35, belt), (s * w, front - 0.35, belt),
                (s * (w - 0.02), front - 0.62, roof - 0.1), (s * (w - t - 0.02), front - 0.62, roof - 0.1), (s * (w - t - 0.02), front - 0.48, roof - 0.1), (s * (w - 0.02), front - 0.48, roof - 0.1)], "Cab")
        b.box((s * (w - 0.01), (front + back) / 2 - 0.15, belt + 0.03), (0.07, front - back - 0.3, 0.06), "Cab")
    b.hexa([(-w, back, top), (w, back, top), (w, back + t, top), (-w, back + t, top),
            (-w, back, roof - 0.1), (w, back, roof - 0.1), (w, back + t, roof - 0.1), (-w, back + t, roof - 0.1)], "Cab")
    b.box((0, back + 0.02, belt + 0.35), (0.9, 0.06, 0.32), "Interior")

    b.hexa([(-w, front - 0.35, top), (w, front - 0.35, top), (w, front, top), (-w, front, top),
            (-w, front - 0.35, belt), (w, front - 0.35, belt), (w, front - 0.05, belt), (-w, front - 0.05, belt)], "Cab")
    b.hexa([(-w + 0.1, front, top + 0.1), (w - 0.1, front, top + 0.1), (w - 0.1, front + 0.06, top + 0.1), (-w + 0.1, front + 0.06, top + 0.1),
            (-w + 0.1, front - 0.05, belt - 0.1), (w - 0.1, front - 0.05, belt - 0.1), (w - 0.1, front + 0.01, belt - 0.1), (-w + 0.1, front + 0.01, belt - 0.1)], "Interior")
    for i in range(9):
        x = -0.7 + i * 0.175
        b.box((x, front + 0.04, (top + belt) / 2), (0.05, 0.05, belt - top - 0.3), "Cab")
    for s in (-1, 1):
        b.disc((s * (w - 0.25), front + 0.03, belt - 0.25), (0, 1, 0), 0.11, 0.08, "Steel", 14)
    b.box((0, front - 0.12, belt + 0.02), (w * 2, 0.3, 0.05), "Cab")
    for x in (-w + 0.04, -0.03, w - 0.04):
        b.hexa([(x - 0.04, front - 0.08, belt), (x + 0.04, front - 0.08, belt), (x + 0.04, front - 0.02, belt), (x - 0.04, front - 0.02, belt),
                (x - 0.04, front - 0.42, roof - 0.08), (x + 0.04, front - 0.42, roof - 0.08), (x + 0.04, front - 0.36, roof - 0.08), (x - 0.04, front - 0.36, roof - 0.08)], "Cab")
    b.hexa([(-w, front - 0.5, roof - 0.12), (w, front - 0.5, roof - 0.12), (w, back, roof - 0.12), (-w, back, roof - 0.12),
            (-w + 0.1, front - 0.45, roof), (w - 0.1, front - 0.45, roof), (w - 0.1, back + 0.05, roof), (-w + 0.1, back + 0.05, roof)], "Cab")
    b.hexa([(-w, front - 0.42, roof - 0.12), (w, front - 0.42, roof - 0.12), (w, front - 0.5, roof - 0.12), (-w, front - 0.5, roof - 0.12),
            (-w + 0.1, front - 0.45, roof), (w - 0.1, front - 0.45, roof), (w - 0.1, front - 0.47, roof), (-w + 0.1, front - 0.47, roof)], "Cab")

    for s in (-1, 1):
        x = s * d["seat_x"]
        y = d["seat_y"]
        b.box((x, y + 0.05, top + 0.42), (0.5, 0.5, 0.1), "Seat")
        b.box((x, y - 0.25, top + 0.8), (0.5, 0.1, 0.7), "Seat", tilt_x=-10)
        b.box((x, y + 0.05, top + 0.2), (0.42, 0.42, 0.34), "Interior")
    b.box((0, front - 0.32, belt - 0.05), (w * 2 - 0.1, 0.25, 0.3), "Interior")

    hub = Vector(d["rotor_hub"])
    for sx in (-0.35, 0.35):
        for sy in (-0.25, 0.25):
            b.tube((sx, d["seat_y"] - 0.1 + sy, roof), (hub.x + sx * 0.25, hub.y + sy * 0.25, hub.z - 0.45), 0.035, "Truss", 8)
    b.tube((hub.x, hub.y, roof - 0.05), (hub.x, hub.y, hub.z - 0.2), 0.09, "Steel", 14)
    b.box((hub.x, hub.y, hub.z - 0.42), (0.36, 0.36, 0.08), "Steel")
    b.box((hub.x, hub.y - 0.35, roof + 0.2), (0.6, 0.55, 0.4), "Steel")
    b.disc((hub.x + 0.35, hub.y - 0.35, roof + 0.25), (1, 0, 0), 0.16, 0.12, "Steel", 12)
    b.path([(0.45, back - 0.1, roof - 0.2), (0.45, back - 0.25, roof + 0.25), (0.45, back - 0.3, roof + 0.55)], 0.05, "Steel", 10)

    tail = Vector(d["tail_rotor"])
    start_top = Vector((0, back - 0.02, roof - 0.15))
    start_low = Vector((0, back - 0.02, belt - 0.2))
    end = Vector((0, tail.y + 0.35, tail.z - 0.05))
    width0, width1 = 0.36, 0.12
    segments = 7
    nodes = []
    for i in range(segments + 1):
        f = i / segments
        center_top = start_top.lerp(end, f)
        center_low = start_low.lerp(end + Vector((0, 0, -0.04)), f)
        wd = width0 + (width1 - width0) * f
        nodes.append([center_top + Vector((-wd, 0, 0)), center_top + Vector((wd, 0, 0)), center_low + Vector((-wd, 0, 0)), center_low + Vector((wd, 0, 0))])
    for i in range(segments):
        a, c = nodes[i], nodes[i + 1]
        for k in range(4):
            b.tube(a[k], c[k], 0.03, "Truss", 6)
        b.tube(a[0], c[2], 0.018, "Truss", 6)
        b.tube(a[1], c[3], 0.018, "Truss", 6)
        b.tube(a[0], c[1], 0.018, "Truss", 6)
        b.tube(a[2], c[3], 0.018, "Truss", 6)
    for n in nodes:
        b.tube(n[0], n[1], 0.02, "Truss", 6)
        b.tube(n[2], n[3], 0.02, "Truss", 6)
        b.tube(n[0], n[2], 0.02, "Truss", 6)
        b.tube(n[1], n[3], 0.02, "Truss", 6)
    b.tube(end + Vector((0, 0.1, 0)), Vector((tail.x - 0.05, tail.y, tail.z)), 0.05, "Steel", 10)
    b.box((0, tail.y + 0.2, tail.z + 0.35), (0.04, 0.45, 0.8), "Cab")
    b.tube((0, start_top.y - 0.2, start_top.z + 0.1), (0, tail.y + 0.6, tail.z + 0.05), 0.03, "Steel", 8)
    b.tube((0.25, back - 0.3, deck_z + 0.08), (0, -1.6, deck_z + 0.08), 0.03, "Truss", 6)
    b.tube((-0.25, back - 0.3, deck_z + 0.08), (0, -1.6, deck_z + 0.08), 0.03, "Truss", 6)
    b.tube((0, -1.6, deck_z + 0.08), nodes[2][2], 0.03, "Truss", 6)


def collider(name, usage, material_key, builder_fn):
    obj = bpy.data.objects.new(name, bpy.data.meshes.new(name))
    bpy.data.collections["ASH_PragaCopter"].objects.link(obj)
    obj["usage"] = usage
    b = Builder()
    builder_fn(b)
    for face in b.bm.faces:
        face.material_index = 0
    obj.data.materials.append(collider_material(material_key))
    b.bm.to_mesh(obj.data)
    b.bm.free()
    return obj


def build_colliders():
    d = DIMENSIONS
    r = d["barrel_radius"]
    top = d["deck_top"]
    w = d["cab_width"] / 2
    for i, (x, y) in enumerate(d["barrels"]):
        collider(f"UCX_Barrel_{i + 1:02d}", "Vehicle", "metal", lambda b, x=x, y=y: b.disc((x, y, r), (0, 1, 0), r, d["barrel_length"], "Barrel", 10))
    collider("UBX_Deck", "Vehicle", "metal", lambda b: b.box((0, d["deck_center_y"], top - 0.04), (d["deck"][0], d["deck"][1], 0.14), "Wood"))
    collider("UBX_Cab", "Vehicle", "metal", lambda b: b.box((0, (d["cab_front"] + d["cab_back"]) / 2, top + d["cab_height"] / 2), (d["cab_width"], d["cab_front"] - d["cab_back"], d["cab_height"]), "Cab"))
    tail = Vector(d["tail_rotor"])
    collider("UBX_Tail", "Vehicle", "metal", lambda b: b.hexa([
        (-0.36, d["cab_back"], top + 0.75), (0.36, d["cab_back"], top + 0.75), (0.12, tail.y + 0.3, tail.z - 0.1), (-0.12, tail.y + 0.3, tail.z - 0.1),
        (-0.36, d["cab_back"], top + d["cab_height"] - 0.1), (0.36, d["cab_back"], top + d["cab_height"] - 0.1), (0.12, tail.y + 0.3, tail.z + 0.1), (-0.12, tail.y + 0.3, tail.z + 0.1)], "Truss"))
    hub = Vector(d["rotor_hub"])
    collider("UCX_FG_Engine", "FireGeo", "engine", lambda b: b.box((hub.x, hub.y - 0.35, top + d["cab_height"] + 0.2), (0.6, 0.55, 0.4), "Steel"))
    collider("UCX_FG_FuelTank", "FireGeo", "fuel", lambda b: b.box((0, d["cab_back"] + 0.02, top + 1.3), (0.9, 0.06, 0.32), "Steel"))
    collider("UTM_FG_Body", "FireGeo", "metal_3mm", build_body)


def blade(b, hub, direction, inner, outer, chord, thickness, droop, material):
    d = direction.normalized()
    side = Vector((0, 0, 1)).cross(d).normalized() if abs(d.z) < 0.9 else Vector((1, 0, 0))
    up = d.cross(side).normalized()
    a = hub + d * inner
    c = hub + d * outer - up * droop
    lo = [a - side * chord / 2 - up * thickness / 2, a + side * chord / 2 - up * thickness / 2, c + side * chord * 0.42 - up * thickness / 2, c - side * chord * 0.42 - up * thickness / 2]
    hi = [v + up * thickness for v in lo]
    b.hexa(lo + hi, material)


def rotor_skeleton(collection, hub_matrix):
    from EnfusionBlenderTools.core import skeleton_utils

    root = bpy.data.objects.new("Armature", None)
    root.ebt_fbx_type = skeleton_utils.FBX_TYPE_LOCATOR
    collection.objects.link(root)
    v_root = skeleton_utils.create_bone_empty("v_root", Matrix.Identity(4))
    collection.objects.link(v_root)
    v_root.parent = root
    v_rotor = skeleton_utils.create_bone_empty("v_rotor", hub_matrix)
    collection.objects.link(v_rotor)
    v_rotor.parent = v_root
    bpy.context.view_layer.update()
    armature = skeleton_utils.build_armature_from_bones([v_root, v_rotor])
    for c in list(armature.users_collection):
        c.objects.unlink(armature)
    collection.objects.link(armature)
    return armature


def build_rotor(name, hub_matrix, builder_fn, hub_colliders):
    from EnfusionBlenderTools.core import skeleton_utils

    collection = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(collection)
    armature = rotor_skeleton(collection, hub_matrix)
    mesh = bpy.data.objects.new(name + "_LOD0", bpy.data.meshes.new(name + "_LOD0"))
    collection.objects.link(mesh)
    b = Builder()
    builder_fn(b)
    b.finish(mesh, material, bone="v_rotor")
    skeleton_utils.bind_mesh_to_armature(mesh, armature)
    for collider_name, fn in hub_colliders:
        obj = bpy.data.objects.new(collider_name, bpy.data.meshes.new(collider_name))
        collection.objects.link(obj)
        obj["usage"] = "FireGeo"
        cb = Builder()
        fn(cb)
        for face in cb.bm.faces:
            face.material_index = 0
        obj.data.materials.append(collider_material("metal"))
        cb.bm.to_mesh(obj.data)
        cb.bm.free()
    return collection


def main_rotor_geometry(b):
    d = DIMENSIONS
    hub = Vector(d["rotor_hub"])
    radius = d["rotor_diameter"] / 2
    b.tube(hub - Vector((0, 0, 0.25)), hub + Vector((0, 0, 0.12)), 0.07, "Steel", 12)
    b.box(tuple(hub + Vector((0, 0, 0.05))), (0.7, 0.16, 0.1), "Steel")
    b.disc(tuple(hub + Vector((0, 0, 0.14))), (0, 0, 1), 0.1, 0.06, "Steel", 12)
    for sign in (-1, 1):
        blade(b, hub + Vector((0, 0, 0.05)), Vector((sign, 0, 0)), 0.3, radius, 0.3, 0.04, 0.08, "Truss")
        b.box(tuple(hub + Vector((sign * 0.3, 0, 0.05))), (0.16, 0.2, 0.08), "Steel")


def tail_rotor_geometry(b):
    d = DIMENSIONS
    hub = Vector(d["tail_rotor"])
    radius = d["tail_rotor_diameter"] / 2
    b.disc(tuple(hub), (1, 0, 0), 0.07, 0.16, "Steel", 10)
    for sign in (-1, 1):
        blade(b, hub + Vector((-0.06, 0, 0)), Vector((0, 0, sign)), 0.06, radius, 0.12, 0.025, 0.0, "Truss")


def render_previews():
    PREVIEW.mkdir(parents=True, exist_ok=True)
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE_NEXT"
    scene.render.resolution_x = 960
    scene.render.resolution_y = 640
    world = scene.world or bpy.data.worlds.new("preview")
    scene.world = world
    world.color = (0.55, 0.6, 0.65)
    for mat in bpy.data.materials:
        mat.use_nodes = True
        bsdf = mat.node_tree.nodes.get("Principled BSDF")
        if bsdf:
            bsdf.inputs["Base Color"].default_value = mat.diffuse_color
            bsdf.inputs["Roughness"].default_value = 0.7
    for obj in bpy.data.objects:
        if obj.type == "MESH" and obj.name.startswith("U"):
            obj.hide_render = True
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    sun.data.energy = 4
    sun.rotation_euler = (math.radians(50), 0, math.radians(35))
    scene.collection.objects.link(sun)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    cam.data.lens = 30
    scene.collection.objects.link(cam)
    scene.camera = cam
    target = Vector((0, -1.2, 1.3))
    for name, angle, height, dist in (("front", 30, 2.5, 10), ("side", 90, 1.5, 11), ("rear", 215, 3, 10), ("top", 60, 9, 6), ("cab", 20, 1.8, 4.5)):
        a = math.radians(angle)
        cam.location = target + Vector((math.sin(a) * dist, math.cos(a) * dist, height))
        cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = str(PREVIEW / f"{name}.png")
        bpy.ops.render.render(write_still=True)


def main():
    import addon_utils
    addon_utils.enable("EnfusionBlenderTools", default_set=True)
    from EnfusionBlenderTools.core import skeleton_utils
    from EnfusionBlenderTools.core.fbx import fbx_io

    bpy.ops.wm.read_homefile(use_empty=True)
    d = DIMENSIONS
    d["deck_top"] = 2 * d["barrel_radius"] + 0.04 + d["deck"][2] + 0.07
    collection = bpy.data.collections.new("ASH_PragaCopter")
    bpy.context.scene.collection.children.link(collection)

    matrices = layout(read_reference())
    armature = build_skeleton(matrices)

    body = bpy.data.objects.new("body_LOD0", bpy.data.meshes.new("body_LOD0"))
    collection.objects.link(body)
    b = Builder()
    build_body(b)
    b.finish(body, material)
    skeleton_utils.bind_mesh_to_armature(body, armature)

    build_colliders()

    com = bpy.data.objects.new("COM_PragaCopter", None)
    collection.objects.link(com)
    com.ebt_fbx_type = skeleton_utils.FBX_TYPE_LOCATOR
    com.location = matrices["COM_UH1"].translation

    if "--no-export" not in sys.argv:
        TARGET.parent.mkdir(parents=True, exist_ok=True)
        settings = fbx_io.FBXExportSettings(
            export_as_single_simple_collider=False,
            force_guid_usage=False,
            update_surface_materials=False,
            global_scale=1.0,
            validation_level=None,
        )
        result = fbx_io.export_collection(TARGET, collection, settings)
        for xob in result.xob_resources:
            print("XOB", xob.resource_name)
        hub = Vector(d["rotor_hub"])
        tail = Vector(d["tail_rotor"])
        rotors = [
            (ROTOR_MAIN, build_rotor("ASH_PragaCopter_RotorMain", matrices["v_rotor"], main_rotor_geometry, [
                ("UTM_FG_RotorHub_Bottom", lambda b: b.tube(hub - Vector((0, 0, 0.3)), hub, 0.1, "Steel", 8)),
                ("UTM_FG_RotorHub_Upper", lambda b: b.box(tuple(hub + Vector((0, 0, 0.06))), (0.8, 0.22, 0.14), "Steel")),
            ])),
            (ROTOR_TAIL, build_rotor("ASH_PragaCopter_RotorTail", matrices["v_tail_rotor"], tail_rotor_geometry, [
                ("UTM_FG_RotorHub", lambda b: b.disc(tuple(tail), (1, 0, 0), 0.1, 0.2, "Steel", 8)),
            ])),
        ]
        for path, rotor_collection in rotors:
            for xob in fbx_io.export_collection(path, rotor_collection, settings).xob_resources:
                print("XOB", xob.resource_name)

    bpy.ops.wm.save_as_mainfile(filepath=str(REPO / "work" / "ASH_PragaCopter.blend"))

    if "--preview" in sys.argv:
        render_previews()


try:
    main()
    print("status: OK")
except Exception:
    traceback.print_exc()
    print("status: FAIL")
