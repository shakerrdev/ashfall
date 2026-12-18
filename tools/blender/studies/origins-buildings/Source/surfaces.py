import numpy as np
from PIL import Image,ImageFilter
from pathlib import Path
out=Path('Tiles')
rng=np.random.default_rng(882)
n=1024
def noise(w,h=0):
 a=rng.normal(125,29,(h or w,w)).clip(0,255).astype('uint8')
 a=np.tile(a,(3,3))
 return (np.asarray(Image.fromarray(a).resize((3*n,3*n),3).crop((n,n,2*n,2*n)),dtype='f')-125)/29
def write(name,a):
 Image.fromarray(a.clip(0,255).astype('uint8')).save(out/(name+'.png'),compress_level=2)
fine=noise(n);grit=noise(332);mid=noise(83);sm=noise(23);big=noise(6);streak=noise(175,4)
f=big*.8+sm*.68+mid*.52+grit*.31+fine*.21+streak*.32
r=np.array([103,54,30])+np.expand_dims(mid*16+grit*14+fine*10+sm*9,2)
for k,c,threshold in [('Oxide',[107,54,35],.15),('Zinc',[108,117,118],1.22),('Moss',[92,104,59],.7),('Blue',[47,82,91],.89),('Scarlet',[140,54,35],.94),('Coal',[52,51,46],1.22),('Ivory',[177,169,143],1.04)]:
 mask=np.clip((f-threshold)*5+.5,0,1)[:,:,None]
 a=np.array(c)+(fine*6+mid*5+sm*7+big*6+streak*9+grit*6)[:,:,None]
 write(k,a*(1-mask)+r*mask)
for k,c in [('Block',[167,151,124]),('Cast',[119,114,101]),('Brick',[134,73,51])]:
 a=big*8+sm*7+mid*8+fine*10+grit*10+streak*3-28*(fine>1.55)-16*(grit>1.6)
 write(k,np.array(c)+a[:,:,None])
grain=noise(7,180)*12+noise(24,511)*12+noise(4,44)*10+mid*4+big*7+fine*6
y,x=np.indices((n,n));warp=(y+noise(11,7)*2+np.sin(x/105)*3).astype(int)%n
grain=grain[warp,x]
for k,c in [('Oak',[108,79,51]),('Pale',[151,124,86]),('Tar',[75,61,48])]:
 write(k,np.array(c)+grain[:,:,None])
write('Tread',np.array([76,77,73])+(grain*.3+np.where(((x+y)%24<4)|((x-y)%24<4),30,0))[:,:,None])
