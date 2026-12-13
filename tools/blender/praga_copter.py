import json
import pathlib
import sys
import traceback

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from mesh_kit import Builder
import praga_geometry as geometry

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
    "CabDark": "{30CE9F39DF48E634}Assets/Vehicles/Helicopters/ASH_PragaCopter/Data/ASH_PragaCopter_CabDark.emat",
    "BarrelA": "{55DEA6C49D38EF2F}Assets/Vehicles/Helicopters/ASH_PragaCopter/Data/ASH_PragaCopter_BarrelA.emat",
    "BarrelB": "{5D5DCDE3628DD0B5}Assets/Vehicles/Helicopters/ASH_PragaCopter/Data/ASH_PragaCopter_BarrelB.emat",
    "BarrelC": "{AFEFCFCAF81ABE58}Assets/Vehicles/Helicopters/ASH_PragaCopter/Data/ASH_PragaCopter_BarrelC.emat",
    "Console": "{30743A0AEBF4A605}Assets/Vehicles/Helicopters/ASH_PragaCopter/Data/ASH_PragaCopter_Console.emat",
    "Gauge": "{2ED933DB386B7386}Assets/Vehicles/Helicopters/ASH_PragaCopter/Data/ASH_PragaCopter_Gauge.emat",
    "Lens": "{07FB7588B449E348}Assets/Vehicles/Helicopters/ASH_PragaCopter/Data/ASH_PragaCopter_Lens.emat",
    "Blade": "{1E08829AC554BC5E}Assets/Vehicles/Helicopters/ASH_PragaCopter/Data/ASH_PragaCopter_Blade.emat",
    "TailBlade": "{D4CF025E83A658F0}Assets/Vehicles/Helicopters/ASH_PragaCopter/Data/ASH_PragaCopter_TailBlade.emat",
    "Rubber": "{7865CA0DF320C8F8}Assets/Vehicles/Helicopters/ASH_PragaCopter/Data/ASH_PragaCopter_Rubber.emat",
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
    mat.diffuse_color = geometry.PREVIEW_COLORS.get(name, (0.5, 0.5, 0.5, 1))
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
    pilot = Vector((d["seat_x"], d["seat_y"], geometry.deck_top(d) + d["seat_height"]))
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
        "v_exhaus": Vector((0.45, d["cab_back"] - 1.35, geometry.deck_top(d) + 1.5)),
        "stepIn_pilot": Vector((1.75, d["seat_y"] - 0.4, 0.0)),
        "stepIn_copilot": Vector((-1.75, d["seat_y"] - 0.4, 0.0)),
    }
    n = d["barrels_per_side"]
    half = (n * d["barrel_length"] + (n - 1) * 0.025) / 2 - 0.3
    front_y = d["pontoon_center_y"] + half
    back_y = d["pontoon_center_y"] - half
    px = d["pontoon_x"]
    contacts = {"L01": (-px, front_y), "L02": (-px, back_y), "R01": (px, front_y), "R02": (px, back_y)}
    for key, (x, y) in contacts.items():
        placed[f"v_ground_contact_{key}"] = Vector((x, y, 0.0))
    matrices = {}
    for name, (position, axes) in reference.items():
        m = blender_matrix(position, axes)
        if name in placed:
            m.translation = placed[name]
        else:
            offset = Vector((shift.x if m.translation.x >= 0 else -shift.x, shift.y, shift.z))
            m.translation = m.translation + offset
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
    builder_fn(b, DIMENSIONS)
    b.finish(mesh, material, bone="v_rotor")
    skeleton_utils.bind_mesh_to_armature(mesh, armature)
    for collider_name, fn in hub_colliders:
        add_collider(collection, collider_name, "FireGeo", "metal", fn)
    return collection


def add_collider(collection, name, usage, key, fn):
    obj = bpy.data.objects.new(name, bpy.data.meshes.new(name))
    collection.objects.link(obj)
    obj["usage"] = usage
    cb = Builder()
    fn(cb)
    for face in cb.bm.faces:
        face.material_index = 0
    obj.data.materials.append(collider_material(key))
    cb.bm.to_mesh(obj.data)
    cb.bm.free()
    return obj


def main():
    import addon_utils
    addon_utils.enable("EnfusionBlenderTools", default_set=True)
    from EnfusionBlenderTools.core import skeleton_utils
    from EnfusionBlenderTools.core.fbx import fbx_io

    bpy.ops.wm.read_homefile(use_empty=True)
    d = DIMENSIONS
    collection = bpy.data.collections.new("ASH_PragaCopter")
    bpy.context.scene.collection.children.link(collection)

    matrices = layout(read_reference())
    armature = build_skeleton(matrices)

    body = bpy.data.objects.new("body_LOD0", bpy.data.meshes.new("body_LOD0"))
    collection.objects.link(body)
    b = Builder()
    geometry.body(b, d)
    b.finish(body, material)
    skeleton_utils.bind_mesh_to_armature(body, armature)

    for name, usage, key, fn in geometry.colliders(d):
        add_collider(collection, name, usage, key, fn)
    add_collider(collection, "UTM_FG_Body", "FireGeo", "metal_3mm", lambda cb: geometry.body(cb, d))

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
            (ROTOR_MAIN, build_rotor("ASH_PragaCopter_RotorMain", matrices["v_rotor"], geometry.main_rotor, [
                ("UTM_FG_RotorHub_Bottom", lambda b: b.tube(hub - Vector((0, 0, 0.3)), hub, 0.1, "Steel", 8)),
                ("UTM_FG_RotorHub_Upper", lambda b: b.box(tuple(hub + Vector((0, 0, 0.06))), (0.8, 0.22, 0.14), "Steel")),
            ])),
            (ROTOR_TAIL, build_rotor("ASH_PragaCopter_RotorTail", matrices["v_tail_rotor"], geometry.tail_rotor, [
                ("UTM_FG_RotorHub", lambda b: b.disc(tuple(tail), (1, 0, 0), 0.1, 0.2, "Steel", 8)),
            ])),
        ]
        for path, rotor_collection in rotors:
            for xob in fbx_io.export_collection(path, rotor_collection, settings).xob_resources:
                print("XOB", xob.resource_name)

    bpy.ops.wm.save_as_mainfile(filepath=str(REPO / "work" / "ASH_PragaCopter.blend"))


try:
    main()
    print("status: OK")
except Exception:
    traceback.print_exc(file=sys.stdout)
    print("status: FAIL")
