import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree


def points(obj):
    matrix=obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).matrix_world
    return [matrix@vertex.co for vertex in obj.data.vertices]


def tree(obj):
    return BVHTree.FromPolygons(points(obj),[tuple(face.vertices) for face in obj.data.polygons])


def mesh_summary(objects):
    stats={}
    for obj in objects:
        if obj.type!="MESH":
            continue
        verts=points(obj)
        assert all(math.isfinite(value) for vert in verts for value in vert),obj.name
        assert all(face.area>1e-10 for face in obj.data.polygons),obj.name
        assert len(obj.data.uv_layers)>0,obj.name
        assert all(math.isfinite(value) for corner in obj.data.uv_layers.active.data for value in corner.uv),obj.name
        obj.data.calc_loop_triangles()
        stats[obj.name]=(len(obj.data.loop_triangles),
                         tuple((min(row),max(row)) for row in zip(*verts)),
                         obj.parent and obj.parent.name)
    return stats


def verify(folder):
    bpy.ops.wm.open_mainfile(filepath=str(folder/"Stronghold.blend"))
    scene=bpy.context.scene
    model=bpy.data.collections["Stronghold | Stage collections"]
    stages=sorted(model.children,key=lambda group:group.name)
    assert [int(group.name[:2]) for group in stages]==list(range(1,24))
    assert all(group.objects and not group.hide_render for group in stages)
    assert len(stages[22].objects)==1
    assert len(stages[21].objects)==2
    assert sum(obj.name.endswith("tower") for obj in model.all_objects)==4
    assert not bpy.data.images
    gate=bpy.data.objects["Timber gate leaf"]
    pivot=gate.parent
    assert pivot.animation_data.action
    deck=tree(bpy.data.objects["Recessed courtyard and perimeter catwalk"])
    supports=tree(bpy.data.objects["Garage posts and deck joists"])
    foundation=tree(bpy.data.objects["Stone foundation"])
    approach=Vector((0,-15,1.7))
    sight=Vector((0,1,0))
    scene.frame_set(1)
    assert tree(gate).ray_cast(approach,sight,6)[0] is not None
    closed_top=max(vert.z for vert in points(gate))
    closed=mesh_summary(model.all_objects)
    for frame in range(1,49):
        scene.frame_set(frame)
        gate_tree=tree(gate)
        assert not gate_tree.overlap(deck),f"Gate intersects the upper deck at frame {frame}"
        assert not gate_tree.overlap(supports),f"Gate intersects deck supports at frame {frame}"
        assert not gate_tree.overlap(foundation),f"Gate intersects stonework at frame {frame}"
        for side in ("Left","Right"):
            cable=bpy.data.objects[f"{side} drawbridge cable"]
            lug=bpy.data.objects[f"{side} gate cable lug"]
            matrix=cable.evaluated_get(bpy.context.evaluated_depsgraph_get()).matrix_world
            assert (matrix.translation-cable.location).length<.001,(frame,side)
            assert (matrix@Vector((0,1,0))-lug.matrix_world.translation).length<.001,(frame,side)
    assert tree(gate).ray_cast(approach,sight,6)[0] is None
    storage=tree(bpy.data.objects["Garage bay dividers and storage"])
    for x in (-1.9,0,1.9):
        for z in (.85,1.85,3.35):
            start=Vector((x,-10.54,z))
            assert all(item.ray_cast(start,sight,19)[0] is None for item in (supports,storage)),(x,z)
    assert minimum_distance_outward(gate,pivot)>3.25 and closed_top>3.9
    assert max(vert.z for vert in points(gate))<.83
    down=Vector((0,0,-1))
    for x,y,z in [(0,0,4.31),(9.7,0,4.91),(-9.7,0,4.91),(0,9.5,4.91),(0,-9.5,4.91)]:
        hit=deck.ray_cast(Vector((x,y,5.6)),down,1.8)[0]
        assert hit is not None and abs(hit.z-z)<.03,(x,y,hit)
    walls=[tree(obj) for obj in model.all_objects if "palisade" in obj.name]
    for tower in [obj for obj in model.all_objects if obj.name.endswith("tower")]:
        bounds=list(zip(*points(tower)))
        x,y=((max(row)+min(row))/2 for row in bounds[:2])
        center=x-math.copysign(.86,x)
        direction=Vector((0,math.copysign(1,y),0))
        for lateral in (-.38,0,.38):
            for z in (5.16,6.53):
                start=Vector((center+lateral,y-math.copysign(3.0,y),z))
                assert tree(tower).ray_cast(start,direction,1.45)[0] is None,(tower.name,start)
                assert all(wall.ray_cast(start,direction,1.45)[0] is None for wall in walls),tower.name
    print("Verified 23 stages, courtyard and catwalk elevations, four deck doorways, "
          "and gate clearance and cable endpoints across 48 frames.")

    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=str(folder/"Stronghold.fbx"),use_anim=False)
    bpy.context.view_layer.update()
    reimported=mesh_summary(bpy.context.scene.objects)
    assert closed.keys()==reimported.keys()
    for name in closed:
        target_count,target_bounds,parent=closed[name]
        count,bounds,parent_name=reimported[name]
        assert count==target_count and parent==parent_name,name
        assert all(abs(a-b)<.0001 for row_a,row_b in zip(target_bounds,bounds)
                   for a,b in zip(row_a,row_b)),name
    total=sum(stats[0] for stats in reimported.values())
    print(f"FBX round trip matched {len(reimported)} named meshes, {total:,} triangles, bounds and gate parent.")


def minimum_distance_outward(gate,pivot):
    return pivot.location.y-min(vert.y for vert in points(gate))


if __name__=="__main__":
    verify(Path(sys.argv[sys.argv.index("--")+1]).resolve())
