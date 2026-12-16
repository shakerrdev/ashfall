import bpy,bmesh,math
from math import cos,sin,pi,tau
from mathutils import Vector as V,Matrix
from mesh_kit import temp_object,bevel,bake
X,Y,Z=(1,0,0),(0,1,0),(0,0,1)
def rounded(b,c,size,mat,r=.016):
 ob=temp_object('formed',lambda t:t.box(c,size,mat))
 bevel(ob,r,3,35)
 b.absorb(bake(ob),mat)
def bolt(b,p,axis,r=.014):
 b.disc(p,axis,r,.012,'Alloy',6)
def pane(b,center,u,v,w,h,r,glass=True):
 cx=V(center);u=V(u);v=V(v)
 points=[cx+u*(sx*(w*.5-r)+r*cos(a))+v*(sy*(h*.5-r)+r*sin(a)) for sx,sy,j in [(1,1,0),(-1,1,1),(-1,-1,2),(1,-1,3)] for a in [j*pi/2+i*pi/10 for i in range(6)]]
 if glass:
  face=[b.bm.verts.new(q) for q in points]
  b.face(face,'Glass',False)
 b.sweep(points+[points[0]],.018,'Rubber',8,False)
def truck(b,d):
 # Pressed steel hood and inset grille
 nose=temp_object('bonnet',lambda c:c.prism([(.882,.779),(1.471,.779),(1.551,.829),(1.551,1.221),(1.476,1.292),(.9,1.408)],-.574,.574,'Cab'))
 bevel(nose,.057,5,26)
 b.absorb(bake(nose),'Cab')
 rounded(b,(0,1.555,1.023),(1.014,.042,.381),'CabDark',.02)
 b.box((0,1.579,1.021),(.972,.012,.346),'Mesh')
 for i in range(10):
  x=(i-4.5)*.097
  rounded(b,(x,1.596,1.022),(.028,.033,.345),'Cab',.012)
 for z in (.842,1.201):
  rounded(b,(0,1.596,z),(1.01,.043,.032),'Cab',.013)
 rounded(b,(0,1.589,.8),(1.22,.095,.07),'Truss',.014)
 for x in (-.497,.497):
  bolt(b,(x,1.638,.799),Y,.014)
  b.box((x,1.533,.786),(.07,.12,.038),'Steel')
 b.disc((0,1.091,1.378),Z,.068,.035,'Steel',18)
 b.tube((0,1.03,1.376),(0,1.136,1.45),.026,'Steel',10)
 b.lathe((0,1.147,1.492),Y,[(.022,-.097),(.072,-.054),(.086,-.021),(.084,.04)],'CabDark',28)
 b.disc((0,1.192,1.492),Y,.087,.015,'Steel',28)
 b.lathe((0,1.201,1.492),Y,[(.075,0),(.066,.01),(.043,.019),(.002,.021)],'Lens',32)
 slope=V((0,-.26,.73)).normalized()
 for s in (-1,1):
  b.tube((s*.555,.96,1.367),(s*.555,1.481,1.264),.01,'CabDark',8)
  for z in (1.01,1.092):
   rounded(b,(s*.575,1.243,z),(.021,.34,.044),'CabDark',.01)
   b.box((s*.589,1.243,z+.018),(.015,.343,.014),'Cab')
  for y in (1.054,1.427):
   b.box((s*.584,y,1.197),(.021,.043,.097),'Steel')
   bolt(b,(s*.599,y,1.173),X,.01)
  pane(b,(s*.456,.863,1.795),(s,0,0),slope,.863,.608,.082)
  pane(b,(s*.953,.205,1.842),Y,Z,.916,.596,.096,False)
  b.box((s*.953,.202,1.528),(.044,.976,.035),'CabDark')
  b.tube((s*.966,.45,1.56),(s*.966,.45,2.126),.012,'Steel',8)
  b.bent([(s*.957,-.34,2.13),(s*.957,-.34,.781),(s*.957,.788,.781),(s*.957,.788,1.52),(s*.957,.688,2.093)],.008,'Rubber',.059,6)
  b.box((s*.958,.21,1.411),(.021,1.12,.025),'CabDark')
  rounded(b,(s*.964,-.158,1.316),(.033,.205,.065),'CabDark',.012)
  b.bent([(s*.98,-.23,1.321),(s*1.013,-.23,1.321),(s*1.013,-.083,1.321),(s*.98,-.083,1.321)],.012,'Alloy',.01,8)
  for z in (.928,1.298):
   b.box((s*.96,.785,z),(.031,.126,.059),'Steel')
   b.tube((s*.981,.781,z-.047),(s*.981,.781,z+.047),.017,'CabDark',10)
   for y in (.743,.823):bolt(b,(s*.979,y,z),X,.009)
  base=V((s*.456,1.005,1.447))
  b.disc(base,Y,.031,.034,'Steel',12)
  b.tube(base,base+slope*.248+V((-.18,.018,0)),.008,'Steel',8)
  b.tube(base+slope*.093+V((-.179,.016,0)),base+slope*.472+V((-.179,.016,0)),.011,'Rubber',8)
  for z in (.831,1.417):
   for j in range(5):bolt(b,(s*.959,-.29+j*.244,z),X,.008)
 pane(b,(0,-.503,1.88),X,Z,1.15,.591,.06)
def fittings(b,d):
 for s in (-1,1):
  for q in range(2):
   x=s*.45+(q-.5)*.314
   b.bent([(x,.22,1.19),(x,.105,1.262),(x,-.045,1.712),(x,-.098,1.827),(x,-.215,1.801)],.022,'CabDark',.04,6)
   b.box((x,.065,1.425),(.056,.026,.067),'Alloy',tilt_x=16)
  for j in range(4):
   b.box((s*.45,.038-.025*j,1.365+.125*j),(.264,.021,.009),'CabDark',tilt_x=10)
  b.box((s*.45,.792,.837),(.23,.05,.083),'Rubber',tilt_x=-15)
  b.tube((s*.45,.798,.746),(s*.45,.798,.842),.021,'Steel')
  b.box((s*.888,.153,1.084),(.049,.824,.174),'Interior')
  b.box((s*.849,.16,1.143),(.059,.428,.059),'Seat')
  b.disc((s*.855,.448,1.27),X,.042,.104,'Steel',14)
  b.tube((s*.804,.448,1.27),(s*.804,.357,1.31),.012,'Alloy',6)
  b.box((s*.084,.232,1.127),(.045,.353,.054),'Steel')
  b.tube((s*.084,.225,1.142),(s*.084,.331,1.285),.014,'Alloy')
  b.ball((s*.084,.331,1.285),.032,'Truss' if s>0 else 'Rubber')
 b.box((0,.234,.918),(.241,.624,.413),'Console')
 b.box((0,.235,1.121),(.217,.558,.034),'Rubber')
 b.box((0,.777,1.465),(.795,.275,.04),'Rubber')
 for s in (-1,1):
  for j in range(3):
   x=s*(.246+j*.039)
   b.disc((x,.573,1.221),Y,.014,.018,'Alloy',10)
   b.tube((x,.572,1.221),(x,.54,1.24),.005,'Steel',6)
   b.disc((x,.537,1.242),Y,.009,.012,'Amber' if j==0 else 'Truss',8)
 normal=V((0,-.28,.08)).normalized()
 up=V((0,.08,.28)).normalized()
 for i,(x,z) in enumerate([(-.24,.19),(-.08,.19),(.08,.19),(.24,.19),(-.16,.07),(0,.07),(.16,.07)]):
  c=V((x,.57,1.18))+up*z+normal*.018
  r=.051 if i<4 else .037
  b.disc(c,normal,r+.004,.01,'Alloy',24)
  b.disc(c+normal*.008,normal,r,.009,'Gauge',32,'Rubber')
  a=(.7,1.12,-.9,.18,-1.4,.74,-.08)[i]
  c+=normal*.014
  b.tube(c,c+(up*cos(a)+V(X)*sin(a))*r*.74,.0019,'Amber',6)
  b.disc(c,normal,.006,.005,'Steel',10)
def hub_detail(b,h):
 b.disc(h+V((0,0,.098)),Z,.121,.037,'Alloy',24)
 for j in range(3):
  a=j*tau/3-pi/20
  for r in (.153,.297,.357):
   vec=V((cos(a),sin(a),0))
   b.disc(h+vec*r,vec,.056,.036,'Alloy',12)
  for sign in (-1,1):
   b.tube(h+vec*.14+V((0,0,.045*sign)),h+vec*.415+V((0,0,.016*sign)),.012,'Steel',8)
  bolt(b,h+vec*.077+V((0,0,.122)),Z,.018)

 for s in (-1,1):
  b.tube(h+V((.075*s,0,.088)),h+V((.075*s,0,.256)),.016,'Steel',10)
 b.lathe(h,Z,[(.115,.246),(.175,.255),(.19,.278),(.19,.322),(.167,.345),(.084,.361),(.001,.366)],'CabDark',32)
 b.disc(h+V((0,0,.273)),Z,.191,.009,'Rubber',32)
