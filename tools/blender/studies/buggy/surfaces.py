from pathlib import Path
import numpy as np,struct,zlib
def png(path,rgba):
 def chunk(tag,data):
  return struct.pack('>I',len(data))+tag+data+struct.pack('>I',zlib.crc32(tag+data))
 h,w,_=rgba.shape
 raw=b''.join(b'\0'+row.tobytes() for row in rgba)
 path.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,6,0,0,0))+chunk(b'IDAT',zlib.compress(raw,5))+chunk(b'IEND',b''))
def build(dest):
 rng=np.random.default_rng(625)
 n=512
 y,x=np.mgrid[0:n,0:n]/n
 def cloud(size):
  a=rng.standard_normal((size+1,size+1))
  def expand(g):
   i=np.arange(n)*size/n;j=i.astype(int);t=(i-j)[:,None];t=t*t*(3-2*t)
   return g[j]*(1-t)+g[j+1]*t
  return expand(expand(a).T).T
 maps=[np.zeros((n*4,n*4,4),np.uint8) for _ in range(2)]
 for i,(hexcol,rough,metal) in enumerate([('434b39',122,43),('343636',150,74),('75352a',166,27),('a18146',156,30),('717265',160,36),('75402e',157,70),('896143',182,0),('55534b',100,201),('7b2424',160,0),('1e1e1d',191,0),('99988b',79,172),('c7781e',86,53),('1a1b19',110,16),('101a1c',73,0),('e7dbb2',50,75),('bdab79',168,0)]):
  f=rng.standard_normal(x.shape);a=cloud(6);q=cloud(26);b=cloud(90)
  variation=6*a+4*q+4*b+4*f
  h=f*.042+b*.065
  k=np.full_like(x,metal);ao=np.ones_like(x)
  rgb=np.array(list(bytes.fromhex(hexcol)))+variation[...,None]
  if i in (0,1,2,3,4,5,7):
   d=(a*.41+q*.43+b*.39+f*.23)+(.38 if i in (2,3,4,5) else -.19)
   d+=np.clip(np.sin(x*156+y*1.6)*.07,0,.2)
   rgb[d>1.3]=[144,111,75];rgb[d>1.44]=[108,57,32];rgb[d>1.72]=[60,39,29]
   k[d>1.3]=15;h[d>1.3]-=.37
   rgb+=variation[...,None]*.44
   for j in range(90):
    m=rng.integers(10,n-80);l=rng.integers(30,n-40);u=np.arange(rng.integers(5,70));row=l+(u*rng.uniform(-.35,.35)).astype(int)
    rgb[row,m+u]+=rng.uniform(-33,74)
  if i in (0,1,2,3,5,7,10):
   rust=cloud(12)*.54+cloud(48)*.31+cloud(150)*.18
   mask=np.clip((rust+.19*f-.76)*3,0,1)[...,None]
   rgb=rgb*(1-mask)+(np.array([98,54,30])+variation[...,None])*mask
   h-=mask[...,0]*.39
   rgb+=np.sin(343*x+q*.5)[...,None]*b[...,None]*4
  if i==6:
   w=y+.009*q+.025*a+.003*b
   v=12*np.sin(w*254)+9*np.sin(w*543)+5*np.sin(w*71)
   rgb+=v[...,None]+a[...,None]*10;h+=v*.018
  if i==8:
   h+=.085*np.sin(455*x)*np.sin(500*y)
   rgb+=np.maximum(0,(a+.27*q)-.75)[...,None]*[31,24,17]
  if i==9:
   rgb+=np.clip(1.75*b+.7*q+f*.23-.63,0,1)[...,None]*[21,15,8]
   h+=b*.055
  if i==12:
   v=np.cos(x*144)+np.cos(y*144)
   rgb[v<.25]=[6,8,9];h+=v*.19;ao[v<.25]=.48
  if i==13:
   u=x-.5;v=y-.5;r=np.hypot(u,v);t=((np.arctan2(-u,v)+6.283)%6.283-.68)/4.92
   mask=(t>=0)&(t<=1)
   rgb[:]=[15,20,19];h*=0
   rgb[mask&(r>.39)&(r<.42)&(t>.78)]=[211,76,37]
   rgb[mask&(r<.39)&(r>.33)&(abs((t*50+.5)%1-.5)<.084)]=[203,211,182]
   rgb[mask&(r<.39)&(r>.285)&(abs((t*10+.5)%1-.5)<.036)]=[250,235,195]
   for j in range(5):rgb[(abs(u-.038*(j-2))<.013)&(abs(v-.204)<.023)]=[173,170,135]
  if i==14:
   h=.17*np.sin(212*x)+.07*np.cos(182*y);rgb+=h[...,None]*134
  if i==15:
   # oxidized plate, worn steel near the lower edge and rain tracks
   rain=cloud(35)*.6+np.repeat(cloud(128)[0:1],n,axis=0)*.43
   patina=np.clip(.42*a+.41*q+.34*b+.18*f+rain*.33,0,1)
   rgb=np.array([112,63,42])+variation[...,None]*1.17
   rgb+=patina[...,None]*[47,19,3]
   raw=np.clip((.27-y)*4+.41*b+.44*q+.15*rain+.1*f,0,1)
   rgb=rgb*(1-raw[...,None])+raw[...,None]*(np.array([134,129,117])+variation[...,None])
   k=41+raw*158;h+=patina*.58;rough=181-raw*61
   for j in range(160):
    m=rng.integers(10,n-60);l=rng.integers(30,n-85);u=np.arange(rng.integers(5,79))
    rgb[l+u,m+(u*rng.uniform(-.24,.24)).astype(int)]+=rng.uniform(-26,65)
  dy,dx=np.gradient(h)
  region=np.s_[i//4*n:(i//4+1)*n,i%4*n:(i%4+1)*n]
  maps[0][region]=np.clip(np.dstack((rgb,rough+variation)),0,255)
  maps[1][region]=np.clip(np.dstack((128-dx*133,128-dy*133,k,ao*255)),0,255)
 for suffix,data in zip(['BCR','NMO'],maps):png(dest/('ASH_ScrapBuggyOrigins_Patina_'+suffix+'.png'),data)
if __name__=='__main__':build(Path(__file__).parent)
