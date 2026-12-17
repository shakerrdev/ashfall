import argparse
import math
import sys
from pathlib import Path

import addon_utils
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree


ASSETS=Path("Assets/Vehicles/Wheeled/ASH_ScrapBuggy")
BODY="ASH_Bathmobile"
WHEEL="ASH_Bathmobile_Wheel"
ATLAS="ASH_Bathmobile_Enamel"


def triangle_count(mesh):
    mesh.calc_loop_triangles()
    return len(mesh.loop_triangles)


def tile_at(uv):
    return int(uv.x*4)+4*(3-int(uv.y*4))


def surface_tree(mesh,world,tiles):
    uv=mesh.uv_layers.active.data
    polygons=[tuple(face.vertices) for face in mesh.polygons
              if tile_at(uv[face.loop_start].uv) in tiles]
    return BVHTree.FromPolygons([world@vertex.co for vertex in mesh.vertices],polygons)


def check_studio(file):
    bpy.ops.wm.open_mainfile(filepath=str(file))
    after=bpy.data.collections["Refit Bathmobile"]
    before=bpy.data.collections["Original Bathmobile"]
    assert before.hide_render and not after.hide_render
    assert len([image for image in bpy.data.images if ATLAS in image.name and image.packed_file])==2
    body=after.objects["Chassis and bathtub.001"]
    bodywork=surface_tree(body.data,body.matrix_world,{0,4,6,10,14})
    for obj in after.objects:
        if not obj.name.endswith("wheel.001"):
            continue
        tire=surface_tree(obj.data,obj.matrix_world,{9})
        assert not bodywork.overlap(tire),f"Static tub or frame intersects {obj.name}"
    assert sum(o.name.endswith("wheel.001") for o in after.objects)==4
    for name in ("Front left wheel","Front right wheel","Rear left wheel","Rear right wheel"):
        assert (after.objects[name+".001"].location-before.objects[name].location).length<.00001
    print("Studio check: all four tire envelopes clear the tub, frame, and selected visible bodywork")


def mesh_check(obj):
    mesh=obj.data
    assert not mesh.validate(clean_customdata=False),obj.name
    assert all(face.area>1e-11 for face in mesh.polygons),obj.name
    assert all(math.isfinite(value) for vertex in mesh.vertices for value in vertex.co),obj.name
    assert all(-.00001<=value<=1.00001 for data in mesh.uv_layers.active.data for value in data.uv),obj.name
    if obj.name.startswith("body"):
        index=obj.vertex_groups["v_body"].index
        assert all(any(group.group==index and abs(group.weight-1)<.00001 for group in vertex.groups)
                   for vertex in mesh.vertices),obj.name
    print(obj.name,triangle_count(mesh))


def read_fbx(file):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=str(file),use_anim=False)
    info={}
    lods={}
    for obj in bpy.context.scene.objects:
        if obj.name.startswith(("body_LOD","Wheel_LOD")):
            lods[obj.name]=triangle_count(obj.data)
            continue
        geometry=None
        if obj.type=="MESH":
            geometry=tuple(sorted(tuple(round(x,4) for x in vertex.co) for vertex in obj.data.vertices))
        elif obj.type=="ARMATURE":
            geometry=tuple(bone.name for bone in obj.data.bones)
        info[obj.name]=(obj.type,obj.parent and obj.parent.name,
                        tuple(round(x,4) for row in obj.matrix_world for x in row),geometry)
    return info,lods


def export(repo,output,stage,tools):
    check_studio(output/"Bathmobile-Studio.blend")
    bpy.context.preferences.filepaths.script_directories.new().directory=str(tools)
    bpy.utils.refresh_script_paths()
    addon_utils.modules(refresh=True)
    addon_utils.enable("EnfusionBlenderTools",default_set=True)
    from EnfusionBlenderTools.core.fbx import fbx_io
    bpy.ops.wm.open_mainfile(filepath=str(output/"Bathmobile-Rig.blend"))
    assert len([image for image in bpy.data.images if ATLAS in image.name and image.packed_file])==2
    for obj in bpy.context.scene.objects:
        obj.hide_set(False)
        obj.hide_render=False
        obj.hide_viewport=False
    expected={}
    for obj in bpy.context.scene.objects:
        if obj.name.startswith(("body_LOD","Wheel_LOD")):
            mesh_check(obj)
            expected[obj.name]=triangle_count(obj.data)
    assert len(expected)==6
    dest=stage/ASSETS
    dest.mkdir(parents=True,exist_ok=True)
    for name in (BODY,WHEEL):
        fbx_io._export_collection_as_fbx(dest/(name+".fbx"),bpy.data.collections[name],1.,None)
    actual={}
    for name in (BODY,WHEEL):
        old,_=read_fbx(repo/ASSETS/(name+".fbx"))
        new,lods=read_fbx(dest/(name+".fbx"))
        changed=[key for key in old.keys()|new.keys() if old.get(key)!=new.get(key)]
        assert not changed,(name,changed)
        actual.update(lods)
        print(f"{name}: verified {len(new)} unchanged non-LOD objects")
    assert expected==actual,(expected,actual)


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    for name in ("repo","output","stage","tools"):
        parser.add_argument(name,type=Path)
    args=parser.parse_args(sys.argv[sys.argv.index("--")+1:])
    export(args.repo.resolve(),args.output.resolve(),args.stage.resolve(),args.tools.resolve())
