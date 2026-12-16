from pathlib import Path
exec((Path(__file__).parent/'studio.py').read_text())
import bmesh
from mathutils import Matrix
root=Path('D:/ashfall')
sys.path.insert(0,str(root/'tools/blender'))
import scrap_buggy as base
assert base.NAME=='ASH_ScrapBuggyOrigins'
sys.path.insert(0,str(p))
def preview_mat(n):
 if n in bpy.data.materials:return bpy.data.materials[n]
 m=bpy.data.materials.new(n)
 m.diffuse_color=base.geometry.PREVIEW_COLORS.get(n.split('_')[-1],(.25,.22,.21,1))
 return m
base.material=preview_mat
for name in ['EnginePlates','PlowDozer','PlowRam']:
 base.build_part(name,*base.PARTS[name],bpy.data.objects['UBX_MainCol_01'].data.materials[0])
base.build_wheel()
bpy.context.view_layer.update()
old='old' in sys.argv
final='final' in sys.argv
if not old:
 import detail,paint,uv
 for m in bpy.data.objects['interior_LOD0'].data.materials:
  print('controls',m.name)
  m.use_nodes=False;m.diffuse_color=(.061,.049,.041,1)
 for name,fn in [('body',detail.body),('Wheel',detail.wheel),('PlowRam',base.geometry.plow_ram),('PlowDozer',detail.blade),('EnginePlates',detail.hood)]:
  o=bpy.data.objects[name+'_LOD0']
  b=base.Builder();fn(b,d)
  uv.finish(o,b,d,name)
  if final and name in ('body','Wheel'):paint.distances(o,o.users_collection[0])
 for o in bpy.data.objects:
  o.hide_set(not o.name.endswith('LOD0'));o.hide_render=not o.name.endswith('LOD0')
 bpy.data.objects['PlowDozer_LOD0'].hide_set(True)
 bpy.data.objects['PlowDozer_LOD0'].hide_render=True
 bpy.data.orphans_purge(do_recursive=True)
 if final:bpy.ops.wm.save_as_mainfile(filepath=str(out/'Buggy-Rig.blend'),copy=True)
assemble()
fit(True,False,True);aim('Pointed')
if final and not old:bpy.ops.wm.save_as_mainfile(filepath=str(out/'Buggy-Studio.blend'),copy=True)
s.render.resolution_percentage=100 if final else 40
s.cycles.samples=(7 if not old else 5) if final else 3
for v in views:
 if 'focus' in sys.argv and v not in ('Pointed','Quarter'):continue
 if old and v not in ['Buggy','Rear','Front','Cabin','Pointed','Quarter']:continue
 fit(v not in ['Engine','Rear','Wheel'],v in ['Buggy','Side'],v in ['Pointed','Quarter'])
 shot(v,(out if final else p)/(('Old-' if old else '')+v+'.png'))
