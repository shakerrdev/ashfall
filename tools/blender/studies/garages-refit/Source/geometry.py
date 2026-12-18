import bpy as b,math,random,sys,pathlib,os,collections,json
from mathutils import Vector as V,Matrix
from math import sin,cos,pi,tau,atan2,ceil
P=pathlib.Path('Rebuilt').resolve()
W=pathlib.Path('Tiles').resolve()
X,Y,Z=[V(v) for v in [(1,0,0),(0,1,0),(0,0,1)]]
def rot(t):return Matrix.Rotation(t,3,'Z')
rev=True
def init():
 global groups,pivots,mats,s,part,random
 b.ops.wm.read_factory_settings(use_empty=True);s=b.context.scene;b.context.preferences.filepaths.save_version=0
 groups={};pivots={};mats={};part='Structure';random.seed(95)
def put(m,vs,fs,g=None):
 if not rev:
  m='Clay'
 g=g or part
 vv,ff,mm=groups.setdefault(g,([],[],[]));k=len(vv)
 vv.extend(vs);ff.extend([tuple(i+k for i in f) for f in fs]);mm.extend([m]*len(fs))
def box(m,p,d,g=None,R=None):
 a,c,h=d
 v=[V((x*a/2,y*c/2,z*h/2)) for x,y,z in [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]]
 put(m,[V(p)+(R@q if R else q) for q in v],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],g)
def rod(m,a,c,r,g=None,n=10):
 a,c=V(a),V(c);w=(c-a).normalized();u=w.orthogonal().normalized();v=w.cross(u)
 vs=[p+r*(cos(i*tau/n)*u+sin(i*tau/n)*v) for p in (a,c) for i in range(n)]
 put(m,vs,[tuple(reversed(range(n))),tuple(range(n,n*2))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],g)
def beam(m,a,c,w,h=None,g=None):
 a,c=V(a),V(c);d=c-a
 box(m,(a+c)/2,(d.length,w,h or w),g,d.to_track_quat('X','Z').to_matrix())
rand=random.uniform
pick=random.choice
def garage(big):
 global w,d,h,gw,gh,x,y,split,trim
 w,d,h,gw,gh=(8.85,13.4,6.42,6.48,5.46) if big else (6.14,7.88,4.07,4.38,3.23)
 x=w/2;y=d/2;split=-.483 if big else 0;trim='Iron' if big else 'Red'
 def wall(a,c,z,t,g,vent=False):
  p=V((*a,z));u=V((*c,z))-p;length=u.length;u.normalize()
  nr=round((t-z)/.286);dh=(t-z)/nr;size=length/round(length/.59)
  for j in range(nr):
   lo=0;zz=z+(j+.5)*dh
   while lo<length-.01:
    hi=min(length,lo+(size*.5 if j%2 and lo==0 else size))
    mid=(hi+lo)/2
    gap=min(abs(mid-length*k) for k in [.27,.72])
    if not (vent and ((j==nr-1 and gap<.78) or (j==nr-2 and gap<.28))):
     beam(pick(['Lime','Lime','Lime','Stone','Dust']),p+u*(lo+.004)+Z*(zz-z),p+u*(hi-.004)+Z*(zz-z),.302+rand(-.006,.006),dh-.009,g)
     beam('Mortar',p+u*lo+Z*(zz-z),p+u*hi+Z*(zz-z),.279,dh,g)
    lo=hi
 def girder(a,c,g):
  a,c=V(a),V(c)
  beam(trim,a,c,.115,.267,g)
  for k in [-.144,.144]:beam(trim,a+Z*k,c+Z*k,.332,.033,g)
  beam(trim,a+(c-a).normalized()*.01,c-(c-a).normalized()*.01,.306,.282,g)
 # foundation and mottled rough floor
 box('Sill',(0,0,.026),(w+.054,d+.046,.067),'Floor')
 box('Gravel',(0,0,.061),(w-.4,d-.46,.035),'Floor')
 for j in range(int(w*d*2.7)):
  px=rand(-x+.35,x-.35);py=rand(-y+.36,y-.36)
  if abs(px)<x-.84 and abs(py)<y-.82 and random.random()<.54:continue
  r=rand(.029,.181)
  rod(pick(['Stone','Sill','Mortar','Gravel']),(px,py,.062),(px,py,rand(.081,.091)),r,'Floor chips',random.randint(4,8))
 for sign in [-1,1]:
  a=sign*(x-.151)
  box('Sill',(a,0,.193),(.349,d,.386),'Plinth')
  wall((a,-y+.299),(a,y-.299),.385,h-.32,'Side walls',True)
  for k in [-1,1]:
   yy=k*(y-.145)
   box(trim,(a,yy,h*.5),(.347,.344,h),'Columns')
   box('Sill',(a,yy,.174),(.43,.426,.348),'Plinth')
   for j in range(1,8):
    zz=.14+j*(h-.33)/8
    for v in [-.093,.093]:rod('Edge',(a+v,yy+k*.17,zz),(a+v,yy+k*.188,zz),.017,'Rivets',6)
  girder((a,-y,h-.16),(a,y,h-.16),'Eaves')
  girder((-x,sign*(y-.15),h-.16),(x,sign*(y-.15),h-.16),'Eaves')
  start=sign*gw/2;end=sign*(x-.294)
  wall((start,-y+.15),(end,-y+.15),.335,h-.32,'Portal')
  box('Sill',((start+end)/2,-y+.15,.167),(abs(end-start),.349,.335),'Plinth')
  box('Seam',(start+sign*.026,-y+.128,gh/2),(.052,.302,gh),'Portal')
 wall((-x+.294,y-.15),(x-.294,y-.15),.385,h-.32,'Rear wall')
 box('Sill',(0,y-.15,.192),(w,.351,.384),'Plinth')
 wall((-gw/2,-y+.15),(gw/2,-y+.15),gh,h-.32,'Portal')
 box('Sill',(0,-y+.015,.047),(gw,.63,.091),'Threshold')
 box('Edge',(0,-y+.035,gh), (gw+.08,.327,.055),'Portal')
 # framed pressed leaves with individually peaked sheet faces on both sides
 for sign in [-1,1]:
  g='Gate.L' if sign==-1 else 'Gate.R'
  hinge=sign*gw/2;yy=-y+.068
  pivots[g]=(hinge,-y-.086,.101)
  a,c=sorted([hinge-sign*.045,split+sign*.021])
  ww=c-a;xx=(a+c)*.5;h0=.105;h1=gh-.042
  box('Rust',(xx,yy,(h0+h1)/2),(ww,.105,h1-h0),g)
  outer=.055;inner=.158 if big else .176
  l=a+(outer if sign<0 else inner);r=c-(inner if sign<0 else outer)
  top=h1-(.515 if big else .448);step=(top-h0-.052)/3
  for sgn in [-1,1]:
   for i in range(3):
    low=h0+.052+step*i;high=low+step
    py=yy+sgn*.064
    vs=[V((u,py,v)) for u,v in [(l,low),(r,low),(r,high),(l,high)]]+[V(((r+l)/2,py+sgn*(.118 if big else .096),(high+low)/2))]
    for j,key in enumerate(['Shadow','Face','Frost','Face']):put(key,[vs[j],vs[(j+1)%4],vs[4]],[(0,1,2) if sgn==-1 else (1,0,2)],g)
    box('Edge',((l+r)/2,py,low),(r-l+.033,.037,.036),g)
   box('Edge',((l+r)/2,py,top),(r-l+.033,.037,.046),g)
   for u in [l,r]:box('Edge',(u,py,(top+h0)/2),(.031,.035,top-h0),g)
   for u in [a+.019,c-.019]:
    box('Edge',(u,py,(h1+h0)*.5),(.041,.032,h1-h0),g)
    for i in range(9):rod('Seam',(u,py,h0+.122+i*(h1-h0-.245)/8),(u,py+sgn*.026,h0+.122+i*(h1-h0-.245)/8),.014,g,8)
   for j in range(1,6):box('Rust',(a+j*ww/6,yy+sgn*.055,(h1+top)/2),(.021,.017,h1-top),g)
  for q in [.125,.49,.87]:
   zz=gh*q
   rod('Seam',(hinge,-y-.086,zz-.134),(hinge,-y-.086,zz+.134),.041,g)
   for dz in [-.092,.092]:rod('Rust',(hinge,-y-.086,zz+dz-.018),(hinge,-y-.086,zz+dz+.018),.048,g)
   box('Edge',(hinge-sign*.077,-y-.039,zz),(.147,.104,.109),g)
  box('Seam',(split+sign*.084,yy-.098,gh*.515),(.091,.078,.31),g)
  box('Rust',(split+sign*.083,yy-.151,gh*.515),(.132,.034,.094),g)
  box('Seam',(split+sign*.135,yy-.107,gh*.319),(.222,.043,.039),g)
  rod('Edge',(split+sign*.108,yy+.08,gh*.49),(split+sign*.108,yy+.08,gh*.49+.36),.022,g)
 # code panel set in right jamb
 xx=gw/2+(x-gw/2-.29)*.5
 for m,dy,z,wd,ht,dep in [('Chalk',.03,1.51,.224,.337,.099),('Edge',.089,1.515,.164,.25,.034),('Seam',.11,1.592,.124,.053,.019)]:
  box(m,(xx,-y-dy,z),(wd,dep,ht),'Keypad')
 for a in range(3):
  for j in range(4):box('Chalk',(xx+(a-1)*.042,-y-.116,1.427+j*.036),(.031,.019,.027),'Keypad')
 # corrugated roof with parallel metal folds, sheet seams and dark underside
 n=round(d/.245);pitch=(d+.157)/n
 for i in range(n):
  py=-y-.0785+i*pitch
  for f1,z1,f2,z2 in [(0,.028,.17,.082),(.17,.082,.39,.082),(.39,.082,.57,.028),(.57,.028,1,.028)]:
   dy=(f2-f1)*pitch;dz=z2-z1
   box('Roof',(0,py+(f1+f2)*pitch*.5,h+(z1+z2)*.5),(w+.175,math.hypot(dy,dz)+.003,.028),'Roof skin',Matrix.Rotation(atan2(dz,dy),3,'X'))
 for k in range(1,4):
  px=-x+k*w/4;box('Edge',(px,0,h+.096),(.044,d+.16,.029),'Roof skin')
  for j in range(1,n,4):rod('Seam',(px,-y+j*pitch,h+.1),(px,-y+j*pitch,h+.128),.022,'Roof skin',6)
 for j in range(1,4 if big else 3):
  yy=-y+d*j/(4 if big else 3)
  for dz in [-.042,-.198]:box(trim,(0,yy,h+dz),(w-.58,.169,.026),'Roof joists')
  box(trim,(0,yy,h-.122),(w-.58,.035,.157),'Roof joists')
 # double steel locker in left rear
 xx=-x+1.179;yy=y-.74;g='Locker'
 box('Green',(xx,yy,.993),(1.267,.677,1.807),g)
 for z in [.132,1.909]:box('Edge',(xx,yy,z),(1.316,.711,.069),g)
 for s in [-1,1]:
  px=xx+s*.312
  box('Seam',(px,yy-.349,1.021),(.62,.042,1.68),g)
  box('Green',(px,yy-.371,1.02),(.598,.041,1.652),g)
  for a in [-1,1]:
   box('Edge',(px+a*.262,yy-.399,1.023),(.024,.022,1.594),g)
   for z in [.618,1.415]:
    if a<0:box('Green',(px,yy-.405,z),(.493,.034,.73),g)
    box('Edge',(px,yy-.413,z+a*.366),(.526,.024,.021),g)
  for z in [.33,1.026,1.73]:rod('Rust',(px+s*.298,yy-.394,z-.054),(px+s*.298,yy-.394,z+.054),.017,g)
  for j in range(5):box('Seam',(px,yy-.426,1.605+j*.029),(.271,.016,.012),g)
  box('Edge',(px-s*.192,yy-.44,1.04),(.05,.053,.181),g)
  for j in range(35):
   z=rand(.236,1.787);u=px+pick([-.229,.229])+rand(-.029,.029)
   box(pick(['Sill','Edge','Chalk']),(u,yy-.425,z),(rand(.003,.018),.008,rand(.009,.083)),g)
 def cross(px,py,pz,angle,g,scale):
  center=V((px,py,pz+.624*scale))
  for v in [(1,0,1),(-1,0,1),(.1,1,.17)]:
   u=rot(angle)@V(v).normalized();a=center-u*.924*scale;c=center+u*.924*scale
   beam('Edge',a,c,.035,.141,g)
   for side in [-1,1]:
    r=u.cross(Z).normalized().cross(u)*side*.068;beam('Edge',a+r,c+r,.142,.024,g)
  for k in [-1,1]:rod('Rust',center+X*k*.103,center+X*k*.158,.057,g,6)
 for a in [-1,1]:cross(a*w*.231,d*.17,h+.097,.08+a*.26,'Roof crosses',1.14)
 if big:cross(.16,-d*.247,h+.097,-.43,'Roof crosses',1.14)
 # isolated removable enclosure
 fx=x+2.25;back=y+2.13;front=-y-4.33
 def fence(a,c,g):
  a=V((*a,0));c=V((*c,0));v=c-a;u=v.normalized();normal=u.cross(Z);R=rot(atan2(u.y,u.x));n=ceil(v.length/2.5)
  for i in range(n+1):
   p=a.lerp(c,i/n);ht=rand(.96,1.23)
   beam('Bark',p,p+Z*ht+u*rand(-.07,.07),.102,.098,g)
   if i==n:continue
   end=a.lerp(c,(i+1)/n)
   for z in [.295,.79]:beam('Wood',p+Z*z,end+Z*(z+rand(-.044,.045)),.069,.107,g)
   for j in range(12):
    if (j>5 and i%2==0) or (j<6 and i%2==1) or random.random()<.14:continue
    ht=rand(.878,1.067);q=p.lerp(end,(j+.51)/12)+normal*.081
    box(pick(['Wood','Ash','Bark']),q+Z*(ht/2+.033),(.176,.052,ht),g,R@Matrix.Rotation(rand(-.066,.066),3,'Y'))
    for z in [.29,.79]:rod('Seam',q+Z*z,q+Z*z+normal*.114,.013,g,6)
 for a in [-1,1]:
  fence((a*fx,front),(a*fx,back),'Yard fence')
  fence((a*gw*.54,front),(a*fx,front),'Yard fence')
  for k in range(4):cross(a*(fx+.711),front+.29+(back-front-.84)*k/3,0,rand(-.83,.8),'Yard crosses',1)
  cross(a*(gw*.54+.78),front-.55,0,.588,'Yard crosses',1)
  cross(a*fx*.62,back+.711,0,1.47,'Yard crosses',1)
 fence((-fx,back),(fx,back),'Yard fence')
 fence((-gw*.54,front),(gw*.54,front),'Yard removable')
