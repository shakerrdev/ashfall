import sys,os;sys.dont_write_bytecode=True;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from geometry import *
import geometry as K
def mat(key):
 if key in K.mats:return K.mats[key]
 m=b.data.materials.new(key);m.use_nodes=True;nt=m.node_tree;sh=nt.nodes.get('Principled BSDF')
 if key=='Clay':sh.inputs[0].default_value=(.42,.385,.33,1)
 else:
  n=nt.nodes.new('ShaderNodeTexImage');n.location=(-630,205)
  n.image=b.data.images.load(str(W/(key+'.png')));n.image.pack()
  nt.links.new(n.outputs[0],sh.inputs[0])
  metal=key in ('Red','Iron','Edge','Roof','Seam','Green','Rust','Face','Shadow','Frost')
  sh.inputs['Metallic'].default_value=.29 if metal else .0
  sh.inputs['Roughness'].default_value=.54 if metal else .8
  bump=nt.nodes.new('ShaderNodeBump');bump.location=(-311,-195);bump.inputs['Strength'].default_value=.32;bump.inputs['Distance'].default_value=.012
  nt.links.new(n.outputs[0],bump.inputs['Height']);nt.links.new(bump.outputs[0],sh.inputs['Normal'])
 K.mats[key]=m;return m
def mesh():
 for g,(vs,fs,mm) in K.groups.items():
  center=V(K.pivots.get(g,(0,0,0)))
  me=b.data.meshes.new(g);me.from_pydata([v-center for v in vs],[],fs);me.update()
  o=b.data.objects.new(g,me);K.s.collection.objects.link(o);o.location=center
  if g in K.pivots:o['pose']='Frames 1 to 49 open outwards'
  keys=sorted(set(mm))
  for k in keys:me.materials.append(mat(k))
  uv=me.uv_layers.new()
  for f,k in zip(me.polygons,mm):
   f.material_index=keys.index(k);i=max(range(3),key=lambda j:abs(f.normal[j]));a,c=[(0,1),(0,2),(1,2)][2-i]
   if k in ['Wood','Bark','Ash']:
    size=[max(vs[j][idx] for j in f.vertices)-min(vs[j][idx] for j in f.vertices) for idx in [a,c]]
    if size[1]>size[0]:a,c=c,a
   for j in f.loop_indices:
    p=vs[me.loops[j].vertex_index];uv.data[j].uv=(p[a]*.355+(.027*int(f.index/6)%1 if g in ["Side walls","Portal","Rear wall"] else 0),p[c]*.355)
  if K.rev and g not in ['Locker','Floor chips','Roof skin','Yard crosses','Yard fence','Yard removable'] and len(fs)<12000 and g not in ['Railings','Access','Lattice','Cladding','Rivets']:
   mod=o.modifiers.new('Softened edges','BEVEL');mod.width=.004 if g in ['Side walls','Portal','Rear wall','Plinth'] else .002;mod.segments=1;mod.harden_normals=True
def aim(o,p,t):
 o.location=p;o.rotation_euler=(V(t)-V(p)).to_track_quat('-Z','Y').to_euler()
args=sys.argv[sys.argv.index('--')+1:]
out=pathlib.Path(args[0]).resolve()
for name in ['SmallGarage','LargeGarage']:
 if name not in args:continue
 big=name.startswith('Large')
 init();K.garage(big);mesh();s=K.s;path=out/name;path.mkdir(parents=True,exist_ok=True)
 s.render.engine='CYCLES';s.cycles.samples=3;s.cycles.max_bounces=4;s.cycles.use_denoising=True
 s.render.resolution_x=1200;s.render.resolution_y=800;s.render.resolution_percentage=100
 s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
 s.world=b.data.worlds.new('Overcast');s.world.use_nodes=True;bg=s.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.67,.762,.87,1);bg.inputs[1].default_value=.82
 b.ops.object.light_add(type='SUN');sun=b.context.object;sun.name='Afternoon';sun.data.energy=3.14;sun.data.angle=.126;sun.data.color=(1,.897,.742);aim(sun,(-4,-9,7),(0,0,0));sun.hide_set(True)
 x,y,h=K.x,K.y,K.h
 b.ops.object.light_add(type='AREA');o=b.context.object;o.name='Bounce';o.data.energy=K.w**2*4.25;o.data.size=K.w*.67;o.data.color=(1,.915,.82);aim(o,(0,-.12*y,h-.53),(0,-.12*y,.2));o.hide_set(True)
 b.ops.mesh.primitive_plane_add(size=1400,location=(0,0,-.008));floor=b.context.object;floor.name='Studio floor';floor.data.materials.append(mat('Earth'));floor.hide_set(True)
 for t in floor.data.uv_layers.active.data:t.uv*=90
 for o in list(s.objects):
  if o.type=='MESH' and o!=floor:
   col='04 • Perimeter' if o.name.startswith('Yard') else '03 • Doors' if o.name.startswith('Gate') else '02 • Interior' if o.name in ['Floor chips','Locker','Roof joists'] else '01 • Shell'
   if col not in b.data.collections:s.collection.children.link(b.data.collections.new(col))
   s.collection.objects.unlink(o);b.data.collections[col].objects.link(o)
 s.frame_start=1;s.frame_end=49
 for sign in [-1,1]:
  o=b.data.objects['Gate.L' if sign==-1 else 'Gate.R']
  for frame,angle in [(1,0),(49,sign*math.radians(94))]:
   o.rotation_euler.z=angle;o.keyframe_insert(data_path='rotation_euler',frame=frame)
 for f,val in [(1,False),(2,True)]:
  o=b.data.objects['Yard removable'];o.hide_render=val;o.hide_viewport=val
  for k in ['hide_render','hide_viewport']:o.keyframe_insert(data_path=k,frame=f)
 s.frame_set(1)
 for f,n in [(1,'Closed • perimeter in place'),(49,'Open • approach clear')]:s.timeline_markers.new(n,frame=f)
 s['Study']='Ashfall • Garage II • Frames 1 and 49 • reference-based estimates, no game integration'
 cameras={}
 def cam(n,p,t,lens,ortho=0):
  b.ops.object.camera_add();o=b.context.object;o.name=n;aim(o,p,t);o.data.lens=lens;o.data.clip_start=.025;o.data.clip_end=350
  if ortho:o.data.type='ORTHO';o.data.ortho_scale=ortho
  o.hide_set(True);cameras[n]=o
 cam('Reference',(-x*3.23,-y*3.75,h*1.67),(0,-.78,h*.47),45)
 cam('Yard',(-x*3.72,-y*4.68,h*2.92),(0,-1.34,h*.38),33)
 cam('Threshold',(.11*x,-y-1.6*K.w,1.64),(0,-y*.9,h*.518),45)
 cam('Interior',(.68*x,-y+.71,1.67),(-.24*x,y*.72,h*.429),21)
 cam('Outward',(-.48*x,y-1.16,1.71),(.19*x,-y,h*.39),23)
 cam('Locker',(-x+3.04,y-3.68,1.49),(-x+1.104,y-.47,1.13),33)
 cam('Rear',(x*3.42,y*3.36,h*1.58),(0,0,h*.53),49)
 cam('Roof',(0,-.002,28),(0,0,0),45,(K.d+1.3)*1.5)
 cam('Cutaway',(-x*2.07,-y*2.46,h*3.34),(0,0,h*.34),40,(K.d+K.w)*1.36)
 cam('Matched',(-.68*30,-30,h*.423+.49*30),(0,0,h*.423),50,18.78 if big else 12.88)
 s.camera=cameras['Reference'];b.ops.object.select_all(action='DESELECT')
 for o in s.objects:
  if o.type=='MESH' and o!=floor:o.select_set(True);b.context.view_layer.objects.active=o
 for area in b.context.screen.areas:
  if area.type=='VIEW_3D':
   v=area.spaces.active;v.region_3d.view_distance=K.d*1.52;v.region_3d.view_location=(0,0,h*.4);v.region_3d.view_rotation=s.camera.rotation_euler.to_quaternion();v.region_3d.view_perspective='ORTHO';v.overlay.show_overlays=False;v.shading.color_type='TEXTURE'
 if 'export' in args:
  b.ops.wm.save_as_mainfile(filepath=str(path/(name+'.blend')),compress=True)
  b.ops.export_scene.fbx(filepath=str(path/(name+'.fbx')),object_types={'MESH'},use_selection=True,path_mode='COPY',embed_textures=True,bake_anim=False)
 if 'draft' in args:s.render.resolution_percentage=40;s.cycles.samples=2
 for n,o in cameras.items():
  if n not in args and 'all' not in args:continue
  s.frame_set(49 if n in ['Interior','Threshold','Outward','Cutaway','Locker'] else 1)
  s.camera=o
  b.data.collections['04 • Perimeter'].hide_render=n not in ['Yard','Reference','Rear','Outward']
  for key in ['Roof skin','Roof crosses','Roof joists']:b.data.objects[key].hide_render=n=='Cutaway'
  s.view_settings.exposure=1.38 if n in ['Interior','Locker'] else .76 if n=='Outward' else 0
  s.render.filepath=str(path/(n+'.jpg'));s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=95
  b.ops.render.render(write_still=True)
