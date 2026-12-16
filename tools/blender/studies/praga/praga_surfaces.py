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
 for i,(hexcol,rough,metal) in enumerate([('515545',122,43),('293133',150,74),('933f2a',166,27),('b48c49',156,30),('395365',160,36),('854331',157,70),('896143',182,0),('676763',100,201),('523a29',160,0),('20201f',191,0),('c7c4a8',79,172),('c7781e',86,53),('1a1b19',110,16),('101a1c',73,0),('e7dbb2',50,75),('bdab79',168,0)]):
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
  if i==6:
   w=y+.009*q+.025*a+.003*b
   v=12*np.sin(w*254)+9*np.sin(w*543)+5*np.sin(w*71)
   rgb+=v[...,None]+a[...,None]*10;h+=v*.018
  if i==8:h+=.065*np.sin(455*x)*np.sin(500*y)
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
   rgb[:]=[55,59,48]
   for j,code in enumerate(['111101101101111']):
    for t,bit in enumerate(code):
     if bit=='1':
      mask=(abs(x-(.145+.133*(t%3)+j*.445))<.067)&(abs(y-(.18+.16*(t//3)))<.081)
      rgb[mask&((f+q)<2.36)]=[212,199,155]
   seven=((abs(y-.185)<.071)&(abs(x-.719)<.185))|((y>.18)&(y<.901)&(abs(x-.86+.38*(y-.18))<.065))
   rgb[seven&((f+q)<2.36)]=[212,199,155]
   rgb+=variation[...,None]
  dy,dx=np.gradient(h)
  region=np.s_[i//4*n:(i//4+1)*n,i%4*n:(i%4+1)*n]
  maps[0][region]=np.clip(np.dstack((rgb,rough+variation)),0,255)
  maps[1][region]=np.clip(np.dstack((128-dx*133,128-dy*133,k,ao*255)),0,255)
 for suffix,data in zip(['BCR','NMO'],maps):png(dest/('ASH_PragaCopter_Refit_'+suffix+'.png'),data)
if __name__=='__main__':build(Path(__file__).parent)
