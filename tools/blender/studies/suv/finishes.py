import bpy,sys,math,os
from pathlib import Path
import numpy as np
from mathutils import Vector
os.environ['OPENBLAS_NUM_THREADS']='1'
out=Path('outputs/Finishes').resolve()
s=bpy.context.scene
s.render.threads_mode='FIXED'
s.render.threads=3
s.render.resolution_x=1200
s.render.resolution_y=720
s.cycles.samples=6
s.cycles.use_denoising=True
s.camera.location=(-8.6,6.65,2.77)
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
names=['01 Oxblood','02 Glacier','03 Forest Service','04 Ashfall Recovery','05 Birch','06 Badlands','07 Salt Road','08 Last Light']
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
 rgb[:]=color(['611925','b3c4c9','244d3e','e88525','afbec3','b59769','486e78','82382c'][k])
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
 if k==0:
  stripe(1.316,.012,'c6a674');stripe(1.29,.005,'af8850')
 if k==1:
  fill((Z<.92)|(Z>1.82)&(Z<2.2),'25394d');stripe(.93,.014,'dde7df')
 if k==2:
  stripe(1.025,.198,'e5d7a4');stripe(.889,.021,'dab770')
  text(-.63,1.01,.021,'FOREST','193427')
  text(.54,1.01,.022,'17','193427')
  for h in (.99,1.04,1.09):fill((abs(X+.18)<.075-(Z-h)*.68)&(Z>h)&(Z<h+.103),'193427')
 if k==3:
  stripe(1.01,.29,'252b2e')
  fill(((X+.68*Z)%.255<.12)&(abs(Z-1.01)<.144)&(abs(X)>.97),'e5a436')
  text(-.55,1.01,.028,'ASHFALL','f7e8cb');text(.46,1.01,.04,'04','f7e8cb')
  stripe(.829,.022,'ffe3a6')
 if k in (4,5):
  pal=['e5e8df','687d8c','303d47'] if k==4 else ['d6bf90','7f5a40','443b33']
  if k==4:
   field=field[(np.arange(H)//27*27)[:,None],np.arange(W)//30*30]
  fill(field<-.43,pal[0]);fill(field>.48,pal[1]);fill((field>1.38)|(noise(17)<-1.72),pal[2])
 if k==6:
  fill((Z>1.28)&(Z<2.23),'d9d3ba');stripe(1.23,.035,'e4d7ae');stripe(1.178,.013,'c7b282')
  text(-.55,1.02,.049,'28','dfd6b9')
 if k==7:
  fill((Z<1.38)&(abs(X-.49)<.43),'565e55')
  stripe(.937,.115,'cec1a1');stripe(.852,.021,'e9cab0')
  text(-.553,1.094,.027,'R 09','ead6ba')
 wear=[0,0,.24,.49,.08,.37,.87,1][k]
 if wear:
  fine=noise(186)
  dirt=np.clip((1.12-Z)*1.6+field*.185+fine*.12+grain*.085,0,1)*wear
  dirt+=np.clip(noise(48,6)*.12,0,.35)*wear
  if k>=6:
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
 for slot,value in [('Roughness',[.23,.28,.44,.49,.55,.61,.69,.78][k]),('Metallic',.38 if k<2 else .09)]:
  bs.inputs[slot].default_value=value;bs.inputs[slot].keyframe_insert('default_value',frame=k+1)
link(prev,bs.inputs['Base Color'])
s.frame_set(1)
s.render.filepath='//Variant-'
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Ashfall-Finishes.blend'))
for n in [3,8,1,2,4,5,6,7]:
 s.frame_set(n)
 s.render.filepath=str(out/(names[n-1]+' SUV.png'))
 bpy.ops.render.render(write_still=True)
