import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from kit import *
import kit as K
def mat(key):
 if key in K.mats:return K.mats[key]
 m=b.data.materials.new(key);m.use_nodes=True;nt=m.node_tree;sh=nt.nodes.get('Principled BSDF')
 if key=='Clay':sh.inputs[0].default_value=(.42,.385,.33,1)
 else:
  n=nt.nodes.new('ShaderNodeTexImage');n.location=(-630,205)
  n.image=b.data.images.load(str(W/(key+'.png')));n.image.pack()
  nt.links.new(n.outputs[0],sh.inputs[0])
  metal=key in ('Blue','Ivory','Oxide','Moss','Scarlet','Zinc','Coal','Tread')
  sh.inputs['Metallic'].default_value=.41 if metal else .0
  sh.inputs['Roughness'].default_value=.54 if metal else .8
  bump=nt.nodes.new('ShaderNodeBump');bump.location=(-311,-195);bump.inputs['Strength'].default_value=.32;bump.inputs['Distance'].default_value=.012
  nt.links.new(n.outputs[0],bump.inputs['Height']);nt.links.new(bump.outputs[0],sh.inputs['Normal'])
 K.mats[key]=m;return m
def mesh():
 for g,(vs,fs,mm) in K.groups.items():
  center=V(K.pivots.get(g,(0,0,0)))
  me=b.data.meshes.new(g);me.from_pydata([v-center for v in vs],[],fs);me.update()
  o=b.data.objects.new(g,me);K.s.collection.objects.link(o);o.location=center
  if g in K.pivots:o['pose']='Closed reference pose, separate static pivot'
  keys=sorted(set(mm))
  for k in keys:me.materials.append(mat(k))
  uv=me.uv_layers.new()
  for f,k in zip(me.polygons,mm):
   f.material_index=keys.index(k);i=max(range(3),key=lambda j:abs(f.normal[j]));a,c=[(0,1),(0,2),(1,2)][2-i]
   if k in ['Oak','Pale','Tar']:
    size=[max(vs[j][idx] for j in f.vertices)-min(vs[j][idx] for j in f.vertices) for idx in [a,c]]
    if size[1]>size[0]:a,c=c,a
   for j in f.loop_indices:
    p=vs[me.loops[j].vertex_index];uv.data[j].uv=(p[a]*.48,p[c]*.48)
  if K.rev and len(fs)<4300 and g not in ['Railings','Access','Lattice','Cladding','Rivets']:
   mod=o.modifiers.new('Softened edges','BEVEL');mod.width=.011 if g not in ['Masonry','Lock'] else .004;mod.segments=1;mod.harden_normals=True
def aim(o,p,t):
 o.location=p;o.rotation_euler=(V(t)-V(p)).to_track_quat('-Z','Y').to_euler()
def scene(name,mid,span):
 s=K.s;s.render.engine='CYCLES';s.cycles.samples=3;s.cycles.max_bounces=2;s.cycles.use_denoising=True
 s.render.resolution_x=900;s.render.resolution_y=800;s.render.resolution_percentage=100
 s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
 s.world=b.data.worlds.new('Overcast');s.world.use_nodes=True;bg=s.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.56,.66,.82,1);bg.inputs[1].default_value=.77
 b.ops.object.light_add(type='SUN');o=b.context.object;o.name='Afternoon';o.data.energy=3.45;o.data.angle=.13;o.data.color=(1,.855,.668);aim(o,(-7,-8,10),(0,0,0));o.hide_set(True)
 b.ops.object.light_add(type='AREA');o=b.context.object;o.name='Skylight';o.data.energy=span**2*11;o.data.size=span;o.data.color=(.72,.87,1);aim(o,(span*.4,span*.42,span),(0,0,0));o.hide_set(True)
 b.ops.mesh.primitive_plane_add(size=span*90,location=(0,0,-.01));floor=b.context.object;floor.name='Studio floor • excluded';fm=b.data.materials.new('Studio');fm.diffuse_color=(.192,.219,.23,1);floor.data.materials.append(fm);floor.hide_set(True)
 cams=[]
 for view,vec in [('Front',(-.68,-1,.49)),('Rear',(.79,.94,.68)),('Detail',(.49,-1,.47))]:
  b.ops.object.camera_add();o=b.context.object;o.name=view;o.data.type='ORTHO';o.data.ortho_scale=span;o.data.clip_end=1000
  t=V(mid)
  if view=='Detail':
   o.data.ortho_scale=span*.56
   if 'Garage' in name:t=V((0,-(5.9 if name=='LargeGarage' else 3.885),mid[2]+.35))
   else:t=t+Z*span*.196
  aim(o,t+V(vec)*span*2,t);o.hide_set(True);cams.append(o)
 s.camera=cams[0];b.ops.object.select_all(action='DESELECT')
 for o in s.objects:
  if o.type=='MESH' and o!=floor:o.select_set(True);b.context.view_layer.objects.active=o
 for area in b.context.screen.areas:
  if area.type=='VIEW_3D':
   v=area.spaces.active;v.region_3d.view_distance=span*.9;v.region_3d.view_location=mid;v.region_3d.view_rotation=cams[0].rotation_euler.to_quaternion();v.region_3d.view_perspective='ORTHO';v.overlay.show_overlays=False;v.shading.color_type='TEXTURE'
 s['Study']='Ashfall • Original visual study based on Origins wiki stills • estimates only'
 path=P/name;path.mkdir(parents=True,exist_ok=True);stem=name if K.rev else 'Blockout'
 if 'draft' in args:s.render.resolution_percentage=48;s.cycles.samples=2
 else:
  b.ops.wm.save_as_mainfile(filepath=str(path/(stem+'.blend')),compress=True)
  if K.rev:b.ops.export_scene.fbx(filepath=str(path/(stem+'.fbx')),object_types={'MESH'},use_selection=True,path_mode='COPY',embed_textures=True,bake_anim=False)
 for o in cams:
  if 'draft' in args and o.name!='Front':continue
  if not K.rev and o.name=='Detail':continue
  s.camera=o;s.render.filepath=str((W if 'draft' in args else path)/(stem+'-'+o.name+'.png'));b.ops.render.render(write_still=True)
args=sys.argv[sys.argv.index('--')+1:]
for name in args:
 if name=='draft':continue
 for rev in ([1] if 'draft' in args else [0,1]):
  init();K.rev=rev
  if 'Garage' in name:mid,span=garage(name=='LargeGarage')
  elif name in ['Mansion','ElectroNest']:mid,span=K.landmark(name)
  else:mid,span=K.tower(name)
  mesh();scene(name,mid,span)
