import json
import pathlib
import sys
import traceback

import bmesh
import bpy
from mathutils import Matrix

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from mesh_kit import Builder
from ebt_export import export
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
VARIANT = ARGS[0] if ARGS else "classic"

ORIGINS_LIKE = ("origins", "bathmobile", "capri", "suv")
if VARIANT == "origins":
    import buggy_origins_geometry as geometry
    NAME = "ASH_ScrapBuggyOrigins"
    DIMENSIONS_FILE = "buggy_origins_dimensions.json"
elif VARIANT == "suv":
    import suv_geometry as geometry
    NAME = "ASH_ArmoredSUV"
    DIMENSIONS_FILE = "suv_dimensions.json"
elif VARIANT == "capri":
    import capri_geometry as geometry
    NAME = "ASH_GatlingCapri"
    DIMENSIONS_FILE = "capri_dimensions.json"
elif VARIANT == "bathmobile":
    import bathmobile_geometry as geometry
    NAME = "ASH_Bathmobile"
    DIMENSIONS_FILE = "bathmobile_dimensions.json"
else:
    import buggy_geometry as geometry
    NAME = "ASH_ScrapBuggy"
    DIMENSIONS_FILE = "buggy_dimensions.json"

REPO = pathlib.Path(__file__).resolve().parents[2]
SOURCE = REPO / "tools" / "blender" / "SampleCar_01.fbx"
TARGET = REPO / "Assets" / "Vehicles" / "Wheeled" / "ASH_ScrapBuggy" / f"{NAME}.fbx"
PARTS = {
    "PlowRam": (geometry.plow_ram, geometry.plow_ram_blade, True),
    "PlowDozer": (geometry.plow_dozer, None, True),
}
if hasattr(geometry, "engine_plates"):
    PARTS["EnginePlates"] = (geometry.engine_plates, None, False)
WHEEL_COLLIDER_MATERIAL = "Rubber_tire_4mm_min_C2BF4F9689827271"
WHEEL_FIRE_MATERIALS = ["Rubber_tire_4mm_min_C2BF4F9689827271", "Metal_5mm_1950188BB10D20EA"]
FIRE_GEO_MATERIAL = "Metal_3mm_EDB153DC99889624"
ITEM_TARGET = REPO / "Assets" / "Items" / "Misc" / "ReinforcingMaterial" / "ASH_ReinforcingMaterial.fbx"

MATERIALS = {
    "Frame": "{E4F6CF88518CFBFB}Assets/Vehicles/Wheeled/ASH_ScrapBuggy/Data/ASH_ScrapBuggy_Frame.emat",
    "Paint": "{9D02453554DA8411}Assets/Vehicles/Wheeled/ASH_ScrapBuggy/Data/ASH_ScrapBuggy_Paint.emat",
    "Seat": "{9C85FE8CBFD04C89}Assets/Vehicles/Wheeled/ASH_ScrapBuggy/Data/ASH_ScrapBuggy_Seat.emat",
    "Engine": "{1424BEDD079357AB}Assets/Vehicles/Wheeled/ASH_ScrapBuggy/Data/ASH_ScrapBuggy_Engine.emat",
    "Floor": "{DC9E1A38CEDC85E2}Assets/Vehicles/Wheeled/ASH_ScrapBuggy/Data/ASH_ScrapBuggy_Floor.emat",
    "Tire": "{E13F7A2AFA10ECE5}Assets/Vehicles/Wheeled/ASH_ScrapBuggy/Data/ASH_ScrapBuggy_Tire.emat",
    "Lens": "{AA1280DF2B5CD7C5}Assets/Vehicles/Wheeled/ASH_ScrapBuggy/Data/ASH_ScrapBuggy_Lens.emat",
    "Plow": "{D88E034CC67ADB57}Assets/Vehicles/Wheeled/ASH_ScrapBuggy/Data/ASH_ScrapBuggy_Plow.emat",
    "SeatDark": "{587CFFF8A7789F20}Assets/Vehicles/Wheeled/ASH_ScrapBuggy/Data/ASH_ScrapBuggy_SeatDark.emat",
    "Crate": "{09FD984B823D49F3}Assets/Vehicles/Wheeled/ASH_ScrapBuggy/Data/ASH_ScrapBuggy_Crate.emat",
    "Gauge": "{FA4DA60FB56222F5}Assets/Vehicles/Wheeled/ASH_ScrapBuggy/Data/ASH_ScrapBuggy_Gauge.emat",
    "Red": "{AE1E5ACBE7CED274}Assets/Vehicles/Wheeled/ASH_ScrapBuggy/Data/ASH_ScrapBuggy_Red.emat",
    "FrameGrey": "{7A824EEEC9F040E5}Assets/Vehicles/Wheeled/ASH_ScrapBuggy/Data/ASH_ScrapBuggy_FrameGrey.emat",
    "Barrel": "{89A1B81C9FCB5540}Assets/Vehicles/Wheeled/ASH_ScrapBuggy/Data/ASH_ScrapBuggy_Barrel.emat",
    "Wood": "{20CAD21AC13930FD}Assets/Vehicles/Wheeled/ASH_ScrapBuggy/Data/ASH_ScrapBuggy_Wood.emat",
    "Canister": "{8DA0B29DBAB07317}Assets/Vehicles/Wheeled/ASH_ScrapBuggy/Data/ASH_ScrapBuggy_Canister.emat",
    "Bath": "{B47A2E61C05D9F31}Assets/Vehicles/Wheeled/ASH_ScrapBuggy/Data/ASH_ScrapBuggy_Bath.emat",
    "BathInside": "{B47A2E61C05D9F32}Assets/Vehicles/Wheeled/ASH_ScrapBuggy/Data/ASH_ScrapBuggy_BathInside.emat",
    "Rust": "{B47A2E61C05D9F33}Assets/Vehicles/Wheeled/ASH_ScrapBuggy/Data/ASH_ScrapBuggy_Rust.emat",
    "Glass": "{B47A2E61C05D9F34}Assets/Vehicles/Wheeled/ASH_ScrapBuggy/Data/ASH_ScrapBuggy_Glass.emat",
    "SuvBlack": "{B47A2E61C05D9F36}Assets/Vehicles/Wheeled/ASH_ScrapBuggy/Data/ASH_ScrapBuggy_SuvBlack.emat",
    "Trim": "{B47A2E61C05D9F37}Assets/Vehicles/Wheeled/ASH_ScrapBuggy/Data/ASH_ScrapBuggy_Trim.emat",
    "Gun": "{B47A2E61C05D9F38}Assets/Vehicles/Wheeled/ASH_ScrapBuggy/Data/ASH_ScrapBuggy_Gun.emat",
    "Chrome": "{B47A2E61C05D9F35}Assets/Vehicles/Wheeled/ASH_ScrapBuggy/Data/ASH_ScrapBuggy_Chrome.emat",
}

DIMENSIONS = json.loads((pathlib.Path(__file__).resolve().parent / DIMENSIONS_FILE).read_text())

SHIFTED_BONES = [
    "driver_idle", "driver_getin", "codriver_idle", "codriver_getin", "v_handbrake_pos",
    "v_door_l01", "v_door_r01", "v_light_switch", "v_light_switch_signal", "v_starter_switch", "v_light_hazard_switch",
]

CONTROL_BONES = [
    "v_steering_wheel", "v_gearshift", "v_handbrake",
    "v_pedal_throttle", "v_pedal_brake", "v_pedal_clutch",
    "v_dashboard_rpm", "v_dashboard_speed", "v_dashboard_fuel", "v_dashboard_coolant_temp",
]

SAMPLE_MATERIALS = {
    "SampleCar_01_interior_01": "{F5900904E0856A51}Assets/Vehicles/Wheeled/SampleCar_01/Data/SampleCar_01_interior_01.emat",
    "SampleCar_01_interior_02": "{AB7820475F08E45E}Assets/Vehicles/Wheeled/SampleCar_01/Data/SampleCar_01_interior_02.emat",
    "SampleCar_01_undercarriage": "{090526960161DB8E}Assets/Vehicles/Wheeled/SampleCar_01/Data/SampleCar_01_undercarriage.emat",
}

REMOVE = [
    "glass2_LOD0",
    "UTM_FG_Door_L01",
    "UTM_FG_Door_L02",
    "UTM_FG_Door_R01",
    "UTM_FG_Door_R02",
    "UTM_FG_Hood",
    "UTM_FG_Trunk",
    "UTM_FG_Trunk2",
    "UTM_FG_Body_02",
    "UTM_FG_Interior",
    "UTM_FG_Dashboard",
    "interior2_LOD0",
    "undercarriage_LOD0",
]

KEEP_INTERIOR_GROUPS = {"v_steering_wheel", "v_gearshift", "v_handbrake", "v_pedal_throttle", "v_pedal_brake", "v_pedal_clutch"}


def material(name):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name)
    short = name.replace("ASH_ScrapBuggy_", "")
    mat.ebt_enfusion_shader_type = "MatPBRBasic"
    mat.ebt_resource_name = MATERIALS[short]
    mat.diffuse_color = geometry.PREVIEW_COLORS.get(short, (0.5, 0.5, 0.5, 1))
    return mat


def keep_interior_controls(obj):
    names = {g.index: g.name for g in obj.vertex_groups}
    remove = []
    for v in obj.data.vertices:
        if not v.groups:
            remove.append(v.index)
            continue
        main = max(v.groups, key=lambda g: g.weight)
        if names.get(main.group) not in KEEP_INTERIOR_GROUPS:
            remove.append(v.index)
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[bm.verts[i] for i in remove], context="VERTS")
    bm.to_mesh(obj.data)
    bm.free()


def replace_steering_wheel(obj):
    import math
    import numpy
    from mathutils import Vector
    names = {g.index: g.name for g in obj.vertex_groups}
    picked = [v.index for v in obj.data.vertices if v.groups and names.get(max(v.groups, key=lambda g: g.weight).group) == "v_steering_wheel"]
    if not picked:
        return
    points = numpy.array([tuple(obj.matrix_world @ obj.data.vertices[i].co) for i in picked])
    center = Vector(points.mean(axis=0))
    _, _, axes = numpy.linalg.svd(points - points.mean(axis=0))
    normal = Vector(axes[2]).normalized()
    if normal.y > 0:
        normal = -normal
    in_plane = [(Vector(p) - center) - normal * (Vector(p) - center).dot(normal) for p in points]
    radius = sorted(v.length for v in in_plane)[int(len(in_plane) * 0.95)]
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[bm.verts[i] for i in picked], context="VERTS")
    bm.to_mesh(obj.data)
    bm.free()

    up = Vector((0, 0, 1))
    side = up.cross(normal).normalized()
    up = normal.cross(side).normalized()
    ring = radius - 0.012
    b = Builder()
    b.lathe(tuple(center), tuple(normal), [(ring + 0.013 * math.cos(t), 0.013 * math.sin(t)) for t in [2 * math.pi * k / 8 for k in range(9)]], "Engine", 28, True, False, False)
    hub = center - normal * 0.035
    for angle in (90, 210, 330):
        a = math.radians(angle)
        tip = center + (side * math.cos(a) + up * math.sin(a)) * (ring - 0.01)
        b.tube(tuple(hub + (tip - hub) * 0.15), tuple(tip), 0.009, "Canister", 6)
    b.disc(tuple(hub), tuple(normal), 0.04, 0.035, "Engine", 14)
    b.disc(tuple(hub + normal * 0.02), tuple(normal), 0.025, 0.006, "Canister", 12)
    wheel = bpy.data.objects.new("steering_tmp", bpy.data.meshes.new("steering_tmp"))
    for collection in obj.users_collection:
        collection.objects.link(wheel)
    b.finish(wheel, lambda n: material("ASH_ScrapBuggy_" + n), bone="v_steering_wheel")
    for modifier in obj.modifiers:
        if modifier.type == "ARMATURE":
            copy = wheel.modifiers.new(modifier.name, "ARMATURE")
            copy.object = modifier.object
    with bpy.context.temp_override(active_object=obj, selected_editable_objects=[obj, wheel], selected_objects=[obj, wheel]):
        bpy.ops.object.join()
    print("STEERING", tuple(round(v, 3) for v in center), round(radius, 3))


def replace_collider(obj, builder_fn):
    material_slot = obj.data.materials[0]
    b = Builder()
    builder_fn(b)
    bm = b.bm
    for face in bm.faces:
        face.material_index = 0
    bm.transform(obj.matrix_world.inverted())
    obj.data.materials.clear()
    obj.data.materials.append(material_slot)
    bm.to_mesh(obj.data)
    bm.free()


def scale_matrix():
    return Matrix.Scale(DIMENSIONS.get("scale", 1.0), 4)


def scale_objects(objects):
    scale = scale_matrix()
    if DIMENSIONS.get("scale", 1.0) == 1.0:
        return
    worlds = {obj: world_of(obj) for obj in objects if obj.type == "EMPTY"}
    for obj in objects:
        if obj.type == "MESH":
            obj.data.transform(obj.matrix_world.inverted() @ scale @ obj.matrix_world)
    for obj in sorted(worlds, key=depth):
        matrix = worlds[obj].copy()
        matrix.translation = scale @ matrix.translation
        place(obj, matrix)


def build_wheel():
    d = DIMENSIONS
    collection = bpy.data.collections.new(f"{NAME}_Wheel")
    bpy.context.scene.collection.children.link(collection)
    mesh = bpy.data.objects.new("Wheel_LOD0", bpy.data.meshes.new("Wheel_LOD0"))
    collection.objects.link(mesh)
    b = Builder()
    geometry.offroad_wheel(b, d)
    b.finish(mesh, lambda n: material("ASH_ScrapBuggy_" + n), bone=None)
    hull = Builder()
    hull.lathe((0, 0, 0), (1, 0, 0), [(d["wheel_radius"], 0.0), (d["wheel_radius"], d["wheel_width"])], "Tire", 16, False, True, True)
    verts = [v.co.copy() for v in hull.bm.verts]
    hull.bm.free()
    rubber = bpy.data.materials.get(WHEEL_COLLIDER_MATERIAL) or bpy.data.materials.new(WHEEL_COLLIDER_MATERIAL)
    collider = collider_from("UCL_VC_wheel00", "VehicleComplex", rubber, verts, True)
    collection.objects.link(collider)
    fire = Builder()
    fire.lathe((0, 0, 0), (1, 0, 0), [(0.3 * d["wheel_radius"], 0.0), (d["wheel_radius"], 0.02), (d["wheel_radius"], d["wheel_width"] - 0.02), (0.3 * d["wheel_radius"], d["wheel_width"])], "Tire", 16, False, True, True)
    fire_obj = bpy.data.objects.new("UTM_FG_Wheel", bpy.data.meshes.new("UTM_FG_Wheel"))
    fire_obj["usage"] = "FireGeo"
    fire_obj.data.materials.append(rubber)
    for face in fire.bm.faces:
        face.material_index = 0
    fire.bm.to_mesh(fire_obj.data)
    fire.bm.free()
    collection.objects.link(fire_obj)
    scale_objects(list(collection.objects))
    return collection


def parents(obj):
    while obj.parent is not None:
        obj = obj.parent
        yield obj


def move_cabin(objects, controls, interior, original_body, delta):
    from EnfusionBlenderTools.core import skeleton_utils
    body = objects["v_body"]
    move = Matrix.Translation(delta)
    cabin_world = move @ original_body
    cabin = skeleton_utils.create_bone_empty("v_cabin", world_of(body).inverted() @ cabin_world)
    for collection in body.users_collection:
        collection.objects.link(cabin)
    cabin.parent = body
    cabin.matrix_parent_inverse = Matrix.Identity(4)
    for bone in controls:
        if bone.parent is body:
            local = skeleton_utils.get_bone_bind_pose(bone)
            bone.parent = cabin
            bone.matrix_parent_inverse = Matrix.Identity(4)
            skeleton_utils.set_bone_bind_pose(bone, local)
    interior.data.transform(interior.matrix_world.inverted() @ move @ interior.matrix_world)
    print("CABIN", tuple(round(v, 3) for v in delta), [bone.name for bone in controls if bone.parent is cabin])


def depth(obj):
    return 0 if obj.parent is None else 1 + depth(obj.parent)


def world_of(obj):
    from EnfusionBlenderTools.core import skeleton_utils
    if obj.ebt_fbx_type == "Bone":
        return skeleton_utils.get_bone_bind_matrix_world(obj).copy()
    return obj.matrix_world.copy()


def place(obj, matrix):
    from EnfusionBlenderTools.core import skeleton_utils
    if obj.ebt_fbx_type != "Bone":
        obj.matrix_world = matrix
        return
    parent = obj.parent
    if parent is None:
        parent_world = Matrix.Identity(4)
    elif parent.ebt_fbx_type == "Bone":
        parent_world = skeleton_utils.get_bone_bind_matrix_world(parent)
    else:
        parent_world = parent.matrix_world
    skeleton_utils.set_bone_bind_pose(obj, parent_world.inverted() @ matrix)


def collider_from(name, usage, mat, verts, hull):
    obj = bpy.data.objects.new(name, bpy.data.meshes.new(name))
    obj["usage"] = usage
    obj.data.materials.append(mat)
    bm = bmesh.new()
    points = [bm.verts.new(v) for v in verts]
    if hull:
        result = bmesh.ops.convex_hull(bm, input=points)
        bmesh.ops.delete(bm, geom=list({g for g in result["geom_interior"] + result["geom_unused"] if isinstance(g, bmesh.types.BMVert)}), context="VERTS")
    bm.to_mesh(obj.data)
    bm.free()
    return obj


def build_part(name, builder_fn, blade_fn, ahead_only, vehicle_material):
    d = DIMENSIONS
    collection = bpy.data.collections.new(f"{NAME}_{name}")
    bpy.context.scene.collection.children.link(collection)
    mesh = bpy.data.objects.new(f"{name}_LOD0", bpy.data.meshes.new(f"{name}_LOD0"))
    collection.objects.link(mesh)
    b = Builder()
    builder_fn(b, d)
    b.finish(mesh, lambda n: material("ASH_ScrapBuggy_" + n), bone=None)
    blade = Builder()
    (blade_fn or builder_fn)(blade, d)
    verts = [v.co.copy() for v in blade.bm.verts if not ahead_only or v.co.y > d["front_y"] + 0.08]
    blade.bm.free()
    collection.objects.link(collider_from(f"UCX_{name}_01", "Vehicle", vehicle_material, verts, True))
    fire_material = bpy.data.materials.get(FIRE_GEO_MATERIAL) or bpy.data.materials.new(FIRE_GEO_MATERIAL)
    fire = Builder()
    (blade_fn or builder_fn)(fire, d)
    fire_obj = bpy.data.objects.new(f"UTM_FG_{name}", bpy.data.meshes.new(f"UTM_FG_{name}"))
    fire_obj["usage"] = "FireGeo"
    fire_obj.data.materials.append(fire_material)
    for face in fire.bm.faces:
        face.material_index = 0
    fire.bm.to_mesh(fire_obj.data)
    fire.bm.free()
    collection.objects.link(fire_obj)
    scale_objects(list(collection.objects))
    return collection


def build_item(collider_material):
    collection = bpy.data.collections.new("ASH_ReinforcingMaterial")
    bpy.context.scene.collection.children.link(collection)
    mesh = bpy.data.objects.new("ReinforcingMaterial_LOD0", bpy.data.meshes.new("ReinforcingMaterial_LOD0"))
    collection.objects.link(mesh)
    b = Builder()
    geometry.reinforcing_material(b)
    b.finish(mesh, lambda n: material("ASH_ScrapBuggy_" + n), bone=None)
    box = Builder()
    box.box((0.0, 0.0, 0.025), (0.6, 0.42, 0.05), "Frame")
    verts = [v.co.copy() for v in box.bm.verts]
    box.bm.free()
    collection.objects.link(collider_from("UBX_ReinforcingMaterial", "ItemFireView", collider_material, verts, True))
    return collection


def main():
    import addon_utils
    addon_utils.enable("EnfusionBlenderTools", default_set=True)
    from EnfusionBlenderTools.core.fbx import fbx_io, skeleton_import

    bpy.ops.wm.read_homefile(use_empty=True)
    before = set(bpy.data.objects)
    bpy.ops.wm.fbx_import(filepath=str(SOURCE), use_anim=False)
    skeleton_import.rebuild_skeletons_from_fbx(before, SOURCE)

    objects = {o.name: o for o in bpy.data.objects}
    print("IMPORTED", sorted(objects))

    for name in REMOVE:
        if name in objects:
            bpy.data.objects.remove(objects[name], do_unlink=True)

    for mat in bpy.data.materials:
        if mat.name in SAMPLE_MATERIALS:
            mat.ebt_enfusion_shader_type = "MatPBRBasic"
            mat.ebt_resource_name = SAMPLE_MATERIALS[mat.name]

    body = objects["body_LOD0"]
    b = Builder()
    geometry.body(b, DIMENSIONS)
    b.finish(body, lambda name: material("ASH_ScrapBuggy_" + name))

    keep_interior_controls(objects["interior_LOD0"])
    if VARIANT in ORIGINS_LIKE:
        replace_steering_wheel(objects["interior_LOD0"])
    shift = DIMENSIONS.get("bone_shift_y", 0.0)
    interior = objects["interior_LOD0"]
    controls = [objects[name] for name in CONTROL_BONES if name in objects]
    original_driver = world_of(objects["driver_idle"]).translation.copy()
    original_body = world_of(objects["v_body"])
    targets = {}
    if shift:
        move = Matrix.Translation((0.0, shift, 0.0))
        for name in SHIFTED_BONES:
            if name in objects:
                targets[name] = move @ world_of(objects[name])
    for name, position in DIMENSIONS.get("bone_positions", {}).items():
        if name in objects:
            matrix = world_of(objects[name])
            matrix.translation = position
            targets[name] = matrix
    for name in sorted(targets, key=lambda n: depth(objects[n])):
        place(objects[name], targets[name])

    replace_collider(objects["UTM_FG_Body_01"], lambda cb: geometry.body(cb, DIMENSIONS))
    fixed = set(controls) | {interior}
    scale_objects([obj for obj in bpy.data.objects if obj not in fixed and not any(p in fixed for p in parents(obj))])
    if shift:
        move_cabin(objects, controls, interior, original_body, world_of(objects["driver_idle"]).translation - original_driver)

    collection = bpy.data.collections.new(NAME)
    bpy.context.scene.collection.children.link(collection)
    for obj in list(bpy.data.objects):
        for c in list(obj.users_collection):
            c.objects.unlink(obj)
        collection.objects.link(obj)

    TARGET.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(REPO / "work" / f"{NAME}.blend"))

    settings = fbx_io.FBXExportSettings(
        export_as_single_simple_collider=False,
        force_guid_usage=False,
        update_surface_materials=False,
        global_scale=1.0,
        validation_level=None,
    )
    export(TARGET, collection, settings)

    vehicle_material = objects["UBX_MainCol_01"].data.materials[0]
    for name, (builder_fn, blade_fn, ahead_only) in PARTS.items():
        part_collection = build_part(name, builder_fn, blade_fn, ahead_only, vehicle_material)
        target = TARGET.with_name(f"{NAME}_{name}.fbx")
        export(target, part_collection, settings)

    if hasattr(geometry, "offroad_wheel"):
        export(TARGET.with_name(f"{NAME}_Wheel.fbx"), build_wheel(), settings)

    if VARIANT not in ORIGINS_LIKE:
        ITEM_TARGET.parent.mkdir(parents=True, exist_ok=True)
        export(ITEM_TARGET, build_item(vehicle_material), settings)


if __name__ == "__main__":
    try:
        main()
        print("status: OK")
    except Exception:
        traceback.print_exc(file=sys.stdout)
        print("status: FAIL")
