import bpy
import sys
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree

root = Path(sys.argv[sys.argv.index("--") + 1])
bpy.ops.wm.open_mainfile(filepath=str(root / 'Scrap-APC.blend'))
assert bpy.context.scene.unit_settings.system == 'METRIC'
assert bpy.context.scene.unit_settings.scale_length == 1


def geometry(objects):
    deps = bpy.context.evaluated_depsgraph_get()
    result = {}
    for original in objects:
        obj = original.evaluated_get(deps)
        data = obj.to_mesh()
        data.calc_loop_triangles()
        points = [obj.matrix_world @ v.co for v in data.vertices]
        triangles = [tuple(t.vertices) for t in data.loop_triangles]
        obj.to_mesh_clear()
        result[original.name] = (points, triangles)
    return result


def bounds(points):
    return [f(v[axis] for v in points) for f in (min,max) for axis in range(3)]


def tree(part):
    points, triangles = part
    return BVHTree.FromPolygons(points, triangles, all_triangles=True)


source = geometry([o for o in bpy.context.scene.objects if o.type == 'MESH' and o.name != 'Studio ground'])
wheel_names = [f'Tire {axle} {side}' for axle in ('Front','Rear') for side in ('L','R')]
assert set(wheel_names + ['Roof access lid, raised','Rear access upper leaf','Sloping hood']) <= source.keys()
for name in wheel_names:
    low_x, low_y, low_z, high_x, high_y, high_z = bounds(source[name][0])
    assert abs(low_z) < .001 and abs(high_z - .91) < .001
    assert abs((low_x+high_x)/2 - (-1.67 if 'Front' in name else 1.50)) < .001
envelope = bounds([v for points,_ in source.values() for v in points])
assert envelope[0] < -2.85 and envelope[3] > 2.56 and envelope[5] > 2.60

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=str(root/'Scrap-APC.fbx'))
imported = geometry([o for o in bpy.context.scene.objects if o.type == 'MESH'])
assert source.keys() == imported.keys(), (source.keys() - imported.keys(), imported.keys() - source.keys())
max_bounds_drift = 0
for name, (points, triangles) in source.items():
    incoming_points, incoming_triangles = imported[name]
    assert len(triangles) == len(incoming_triangles), name
    drift = max(abs(a-b) for a,b in zip(bounds(points), bounds(incoming_points)))
    max_bounds_drift = max(drift,max_bounds_drift)
assert max_bounds_drift < .0001, max_bounds_drift

hard_parts = ('Wheel skirt','Skirt crown','Cab and cargo floor','Frame rail',
              'Wedge cab side','Rear body side','Lower boarding','Cargo wheel tub')
obstacles = {name:tree(part) for name,part in source.items() if name.startswith(hard_parts)}
collisions = []
for name in wheel_names:
    axle, side = name.split()[1:]
    moving = [name] + [n for n in source if n.startswith(f'Tread {axle} {side} ')]
    for moving_name in moving:
        moving_tree = tree(source[moving_name])
        hits = [n for n,obstacle in obstacles.items() if moving_tree.overlap(obstacle)]
        if hits:
            collisions.append((moving_name, hits))
assert not collisions, collisions

roof_parts = [tree(part) for name,part in source.items()
              if name.startswith(('Cargo roof','Cab brow','Roof access','Deck salvage','Locker','Roof opening'))]
for x in (.56,.76,1.00,1.18):
    for y in (-.43,-.22,0,.22,.43):
        assert not any(t.ray_cast(Vector((x,y,3)),Vector((0,0,-1)),1.08)[0] is not None
                       for t in roof_parts), (x,y)

raised_lid = tree(source['Roof access lid, raised'])
assert not any(raised_lid.overlap(tree(source[name])) for name in ('Deck salvage locker','Locker lid','Locker catch'))

rear_leaf = tree(source['Rear access upper leaf'])
rear_jambs = [tree(part) for name,part in source.items() if name.startswith('Rear access jamb')]
assert len(rear_jambs) == 2 and not any(rear_leaf.overlap(t) for t in rear_jambs)

vision_frames = [tree(part) for name,part in source.items() if name.startswith('Vision frame')]
vision_panes = [tree(part) for name,part in source.items() if name.startswith('Recessed vision glazing')]
assert len(vision_frames) == 8 and len(vision_panes) == 2
for center in (-.457,.457):
    for offset in (-.22,0,.22):
        origin = Vector((-.58,center+offset,2.2))
        down = Vector((0,0,-1))
        assert not any(t.ray_cast(origin,down,.4)[0] is not None for t in vision_frames)
        assert any(t.ray_cast(origin,down,.4)[0] is not None for t in vision_panes)

bpy.ops.wm.open_mainfile(filepath=str(root.parent / 'Revision-2' / 'Scrap-APC.blend'))
prior = geometry([o for o in bpy.context.scene.objects if o.type == 'MESH' and o.name != 'Studio ground'])
prior_envelope = bounds([v for points,_ in prior.values() for v in points])
assert max(abs(a-b) for a,b in zip(envelope,prior_envelope)) < .001

bpy.ops.wm.open_mainfile(filepath=str(root.parent / 'Scrap-APC-Blockout.blend'))
blockout = geometry([o for o in bpy.context.scene.objects if o.name in wheel_names])
assert set(blockout) == set(wheel_names)
for name in wheel_names:
    assert bounds(blockout[name][0]) == bounds(source[name][0]), name

summary = [
    'Blender source reopened and static FBX imported in an empty Blender scene.',
    f'{len(source)} named mesh objects and {sum(len(t) for _, t in source.values()):,} evaluated triangles matched.',
    f'Maximum per-object world bounds deviation {max_bounds_drift:.7f} m.',
    'Meter scale confirmed. Nose points toward -X, up is +Z, all four tires have 0.91 m diameter and a 3.17 m wheelbase.',
    'Overall XYZ bounds (min x/y/z, max x/y/z) in meters: ' + ', '.join(f'{v:.3f}' for v in envelope) + '.',
    'Triangle overlap checks cleared all four tire casings and modeled tread against skirts, skirt crowns, floor, frame rails, side plates, steps and rear wheel tubs.',
    'Twenty downward clearance rays cleared the roof aperture. The closed rear leaf cleared both jambs and the raised lid cleared the adjacent locker.',
    'Six rays reached the recessed glazing through the revised vision frames.',
    'The preserved blockout matched the four detailed tire bounds. The revised envelope matched Revision 2 within 1 mm.',
    'Static pose only. Rear leaf closed. Driver sight slots use recessed glazing. Swing, steering, suspension, animation and gameplay were not tested.',
    'FBX carries geometry and basic material slots. Procedural finish is authored in the Blender file.',
]
print('\n'.join(summary))
(root/'Checks.txt').write_text('\n'.join(summary)+'\n', encoding='utf-8')
