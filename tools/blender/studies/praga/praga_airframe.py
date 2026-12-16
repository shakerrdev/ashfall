from praga_finish import *

def structure(b,d):
 # Open truss with alternating diagonals
 for s in (-1,1):
  b.box((s*.677,-1.216,.667),(.142,.103,.069),'Steel')
  b.box((s*.72,-2.636,.662),(.124,.116,.061),'Steel')
  foot=(s*.698,-.31,2.14)
  b.box(foot,(.165,.178,.043),'Steel')
  for start,dy in [(foot,.073),((s*.639,-1.216,2.15),-.073)]:
   b.tube(start,(s*.075,-.75+dy,2.727),.027,'Truss',10)
  b.tube((s*.639,-1.216,2.15),(s*.744,-2.636,.642),.022,'Cab',8)
  b.tube((s*.639,-1.216,2.15),(s*.698,-.31,2.14),.022,'Truss',8)
  b.tube((s*.639,-1.216,2.15),(s*.639,-1.216,.64),.024,'Truss',8)
  b.tube((s*.639,-1.216,2.15),(s*.41,-1.216,2.095),.027,'Truss',8)
  b.tube((s*.639,-1.216,1.34),(0,-1.216,1.42),.023,'Truss',8)
  for y in (-2.66,-1.755,-.85,.055,.96):
   for off in (-.22,.22):
    b.box((s*1.314,y+off,.441),(.027,.071,.045),'Steel')
    bolt(b,(s*1.332,y+off,.441),X,.011)
 b.box((0,-.75,2.73),(.25,.25,.055),'Steel')
 b.lathe((0,-.75,2.745),Z,[(.113,0),(.106,.06),(.081,.095),(.064,.366),(.089,.4),(.089,.443)],'CabDark',24)
 for j in range(4):
  a=j*pi/2
  b.tube((.099*cos(a),-.75+.099*sin(a),2.74),(.111*cos(a+.17),-.75+.111*sin(a+.17),3.18),.011,'Steel',8)
 for z in (2.788,3.073,3.125):
  b.disc((0,-.75,z),Z,.098,.019,'Steel',20)
 b.tube((0,-.75,2.73),(0,-.75,2.1),.033,'Steel',10)
 b.tube((-.639,-1.216,2.15),(.639,-1.216,2.15),.023,'Truss',8)
 def pt(s,j):
  t=j/8
  return V((s*(.41-.353*t),-1.216-3.68*t,2.095-.285*t if s else 1.42+.278*t))
 for s in (-1,0,1):
  b.tube(pt(s,0),pt(s,8),.025 if s else .021,'Truss',8)
  if not s:continue
  for j in range(0,8,2):
   for k in (j,j+2):b.tube(pt(s,k),pt(0,j+1),.016,'Truss',7)
   b.tube(pt(s,j),pt(-s,j+2),.011,'Steel',6)
   b.disc(pt(s,j),X,.042,.032,'Truss',10)
   bolt(b,pt(s,j)+V((s*.023,0,0)),X,.012)
  for j in (0,2,4,6,8):
   if s>0:b.tube(pt(s,j),pt(-s,j),.016,'Truss',8)
 b.tube(pt(0,0),(0,-1.216,2.15),.021,'Steel',8)
 b.tube((0,-1.216,2.079),(0,-4.95,1.774),.017,'Steel',10)
 # Rounded vertical tail sheet
 outline=[]
 for y,z,start in [(-5,2.135,0),(-5.06,2.135,90),(-5.06,1.392,180),(-5,1.392,270)]:
  for i in range(6):
   a=math.radians(start+i*18)
   outline.append((y+.119*cos(a),z+.119*sin(a)))
 ob=temp_object('tail_sheet',lambda t:t.prism(outline,-.016,.016,'BarrelC'))
 bevel(ob,.009,2,35);b.absorb(bake(ob),'BarrelC')
 for j in range(7):
  for y in (-4.906,-5.151):b.disc((0,y,1.43+j*.11),X,.008,.039,'Steel',8)
 b.tube((0,-4.887,1.71),(0,-5,1.75),.058,'Steel',12)
 b.disc((-.064,-5,1.75),X,.087,.211,'CabDark',16)
 b.bent([(0,-4.69,1.723),(0,-4.942,1.166),(0,-5.19,1.114)],.011,'Steel',.05,8)

def salvage(b):
 # Short plank floor, corrugated divider and paired outward-facing cushions
 for j in range(8):
  x=(j-3.5)*.177
  b.box((x,-.864,.709),(.171,.733,.045),'Wood')
  for y in (-.574,-1.145):bolt(b,(x,y,.734),Z,.009)
 b.box((0,-.855,2.12),(1.54,.8,.034),'Steel')
 b.box((0,-1.211,1.431),(1.414,.027,1.387),'Alloy')
 for j in range(25):
  x=(j-12)*.056
  b.disc((x,-1.229,1.426),Z,.018,1.356,'Alloy',8)
 for z in (.754,2.113):
  b.box((0,-1.253,z),(1.453,.047,.05),'Truss')
 for s in (-1,1):
  x=s*.698
  b.box((x,-1.233,1.429),(.047,.063,1.406),'Truss')
  for j in range(6):bolt(b,(x,-1.269,.798+j*.252),Y,.012)
  rounded(b,(s*.46,-.859,1.003),(.533,.563,.146),'CabDark',.055)
  rounded(b,(s*.191,-.859,1.32),(.109,.568,.697),'Rubber',.042)
  for j in range(4):
   rounded(b,(s*.471,-1.056+.132*j,1.073),(.454,.127,.032),'Rubber',.014)
   b.box((s*.25,-.854,1.158+j*.137),(.012,.471,.009),'CabDark')
  for y in (-1.077,-.642):
   b.bent([(s*.64,y,.742),(s*.64,y,.93),(s*.171,y,.93),(s*.171,y,1.63)],.019,'Steel',.04,8)
  b.tube((s*.731,-.555,2.126),(s*.731,-1.24,2.126),.019,'Truss')
  b.bent([(s*.7,-.654,2.123),(s*.7,-.654,2.027),(s*.7,-.93,2.027),(s*.7,-.93,2.123)],.014,'Steel',.025,8)
 # Exposed transverse drum with rolled edges, ribbed cradle and end fittings
 c=V((0,-2.145,1.038))
 b.lathe(c,Y,[(.263,-.413),(.306,-.39),(.312,-.34),(.31,.36),(.29,.397),(.264,.41)],'Tank',32)
 for m in (-1,1):
  b.disc(c+V((0,m*.412,0)),Y,.255,.014,'Tank',32)
  b.disc(c+V((.129,m*.431,.096)),Y,.049,.036,'CabDark',12)
  bolt(b,c+V((.129,m*.453,.096)),Y,.026)
  for yy in (-.377,-.182):
   b.disc(c+V((0,m*yy,0)),Y,.318,.023,'Steel',32)
  for y in (-2.4,-1.92):
   b.box((m*.194,y,.778),(.109,.096,.112),'Steel')
   bolt(b,(m*.251,y,.78),X,.017)
   b.tube((m*.719,y,.648),(m*.21,y,.839),.027,'Steel',8)
   b.tube((m*.72,y,.645),(-m*.02,y,.688),.022,'Steel',8)
 b.bent([(.129,-1.72,1.134),(.129,-1.611,1.13),(.36,-1.574,1.267),(.36,-1.285,1.326)],.018,'Rubber',.038,8)
 # External spoked wheel
 c=V((0,-1.531,1.578))
 b.disc(c,X,.072,1.173,'Steel',18)
 rounded(b,(0,-1.427,1.57),(.532,.333,.286),'CabDark',.042)
 for s in (-1,1):
  cc=c+V((s*.536,0,0))
  ring=[cc+V((0,.302*cos(i*tau/40),.302*sin(i*tau/40))) for i in range(41)]
  b.sweep(ring,.024,'CabDark',8,False)
  for k in range(18):
   a=k*tau/18
   b.box(cc+V((0,.318*cos(a),.318*sin(a))),(.047,.031,.033),'Steel',rot=Matrix.Rotation(a,3,'X'))
  b.disc(cc,X,.104,.11,'CabDark',20)
  bolt(b,cc+V((s*.064,0,0)),X,.043)
  for j in range(6):
   a=tau*j/6+.22
   b.tube(cc,cc+V((0,.301*cos(a),.301*sin(a))),.019,'Steel',8)
   bolt(b,cc+V((s*.055,.074*cos(a),.074*sin(a))),X,.011)
  b.tube((s*.395,-1.51,1.584),(s*.395,-1.215,1.946),.025,'Steel')
