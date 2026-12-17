import itertools
import json
import math
from pathlib import Path
import sys
import bpy
from bpy_extras.object_utils import world_to_camera_view

out, report_path = map(Path, sys.argv[sys.argv.index("--") + 1:])
out = out.resolve()
rotor_names = [f"ASH_FF_Rotor_{p}{s}" for p,s in itertools.product("FA","LR")]
expected_pivots = dict(zip(rotor_names, [
    (-6.12,5.23,4.98),(6.12,5.23,4.98),(-6.79,-5.25,5.15),(6.79,-5.25,5.15)]))
tolerance = .0002

def points_bounds(points):
    return [tuple(func(p[i] for p in points) for i in range(3)) for func in (min,max)]

def bounds_delta(a, b):
    return max(abs(u-v) for u,v in zip(itertools.chain(*a),itertools.chain(*b)))

def snapshot():
    meshes, empties = {}, {}
    graph = bpy.context.evaluated_depsgraph_get()
    for obj in bpy.context.scene.objects:
        if any(c.name=="90 Review studio" for c in obj.users_collection):
            continue
        if obj.type == "EMPTY":
            empties[obj.name] = tuple(obj.matrix_world.translation)
        elif obj.type == "MESH":
            evaluated = obj.evaluated_get(graph)
            mesh = evaluated.to_mesh()
            mesh.calc_loop_triangles()
            points = [evaluated.matrix_world @ v.co for v in mesh.vertices]
            meshes[obj.name] = dict(
                bounds=points_bounds(points), points=points,
                origin=tuple(obj.matrix_world.translation),
                z_axis=tuple(obj.matrix_world.to_3x3().col[2].normalized()),
                parent=obj.parent.name if obj.parent else None,
                materials=sorted(m.name for m in mesh.materials if m),
                atlas_uv=all(-.0001<=c<=1.0001 for loop in mesh.uv_layers["Salvage Atlas"].data
                             for c in loop.uv) if "Salvage Atlas" in mesh.uv_layers else False,
                faces=[tuple(t.vertices) for t in mesh.loop_triangles])
            evaluated.to_mesh_clear()
    return meshes, empties

def clip_z(poly, z, lower):
    result = []
    for a,b in zip(poly,poly[1:]+poly[:1]):
        first = (a[2]>=z) if lower else (a[2]<=z)
        second = (b[2]>=z) if lower else (b[2]<=z)
        if first:
            result.append(a)
        if first != second:
            result.append(a.lerp(b,(z-a.z)/(b.z-a.z)))
    return result

def distance_xy(poly, cx, cy):
    turns, distances = [], []
    for a,b in zip(poly,poly[1:]+poly[:1]):
        x,y = a.x-cx,a.y-cy
        dx,dy = b.x-a.x,b.y-a.y
        turns.append(x*dy-y*dx)
        denom = dx*dx+dy*dy
        q = min(1,max(0,-(x*dx+y*dy)/denom)) if denom else 0
        distances.append(math.hypot(x+q*dx,y+q*dy))
    if len(poly)>2 and abs(sum(turns))>1e-10:
        if min(turns)>=0 or max(turns)<=0:
            return 0
    return min(distances)

def hits(meshes, rotor, radius, bottom, top):
    cx,cy,cz = expected_pivots[rotor]
    bottom,top = bottom+cz,top+cz
    results = []
    for name,obj in meshes.items():
        lo,hi = obj["bounds"]
        if name==rotor or lo[2]>top or hi[2]<bottom:
            continue
        if math.hypot(max(lo[0]-cx,cx-hi[0],0),max(lo[1]-cy,cy-hi[1],0))>radius:
            continue
        for face in obj["faces"]:
            poly = [obj["points"][i] for i in face]
            poly = clip_z(clip_z(poly,bottom,True),top,False)
            if poly and distance_xy(poly,cx,cy)<radius-1e-5:
                results.append(name)
                break
    return results

bpy.ops.wm.open_mainfile(filepath=str(out.parent/"Flying-Fortress.blend"))
previous, _ = snapshot()
camera_matrices = {ob.name: ob.matrix_world.copy() for ob in bpy.context.scene.objects
                   if ob.type=="CAMERA"}
bpy.ops.wm.open_mainfile(filepath=str(out/"Flying-Fortress.blend"))
scene = bpy.context.scene
assert scene.unit_settings.system == "METRIC"
assert scene.unit_settings.scale_length == 1
original, groups = snapshot()
all_points = [p for item in original.values() for p in item["points"]]
previous_points = [p for item in previous.values() for p in item["points"]]
extent = points_bounds(all_points)
previous_extent = points_bounds(previous_points)
assert all(abs(a[i]-b[i]) < tolerance
           for a,b in zip(extent,previous_extent) for i in range(3))
lane_obstructions = [
    name for name,part in original.items()
    if all(lo < upper and hi > lower for lo,hi,lower,upper in
           zip(*part["bounds"],(-1.90,-5.0,2.045),(1.90,4.0,3.55)))
]
assert not lane_obstructions, lane_obstructions
assert set(groups) == {"ASH_FF_Ramp_Hinge"} | {
    key.replace("Rotor","Nacelle") for key in rotor_names}
for name, pivot in expected_pivots.items():
    assert math.dist(original[name]["origin"],pivot) < tolerance
    assert math.dist(previous[name]["origin"],pivot) < tolerance
    assert math.dist(original[name]["z_axis"],(0,0,1)) < tolerance
for name in groups:
    assert any(p["parent"] == name for p in original.values()), name

framing = {}
for name, height in (("Front",690),("Side",540),("Rear",690),("Overhead",1030),("Cargo",690)):
    cam = scene.objects[name]
    assert cam.matrix_world == camera_matrices[name]
    if name == "Cargo":
        continue
    scene.render.resolution_y = height
    framing[name] = points_bounds([world_to_camera_view(scene,cam,p) for p in all_points])
    lo,hi = framing[name]
    assert min(lo[:2])>.01 and max(hi[:2])<.99, f"{name} clips or has under 1% margin: {lo}, {hi}"

radii = {name:max(math.hypot(p.x-expected_pivots[name][0],p.y-expected_pivots[name][1])
                  for p in original[name]["points"]) for name in rotor_names}
pairs = {f"{a[-2:]} / {b[-2:]}":math.dist(expected_pivots[a][:2],expected_pivots[b][:2])
         - radii[a] - radii[b] for a,b in itertools.combinations(rotor_names,2)}
blade_hits, hub_hits, nearby = {}, {}, {}
spindle_gaps = {}
for name,r in radii.items():
    blade_hits[name] = hits(original,name,r,-.061,.052)
    hub_hits[name] = hits(original,name,.336,-.14,.238)
    nearby[name] = hits(original,name,r,-.50,.24)
    spindle = original[name[-2:]+" | mast spindle"]
    spindle_gaps[name] = expected_pivots[name][2]-.14-spindle["bounds"][1][2]
assert min(pairs.values())>0 and not any(blade_hits.values()) and not any(hub_hits.values()), (
    pairs,blade_hits,hub_hits)
assert min(spindle_gaps.values())>0

for obj in list(scene.objects):
    if obj.name in original or obj.name in groups:
        bpy.data.objects.remove(obj,do_unlink=True)
bpy.ops.import_scene.fbx(filepath=str(out/"Flying-Fortress-Textured.fbx"),use_image_search=False)
reimported, imported_groups = snapshot()
assert original.keys() == reimported.keys(), (original.keys()-reimported.keys(),
                                            reimported.keys()-original.keys())
assert groups.keys() == imported_groups.keys()
max_group_error = max(math.dist(groups[key],imported_groups[key]) for key in groups)
assert max_group_error < tolerance
max_error = max(bounds_delta(obj["bounds"],reimported[name]["bounds"])
                for name,obj in original.items())
assert max_error < tolerance, max_error
for name,obj in original.items():
    imported = reimported[name]
    assert obj["parent"]==imported["parent"], name
    assert len(obj["faces"])==len(imported["faces"]), name
    assert [mat+" export" for mat in obj["materials"]]==imported["materials"], name
    assert imported["atlas_uv"], name
    assert math.dist(obj["origin"],imported["origin"])<tolerance, name
for name in rotor_names:
    assert math.dist(reimported[name]["z_axis"],(0,0,1)) < tolerance, name
    assert math.dist(reimported[name]["origin"],expected_pivots[name]) < tolerance

textured = set()
for mat in bpy.data.materials:
    if not mat.use_nodes or not mat.name.endswith(" export"):
        continue
    shaders = [node for node in mat.node_tree.nodes if node.type=="BSDF_PRINCIPLED"]
    if not shaders or not shaders[0].inputs["Base Color"].is_linked:
        continue
    image = shaders[0].inputs["Base Color"].links[0].from_node.image
    assert image.packed_file and image.size[:] == (4096,4096), mat.name
    textured.add(mat.name)
assert len(textured)>=9, textured
roughness = bpy.data.images.load(str(out/"Fortress-Roughness.png"))
assert roughness.size[:] == (4096,4096)
roughness.colorspace_settings.name = "Non-Color"
for name in textured:
    material = bpy.data.materials[name]
    nodes = material.node_tree.nodes
    shader = next(node for node in nodes if node.type=="BSDF_PRINCIPLED")
    tex = nodes.new("ShaderNodeTexImage")
    tex.image = roughness
    material.node_tree.links.new(tex.outputs["Color"],shader.inputs["Roughness"])

report = dict(meshes=len(original),triangles=sum(len(obj["faces"]) for obj in original.values()),
              bounds=extent,prior_bounds=previous_extent,pivots=expected_pivots,
              radii=radii,rotor_pairs=pairs,blade_hits=blade_hits,hub_hits=hub_hits,
              near_envelope=nearby,spindle_gaps_m=spindle_gaps,max_bounds_delta_m=max_error,
              max_group_origin_delta_m=max_group_error,textured_materials=len(textured),
              camera_bounds={k:[a[:2],b[:2]] for k,(a,b) in framing.items()})
report_path.write_text(json.dumps(report,indent=2)+"\n", encoding="utf-8")
print(json.dumps(report,indent=2))
scene.render.resolution_y = 690
scene.render.filepath = str(out/"renders"/"textured-front.jpg")
bpy.ops.render.render(write_still=True)
