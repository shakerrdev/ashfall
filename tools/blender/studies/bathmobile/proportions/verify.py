import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree


MODEL="Bathmobile | Reference proportions"


def points(obj):
    return [obj.matrix_world @ vertex.co for vertex in obj.data.vertices]


def bounds(vertices):
    return tuple((min(axis),max(axis)) for axis in zip(*vertices))


def mesh_stats(objects):
    results={}
    for obj in objects:
        assert obj.type=="MESH",obj.name
        vertices=points(obj)
        assert all(math.isfinite(value) for vertex in vertices for value in vertex),obj.name
        assert all(face.area>1e-10 for face in obj.data.polygons),obj.name
        if obj.name!="Cockpit controls":
            assert all(-.0001<=value<=1.0001 for item in obj.data.uv_layers.active.data for value in item.uv),obj.name
        obj.data.calc_loop_triangles()
        results[obj.name]=(len(obj.data.loop_triangles),bounds(vertices))
    return results


def proxy(obj,tire_only=False):
    uv=obj.data.uv_layers.active.data
    polygons=[]
    for face in obj.data.polygons:
        coord=uv[face.loop_start].uv
        tile=int(coord.x*4)+4*(3-int(coord.y*4))
        if not tire_only or tile==9:
            polygons.append(tuple(face.vertices))
    assert polygons,obj.name
    return BVHTree.FromPolygons(points(obj),polygons)


def check_proportions(group):
    tub=group.objects["Tub and drain"]
    drum=group.objects["Recessed storage drum"]
    near_front=group.objects["Front right wheel | revised"]
    near_rear=group.objects["Rear right wheel | revised"]
    wheelbase=near_front.location.y-near_rear.location.y
    tub_x,tub_y,_=bounds(points(tub))
    front_z=bounds(points(near_front))[2]
    rear_z=bounds(points(near_rear))[2]
    ratio=(rear_z[1]-rear_z[0])/(front_z[1]-front_z[0])
    assert 1.38<ratio<1.46,ratio
    assert abs(front_z[0]-rear_z[0])<.01
    assert min(front_z[0],rear_z[0])>-.014
    assert .82<(tub_y[1]-tub_y[0])/wheelbase<.86
    tub_tree=proxy(tub)
    drum_center_z=.934*1.15
    back=Vector((0,-2.16*1.15,drum_center_z))
    direction=Vector((0,1,0))
    # A ray through the recess clears the shell. A neighboring ray still
    # meets the rear wall, showing that the opening is local.
    assert tub_tree.ray_cast(back,direction,.72)[0] is None
    assert tub_tree.ray_cast(back+Vector((.25*1.15,0,0)),direction,.72)[0] is not None
    assert proxy(drum).ray_cast(back,direction,.72)[0] is not None
    obstacles=[proxy(group.objects[name]) for name in
               ("Tub and drain","Exposed engine and headers","Recessed storage drum","Tall radiator")]
    for obj in group.objects:
        if "wheel | revised" in obj.name:
            tire=proxy(obj,tire_only=True)
            assert not any(tire.overlap(obstacle) for obstacle in obstacles),obj.name
    controls=group.objects["Cockpit controls"]
    assert max(vertex.z for vertex in points(controls))>max(vertex.z for vertex in points(tub))+.08
    print(f"Wheelbase {wheelbase:.3f} m, tub width {tub_x[1]-tub_x[0]:.3f} m, "
          f"tub length {tub_y[1]-tub_y[0]:.3f} m, rear/front tire diameter {ratio:.3f}.")
    print("Verified local rear opening, mounted storage drum, four static tire clearances, and visible steering wheel.")


def verify(output):
    bpy.ops.wm.open_mainfile(filepath=str(output/"Bathmobile-Proportions.blend"))
    group=bpy.data.collections[MODEL]
    assert len(group.all_objects)==12
    assert not group.hide_render
    assert bpy.data.collections["Refit Bathmobile"].hide_render
    assert bpy.data.collections["Original Bathmobile"].hide_render
    assert sum(bool(image.packed_file) for image in bpy.data.images)==2
    bpy.context.view_layer.update()
    before=mesh_stats(group.all_objects)
    check_proportions(group)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=str(output/"Bathmobile-Proportions.fbx"),use_anim=False)
    bpy.context.view_layer.update()
    after=mesh_stats(bpy.context.scene.objects)
    assert before.keys()==after.keys()
    for name in before:
        triangles,box=before[name]
        assert triangles==after[name][0],name
        assert all(abs(a-b)<.0001 for left,right in zip(box,after[name][1])
                   for a,b in zip(left,right)),name
    print(f"Reimport verified {len(after)} meshes and {sum(value[0] for value in after.values()):,} triangles.")


if __name__=="__main__":
    verify(Path(sys.argv[sys.argv.index("--")+1]).resolve())
