import json
import pathlib
import sys
import traceback

import bpy

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import house_geometry as geometry
import house_materials
from ebt_export import export
from mesh_kit import Builder

REPO = HERE.parents[1]
FOLDER = REPO / "Assets" / "Structures" / "Ashfall" / "Houses"
DIMENSIONS = json.loads((HERE / "house_dimensions.json").read_text())
COLLIDERS = {
    "wood": "Wood_EA270CE454C419FD",
    "concrete": "Concrete_1A05231C3FD1627A",
    "metal": "Metal_sheet_B701566F3B8A0DF6",
    "steel": "Metal_CE9253778DD8FBDE",
}
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def material(name):
    full = house_materials.PREFIX + name
    mat = bpy.data.materials.get(full)
    if mat:
        return mat
    mat = bpy.data.materials.new(full)
    mat.ebt_enfusion_shader_type = "MatPBRMulti"
    mat.ebt_resource_name = house_materials.resource(name)
    mat.diffuse_color = geometry.PREVIEW_COLORS.get(name, (0.5, 0.5, 0.5, 1))
    return mat


def collider_material(key):
    name = COLLIDERS[key]
    return bpy.data.materials.get(name) or bpy.data.materials.new(name)


def mesh_object(collection, name, fn, d):
    obj = bpy.data.objects.new(name, bpy.data.meshes.new(name))
    collection.objects.link(obj)
    b = Builder()
    fn(b, d)
    geometry.finish(b, obj, material)
    print(name, "verts", len(obj.data.vertices), "faces", len(obj.data.polygons), flush=True)
    return obj


def collider(collection, name, usage, key, fn):
    obj = bpy.data.objects.new(name, bpy.data.meshes.new(name))
    collection.objects.link(obj)
    obj["usage"] = usage
    b = Builder()
    fn(b)
    for face in b.bm.faces:
        face.material_index = 0
    import bmesh
    bmesh.ops.recalc_face_normals(b.bm, faces=b.bm.faces)
    obj.data.materials.append(collider_material(key))
    b.bm.to_mesh(obj.data)
    b.bm.free()
    return obj


def boxes(collection, items, key):
    for name, fn in items:
        collider(collection, name, "Building", key, fn)
        collider(collection, name.replace("UBX_", "UBX_FG_").replace("UCX_", "UCX_FG_"), "BuildingFireView", key, fn)


def new_collection(name):
    collection = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(collection)
    return collection


def house_collection(key, d):
    name = "ASH_House_" + d["prefab"]
    collection = new_collection(name)
    mesh_object(collection, d["prefab"] + "_LOD0", geometry.house, d)
    wall_key = d.get("wall_collider", "metal" if d["style"] == "hero" else "concrete")
    roof_key = d.get("roof_collider", "metal" if d["style"] == "hero" else "wood")
    items = geometry.house_colliders(d)
    fence = [i for i in items if "Fence" in i[0]]
    roof = [i for i in items if "Roof" in i[0]]
    boxes(collection, [i for i in items if i not in fence and i not in roof], wall_key)
    boxes(collection, roof, roof_key)
    boxes(collection, fence, "wood")
    boxes(collection, geometry.all_furniture_colliders(d), "wood")
    return name, collection


def part_collection(name, fn, d, colliders, key):
    collection = new_collection(name)
    mesh_object(collection, name.replace("ASH_House_", "") + "_LOD0", fn, d)
    boxes(collection, colliders, key)
    return collection


def main():
    import addon_utils
    addon_utils.enable("EnfusionBlenderTools", default_set=True)
    from EnfusionBlenderTools.core.fbx import fbx_io

    bpy.ops.wm.read_homefile(use_empty=True)
    house_materials.write(REPO)
    settings = fbx_io.FBXExportSettings(
        export_as_single_simple_collider=False,
        force_guid_usage=False,
        update_surface_materials=False,
        global_scale=1.0,
        validation_level=None,
    )
    FOLDER.mkdir(parents=True, exist_ok=True)
    only = set(ARGS) - {"--no-export"}
    jobs = []
    first = next(iter(DIMENSIONS.values()))
    if not only or "foundation" in only:
        jobs.append(("ASH_House_Foundation", part_collection("ASH_House_Foundation", geometry.foundation, first, geometry.foundation_colliders(first), "concrete")))
    if not only or "hedgehog" in only:
        jobs.append(("ASH_Hedgehog", part_collection("ASH_Hedgehog", geometry.hedgehog_grounded, first, geometry.hedgehog_colliders(), "steel")))
    for key, d in DIMENSIONS.items():
        if only and key not in only:
            continue
        if d.get("own_foundation"):
            name = f"ASH_House_{d['prefab']}_Foundation"
            jobs.append((name, part_collection(name, geometry.foundation, d, geometry.foundation_colliders(d), "concrete")))
        jobs.append(house_collection(key, d))
        jobs.append((f"ASH_House_{d['prefab']}_Door", part_collection(f"ASH_House_{d['prefab']}_Door", geometry.door_leaf, d, geometry.door_colliders(d), "metal")))
        jobs.append((f"ASH_House_{d['prefab']}_Gate", part_collection(f"ASH_House_{d['prefab']}_Gate", geometry.gate_for(d), d, geometry.gate_colliders(d), "wood")))
    bpy.ops.wm.save_as_mainfile(filepath=str(REPO / "work" / "ASH_Houses.blend"))
    if "--no-export" in ARGS:
        return
    for name, collection in jobs:
        export(FOLDER / f"{name}.fbx", collection, settings)


try:
    main()
    print("status: OK")
except Exception:
    traceback.print_exc(file=sys.stdout)
    print("status: FAIL")
