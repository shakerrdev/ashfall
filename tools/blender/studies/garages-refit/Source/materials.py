import numpy as np
from PIL import Image
from pathlib import Path
out=Path('Tiles');out.mkdir(exist_ok=True)
rng=np.random.default_rng(1284);n=1024
def noise(w,h=0):
 a=np.tile(np.clip(rng.normal(125,29,(h or w,w)),0,255).astype('uint8'),(3,3))
 return (np.asarray(Image.fromarray(a).resize((3*n,3*n),3).crop((n,n,2*n,2*n)),dtype='f')-125)/29
def write(name,a):
 Image.fromarray(a.clip(0,255).astype('uint8')).save(out/(name+'.png'),compress_level=2)
def rgb(a):return a[:,:,None]
fine=noise(n);grit=noise(335);mid=noise(80);sm=noise(21);big=noise(6);streak=noise(116,5)
f=big*.6+sm*.46+mid*.48+grit*.32+fine*.15+streak*.32
for k,c,threshold in [('Red',[113,53,43],.84),('Iron',[68,64,76],.53),('Face',[129,136,133],2.08),('Edge',[86,89,82],1.38),('Green',[46,83,70],.94),('Seam',[51,48,42],1.38),('Roof',[75,81,79],1.28),('Rust',[109,91,67],.13),('Chalk',[193,186,164],1.38)]:
 s=f if k!='Rust' else f+noise(43,3)*.74
 mask=rgb(np.clip((s-threshold)*4+.5,0,1))
 strength=.45 if k=='Face' else 1
 a=np.array(c)+rgb(fine*6+mid*5+sm*7+big*6+streak*9+grit*6)*strength
 r=np.array([85,48,32] if k!='Green' else [114,133,122])+rgb(mid*16+grit*14+fine*10+sm*9)
 write(k,a*(1-mask)+r*mask)
for k,c in [('Lime',[177,162,136]),('Stone',[159,145,121]),('Dust',[184,171,149]),('Sill',[102,103,91]),('Mortar',[99,92,76])]:
 a=big*7+sm*9+mid*8+fine*10+grit*11+streak*4-37*(fine>1.55)-16*(grit>1.6)
 write(k,np.array(c)+rgb(a))
grain=noise(9,220)*14+noise(23,512)*10+noise(5,44)*11+mid*5+big*10+fine*8
for k,c in [('Wood',[132,116,94]),('Ash',[158,142,117]),('Bark',[101,88,73])]:write(k,np.array(c)+rgb(grain))
a=sm*9+mid*14+fine*15+grit*13+big*8+noise(46,8)*9
write('Gravel',np.array([115,104,86])+rgb(a))

face=np.array(Image.open(out/'Face.png'),dtype='f')
write('Frost',face+13)
write('Shadow',face-14)
write('Earth',np.array([83,78,59])+rgb(fine*12+grit*13+mid*7+sm*6+big*5))
