import bpy as b,math,random,sys,pathlib,os,collections,json
from mathutils import Vector as V,Matrix
from math import sin,cos,pi,tau,atan2,ceil
P=pathlib.Path('Rebuilt').resolve()
W=pathlib.Path('Tiles').resolve()
X,Y,Z=[V(v) for v in [(1,0,0),(0,1,0),(0,0,1)]]
def rot(t):return Matrix.Rotation(t,3,'Z')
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
def wood():return random.choice(['Oak','Oak','Pale','Tar'])
def metal():return random.choice(['Zinc','Oxide','Blue','Coal','Moss','Scarlet'])
def rail(a,c,h=1.04,g='Railings'):
 a,c=V(a),V(c);d=c-a;n=ceil(d.length/1.65)
 for i in range(n+1):
  p=a+d*i/n;rod('Coal',p,p+Z*h,.034,g)
 for z in [.48*h,h]:rod('Oxide',a+Z*z,c+Z*z,.031,g)
def ladder(x,y,z,t,g='Access',w=.62):
 for sign in [-1,1]:rod('Coal',(x+sign*w/2,y,z),(x+sign*w/2,y,t+.66),.039,g)
 for i in range(round((t-z)/.31)):
  q=z+.21+.31*i;rod('Zinc',(x-w/2,y,q),(x+w/2,y,q),.027,g)
def deck(x,y,z,w,d,g='Deck',hole=False):
 if not rev and not hole:box('Oak',(x,y,z-.06),(w,d,.12),g);return
 n=ceil(d/.245)
 for i in range(n):
  yy=y-d/2+(i+.5)*d/n
  if hole and yy<y-d/2+1.06:
   for side in (-1,1):box(wood(),(x+side*(w+.98)/4,yy,z-.063),((w-.98)/2,d/n-.009,.126),g)
  else:box(wood(),(x,yy,z-.063),(w,d/n-.009,.126),g)
 for xx in [x-w*.46,x+w*.46,x-.55,x+.55]:box('Tar',(xx,y,z-.2),(.155,d,.175),g)
def panel(a,c,z,h,m,g='Cladding',rib=False):
 a=V((*a,z));c=V((*c,z));d=c-a;u=d.normalized();normal=u.cross(Z)
 beam(m,a+Z*h/2,c+Z*h/2,.078,h,g)
 if not rev:return
 n=ceil(d.length/(.155 if rib else 1.16))
 for i in range(n+1):
  p=a+d*(i/n)
  beam(m if rib else 'Coal',p,p+Z*h,.044 if rib else .072,.115,g) if False else box(m if rib else 'Coal',p+Z*h/2,(.042 if rib else .067,.115,h),g,rot(atan2(d.y,d.x)))
  if i%4==0 or not rib:
   for k in [.1,h-.1]:rod('Zinc',p+Z*k-normal*.072,p+Z*k+normal*.072,.021,g,6)
 for k in [.025,h-.025]:beam('Coal',a+Z*k,c+Z*k,.11,.053,g)
def roof(x,y,z,w,d,g='Roof',m='Zinc'):
 box(m,(x,y,z),(w,d,.105),g)
 if not rev:return
 for i in range(ceil(w/.19)):
  xx=x-w/2+.065+i*.19;box(m,(xx,y,z+.064),(.052,d,.043),g)
 for side in [-1,1]:
  box('Coal',(x,y+side*d*.5,z),(w+.11,.088,.16),g)
  box('Oxide',(x+side*w*.5,y,z),(.095,d,.16),g)
def masonry(a,c,z,h,g='Masonry',m='Block'):
 a=V((*a,z));c=V((*c,z));d=c-a;u=d.normalized()
 if not rev:beam(m,a+Z*h/2,c+Z*h/2,.28,h,g);return
 beam('Cast',a+Z*h/2,c+Z*h/2,.255,h,g)
 N=ceil(h/.396);w=d.length/ceil(d.length/.79)
 for j in range(N):
  start=0
  while start<d.length-.02:
   end=min(d.length,start+(w/2 if j%2 and start==0 else w))
   t=Z*((j+.5)*h/N)
   beam(m,a+u*(start+.006)+t,a+u*(end-.006)+t,.28+random.uniform(-.006,.007),h/N-.012,g)
   start=end
def gate(x,y,z,w,h,rows=3,m='Zinc'):
 for side in [-1,1]:
  g='Gate.L' if side<0 else 'Gate.R';pivots[g]=(x+side*w/2,y,z)
  xx=x+side*w*.25;ww=w*.5-.026
  box('Oxide',(xx,y,z+h/2),(ww,.139,h-.02),g)
  if not rev:continue
  ph=(h-.53)/rows
  for i in range(rows):
   zz=z+.085+ph*(i+.5)
   box(m,(xx,y-.08,zz),(ww-.16,.062,ph-.07),g)
   for sign in [-1,1]:
    a=(xx-ww/2+.09,y-.118,zz+sign*(ph/2-.055));c=(xx+ww/2-.09,y-.118,zz-sign*(ph/2-.055))
    beam(m,a,c,.033,.047,g)
    beam('Coal',(a[0],y+.09,a[2]),(c[0],y+.09,c[2]),.062,.07,g)
   box('Coal',(xx,y-.09,zz-ph/2),(ww,.092,.058),g)
  for sx in [-1,1]:
   px=xx+sx*(ww/2-.037);box('Oxide',(px,y-.095,z+h/2),(.1,.09,h),g)
   for k in range(10):rod('Zinc',(px,y-.157,z+.15+k*(h-.3)/9),(px,y-.128,z+.15+k*(h-.3)/9),.023,g,6)
  for k in [.18,.52,.86]:
   px=x+side*w/2;zz=z+h*k
   rod('Coal',(px,y-.149,zz-.145),(px,y-.149,zz+.145),.064,g)
   box('Coal',(px-side*.22,y-.145,zz),(.46,.065,.114),g)
  for j in range(1,9):box('Oxide',(xx-ww/2+j*ww/9,y-.081,z+h-.229),(.045,.047,.397),g)
  box('Coal',(x+side*.122,y-.204,z+1.27),(.082,.118,.324),g)
 if rev:
  xx=x+w/2+.35
  box('Ivory',(xx,y-.064,z+1.39),(.26,.16,.41),'Lock')
  box('Coal',(xx,y-.155,z+1.405),(.186,.032,.308),'Lock')
  for i in range(3):
   for j in range(4):box('Zinc',(xx+(i-1)*.051,y-.18,z+1.314+j*.046),(.032,.016,.027),'Lock')
  box('Moss',(xx,y-.178,z+1.507),(.137,.012,.043),'Lock')
def trap(x,y,z,t):
 p=V((x,y,z+.54));R=rot(t)
 for v in [(1,0,1),(-1,0,1),(0,1,0)]:
  u=R@V(v).normalized();a=p-u*.8;c=p+u*.8
  beam('Coal',a,c,.108,.124,'Roof salvage')
  for side in [-1,1]:
   n=u.cross(Z).normalized()*.055*side;beam('Oxide',a+n,c+n,.028,.185,'Roof salvage')
def garage(big):
 w,d,h,gw,gh=(7.85,11.8,5.94,5.86,5.14) if big else (5.95,7.77,3.54,4.24,2.79)
 x=w/2;y=d/2;m='Coal' if big else 'Scarlet';z=.24
 box('Cast',(0,0,.112),(w+.21,d+.22,.224),'Slab')
 box('Cast',(0,-y-.61,.107),(gw+.35,1.22,.13),'Threshold',Matrix.Rotation(.15,3,'X'))
 for side in [-1,1]:
  masonry((side*(x-.14),-y),(side*(x-.14),y),z,h)
  masonry((side*gw/2,-y+.14),(side*(x-.08),-y+.14),z,gh)
  for sy in [-1,1]:
   box(m,(side*(x-.135),sy*(y-.135),z+h/2),(.39,.39,h),'Piers')
   box('Cast',(side*(x-.135),sy*(y-.135),.28),(.46,.46,.56),'Piers')
  if rev:
   for i in range(1,5):
    yy=-y+d*i/5
    box('Cast',(side*(x-.28),yy,z+h/2),(.22,.23,h),'Piers')
   rod('Oxide',(side*(x+.075),y-.33,.22),(side*(x+.075),y-.33,h+.3),.067,'Rainwater')
   for k in range(4):box('Coal',(side*(x+.04),y-.33,.4+k*(h-.3)/4),(.205,.181,.045),'Rainwater')
 masonry((-x,y-.14),(x,y-.14),z,h)
 masonry((-x,-y+.14),(x,-y+.14),z+gh,h-gh)
 gate(0,-y+.055,z,gw,gh,3 if big else 2)
 box(m,(0,-y+.086,h+.116),(w+.064,.27,.325),'Lintel')
 roof(0,0,h+.31,w+.38,d+.42)
 if rev:
  for i in range(6):
   yy=-y+.38+(d-.76)*i/5
   box('Coal',(0,yy,h+.09),(w-.49,.122,.22),'Trusses')
   for side in [-1,1]:beam('Oxide',(side*(x-.38),yy,h-.72),(side*(x-1.28),yy,h+.068),.113,g='Trusses')
  for i in range(3 if big else 1):trap((i-1)*1.48 if big else 0,(-.84 if i%2 else .57),h+.386,i*.8+.38)
  for j in range(3):
   box('Oak',(0,y-.65,.48+j*.55),(w*.63,.58,.081),'Shelves')
  for px in [-w*.30,0,w*.30]:box('Tar',(px,y-.65,1.04),(.09,.54,1.83),'Shelves')
 return (0,0,h*.45),max(w*1.72,d*1.35)
def tower(name):
 generic=name=='Watchtower'
 i=0 if generic else int(name[-1])
 h=[4.08,5.25,5.6,6.1,4.35][i];w=[2.23,3.55,3.77,3.55,4.42][i];x=w/2
 if generic:
  for a in [-1,1]:
   for c in [-1,1]:
    p=V((a*(x-.19),c*(x-.19),0))
    rod('Tar',p,p+Z*(h+1.9),.145,'Log posts',12)
    if rev:
     for z in [.21,h-.4,h+.54]:rod('Coal',p+Z*z,p+Z*(z+.153),.154,'Straps')
   for k in range(3):
    beam(wood(),(a*(x-.17),-x,k*1.14+.53),(a*(x-.17),x,k*1.14+1.22),.115,.144,'Braces')
   beam('Oak',(-x,a*(x-.15),1.24),(x,a*(x-.15),2.13),.125,.175,'Braces')
  deck(0,0,h,w,w,hole=True);ladder(0,-x+.43,0,h)
  for j in range(7):
   z=h+.115+j*.226
   for a in [-1,1]:
    box(['Tar','Oak','Moss','Oak','Pale','Tar','Scarlet'][j],(a*x,0,z),(.11,w+.13,.211),'Boards')
    box(wood(),(0,a*x,z),(w,.104,.213),'Boards')
  for a in [-1,1]:
   panel((a*x,-x),(a*x,x),h+1.6,.6,'Blue','Shield')
   for c in [-1,1]:box('Tar',(a*x,c*x,h+1.59),(.105,.105,3.18),'Canopy')
  roof(0,0,h+3.19,w+.36,w+.32,m='Coal')
  box('Zinc',(0,-x-.097,h+.98),(1.85,.136,1.97),'Shield')
  if rev:
   for j in range(40):
    a=tau*j/40;p=V((.57*cos(a),-x-.261,h+1+.57*sin(a)))
    box('Coal',p,(.262,.232,.119),'Spare tyre',Matrix.Rotation(-a,3,'Y'))
   for y in [-x-.32,-x-.23]:rod('Tar',(0,y,h+1),(0,y-.06,h+1),.403,'Spare tyre',32)
   for sign in [-1,1]:beam('Oxide',(sign*.89,-x-.41,h+.15),(-sign*.89,-x-.41,h+1.88),.082,.098,'Shield')
   for j in range(12):
    xx=-.8+j*.143
    box('Zinc',(xx,-x-.182,h+.961),(.045,.054,1.885),'Shield')
  return (0,0,3.55),10.44
 legs=6 if i==3 else 4
 base=2.24 if i!=1 else 1.65
 pts=[]
 for j in range(legs):
  a=tau*j/legs+pi/4
  p=V((base*cos(a),base*sin(a),.16));q=V((x*.92*cos(a),x*.92*sin(a),h-.15))
  pts.append((p,q));box('Cast',p,(.67,.67,.32),'Footings')
  rod('Oxide',p,q,.094,'Legs')
  if rev:
   rod('Moss',p,p+(q-p)*.12,.135,'Legs')
   for k in [.29,.64,.92]:
    t=p+(q-p)*k;rod('Zinc',t,t+Z*.13,.118,'Legs')
 for j,(p,q) in enumerate(pts):
  u,v=pts[(j+1)%legs]
  if p.y<-.01 and u.y<-.01 and i!=1:continue
  for k in range(2):
   a=p.lerp(q,k/2);c=u.lerp(v,k/2);e=p.lerp(q,(k+1)/2);f=u.lerp(v,(k+1)/2)
   rod('Coal',a,f,.048,'Cross braces')
   if rev:rod('Coal',c,e,.04,'Cross braces');rod('Oxide',e,f,.056,'Cross braces')
 z=h
 if i==1:
  deck(0,0,h,w,w)
  length=5.1
  for sign in [-1,1]:
   beam('Coal',(sign*.55,-x-length,.06),(sign*.55,-x,h-.1),.146,.21,'Stair')
   if rev:
    for t in [0,.25,.5,.75,1]:
     p=V((sign*.55,-x-length+length*t,h*t))
     rod('Oxide',p,p+Z*.88,.037,'Stair')
    rod('Coal',(sign*.55,-x-length,.88),(sign*.55,-x,h+.88),.036,'Stair')
  for j in range(23):box(wood(),(0,-x-length+(j+.5)*length/23,(j+1)*h/23-.055),(1.23,.261,.11),'Stair')
  for sign in [-1,1]:
   panel((sign*x,-x),(sign*x,x),h,1.23,'Coal')
   panel((sign*.61,-x),(sign*x,-x),h,1.12,'Moss','Shields')
   box('Moss',(sign*1.19,-x-.27,h+1.42),(1.15,.095,.85),'Shields',Matrix.Rotation(.69,3,'X'))
  panel((-x,x),(x,x),h,1.35,'Oxide')
  return (0,-1.97,3.42),12.56
 deck(0,0,h,w,w,hole=True);ladder(0,-x+.46,.03,h)
 if i==3:
  for sign in [-1,1]:panel((sign*.56,-x+.07),(sign*.56,-x+.81),.42,h-.61,'Oxide','Climb screen')
  for j in range(5):panel((-.53,-x+.05),(.53,-x+.05),.68+j*.99,.88,'Oxide','Climb screen')
 if i==4:
  for sign in [-1,1]:
   for sy in [-1,1]:rod('Coal',(sign*x,sy*x,h-.27),(sign*x,sy*x,h+2.55),.091,'Upper frame')
   panel((sign*x,-x),(sign*x,x),h,1.6,'Zinc')
   panel((-.99* x,sign*x),(.99*x,sign*x),h,1.29,'Moss')
   panel((-x,sign*x),(x,sign*x),h+1.98,.52,'Zinc')
  ladder(0,-x+.46,h,h+2.56);h+=2.56
  deck(0,0,h,w,w,'Upper deck',True)
  for sy in [-1,1]:box('Tread',(sy*(w+.98)/4,0,h+.016),((w-.98)/2,w,.035),'Upper deck')
 for j in range(4):
  a=rot(j*pi/2);u=a@X;v=a@Y
  def pos(k):return (u*k-v*x)[:2]
  panel(pos(-x),pos(x),h,1.03,'Moss' if i!=3 else 'Oxide')
  if i!=4:
   panel(pos(-x),pos(-x+.45),h+1.03,.86,'Coal')
   panel(pos(x-.45),pos(x),h+1.03,.86,'Coal')
   panel(pos(-x),pos(x),h+1.89,.52,'Zinc')
   if rev:
    box('Oxide',-v*(x+.267)+Z*(h+1.67),(w-.91,.085,.73),'Shields',a@Matrix.Rotation(.92,3,'X'))
  if rev:
   for t in [-.54,.54]:box('Oxide',u*t-v*(x+.054)+Z*(h+.62),(.83,.038,.263),'Patches',a)
   rod('Coal',-x*u-v*x+Z*h,-x*u-v*x+Z*(h+(1.17 if i==4 else 2.45)),.072,'Posts')
 if i!=4:roof(0,0,h+2.48,w+.57,w+.57,m='Oxide' if i==3 else 'Zinc')
 else:
  box('Zinc',(0,-x-.5,h+1.51),(w,.125,1.52),'Window shield',Matrix.Rotation(.83,3,'X'))
  for side in [-1,1]:beam('Coal',(side*(x-.17),-x,h+.42),(side*(x-.17),-x-1.045,h+2.03),.078,g='Window shield')
 total=h+(2.61 if i!=4 else 2.19)
 return (0,0,total*.485),total*1.53

def room(x,y,z,w,d,h,g,skin='Zinc',brick=False):
 for j in range(4):
  R=rot(j*pi/2);u=R@X;v=R@Y
  hw=(w if j%2==0 else d)*.5;hd=(d if j%2==0 else w)*.5
  c=V((x,y,0))-v*hd
  a=c-u*hw;end=c+u*hw;size=min(hw*.62,1.31)
  def fill(start,stop,zz,hh):
   if brick:masonry(start[:2],stop[:2],zz,hh,g,'Cast')
   else:panel(start[:2],stop[:2],zz,hh,skin,g,rev and j%2==0)
  door=j==3
  if door:size=.595
  fill(a,c-u*size,z,h);fill(c+u*size,end,z,h)
  if not door:fill(c-u*size,c+u*size,z,1.05)
  fill(c-u*size,c+u*size,z+2.18,h-2.18)
  if rev:
   for side in [-1,1]:
    p=c+side*u*size
    box('Oak',p+Z*(z+1.12 if door else z+1.62),(.13,.33,2.24 if door else 1.22),g,R)
   for zz in ([2.2] if door else [1.035,2.2]):box('Tar',c+Z*(z+zz),(2*size+.25,.409,.117),g,R)
   if not door:
    for side in [-1,1]:
     mid=c+u*side*(size-.178)+v*.191
     for k in range(5):box('Scarlet' if k%2 else 'Oxide',mid+u*(k-2)*.076+Z*(z+1.6),(.082,.069,1.116),g,R)
     for k in range(6):box('Pale',mid+Z*(z+1.12+k*.193),(.386,.079,.023),g,R)
    for k in [-.36,0,.36]:box('Coal',c+u*size*k+Z*(z+1.6),(.045,.044,1.123),g,R)
   if not brick:box('Tar',a+Z*(z+h/2),(.18,.18,h+.1),g)
 if rev:
  box('Oak',(x+w/2-.59,y,z+.77),(.82,d*.63,.11),g)
  for dy in [-1,1]:box('Tar',(x+w/2-.59,y+dy*d*.27,z+.36),(.65,.12,.72),g)
def mansion():
 w=8.5;d=9.6;h=4.82;xx=2.;x=w/2;y=d/2;z=.28
 box('Cast',(xx,0,.14),(w+.27,d+.29,.28),'Plinth')
 for a in [-1,1]:
  masonry((xx+a*(x-.14),-y),(xx+a*(x-.14),y),z,h)
  masonry((xx+a*2.88,-y+.14),(xx+a*x,-y+.14),z,h)
  for side in [-1,1]:box('Cast',(xx+a*(x-.17),side*(y-.18),z+h/2),(.45,.44,h),'Frame')
 masonry((xx-x,y-.14),(xx+x,y-.14),z,h)
 masonry((xx-x,-y+.14),(xx+x,-y+.14),4.54,.56)
 gate(xx,-y+.07,z,5.76,4.26,3,'Blue')
 box('Cast',(xx,-y-.825,.142),(5.92,1.71,.155),'Ramp',Matrix.Rotation(.15,3,'X'))
 box('Coal',(xx,0,5.175),(w+.36,d+.37,.19),'Deck slab')
 deck(-4.84,0,5.27,5.24,8.9,'West deck',True)
 for a in [-1,1]:
  for j in [-1,0,1]:
   p=V((-4.88+a*2.22,4.09*j,0))
   box('Cast',p+Z*.16,(.68,.64,.32),'Stilts');rod('Oxide',p,p+Z*5.15,.134,'Stilts')
   if rev:
    for side in [-a]:beam('Tar',p+Z*3.59,p+X*side*1.12+Z*5.07,.146,g='Stilts')
  panel((-7.45,a*4.43),(-2.26,a*4.43),5.24,1.25,'Oxide','Parapet',True)
 for j in [-1,1]:panel((-7.45,j*4.44),(-7.45,j*1.2),5.24,1.24,'Blue','Parapet')
 ladder(-4.84,-3.96,0,5.27)
 room(2,.52,5.27,7.36,7.57,3.3,'Upper house',brick=True)
 deck(2,.52,8.77,7.98,8.12,'Terrace')
 for a in [-1,1]:
  panel((-1.94,.52+a*4.02),(5.95,.52+a*4.02),8.78,1.02,'Oxide','Roof screen',True)
  for side in [-1,1]:
   box('Tar',(2+a*3.76,.52+side*3.84,10),(.182,.182,2.55),'Canopy')
   if rev:beam('Oak',(2+a*3.75,.52+side*3.84,10.36),(2+a*2.87,.52+side*3.84,11.21),.132,g='Canopy')
  rail((2+a*3.91,-3.49,8.79),(2+a*3.91,4.55,8.79))
 roof(2,.52,11.32,8.32,8.64,'Canopy','Tar')
 if rev:
  for k in range(6):box('Oak',(2,-3.22+1.46*k,11.18),(8.2,.119,.205),'Canopy')
  box('Brick',(4.84,3.14,10.54),(.61,.67,4.08),'Chimney')
  for j in range(11):box('Cast',(4.84,3.14,9.33+j*.309),(.635,.698,.039),'Chimney')
  box('Coal',(4.84,3.14,12.61),(.78,.79,.142),'Chimney')
  ladder(-2.26,3.59,5.27,8.78)
  rail((-2.18,-4.75,5.27),(6.16,-4.75,5.27))
  rail((6.16,-4.75,5.27),(6.16,4.7,5.27))
  rail((6.16,4.7,5.27),(-2.18,4.7,5.27))
 # offset lookout
 for j in range(3):
  z=5.28+j*1.79
  for a in [-1,1]:
   panel((-7.42,a*.94),(-5.46,a*.94),z,1.79,['Moss','Ivory','Oxide'][j],'Lookout shaft')
   if j or a<0:panel((-6.44+a*.97,-.94),(-6.44+a*.97,.94),z,1.79,['Blue','Cast','Oxide'][j],'Lookout shaft')
 deck(-6.44,0,10.69,3.44,3.35,'Lookout deck',True)
 ladder(-6.44,-.7,5.27,10.69)
 room(-6.44,0,10.69,3.19,3.21,2.61,'Lookout','Blue')
 roof(-6.44,0,13.43,3.74,3.76,'Lookout roof','Coal')
 return (-.8,0,6.12),22.85
def nest():
 # steel lattice and enclosed ladder spine
 for i in range(4):
  a=rot(i*pi/2);p=a@V((-1.57,-1.57,0));q=a@V((1.57,-1.57,0))
  box('Cast',p+Z*.22,(.89,.89,.44),'Pylon feet')
  beam('Coal',p,p*.47+Z*20,.214,g='Lattice')
  for k in range(10):
   u=p*(1-.053*k)+Z*(k*2);v=q*(1-.053*k)+Z*(k*2)
   c=p*(1-.053*(k+1))+Z*(2*k+2);e=q*(1-.053*(k+1))+Z*(2*k+2)
   beam('Oxide',u,v,.106,g='Lattice')
   beam('Coal',u,e,.088,g='Lattice')
   if rev:beam('Coal',v,c,.088,g='Lattice')
 for k in range(11):
  z=k*1.8
  for j in range(4):
   if j==3 and k in [0,3,6,8]:continue
   R=rot(j*pi/2);p=V((3.11,0,0));u=R@X;v=R@Y
   panel((p-u*.752-v*.75)[:2],(p+u*.752-v*.75)[:2],z,1.79,['Moss','Oxide','Tar','Blue','Coal'][k%5],'Service shaft')
 ladder(3.13,-.39,.025,19.94)
 for k,(z,w,d) in enumerate([(5.55,7.24,5.82),(11.16,8.52,6.56),(15.37,10.43,7.59)]):
  g='Level '+str(k+1);x=w/2;y=d/2
  for side in [-1,1]:
   box('Coal',(0,side*(y-.28),z-.285),(w,.21,.36),g)
   box('Tar',(side*(x-.34),0,z-.285),(.2,d,.36),g)
   for sy in [-1,1]:
    beam('Oxide',(side,sy,z-2.1),(side*(x-.44),sy*(y-.28),z-.22),.183,g=g)
    if rev:box('Tar',(side*x,sy*y,z+.65),(.146,.146,1.42),g)
   panel((-x,side*y),(x,side*y),z,1.03,['Blue','Oxide','Coal'][k],g)
   rail((side*x,-y,z),(side*x,y,z),g=g)
  # split around lattice core and ladder
  for side in [-1,1]:
   deck(0,side*(y+1.4)/2,z,w,y-1.4,g)
   if side<0:deck(-(x+1.34)/2,0,z,x-1.34,2.8,g)
   else:
    deck(1.84,0,z,1,2.8,g)
    if x>3.9:deck((x+3.89)/2,0,z,x-3.89,2.8,g)
  for sign in (-1,1):
   box('Tread',(0,sign*1.12,z-.04),(2.68,.56,.08),g)
  room(-1.32,.21,z,w*.55,d-.96,2.67,g,['Zinc','Oxide','Blue'][k])
  roof(-1.32,.21,z+2.77,w*.55+.33,d-.66,g,'Tar')
  if rev:
   for side in [-1,1]:
    beam('Coal',(side*x,-y,z+1.42),(side*x,-y,z+2.96),.09,g=g)
    rod('Ivory',(side*x,-y,z+2.83),(side*x,-y,z+3.03),.124,g)
 # flared octagonal landing apron
 for j in range(8):
  a=tau*j/8;R=rot(a);u=R@X;v=R@Y
  p=V((0,0,19.98));width=2*6.92*math.tan(pi/8)
  a0=p+v*6.92-u*width/2;a1=a0+u*width
  beam('Coal',(0,0,19.6),a0-Z*.16,.295,.418,'Apron')
  beam('Oxide',a0-Z*.25,a1-Z*.25,.26,.465,'Apron')
  beam('Coal',v*1.31+Z*16.8,a0-Z*.33,.235,g='Cantilevers')
  if rev:beam('Oxide',v*1.57+Z*17.82,a1-Z*.33,.169,g='Cantilevers')
  p0=a0-Z*.1;p1=a1-Z*.1
  if j==6:
   # tile this wedge around a physical ladder opening
   for xa,xb in [(0,2.52),(2.52,3.75),(3.75,6.92)]:
    lo=xa*math.tan(pi/8);hi=xb*math.tan(pi/8)
    for sign in (-1,1):
     inset=.96 if xa==2.52 else 0
     vs=[V((xa,sign*inset,19.98)),V((xb,sign*inset,19.98)),V((xb,sign*hi,19.98)),V((xa,sign*lo,19.98))]
     if sign<0:vs.reverse()
     if xa==0:vs=vs[:-1] if sign>0 else vs[1:]
     put('Tread',vs,[tuple(range(len(vs)))],'Apron')
   for side in (-1,1):
    box('Coal',(3.135,side*.96,19.95),(1.32,.08,.19),'Hatch')
    box('Coal',(3.135+side*.615,0,19.95),(.08,1.94,.19),'Hatch')
   if rev:
    box('Moss',(3.93,0,20.56),(1.23,1.88,.078),'Hatch cover',Matrix.Rotation(-1.27,3,'Y'))
    pivots['Hatch cover']=(3.75,0,19.98)
  else:put('Tread',[p,p+v*6.92+u*width/2,p+v*6.92-u*width/2,p-Z*.1,p1,p0],[(0,1,2),(5,4,3),(1,4,5,2)],'Apron')
  # splayed sections alternate with raised canopy petals
  g='Hangar leaf %02d'%(j+1);pivots[g]=tuple((a0+a1)*.5)
  top=v*(9.91 if j%2==0 else 6.14)+Z*(21.83 if j%2==0 else 24.36)
  half=width*(.36 if j%2==0 else .44)
  for side in [-1,1]:beam('Coal',a0 if side<0 else a1,top+side*half*u,.17,g=g)
  n=8 if rev else 1
  for k in range(n):
   bottom=(a0+a1)*.5;d=top-bottom;f=(k+.5)/n
   c=bottom.lerp(top,f);ww=width*(1-f)+2*half*f
   box((['Blue','Coal','Oxide','Zinc','Moss','Tar','Scarlet','Coal'][k] if j%2 else 'Zinc'),c,(ww,.113,d.length/n-.018),g,R@Matrix.Rotation(-atan2(d.dot(v),d.z),3,'X'))
  beam('Oxide',top-u*half,top+u*half,.186,g=g)
  if rev:
   for side in [-1,1]:
    c=a0.lerp(a1,.5+side*.28)
    rod('Coal',c-.42*u,c+.42*u,.156,g)
   beam('Ivory',a0*.85+Z*3.018,a1*.85+Z*3.018,.146,.016,'Apron marks')
 return (0,0,12.61),34.8
def landmark(name):return mansion() if name=='Mansion' else nest()
