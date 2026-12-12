import json
import pathlib
import sys
import traceback

import bmesh
import bpy

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from mesh_kit import Builder
import buggy_geometry as geometry

REPO = pathlib.Path(__file__).resolve().parents[2]
SOURCE = REPO / "tools" / "blender" / "SampleCar_01.fbx"
TARGET = REPO / "Assets" / "Vehicles" / "Wheeled" / "ASH_ScrapBuggy" / "ASH_ScrapBuggy.fbx"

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
}

DIMENSIONS = json.loads((pathlib.Path(__file__).resolve().parent / "buggy_dimensions.json").read_text())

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

    replace_collider(objects["UTM_FG_Body_01"], lambda cb: geometry.body(cb, DIMENSIONS))
    plow = bpy.data.objects.new("UBX_Plow", bpy.data.meshes.new("UBX_Plow"))
    bpy.context.scene.collection.objects.link(plow)
    plow["usage"] = "Vehicle"
    plow.data.materials.append(objects["UBX_MainCol_01"].data.materials[0])
    pb = Builder()
    d = DIMENSIONS
    pb.box((0, d["plow_y"] + 0.1, 0.07 + d["plow_height"] / 2), (d["plow_width"], 0.35, d["plow_height"]), "Frame")
    pb.bm.to_mesh(plow.data)
    pb.bm.free()

    collection = bpy.data.collections.new("ASH_ScrapBuggy")
    bpy.context.scene.collection.children.link(collection)
    for obj in list(bpy.data.objects):
        for c in list(obj.users_collection):
            c.objects.unlink(obj)
        collection.objects.link(obj)

    TARGET.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(REPO / "work" / "ASH_ScrapBuggy.blend"))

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


try:
    main()
    print("status: OK")
except Exception:
    traceback.print_exc()
    print("status: FAIL")
