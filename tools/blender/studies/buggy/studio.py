import bpy,sys,math,json
from pathlib import Path
from mathutils import Vector
p=Path(__file__).parent.resolve()
sys.path.insert(0,str(p))
out=Path('outputs/Buggy').resolve()
s=bpy.context.scene
d=json.loads((p/'buggy_origins_dimensions.json').read_text())
objs=[o for o in bpy.data.objects if o.name.endswith('LOD0')]
def studio():
 for o in list(bpy.data.objects):
  if o not in objs:bpy.data.objects.remove(o,do_unlink=True)
 for o in objs:
  o.hide_set(False);o.hide_render=False;o.hide_viewport=False;world=o.matrix_world.copy();o.modifiers.clear();o.parent=None;o.matrix_world=world
  print(o.name,len(o.data.loop_triangles),o.dimensions[:],flush=True)
 for c in bpy.data.collections:c.hide_render=False;c.hide_viewport=False
 for c in bpy.context.view_layer.layer_collection.children:c.exclude=False;c.hide_viewport=False
 s.world=bpy.data.worlds.new('Overcast')
 s.world.color=(.32,.37,.45)
 bpy.ops.mesh.primitive_plane_add(size=4000,location=(0,0,-.002))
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
 s.render.resolution_x=1536;s.render.resolution_y=960;s.render.resolution_percentage=100
 s.render.image_settings.file_format='PNG'
 s.view_settings.view_transform='AgX'
 s.render.film_transparent=False
 bpy.data.orphans_purge(do_recursive=True)
views={'Buggy':((-6.18,7.36,3.54),(0,.03,1.08),54),'Rear':((-5.1,-6.76,3.35),(0,-.32,1.08),51),'Front':((3.45,7.83,2.63),(0,.05,1.08),55),'Cabin':((-2.93,1.113,1.867),(-.035,-.579,.965),49),'Engine':((-2.83,3.04,2.264),(0,.815,.698),51),'Wheel':((-2.92,2.63,1.078),(-.69,1.29,.522),61),'Side':((-9,0,2.43),(0,.13,1.099),54)}
def aim(v):
 pos,target,lens=views[v];s.camera.location=pos;s.camera.rotation_euler=(Vector(target)-s.camera.location).to_track_quat('-Z','Y').to_euler();s.camera.data.lens=lens
def shot(v,path):
 aim(v);s.render.filepath=str(path);bpy.ops.render.render(write_still=True)


views.update(Pointed=((-5.85,7.89,3.98),(0,.22,1.05),54),Quarter=((2.68,6.54,3.51),(0,1.19,.79),49))
def fit(plates,dozer,pointed=False):
 for n,vis in [('EnginePlates',plates),('PlowDozer',dozer),('PlowRam',pointed)]:
  o=bpy.data.objects[n+'_LOD0'];o.hide_render=not vis;o.hide_set(not vis)
def assemble():
 from mathutils import Matrix
 global objs
 objs=[o for o in bpy.data.objects if o.name.endswith('LOD0')]
 studio()
 w=bpy.data.objects['Wheel_LOD0']
 for i,side in enumerate((-1,1)):
  for j,y in enumerate([1.18,-1.28]):
   obj=w if i+j==0 else w.copy()
   if obj!=w:s.collection.objects.link(obj)
   obj.matrix_world=Matrix.Translation((side*.815*1.15,y*1.15,.368)) @ Matrix.Rotation(math.pi if side>0 else 0,4,'Z')
 bpy.context.view_layer.update()
