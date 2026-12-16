import bpy,sys,math,os
from pathlib import Path
import numpy as np
from mathutils import Vector
os.environ['OPENBLAS_NUM_THREADS']='1'
out=Path('outputs/Arland').resolve()
s=bpy.context.scene
s.render.threads_mode='FIXED'
s.render.threads=3
s.render.resolution_x=1200
s.render.resolution_y=720
s.cycles.samples=5
s.cycles.use_denoising=True
s.camera.location=(-8.5,6.5,4.14)
s.camera.rotation_euler=(Vector((0,.07,1.28))-s.camera.location).to_track_quat('-Z','Y').to_euler()
s.camera.data.lens=53
o=bpy.data.objects['body_LOD0']
m=o.data
orig=m.uv_layers.active.name
uv=m.uv_layers.new(name='Coachwork')
m.uv_layers.active=m.uv_layers[orig]
m.uv_layers[orig].active_render=True
mat=bpy.data.materials.new('Ashfall | Paint selection')
mat.use_nodes=True
m.materials.append(mat)
nodes=mat.node_tree.nodes
bs=nodes.get('Principled BSDF')
link=mat.node_tree.links.new
src=nodes.new('ShaderNodeUVMap')
src.uv_map=uv.name
src.location=(-2400,0)
for f in m.polygons:
 if f.material_index!=2:continue
 a,b=m.uv_layers[orig].data[f.loop_start].uv
 if a>.25 or b<.75:continue
 f.material_index=3
 side=abs(f.center.x)>.79 and abs(f.normal.x)>.42
 for i in f.loop_indices:
  x,y,z=m.vertices[m.loops[i].vertex_index].co
  if side: u,v=(3-y if f.center.x<0 else 3+y)/6,z/5
  elif abs(f.normal.y)>.75: u,v=(1.35+x)/6 if y>0 else (4.65-x)/6,(2.25+z)/5
  else:u,v=(3-y)/6,(3.49+x)/5
  uv.data[i].uv=(u,v)
names=['01 Origins Special','02 Origins Charcoal','03 Arland Relief','04 Ferry Salvage','05 Sector Nine','06 Rust Saints']
chars=dict(zip('01234789AFHILNORSVETCYP',[0x7b6f,0x2492,0x73e7,0x73cf,0x5bc9,0x7249,0x7bef,0x7bcf,0x2bed,0x79a4,0x5bed,0x7497,0x4927,0x5fed,0x7b6f,0x6bad,0x79cf,0x5b6a,0x79a7,0x7492,0x7927,0x5a92,0x6ba4]))
def color(h):return np.array(list(bytes.fromhex(h)),dtype=np.float32)
def generate(k):
 rng=np.random.default_rng(504+k)
 W,H=2048,1600
 X=np.arange(W,dtype='f')/W*6-3
 Z=np.arange(H,dtype='f')[:,None]/H*5
 def noise(n,h=None):
  h=h or n
  g=rng.normal(size=(h+1,n+1)).astype('f')
  def interp(g,count):
   u=np.arange(count,dtype='f')*(len(g)-1)/count
   i=u.astype('i');f=(u-i).astype('f')[:,None];f=f*f*(3-2*f)
   return g[i]*(1-f)+g[i+1]*f
  return interp(interp(g.T,W).T,H)
 field=noise(9)+.54*noise(22)+.21*noise(46)+.1*noise(120)
 grain=rng.standard_normal((H,W),dtype='f')
 rgb=np.empty((H,W,3),'f')
 rgb[:]=color(['473729','303237','c5c6b3','286377','535845','302d2c'][k])
 def fill(mask,c):rgb[np.broadcast_to(mask,(H,W))]=color(c)
 def stripe(z,w,c):fill(abs(Z-z)<w/2,c)
 def text(x,z,size,word,c):
  x-=len(word)*size*2
  for ch in word:
   bits=chars.get(ch,0)
   for i in range(15):
    if bits&(1<<(14-i)):
     xx=round((x+3+(i%3)*size)*W/6); yy=round((z+(2-i//3)*size)*H/5)
     rgb[yy:yy+round(size*H/5),xx:xx+round(size*W/6)]=color(c)
   x+=4*size
 def skull(a,b,r):
  u=a/r;v=b/r
  form=(u*u+(v-.15)**2<.78)|((abs(u)<.53)&(v>-.83)&(v<0))
  form &= ~(((abs(u)-.35)**2+(v-.12)**2<.069)|((abs(u)<.095)&(v<-.12)&(v>-.30))|((v<-.55)&((abs(u)% .23)<.042)))
  return form
 if k==0:
  fill(field>.28,'6f472d');fill(field<-.33,'383f28');fill(field<-1.2,'202721');fill(field>1.3,'a17148')
  a=X+.21;b=Z-3.49
  fill((a*a+b*b)<.88**2,'384d2b')
  fill(skull(b,-a,.665),'d4a948')
  fill((abs(abs(b)-.71+.1*np.sin(14*a))<.037)&(abs(a)<.62),'d8bf72')
  for j in range(32):
   x=rng.uniform(-2.51,2.58);z=rng.uniform(.78,1.37)
   r2=(X-x)**2+(Z-z)**2
   fill(r2<.00031,'b9b19c');fill(r2<.000106,'252222')
 if k==1:
  fill((abs(abs(Z-3.49)-.60)<.018)&(X< -1.51)&(X> -2.57),'aab0ad')
 if k==2:
  stripe(.88,.082,'9c3c27');stripe(.806,.014,'812f25')
  fill(((abs(X+.57)<.055)&(abs(Z-1.11)<.162))|((abs(X+.57)<.162)&(abs(Z-1.11)<.055)),'346664')
  text(.54,1.095,.025,'A 17','263f43')
  text(.54,.984,.014,'RELIEF','263f43')
  fill((abs(X+1.97)<.29)&(abs(Z-3.49)<.07)|(abs(X+1.97)<.07)&(abs(Z-3.49)<.29),'346664')
 if k==3:
  fill((Z<1.38)&(abs(X+.58)<.56),'a07034')
  stripe(.835,.06,'d4bd7d')
  text(-.57,1.05,.029,'PORT','ede2be');text(.5,1.04,.046,'07','f6e1bb')
  fill((Z>1.30)&(Z<2.1),'47565a')
 if k==4:
  fill(field<-.33,'373e34');fill(field>.66,'766e51');fill(field>1.47,'262825')
  fill((abs(X+.58)<.34)&(abs(Z-1.033)<.123),'262921')
  text(-.58,1.018,.021,'SECTOR','dfd9b8')
  text(.48,1.02,.04,'09','ccc6a4')
  fill((abs(X-.92+.38*(Z-1))<.039)&(abs(Z-1.07)<.32),'c3a359')
 if k==5:
  fill((abs(X-.47)<.46)&(Z<1.38),'6d2a22')
  fill((abs(Z-3.49)<.46)&(X< -1.48),'6d2a22')
  fill(skull(X+.57,Z-1.037,.205),'d6c6a5')
  fill(skull(Z-3.49,-X-2.08,.41),'d6c6a5')
  for a in [.25,.41,.57]:fill((abs(X-a-.37*(Z-1))<.035)&(abs(Z-1.047)<.183),'dcc3a2')
 wear=[1,.085,.475,.99,.43,.84][k]
 if wear:
  fine=noise(186)
  dirt=np.clip((1.12-Z)*1.6+field*.185+fine*.12+grain*.085,0,1)*wear
  dirt+=np.clip(noise(48,6)*.12,0,.35)*wear
  if k in (0,3,5):
   pits=noise(520)
   mask=field+.67*fine+.44*pits+.26*grain+np.maximum(0,1.1-Z)*1.55
   fill(mask>2.05,'bfa782');fill(mask>2.25,'814227');fill(mask>2.57,'4b3023')
   for j in range(145):
    a=rng.integers(10,W-150);b=rng.integers(170,443);l=rng.integers(10,145)
    i=np.arange(l);row=b+(i*rng.uniform(-.26,.26)).astype(int)
    rgb[row,a+i]=color('362d26');rgb[row+1,a+i]=color('b09c7f')
  rgb+=((color('a48c6a')-rgb)*dirt[:,:,None])
  rgb+=((fine*6+grain*6+field*9)*wear)[:,:,None]
 rgb=np.clip(rgb/255,0,1)
 pixels=np.ones((H,W,4),'f')
 pixels[:,:,:3]=rgb
 im=bpy.data.images.new(names[k],width=W,height=H,alpha=False)
 im.pixels.foreach_set(pixels.ravel())
 im.update()
 im.filepath_raw=str(out/(names[k]+'.png'))
 im.file_format='PNG'
 im.save()
 im.pack()
 return im
s.frame_start=1;s.frame_end=len(names)
for k,name in enumerate(names):
 print('Creating',name,flush=True)
 im=generate(k)
 tex=nodes.new('ShaderNodeTexImage');tex.image=im;tex.location=(-2060,1150-330*k)
 link(src.outputs[0],tex.inputs[0])
 if k==0:prev=tex.outputs[0]
 else:
  mix=nodes.new('ShaderNodeMixRGB');mix.location=(-1860+220*k,700-180*k)
  link(prev,mix.inputs[1]);link(tex.outputs[0],mix.inputs[2])
  f=mix.inputs[0]
  for frame,val in [(k,0),(k+1,1)]:
   f.default_value=val;f.keyframe_insert('default_value',frame=frame)
  prev=mix.outputs[0]
 s.timeline_markers.new(name,frame=k+1)
 for slot,value in [('Roughness',[.78,.44,.57,.72,.56,.69][k]),('Metallic',.38 if k<2 else .09)]:
  bs.inputs[slot].default_value=value;bs.inputs[slot].keyframe_insert('default_value',frame=k+1)
link(prev,bs.inputs['Base Color'])
def visible(obj,frames):
 for i in range(1,7):
  obj.hide_render=obj.hide_viewport=i not in frames
  for prop in ['hide_render','hide_viewport']:obj.keyframe_insert(prop,frame=i)
for ob in list(s.objects):
 if ob.name in ('ArmoredSUV_Turret','M134_SUV'):visible(ob,[2,5,6])
bpy.ops.mesh.primitive_cube_add(location=(0,-.565,1.988))
cap=bpy.context.object
cap.name='Civilian roof skin'
cap.dimensions=(1.61,3.985,.062)
bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
cap.data.materials.append(mat)
cap.data.uv_layers.active.name='Coachwork'
for l in cap.data.loops:
 x,y,z=cap.matrix_world@cap.data.vertices[l.vertex_index].co
 cap.data.uv_layers.active.data[l.index].uv=((3-y)/6,(3.49+x)/5)
bevel=cap.modifiers.new('Rolled lip','BEVEL');bevel.width=.029;bevel.segments=4
visible(cap,[1,3,4])
rim=bpy.data.materials.new('Aluminium');rim.diffuse_color=(.55,.56,.53,1);rim.metallic=.55;rim.roughness=.38
for ob in list(s.objects):
 if not ob.name.startswith('ArmoredSUV_Wheel'):continue
 ob2=ob.copy();ob2.data=ob.data.copy();s.collection.objects.link(ob2)
 ob2.data.materials.append(rim)
 for face in ob2.data.polygons:
  u,v=ob2.data.uv_layers.active.data[face.loop_start].uv
  if int(4*u)+4*int(4*(1-v)) in (3,4):face.material_index=2
 visible(ob,[3,4,5,6]);visible(ob2,[1,2])
s.frame_set(1)
s.render.filepath='//Variant-'
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Ashfall-Arland.blend'))
for n in range(1,7):
 s.frame_set(n)
 s.render.filepath=str(out/(names[n-1]+' SUV.png'))
 bpy.ops.render.render(write_still=True)
