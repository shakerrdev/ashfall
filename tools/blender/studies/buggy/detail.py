import buggy_origins_geometry as g
from mesh_kit import temp_object,bevel,bake
from mathutils import Vector as V,Matrix
from math import sin,cos,tau,radians
X,Y,Z=(1,0,0),(0,1,0),(0,0,1)
E,T,A,F='Engine','Tire','Alloy','FrameGrey'
def rot(a,k='X'):return Matrix.Rotation(a,3,k)
def soft(b,c,size,m,r=.008,R=None):
 o=temp_object('press',lambda t:t.box(c,size,m,rot=R))
 bevel(o,r,2,35);b.absorb(bake(o),m)
def wheel(b,d):
 O=(0,0,0)
 b.lathe(O,X,[(.165,.046),(.177,.018),(.208,.006),(.265,.011),(.293,.024),(.305,.046),(.307,.174),(.293,.196),(.265,.209),(.208,.214),(.177,.202),(.165,.174)],T,40,True,False,False)
 for i in range(30):
  for j in range(3):
   R=rot(tau*(i+.22*(j%2))/30)
   b.box(R@V((.042+j*.068,0,.305 if j==1 else .301)),(.069,.048,.03),T,rot=R@rot((-.23 if j==1 else .23)*(-1)**i,'Z'))
 for r in [.206,.256]:
  b.lathe(O,X,[(r-.004,.013),(r,.005),(r+.004,.013)],T,40,True,False,False)
 b.lathe(O,X,[(.053,.019),(.082,.023),(.112,.049),(.14,.07),(.153,.067),(.16,.027),(.168,.014),(.181,.014),(.185,.021),(.176,.03),(.172,.19),(.18,.2),(.157,.2),(.142,.15),(.07,.132)],A,40)
 b.lathe(O,X,[(.034,-.012),(.045,-.004),(.049,.021),(.061,.026)],E,20)
 for i in range(8):
  a=tau*i/8
  R=rot(a)
  b.disc(R@V((.016,0,.066)),X,.011,.029,E,6)
  b.disc(R@V((0,0,.066)),X,.008,.006,A,6)
  b.disc(R@V((.052,0,.126)),R@V((.84,0,-.55)),.019,.009,E,12)
def cabin(b):
 R=rot(radians(12))
 for s in [-1,1]:
  x=s*.35
  def back(a,z):return V((x,-.82,.895))+R@V((a,.054,z))
  for j in range(7):
   soft(b,back(0,-.258+.078*j),(.313,.036,.076),'Seat',.016,R)
  for j in range(5):soft(b,(x,-.679+.069*j,.53),(.315,.067,.034),'Seat',.015)
  for a in [-.154,.154]:
   b.tube(back(a,-.313),back(a,.255),.005,'Barrel',6)
  soft(b,(s*.091,-.63,.526),(.048,.059,.119),T)
  b.box((s*.091,-.627,.587),(.033,.035,.01),'Red')
  for j in range(4):b.box((x-.12+j*.077,-.215,.359),(.014,.29,.015),E)
 for j,x in enumerate([-.47,-.35,-.23]):
  b.lathe((x,-.08,.82),Y,[(.043,.005),(.044,-.011),(.037,-.014),(.036,-.007)],A,24,True,False,False)
  b.disc((x,-.089,.82),Y,.036,.003,'Gauge',24)
  a=j*1.6-.42
  b.tube((x,-.092,.82),(x+.028*cos(a),-.092,.82+.028*sin(a)),.0025,'Ochre',5)
  b.disc((x,-.093,.82),Y,.005,.004,A,8)
 soft(b,(.064,-.054,.76),(.215,.054,.106),E)
 for i in range(4):
  x=.001+.042*i
  b.disc((x,-.084,.76),Y,.012,.009,A,6)
  b.tube((x,-.085,.76),(x,-.11,.75+.021*(i%2)),.005,T,7)
 b.bent([(.206,-.04,.91),(.206,-.16,.91),(.493,-.16,.91),(.493,-.04,.91)],.014,F,.04)
 b.tube((.233,-.16,.91),(.466,-.16,.91),.02,T)
def cargo(b):
 for y in [-1.235,-.635]:
  b.box((-.3,y,1.936),(.547,.046,.013),T)
  for x in [-.573,-.027]:
   b.box((x,y,1.748),(.012,.046,.386),T)
   b.box((x,y,1.835),(.021,.062,.054),A)
   b.box((x,y,1.837),(.026,.041,.026),E)
  b.box((-.30,y,1.553),(.56,.045,.012),T)
 b.bent([(-.562,-1.035,1.787),(-.604,-1.035,1.787),(-.604,-.835,1.787),(-.562,-.835,1.787)],.009,E,.02)
 for s in [-1,1]:
  b.box((-.3,-.935+s*.404,1.714),(.47,.016,.047),'Crate')
  b.tube((.18,-.925+s*.156,1.967),(.418,-.925-s*.156,1.967),.009,'Canister',7)
  b.bent([(.3+s*.035,-1.013,1.97),(.3+s*.035,-1.013,2.025),(.3+s*.035,-.837,2.025),(.3+s*.035,-.837,1.97)],.011,E,.025)
  x=.56*s
  b.lathe((x,-.415,1.617),Y,[(.1,-.078),(.106,-.035),(.103,.006),(.096,.015),(.088,.012),(.088,-.005)],A,32,True,False,False)
  for j in [-1,0,1]:
   h=.089-.012*abs(j)
   b.tube((x+.044*j,-.396,1.617-h),(x+.044*j,-.396,1.617+h),.004,E,6)
  b.box((x,-.512,1.514),(.087,.132,.029),E)
  soft(b,(s*.45,-1.884,.49),(.154,.067,.094),E)
  soft(b,(s*.45,-1.921,.49),(.112,.023,.064),'Red')
  b.box((s*.49,-1.934,.49),(.028,.005,.054),'Amber')
  b.tube((s*.45,-1.881,.492),(s*.45,-1.881,.55),.022,F)
 for j in range(28):
  a=tau*j/28
  for axis,c,r in [('Y',(0,-1.775,.7025),.33),('Z',(.3,-.905,1.687),.3)]:
   R=rot(a,axis)
   b.box(V(c)+R@V((r,0,0)),(.021,.175,.048) if axis=='Y' else (.021,.045,.165),T,rot=R@rot(.16*(-1)**j))
 b.lathe((0,-1.89,.7025),Y,[(.06,-.022),(.082,-.02),(.135,.035),(.15,-.005),(.17,-.009),(.174,.012),(.158,.12)],A,28)
 for i in range(6):b.disc((.111*cos(tau*i/6),-1.89,.7025+.111*sin(tau*i/6)),Y,.019,.02,E,10)
 for z in [.54,1.078]:b.lathe((0,-1.27,z),Z,[(.282,0),(.284,.035)],E,24,True,False,False)
def body(b,d):
 # Offset the two seat-side uprights outside the bolsters.
 tube=b.tube
 def upright(a,h,r,*args,**kw):
  if r==.026 and abs(a[1]+.47)<.001:
   sign=1 if a[0]>0 else -1
   b.bent([a,(sign*.63,-.47,.36),(sign*.63,-.45,1.26),h],r,F,.055,10)
  else:tube(a,h,r,*args,**kw)
 b.tube=upright
 g.body(b,d)
 b.tube=tube
 soft(b,(0,-.013,.766),(1.01,.045,.335),E)
 b.tube((-.5,-.034,.92),(.5,-.034,.92),.016,F)
 for s in [-1,1]:
  b.bent([(s*.5,-1.49,.36),(s*.42,-1.28,.717),(s*.58,-1.55,.935)],.024,F,.038)
  b.tube((s*.53,-1.2,.33),(s*.53,-1.28,.32),.025,E)
  b.tube((s*.53,1.26,.33),(s*.53,1.18,.32),.025,E)
  b.tube((s*.42,-1.28,.716),(s*.5,-1.037,.36),.022,F)
  b.tube((s*.63,-.456,.8),(s*.63,-.452,1.122),.034,T)
  for j in range(3):
   y=.39+.136*j
   b.tube((s*.236,y,.731),(s*.236,y+.069,.731),.012,A)
  for y in [-1.374,-.574]:
   b.box((s*.505,y,1.546),(.097,.058,.066),E)
  for z in [.5025,.9025]:
   b.tube((s*.36,-1.87,z),(s*.36,-1.87,.55 if z<.6 else 1),.012,E)
 for v in b.bm.verts:
  if v.co.y<-1.93 and any(b.slots[f.material_index]=='SeatDark' for f in v.link_faces):v.co.y+=.104
  if v.co.y<-1.93 and abs(v.co.x)<.17 and .536<v.co.z<.869 and any(b.slots[f.material_index]=='Canister' for f in v.link_faces):v.co.y+=.21
 for y in [-1.064,-.786]:
  b.box((.3,y,1.979),(.36,.028,.011),T)
  for side in [-1,1]:
   b.strip([(.3+side*.176,y,1.978),(.3+side*.283,y,1.784),(.3+side*.286,y,1.555)],.033,.008,T,(0,0,1))
 cabin(b);cargo(b)
 b.box((0,1.168,.536),(.536,.02,.297),'Mesh')
 for s in [-1,1]:
  for y in [1.18,-1.28]:
   b.tube((0,y,.32),(s*.738,y,.32),.041,E)
   b.disc((s*.621,y,.32),X,.105,.122,E,16)
   for k in [-1,1]:
    b.tube((s*.43,y+k*.222,.375),(s*.59,y,.292),.019,F,8)
   def shock(t):return V((s*(.53-.11*t),y+.08,.329+.384*t))
   b.tube(shock(0),shock(1),.019,A)
   b.tube(shock(.08),shock(.56),.031,E)
   for t in [.14,.89]:b.tube(shock(t),shock(t+.036),.048,E)
   b.sweep([shock(.17+.73*j/60)+V((.04*cos(tau*j/10),.04*sin(tau*j/10),0)) for j in range(61)],.007,'Ochre',6)
   b.tube(shock(1),(s*.42,y,.716),.032,F)
  for i in range(4):
   y=.39+.136*i
   b.bent([(s*.083,.52+i*.016,.747),(s*.27,y,.779),(s*.343,y,.653),(s*.24,y,.584)],.009,T,.034,6)
   b.disc((s*.338,y,.652),Z,.016,.026,A,6)
  b.lathe((s*.46,-.57,.28),Y,[(.033,.036),(.037,-.05),(.03,-.05),(.028,0)],E,16)
def hood(b,d):
 line=[(-.04,.97,.59),(.76,.876,.452),(1.51,.74,.451)]
 for (y,z,w),(h,k,u) in zip(line,line[1:]):
  pts=[(-w,y,z),(w,y,z),(u,h,k),(-u,h,k)]
  b.hexa(pts+[(x,a,c+.014) for x,a,c in pts],F)
  for s in [-1,1]:
   b.tube((s*w,y,z),(s*u,h,k),.013,E)
   pts=[(s*w,y,z),(s*u,h,k),(s*u,h,.42),(s*w,y,.42)]
   b.hexa(pts+[(x+s*.011,a,c) for x,a,c in pts],'Frame')
   for j in range(4):
    t=(j+.45)/4
    b.disc((s*((1-t)*w+t*u-.034),y+t*(h-y),z+t*(k-z)+.015),Z,.012,.008,A,6)
 for s in [-1,1]:
  for j in range(6):
   y=.848+j*.094
   b.box((s*.466,y,.59),(.009,.051,.172),E,-12)
   b.box((s*.473,y-.019,.594),(.016,.017,.176),F,-12)
 R=rot(-.18)
 soft(b,(.194,1.135,.829),(.338,.314,.012),'Frame',.005,R)
 for x in [.053,.333]:
  for y in [-.129,.129]:b.disc((x,1.135+y,.837-.18*y),Z,.011,.008,A,6)
 for side in [-1,1]:
  for j in range(3):
   y=.073+.263*j
   w=.602-(y+.04)*.1725
   b.box((side*w,y,.643),(.019,.032,.462),F)
   for z in [.466,.819]:b.disc((side*(w+.012),y,z),X,.013,.012,A,6)
  for j in range(2):
   z=.491+j*.295
   b.tube((side*.606,-.038,z),(side*.468,.757,z),.009,E)
 b.box((0,1.456,.559),(.811,.018,.337),'Mesh')
def blade(b,d):
 g.plow_dozer(b,d)
 b.box((0,1.96,.104),(1.605,.026,.067),A,26)
 for i in range(13):
  x=(i-6)*.124
  b.disc((x,1.979,.107),Y,.017,.018,E,6)
  b.disc((x,1.997,.631),Y,.012,.04,A,6)
 b.tube((-.807,2,.669),(.807,2,.669),.017,E)
 for x in [-.8,-.52,.52,.8]:
  b.sweep([(x,1.98+.45*(cos(radians(42))-cos(a))+.02*sin(2*a)-.017,.37+.30*sin(a)/sin(radians(42))) for a in map(radians,range(-42,43,7))],.023,F,7)
