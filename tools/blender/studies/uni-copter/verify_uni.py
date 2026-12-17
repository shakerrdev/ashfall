import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector


def mesh_stats(objects, evaluated=False):
    depsgraph = bpy.context.evaluated_depsgraph_get()
    triangles = 0
    bounds = [[math.inf] * 3, [-math.inf] * 3]
    for obj in objects:
        if obj.type != "MESH":
            continue
        obj = obj.evaluated_get(depsgraph) if evaluated else obj
        mesh = obj.data
        mesh.calc_loop_triangles()
        triangles += len(mesh.loop_triangles)
        assert all(face.area > 1e-10 for face in mesh.polygons), obj.name
        for vertex in mesh.vertices:
            for axis, value in enumerate(obj.matrix_world @ vertex.co):
                assert math.isfinite(value)
                bounds[0][axis] = min(bounds[0][axis], value)
                bounds[1][axis] = max(bounds[1][axis], value)
    return triangles, bounds


output = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
bpy.ops.wm.open_mainfile(filepath=str(output / "Uni-Copter.blend"))
blockout = bpy.data.collections["01 | Proportion blockout"]
model = bpy.data.collections["02 | Uni Copter"]
assert blockout.hide_render and blockout.hide_viewport
assert not model.hide_render and not model.hide_viewport
assert not bpy.data.images
pivots = {"Main_Rotor_Pivot_Z": (0, -0.57, 2.48), "Tail_Rotor_Pivot_X": (0.15, -3.72, 1.98)}


def check_pivots(objects):
    for name, location in pivots.items():
        pivot = objects[name]
        assert (pivot.matrix_world.translation - Vector(location)).length < 0.0001
        assert len([child for child in pivot.children if "rotor blade" in child.name]) == 2


bpy.context.view_layer.update()
check_pivots(model.all_objects)
source = mesh_stats(model.all_objects, evaluated=True)
expected_mesh_count = sum(obj.type == "MESH" for obj in model.all_objects)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=str(output / "Uni-Copter.fbx"))
bpy.context.view_layer.update()
objects = bpy.context.scene.objects
check_pivots(objects)
exported = mesh_stats(objects)
assert sum(obj.type == "MESH" for obj in objects) == expected_mesh_count
assert source[0] == exported[0], (source[0], exported[0])
assert all(abs(a - b) < 0.0001 for row_a, row_b in zip(source[1], exported[1])
           for a, b in zip(row_a, row_b)), (source[1], exported[1])
assert len(objects) == expected_mesh_count + len(pivots)
print(f"Verified {expected_mesh_count} meshes, {source[0]} triangles, bounds {source[1]}, two rotor pivots.")
