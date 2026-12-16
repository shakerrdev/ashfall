import math
import pathlib
import sys
import traceback

import bmesh
import bpy
from mathutils import Matrix, Vector

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(REPO / "tools" / "a2port"))
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
sys.argv = [sys.argv[0], "--", "suv"]
import scrap_buggy as sb
import suv_build
import suv_trim
from ebt_export import export

MODEL = REPO / "work/a2port/ca/wheeled_pmc/ArmoredSUV/ArmoredSUV_PMC_mlod.p3d"
ASSETS = REPO / "Assets/Vehicles/Wheeled/ASH_ArmoredSUV"
DATA = ASSETS / "Data"
NAME = "ASH_ArmoredSUV"
EMATS = {
    "ASH_ArmoredSUV_Finish": "{75A50BCE8196FCB7}Assets/Vehicles/Wheeled/ASH_ArmoredSUV/Data/ASH_ArmoredSUV_Finish.emat",
    "ASH_ArmoredSUV_Body": "{7C3A1E58D24B6F01}Assets/Vehicles/Wheeled/ASH_ArmoredSUV/Data/ASH_ArmoredSUV_Body.emat",
    "ASH_ArmoredSUV_Glass": "{7C3A1E58D24B6F02}Assets/Vehicles/Wheeled/ASH_ArmoredSUV/Data/ASH_ArmoredSUV_Glass.emat",
    "ASH_ScrapBuggy_Gun": "{B47A2E61C05D9F38}Assets/Vehicles/Wheeled/ASH_ScrapBuggy/Data/ASH_ScrapBuggy_Gun.emat",
}
TEXTURES = ["Body_BCR", "Body_NMO", "Glass_BCR", "Glass_NMO", "Finish_BCR", "Finish_NMO"]
EMAT_BODIES = {
    "ASH_ArmoredSUV_Finish": "MatPBRBasic {{\n BCRMap \"{Finish_BCR}\"\n NMOMap \"{Finish_NMO}\"\n}}\n",
    "ASH_ArmoredSUV_Body": "MatPBRBasic {{\n BCRMap \"{Body_BCR}\"\n NMOMap \"{Body_NMO}\"\n}}\n",
    "ASH_ArmoredSUV_Glass": (
        "MatPBRBasicGlass {{\n Sort translucent\n BlendMode AlphaBlend\n AlphaMul 0.45\n SpecularMul 2\n"
        " BCRMap \"{Glass_BCR}\"\n NMOMap \"{Glass_NMO}\"\n}}\n"
    ),
}
DROP = sb.REMOVE + ["interior_LOD0", "UTM_FG_undercarriage", "UCX_MainCol_02"]
HITZONES = {
    "UCX_FG_Engine": (0.0, 2.05, 0.85),
    "UCX_FG_Battery": (-0.55, 2.3, 1.0),
    "UCX_FG_Gearbox": (0.0, 1.15, 0.55),
    "UCX_FG_FuelTank": (0.0, -1.9, 0.45),
}


def register_textures():
    from EnfusionBlenderTools.ebt import ebt_utils
    from enfusion import workbench

    connection = ebt_utils.get_workbench_connection_info()
    paths = [str(DATA / f"{NAME}_{t}.png") for t in TEXTURES]
    workbench.call_function(connection, "RegisterResource", {"path": paths})
    names = {}
    for texture, path in zip(TEXTURES, paths):
        info = workbench.call_function(connection, "GetResourceInfo", {"path": path, "expandResource": False})
        name = info.get("resourceName") or info.get("ResourceName") or ""
        if not name:
            raise RuntimeError(f"Workbench did not register {path}: {info}")
        names[texture] = name.rsplit(".", 1)[0] + ".edds"
        print("TEXTURE", names[texture], flush=True)
    return names


def write_emats(textures):
    for material, template in EMAT_BODIES.items():
        path = REPO / EMATS[material].split("}", 1)[1]
        path.write_text(template.format(**textures))
        print("EMAT", path, flush=True)


def material(name):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.ebt_enfusion_shader_type = "MatPBRBasicGlass" if "Glass" in name else "MatPBRBasic"
    mat.ebt_resource_name = EMATS[name]
    return mat


def adopt_mesh(target, source):
    mesh = source.data
    mesh.transform(target.matrix_world.inverted())
    old = target.data
    target.data = mesh
    bpy.data.objects.remove(source, do_unlink=True)
    bpy.data.meshes.remove(old)
    for slot in target.material_slots:
        slot.material = material(slot.material.name)
    for group in list(target.vertex_groups):
        target.vertex_groups.remove(group)
    target.vertex_groups.new(name="v_body").add(list(range(len(mesh.vertices))), 1.0, "REPLACE")


def align_wheels(objects, anchors):
    for axle_id in ("01", "02"):
        axle = objects["v_axle_" + axle_id]
        keys = ["l" + axle_id, "r" + axle_id]
        wheels = [objects["v_wheel_" + key] for key in keys]
        targets = [anchors[wheel.name] for wheel in wheels]
        offsets = [target - sb.world_of(wheel).translation for target, wheel in zip(targets, wheels)]
        centre = (offsets[0] + offsets[1]) * .5
        sb.place(axle, Matrix.Translation(centre) @ sb.world_of(axle))
        for key, wheel, target in zip(keys, wheels, targets):
            suspension = objects["v_suspension_" + key]
            delta = target - sb.world_of(wheel).translation
            sb.place(suspension, Matrix.Translation(delta) @ sb.world_of(suspension))
        for wheel, target in zip(wheels, targets):
            if (sb.world_of(wheel).translation - target).length > .0001:
                raise ValueError(f"Misaligned wheel {wheel.name}")


def move_anchor(objects, name, position):
    if name not in objects:
        print("MISSING", name, flush=True)
        return
    matrix = sb.world_of(objects[name])
    matrix.translation = position
    sb.place(objects[name], matrix)


def replace_mesh(obj, verts, faces, hull):
    bm = bmesh.new()
    points = [bm.verts.new(obj.matrix_world.inverted() @ v) for v in verts]
    if hull:
        result = bmesh.ops.convex_hull(bm, input=points)
        unused = {g for g in result["geom_interior"] + result["geom_unused"] if isinstance(g, bmesh.types.BMVert)}
        bmesh.ops.delete(bm, geom=list(unused), context="VERTS")
    else:
        bm.verts.ensure_lookup_table()
        for face in faces:
            try:
                bm.faces.new([points[i] for i in face])
            except ValueError:
                pass
    for face in bm.faces:
        face.material_index = 0
    bm.to_mesh(obj.data)
    bm.free()


def physics_colliders(objects, port):
    template = objects["UBX_MainCol_01"]
    collection = template.users_collection[0]
    made = []
    for index, (name, verts) in enumerate(port.physics(), 1):
        obj = bpy.data.objects.new(f"UCX_MainCol_{index:02d}", bpy.data.meshes.new(f"UCX_MainCol_{index:02d}"))
        for key in template.keys():
            obj[key] = template[key]
        obj.data.materials.append(template.data.materials[0])
        collection.objects.link(obj)
        obj.parent = template.parent
        obj.matrix_world = Matrix.Identity(4)
        replace_mesh(obj, verts, None, True)
        made.append(obj.name)
    bpy.data.objects.remove(template, do_unlink=True)
    print("PHYSICS", len(made), flush=True)


def wheel_colliders(objects, anchors, radius, width):
    for obj in list(objects.values()):
        if not obj.name.startswith("UCL_MT_wheel_"):
            continue
        key = obj.name.rsplit("_", 1)[1].lower()
        outer = anchors[f"v_wheel_{key}"]
        inward = 1 if outer.x < 0 else -1
        ring = []
        for i in range(16):
            a = 2 * math.pi * i / 16
            for dx in (0.0, width):
                ring.append(Vector((outer.x + inward * dx, outer.y + radius * math.cos(a), outer.z + radius * math.sin(a))))
        replace_mesh(obj, ring, None, True)


def fire_geometry(objects, port):
    verts, faces = port.fire_faces()
    replace_mesh(objects["UTM_FG_Body_01"], verts, faces, False)
    for name, position in HITZONES.items():
        if name in objects:
            matrix = objects[name].matrix_world.copy()
            matrix.translation = position
            objects[name].matrix_world = matrix


def build_wheel(port, settings):
    collection = bpy.data.collections.new(f"{NAME}_Wheel")
    bpy.context.scene.collection.children.link(collection)
    wheel, radius, width = port.wheel("Wheel_LOD0")
    suv_trim.rims(wheel)
    for slot in wheel.material_slots:
        slot.material = material(slot.material.name)
    collection.objects.link(wheel)
    suv_trim.distances(wheel, collection)
    rubber = bpy.data.materials.get(sb.WHEEL_COLLIDER_MATERIAL) or bpy.data.materials.new(sb.WHEEL_COLLIDER_MATERIAL)
    ring = [Vector((dx, radius * math.cos(2 * math.pi * i / 16), radius * math.sin(2 * math.pi * i / 16))) for i in range(16) for dx in (0.0, width)]
    collection.objects.link(sb.collider_from("UCL_VC_wheel00", "VehicleComplex", rubber, ring, True))
    fire = sb.collider_from("UTM_FG_Wheel", "FireGeo", rubber, ring, True)
    collection.objects.link(fire)
    export(ASSETS / f"{NAME}_Wheel.fbx", collection, settings)
    return radius, width


ARMOUR_MATERIAL = "Metal_5mm_1950188BB10D20EA"


def skeleton(collection, frames, binds):
    from EnfusionBlenderTools.core import skeleton_utils

    root = bpy.data.objects.new("Armature", None)
    root.ebt_fbx_type = skeleton_utils.FBX_TYPE_LOCATOR
    collection.objects.link(root)
    bones = {}
    for name, (parent, offset) in frames.items():
        bone = skeleton_utils.create_bone_empty(name, Matrix.Translation(offset), radius=0.05)
        collection.objects.link(bone)
        bone.parent = bones[parent] if parent else root
        bones[name] = bone
    bpy.context.view_layer.update()
    armature = skeleton_utils.build_armature_from_bones(list(bones.values()))
    for c in list(armature.users_collection):
        c.objects.unlink(armature)
    collection.objects.link(armature)
    for mesh in binds:
        skeleton_utils.bind_mesh_to_armature(mesh, armature)
    return bones


def assign_materials(obj):
    for slot in obj.material_slots:
        slot.material = material(slot.material.name)


def bone_collider(collection, bones, bone, name, points):
    armour = bpy.data.materials.get(ARMOUR_MATERIAL) or bpy.data.materials.new(ARMOUR_MATERIAL)
    obj = sb.collider_from(name, "FireGeo", armour, points, True)
    collection.objects.link(obj)
    world = sb.world_of(bones[bone])
    obj.data.transform(world.inverted())
    obj.parent = bones[bone]
    obj.matrix_world = world
    return obj


def build_turret(port, settings):
    collection = bpy.data.collections.new(f"{NAME}_Turret")
    bpy.context.scene.collection.children.link(collection)
    _, _, frames, _ = port.turret_frames()
    mesh = port.turret("Turret_LOD0")
    collection.objects.link(mesh)
    assign_materials(mesh)
    bones = skeleton(collection, frames, [mesh])
    for part, bone in suv_build.TURRET_BONES.items():
        bone_collider(collection, bones, bone, f"UCX_FG_{part}", port.turret_part_points(part))
    export(ASSETS / f"{NAME}_Turret.fbx", collection, settings)


def build_weapon(port, settings):
    collection = bpy.data.collections.new("ASH_M134_SUV")
    bpy.context.scene.collection.children.link(collection)
    _, _, _, frames = port.turret_frames()
    mesh = port.weapon("M134_LOD0")
    collection.objects.link(mesh)
    assign_materials(mesh)
    bones = skeleton(collection, frames, [mesh])
    points = [v.co.copy() for v in mesh.data.vertices]
    bone_collider(collection, bones, "w_turret_vertical", "UCX_FG_M134", points)
    export(ASSETS / "ASH_M134_SUV.fbx", collection, settings)


def main():
    import addon_utils
    addon_utils.enable("EnfusionBlenderTools", default_set=True)
    from EnfusionBlenderTools.core.fbx import fbx_io, skeleton_import

    from suv_surfaces import generate
    generate(DATA)
    textures = register_textures()
    write_emats(textures)

    bpy.ops.wm.read_homefile(use_empty=True)
    before = set(bpy.data.objects)
    bpy.ops.wm.fbx_import(filepath=str(sb.SOURCE), use_anim=False)
    skeleton_import.rebuild_skeletons_from_fbx(before, sb.SOURCE)
    objects = {o.name: o for o in bpy.data.objects}
    for name in DROP:
        if name in objects:
            bpy.data.objects.remove(objects.pop(name), do_unlink=True)
    for mat in bpy.data.materials:
        if mat.name in sb.SAMPLE_MATERIALS:
            mat.ebt_enfusion_shader_type = "MatPBRBasic"
            mat.ebt_resource_name = sb.SAMPLE_MATERIALS[mat.name]

    port = suv_build.Port(MODEL)
    print("REPAIRED", port.repaired, flush=True)
    anchors = port.anchors()
    shell = port.body("body_tmp")
    suv_trim.exterior(shell)
    adopt_mesh(objects["body_LOD0"], shell)

    align_wheels(objects, anchors)
    for name, position in anchors.items():
        if not name.startswith("v_wheel_") and name != "gunner":
            move_anchor(objects, name, position)

    _, radius, width = port.wheel_frame("L01")
    objects = {o.name: o for o in bpy.data.objects}
    wheel_colliders(objects, anchors, radius, width)
    physics_colliders(objects, port)
    objects = {o.name: o for o in bpy.data.objects}
    fire_geometry(objects, port)

    collection = bpy.data.collections.new(NAME)
    bpy.context.scene.collection.children.link(collection)
    for obj in list(bpy.data.objects):
        for c in list(obj.users_collection):
            c.objects.unlink(obj)
        collection.objects.link(obj)
    suv_trim.distances(objects["body_LOD0"], collection)
    bpy.ops.wm.save_as_mainfile(filepath=str(REPO / "work" / f"{NAME}.blend"))

    settings = fbx_io.FBXExportSettings(
        export_as_single_simple_collider=False,
        force_guid_usage=False,
        update_surface_materials=False,
        global_scale=1.0,
        validation_level=None,
    )
    ASSETS.mkdir(parents=True, exist_ok=True)
    export(ASSETS / f"{NAME}.fbx", collection, settings)
    build_wheel(port, settings)
    build_turret(port, settings)
    build_weapon(port, settings)
    print("WHEEL_RADIUS", round(radius, 3), "WHEEL_WIDTH", round(width, 3), flush=True)


if __name__ == "__main__":
    try:
        main()
        print("status: OK")
    except Exception:
        traceback.print_exc(file=sys.stdout)
        print("status: FAIL")
