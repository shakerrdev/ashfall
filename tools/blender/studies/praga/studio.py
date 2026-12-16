import bpy,sys,math,json
from pathlib import Path
from mathutils import Vector
p=Path(__file__).parent.resolve()
sys.path.insert(0,str(p))
out=Path('outputs/Praga-II').resolve()
s=bpy.context.scene
d=json.loads((p/'praga_dimensions.json').read_text())
objs=[o for o in bpy.data.objects if o.name.endswith('LOD0')]
def studio():
 for o in list(bpy.data.objects):
  if o not in objs:bpy.data.objects.remove(o,do_unlink=True)
 for o in objs:
  o.hide_set(False);o.hide_render=False;o.hide_viewport=False;o.modifiers.clear();o.parent=None
  print(o.name,len(o.data.loop_triangles),o.dimensions[:],flush=True)
 for c in bpy.data.collections:c.hide_render=False;c.hide_viewport=False
 for c in bpy.context.view_layer.layer_collection.children:c.exclude=False;c.hide_viewport=False
 s.world=bpy.data.worlds.new('Overcast')
 s.world.color=(.32,.37,.45)
 bpy.ops.mesh.primitive_plane_add(size=4000,location=(0,0,-.02))
 floor=bpy.data.materials.new('Slate');floor.diffuse_color=(.114,.137,.16,1)
 bpy.context.object.data.materials.append(floor)
 for pos,power,size,col in [((-4,4,7),960,5,(1,.88,.72)),((4,1,6),780,4,(.77,.88,1)),((0,-6,5),1150,3,(1,.83,.68)),((0,.12,2.1),5,.6,(1,.86,.72))]:
  bpy.ops.object.light_add(type='AREA',location=pos)
  l=bpy.context.object;l.rotation_euler=(Vector((0,-.8,1))-l.location).to_track_quat('-Z','Y').to_euler()
  l.data.energy=power;l.data.size=size;l.data.color=col
 # Curved sweep beyond the frame prevents a hard horizon at shallow views.
 verts=[];faces=[]
 for j in range(18):
  angle=min(j,16)*math.pi/32
  radius=14+6*math.sin(angle);z=-.021+6*(1-math.cos(angle))+(20 if j==17 else 0)
  for i in range(96):
   a=math.tau*i/96;verts.append((radius*math.cos(a),radius*math.sin(a),z))
   if j:
    k=(j-1)*96+i;h=(j-1)*96+(i+1)%96
    faces.append((k,h,h+96,k+96))
 m=bpy.data.meshes.new('Cyclorama');m.from_pydata(verts,[],faces)
 for f in m.polygons:f.use_smooth=True
 o=bpy.data.objects.new('Cyclorama',m);s.collection.objects.link(o);m.materials.append(floor)
 bpy.ops.object.camera_add()
 s.camera=bpy.context.object;s.camera.data.clip_start=.01
 s.render.engine='CYCLES';s.cycles.samples=10;s.cycles.use_denoising=True
 s.render.threads_mode='FIXED';s.render.threads=3
 s.render.resolution_x=1620;s.render.resolution_y=1008;s.render.resolution_percentage=100
 s.render.image_settings.file_format='PNG'
 s.view_settings.view_transform='AgX'
 s.render.film_transparent=False
 bpy.data.orphans_purge(do_recursive=True)
views={'Praga':((-10.9,5.63,5.18),(0,-1.23,1.56),48),'Side':((-13.6,-1.55,3.95),(0,-1.12,1.59),45),'Engine':((4.55,-4.06,3.08),(0,-1.04,1.48),51),'Cab':((-3.75,4.83,2.5),(0,.3,1.29),57),'Panel':((0,-.36,1.82),(0,.74,1.335),20)}
views['Bay']=((-4.55,-3.43,2.77),(0,-1.18,1.29),49)
views['Approach']=((-5.1,8.6,2.38),(0,-.975,1.722),41)
def aim(v):
 pos,target,lens=views[v];s.camera.location=pos;s.camera.rotation_euler=(Vector(target)-s.camera.location).to_track_quat('-Z','Y').to_euler();s.camera.data.lens=lens
def shot(v,path):
 aim(v);s.render.filepath=str(path);bpy.ops.render.render(write_still=True)
