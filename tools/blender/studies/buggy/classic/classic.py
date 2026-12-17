"""Independent visual study. Run from the same directory as build.py."""
from pathlib import Path
import bpy,sys,math
from mathutils import Vector
p=Path(__file__).parent.resolve()
out=Path('outputs/Buggy').resolve()
final='final' in sys.argv
def make():
 # Shallow compound curvature across two continuous, folded sheet surfaces.
 verts=[];faces=[];coords=[];smooth=[]
 def point(side,t,h):
  return (side*(.014+t*(.802-.042*h)),
          2.337-.469*t-.205*h-.098*math.sin(math.pi*h)+.021*t*t,
          .065+.608*h-.032*t*h+.006*t*t)
 def vertex(xyz):
  verts.append(tuple(1.15*v for v in xyz));return len(verts)-1
 def face(ids,tile=15,soft=True):
  faces.append(ids);smooth.append(soft)
  uv=[]
  for idx in ids:
   x,y,z=[a/1.15 for a in verts[idx]]
   u=.5+x/1.74
   v=.975-.946*(z-.05)/.67
   uv.append(((tile%4+u)/4,(3-tile//4+v)/4))
  coords.append(uv)
 def panel(rows,tile):
  grid=[[vertex(a) for a in row] for row in rows]
  for a,b in zip(grid,grid[1:]):
   for i in range(len(a)-1):face([a[i],b[i],b[i+1],a[i+1]],tile)
 def across(h):
  return [point(side,i/5,h) for side in (-1,1) for i in (range(5,-1,-1) if side<0 else range(6))]
 panel([across(i/16) for i in range(17)],15)
 def back(x,z,end):
  if not end:return 1.587
  h=(z-.065)/.608
  t=(x-.014)/(.802-.042*h)
  return point(1,t,(z-.065-.006*t*t)/(.608-.032*t))[1]-.009
 # Shadowed lower apron behind the sheet, visible in profile
 for side in (-1,1):
  for x in [.345,.421]:
   panel([[(side*x,back(x,z,y),z) for z in [.318,.417]] for y in [False,True]],1)
  for z in [.318,.417]:
   panel([[(side*x,back(x,z,y),z) for x in [.345,.421]] for y in [False,True]],1)
 # narrow return at the crown and a dark seam along the fold
 panel([[(x,y+dy,z+dz) for x,y,z in across(1)] for dy,dz in [(0,0),(-.009,.008),(-.029,.01),(-.042,.002)]],5)
 panel([[(x,y+.006,z) for x,y,z in across(h)] for h in [0,.025,.048]],10)
 for side in (-1,1):
  panel([[tuple(Vector(point(side,t,i/16))+Vector((0,.004,0))) for t in [.967,1]] for i in range(17)],5)
 m=bpy.data.meshes.new('Oxide ? folded plate')
 m.from_pydata(verts,[],faces);m.update()
 layer=m.uv_layers.new(name='UVChannel_1')
 for f,uv in zip(m.polygons,coords):
  f.use_smooth=True
  for l,q in zip(f.loop_indices,uv):layer.data[l].uv=q
 m.materials.append(bpy.data.materials['ASH_ScrapBuggyOrigins_Patina'])
 o=bpy.data.objects.new('Classic V | visual study',m)
 bpy.context.scene.collection.objects.link(o)
 bpy.ops.object.select_all(action='DESELECT')
 bpy.context.view_layer.objects.active=o;o.select_set(True)
 mod=o.modifiers.new('Sheet','SOLIDIFY');mod.thickness=.014;mod.offset=-1
 bpy.ops.object.modifier_apply(modifier=mod.name)
 mod=o.modifiers.new('Edge highlights','BEVEL');mod.width=.003;mod.segments=2;mod.limit_method='ANGLE'
 bpy.ops.object.modifier_apply(modifier=mod.name)
 assert not o.data.validate()
 print('Classic',len(o.data.loop_triangles))
 return o
bpy.ops.wm.open_mainfile(filepath=str(out/'Buggy-Studio.blend'))
s=bpy.context.scene
for n in ('PlowRam_LOD0','PlowDozer_LOD0'):
 o=bpy.data.objects[n];o.hide_render=True;o.hide_set(True)
o=make()
s.render.resolution_percentage=100 if final else 40
s.cycles.samples=7 if final else 3
s.render.threads_mode='FIXED';s.render.threads=3
if final:
 bpy.ops.wm.save_as_mainfile(filepath=str(out/'Classic-V.blend'),copy=True)
 bpy.ops.export_scene.fbx(filepath=str(out/'Classic-V.fbx'),use_selection=True,object_types={'MESH'},bake_anim=False)
for n in ['Pointed','Quarter']:
 if n=='Quarter':
  s.camera.location=(2.68,6.54,3.51)
  s.camera.rotation_euler=(Vector((0,1.19,.79))-s.camera.location).to_track_quat('-Z','Y').to_euler()
  s.camera.data.lens=49
 s.render.filepath=str((out if final else p)/('Classic-'+n+'.png'))
 bpy.ops.render.render(write_still=True)
