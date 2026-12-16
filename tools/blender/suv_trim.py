from math import cos, sin, tau, pi, radians
import math
import bpy
import bmesh
from mathutils import Matrix, Vector

FINISH = "ASH_ArmoredSUV_Finish"
PAINT, RUBBER, TIRE, SILVER, STEEL, LEATHER, FABRIC, AMBER, RED, BLACK, WHITE, WALNUT, MAP, DIAL, MESH, SADDLE = range(16)
GRAPHITE = STEEL


def tile(index, u, v):
    return ((index%4+.035+.93*u)/4, 1-(index//4+.035+.93*v)/4)


class Trim:
    def __init__(self,obj):
        self.obj=obj
        self.mesh=bmesh.new()
        self.mesh.from_mesh(obj.data)
        self.uv=self.mesh.loops.layers.uv.active
        self.added=[]
        self.idx=len(obj.data.materials)
        obj.data.materials.append(bpy.data.materials.get(FINISH) or bpy.data.materials.new(FINISH))

    def coat(self,f,color):
        f.material_index=self.idx
        f.normal_update()
        axis=max(range(3),key=lambda i:abs(f.normal[i]))
        u,v=((1,2),(0,2),(0,1))[axis]
        scale=max(.19,max((a.co-b.co).length for a in f.verts for b in f.verts)*1.12)
        c=f.calc_center_median()
        for loop in f.loops:
            d=loop.vert.co-c
            loop[self.uv].uv=tile(color,min(.99,max(.01,.5+d[u]/scale)),min(.99,max(.01,.5-d[v]/scale)))

    def solid(self,sections,color,closed=False,smooth=False):
        rows=[[self.mesh.verts.new(p) for p in row] for row in sections]
        faces=[]
        for a,b in zip(rows,rows[1:]+rows[:int(closed)]):
            for i in range(len(a)):
                faces.append(self.mesh.faces.new((a[i-1],a[i],b[i],b[i-1])))
        sides=len(faces)
        if not closed:
            faces.extend((self.mesh.faces.new(rows[0][::-1]),self.mesh.faces.new(rows[-1])))
        bmesh.ops.recalc_face_normals(self.mesh,faces=faces)
        for i,f in enumerate(faces):
            self.coat(f,color)
            f.smooth=smooth and i<sides
        if smooth:
            for f in faces:
                for edge in f.edges:
                    if edge.calc_face_angle(0)>.72: edge.smooth=False
        self.added.extend(faces)

    def picture(self,points,color,flip=False):
        verts=[self.mesh.verts.new(v) for v in points]
        f=self.mesh.faces.new(verts)
        f.material_index=self.idx
        for loop,uv in zip(f.loops,((0,1),(1,1),(1,0),(0,0))):
            loop[self.uv].uv=tile(color,*uv)
        if flip: f.normal_flip()
        self.added.append(f)

    def box(self,center,size,color,bevel=.004,yaw=0,tilt=0):
        a,b,c=(v*.5 for v in size)
        r=min(bevel,.82*min(a,b,c))
        rot=Matrix.Rotation(yaw,3,'Z')@Matrix.Rotation(tilt,3,'X')
        rows=[]
        for z,d in [(-c,r),(-c+r,0),(c-r,0),(c,r)]:
            k=max(.0001,r-d)
            rows.append([Vector(center)+rot@Vector((sx*(a-r)+k*cos(ang),sy*(b-r)+k*sin(ang),z)) for sx,sy,start in ((1,1,0),(-1,1,1),(-1,-1,2),(1,-1,3)) for ang in (start*pi/2,(start+1)*pi/2)])
        self.solid(rows,color)

    def tube(self,path,r,color,n=8):
        pts=[Vector(p) for p in path]
        rows=[]
        axis=Vector((1,0,0))
        for i,p in enumerate(pts):
            direction=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized()
            if abs(axis.dot(direction))>.97: axis=Vector((0,0,1)) if abs(direction.z)<.8 else Vector((0,1,0))
            across=direction.cross(axis).normalized()
            axis=across.cross(direction).normalized()
            rows.append([p+r*(axis*cos(tau*j/n)+across*sin(tau*j/n)) for j in range(n)])
        self.solid(rows,color,smooth=True)

    def ring(self,profile,color,n=48):
        self.solid([[(x,r*cos(i*tau/n),r*sin(i*tau/n)) for x,r in profile] for i in range(n)],color,True,True)
    def bar(self, center, size, color, angle=0, roll=0):
        rotation = Matrix.Rotation(angle, 3, 'Z') @ Matrix.Rotation(roll, 3, 'X')
        a, b, c = (d/2 for d in size)
        r = min(b,c)*.45
        profile = [(-b+r,-c),(b-r,-c),(b,-c+r),(b,c-r),(b-r,c),(-b+r,c),(-b,c-r),(-b,-c+r)]
        self.solid([[Vector(center)+rotation@Vector((x,y,z)) for y,z in profile] for x in (-a,a)], color)

    def finish(self):
        bm = self.mesh
        bmesh.ops.triangulate(bm, faces=[f for f in self.added if len(f.verts)>4])
        bm.to_mesh(self.obj.data)
        bm.free()
        self.obj.data.update()


def separate_glass(obj):
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bm.normal_update()
    uv = bm.loops.layers.uv.active
    inside = []
    copies = {}
    for face in list(bm.faces):
        if not obj.data.materials[face.material_index].name.endswith("_Glass"):
            continue
        centre = face.calc_center_median()
        if centre.z < 1.3:
            continue
        if abs(face.normal.x) > .85:
            outward = Vector((1 if centre.x > 0 else -1, 0, 0))
        else:
            outward = Vector((0, 1 if centre.y > 0 else -1, 0))
        if face.normal.dot(outward) >= 0:
            continue
        vertices = []
        for v in face.verts:
            if v not in copies:
                copies[v] = bm.verts.new(v.co - outward * .005)
            vertices.append(copies[v])
        inner = bm.faces.new(vertices)
        inner.material_index = face.material_index
        inner.smooth = True
        for dst, src in zip(inner.loops, face.loops):
            dst[uv].uv = src[uv].uv
        inside.append(face)
    bmesh.ops.delete(bm, geom=inside, context="FACES")
    bm.to_mesh(obj.data)
    bm.free()
    obj.data.update()
    if obj.data.validate(clean_customdata=False):
        raise ValueError("Invalid SUV geometry after splitting cabin glass")


def fenders(t, side):
    front = [(1.394,.57),(1.425,.78),(1.473,.927),(1.519,.987),(1.584,1.032),(1.705,1.063),(1.894,1.065),(2.08,1.06),(2.206,1.033),(2.29,.975),(2.362,.873),(2.416,.76),(2.442,.60)]
    rear = [(-2.056,.59),(-2.035,.788),(-1.987,.946),(-1.903,1.024),(-1.76,1.068),(-1.403,1.068),(-1.267,1.045),(-1.175,.99),(-1.123,.915),(-1.087,.775),(-1.062,.54)]
    for path in (front,rear):
        rows = []
        for i,(y,z) in enumerate(path):
            a = Vector(path[max(0,i-1)])
            b = Vector(path[min(len(path)-1,i+1)])
            tangent = (b-a).normalized()
            profile = ((.953,0),(1.042,0),(1.054,.012),(1.053,.038),(1.033,.061),(.95,.061))
            rows.append([(side*x,y-tangent.y*d,z+tangent.x*d) for x,d in profile])
        t.solid(rows,RUBBER,smooth=True)
    t.bar((side*.912,-2.085,.45),(.278,.027,.31),BLACK,roll=-.12)
    t.bar((side*.912,-2.118,.322),(.247,.012,.02),STEEL)


def rear_trim(t):
    t.bar((0,-2.532,1.928),(1.49,.182,.046),RUBBER)
    t.bar((0,-2.595,1.902),(.613,.051,.041),BLACK)
    t.bar((0,-2.624,1.904),(.56,.013,.019),RED)
    t.bar((0,-2.779,1.279),(1.585,.067,.042),BLACK)
    t.bar((0,-2.813,1.285),(1.55,.01,.009),STEEL)
    t.bar((0,-2.826,.753),(1.436,.133,.032),RUBBER)
    for side in (-1,1):
        t.bar((side*1.103,1.158,1.502),(.166,.021,.014),AMBER,-side*.249)
        t.bar((side*1.103,1.153,1.487),(.173,.025,.013),BLACK,-side*.249)
        for y in (-2.06,-1.42,-.82,-.04):
            t.bar((side*.682,y,1.99),(.063,.108,.056),BLACK)
        t.bar((side*.682,-1.05,2.025),(2.114,.049,.043),RUBBER,math.pi/2)


def cabin(t):
    def dial(x,y,z,r):
        for profile,color in [([(-.017,r),(-.012,r+.004),(.01,r+.004),(.01,.001),(-.017,.001)],STEEL),
                              ([(-.02,r-.003),(-.016,r),(-.014,.001),(-.02,.001)],BLACK)]:
            t.solid([[(x+rad*math.cos(i*math.tau/16),y+depth,z+rad*math.sin(i*math.tau/16)) for depth,rad in profile] for i in range(16)],color,True)
        t.bar((x,y-.021,z+r*.61),(.003,.003,r*.48),WHITE)
    for side in (-1,1):
        x=side*.16
        t.bar((x,.997,1.198),(.063,.062,.141),BLACK,roll=-.39)
        for i in range(6):
            t.bar((x,.941+.009*i,1.146+i*.021),(.054,.017,.007),GRAPHITE)
        dial(side*.086,.952,1.07,.024)
        for i in range(4):
            t.bar((side*(.015+.029*i),.928,1.008),(.025,.034,.022),RUBBER)
        t.bar((side*.513,1.022,1.173),(.322,.076,.025),WALNUT)
        t.bar((side*.118,.416,1.027),(.289,.018,.015),WALNUT,math.pi/2)
    for x in (-.122,.122):
        t.bar((x,1.006,1.202),(.014,.059,.157),RUBBER,roll=-.4)
    for z in (1.13,1.276):
        t.bar((0,.963+(z-1.13)*.426,z),(.259,.045,.013),RUBBER)
    t.bar((0,.948,1.075),(.098,.033,.026),BLACK)
    for i in range(5):
        t.bar((-.032+.016*i,.93,1.076),(.01,.005,.006),AMBER if i==4 else WHITE)
    t.bar((0,.407,1.029),(.221,.254,.012),BLACK)
    for y in (.349,.465):
        t.solid([[((.051+dr)*math.cos(i*math.tau/24),y+(.051+dr)*math.sin(i*math.tau/24),h) for dr,h in ((-.005,1.033),(-.005,1.043),(0,1.046),(.004,1.043),(.004,1.033))] for i in range(24)],STEEL,True)
    t.bar((0,.442,1.855),(.03,.085,.136),RUBBER)
    t.bar((0,.408,1.793),(.297,.047,.09),BLACK)
    t.bar((0,.383,1.793),(.272,.011,.071),GRAPHITE)
    t.box((0,.027,1.035),(.303,.381,.097),LEATHER,.039)
    for side in (-1,1):
        t.tube([(side*.122,-.119,1.084),(side*.122,.17,1.084)],.002,SADDLE,5)
    t.tube([(-.452,1.018,1.27),(-.452,.814,1.331)],.049,BLACK,16)
    rows=[]
    for i in range(48):
        a=i*math.tau/48
        row=[]
        for j in range(8):
            b=j*math.tau/8
            radius=.198+.021*math.cos(b)
            height=radius*math.sin(a)
            row.append((-.452+radius*math.cos(a),.845+.29*height+.021*math.sin(b),1.324+.957*height))
        rows.append(row)
    t.solid(rows,LEATHER,True,True)
    t.tube([(-.452,.814,1.32),(-.452,.844,1.316)],.076,BLACK,16)
    for side in (-1,1):
        t.tube([(-.452+side*.045,.804,1.291),(-.452+side*.064,.803,1.228),(-.452+side*.081,.794,1.154)],.014,STEEL)
        t.tube([(-.452+side*.154,.807,1.324),(-.452+side*.195,.845,1.324)],.021,BLACK)



def strip_legacy(t):
    bm=t.mesh
    unseen=set(bm.verts)
    discard=[]
    seats=0
    while unseen:
        group=[unseen.pop()]
        for v in group:
            for e in v.link_edges:
                other=e.other_vert(v)
                if other in unseen:
                    unseen.remove(other)
                    group.append(other)
        if len(group)>500: continue
        x,y,z=zip(*(v.co for v in group))
        seat=len(group)==24 and min(z)>.68 and max(z)>1.49 and max(y)<.91 and min(y)>-1
        handles=len(group)==30 and min(z)>1.17 and max(z)<1.26
        strip=len(group)==20 and min(z)>.79 and max(z)<.91 and min(map(abs,x))>.95
        if (len(group)==118 and max(x)<0 and min(z)>1.1) or seat or handles or strip:
            discard.extend(group)
            seats+=int(seat)
    if seats!=8: raise ValueError(f"Unexpected seat count {seats}")
    bmesh.ops.delete(bm,geom=discard,context='VERTS')
    for v in bm.verts:
        if v.co.x < -1.23: v.co.x+=.198
    bm.normal_update()
    for f in bm.faces:
        if f.material_index!=0: continue
        x,y,z=f.calc_center_median()
        u=sum(l[t.uv].uv.x for l in f.loops)*512/len(f.loops)
        v=sum(l[t.uv].uv.y for l in f.loops)*512/len(f.loops)
        if y>2.42 and .91<z<1.225 and abs(x)>.51: continue
        if y< -2.569 and abs(x)>.802 and .93<z<1.401 and (f.normal.y<-.4 or abs(f.normal.x)>.7): continue
        if v>358 and ((abs(x)>.84 and x*f.normal.x>.22) or (z>1.92 and f.normal.z>.3) or (y>1.43 and z>1.23 and f.normal.z>.1) or (y< -2.665 and abs(x)<.79 and z>.84 and f.normal.y<-.32)):
            t.coat(f,PAINT)
        elif z>.81 and z<1.375 and .92<y<1.27 and f.normal.y<-.44 and abs(x)>.19:
            t.coat(f,LEATHER)
        elif y>2.42 and z<.925 and f.normal.y>.05:
            t.coat(f,RUBBER)
    for e in bm.edges:
        if e.calc_face_angle(0)>.72 and not all(v.co.y>2.4 and v.co.z<1.25 for v in e.verts): e.smooth=False


def cabin_chairs(t):
    def cushion(origin,sections,color):
        rows=[]
        for z,offset,width,depth in sections:
            rows.append([(origin[0]+width*math.copysign(abs(cos(a))**.45,cos(a)),origin[1]+offset+depth*math.copysign(abs(sin(a))**.45,sin(a)),z) for a in [tau*(i+.5)/16 for i in range(16)]])
        t.solid(rows,color,smooth=True)
    for y in (.075,-.865):
        for x in (-.453,.453):
            p=(x,y)
            cushion(p,[(.727,.335,.264,.296),(.849,.335,.286,.315),(.895,.335,.27,.302)],RUBBER)
            cushion(p,[(.869,.345,.268,.286),(.941,.363,.288,.306),(.982,.365,.282,.294),(1.004,.37,.242,.261)],LEATHER)
            cushion(p,[(.998,.38,.175,.247),(1.012,.38,.169,.241)],FABRIC)
            cushion(p,[(.905,.089,.235,.085),(1.027,.085,.283,.113),(1.263,.047,.269,.094),(1.423,.014,.267,.082),(1.489,-.003,.231,.074),(1.513,-.003,.18,.057)],LEATHER)
            cushion(p,[(1.017,.19,.167,.025),(1.079,.176,.173,.039),(1.29,.132,.157,.035),(1.433,.09,.158,.032),(1.466,.078,.147,.025)],FABRIC)
            for s in (-1,1):
                t.tube([(x+s*.083,y,1.49),(x+s*.083,y,1.578)],.009,STEEL)
                cushion((x+s*.205,y),[(.998,.203,.047,.056),(1.102,.182,.06,.085),(1.345,.117,.048,.066),(1.45,.078,.033,.034)],LEATHER)
                t.tube([(x+s*.153,y+.228,1.033),(x+s*.156,y+.217,1.09),(x+s*.145,y+.168,1.292),(x+s*.143,y+.122,1.435)],.0024,SADDLE,5)
            cushion(p,[(1.543,-.012,.125,.061),(1.562,-.012,.165,.079),(1.69,-.023,.166,.076),(1.717,-.027,.139,.058),(1.723,-.027,.106,.045)],LEATHER)
            t.box((x,y-.056,1.224),(.34,.033,.228),RUBBER,.014)
            t.bar((x,y-.074,1.329),(.322,.009,.012),SADDLE)
            for i in range(3):
                t.tube([(x+u,y+.217-i*.018,1.097+i*.082) for u in (-.144,0,.144)],.002,LEATHER,5)


def screens(t):
    t.box((0,.97,1.205),(.233,.041,.134),BLACK,.008,tilt=-.391)
    t.picture([(-.107,.916,1.15),(.107,.916,1.15),(.107,.962,1.259),(-.107,.962,1.259)],MAP)
    profile=[(-.188,-.065),(-.188,.013),(-.175,.055),(-.149,.084),(-.098,.097),(.098,.097),(.149,.084),(.175,.055),(.188,.013),(.188,-.065)]
    t.solid([[(-.452+dx*k,y,1.378+dz*k) for dx,dz in profile] for y,k in ((.979,.96),(.984,1),(1.095,.94))],BLACK)
    t.tube([(-.452+dx,.977,1.378+dz) for dx,dz in profile],.005,LEATHER)
    for x in (-.536,-.367):
        t.tube([(x,1.031,1.378),(x,.966,1.378)],.082,BLACK,32)
        t.tube([(x,.969,1.378),(x,.961,1.378)],.078,STEEL,32)
        face=t.mesh.faces.new([t.mesh.verts.new((x+.073*cos(i*tau/32),.959,1.378+.073*sin(i*tau/32))) for i in range(32)])
        face.material_index=t.idx
        for i,loop in enumerate(face.loops):
            loop[t.uv].uv=tile(DIAL,.5+.49*cos(i*tau/32),.5-.49*sin(i*tau/32))
        t.added.append(face)
        theta=1.28 if x<-.45 else .64
        t.tube([(x,.957,1.378),(x-.053*sin(theta),.957,1.378-.053*cos(theta))],.00165,AMBER,6)
        t.tube([(x,.959,1.378),(x,.953,1.378)],.008,STEEL,16)
        t.tube([(x,.954,1.378),(x,.952,1.378)],.0055,BLACK,16)
    t.box((-.452,.787,1.323),(.159,.066,.119),LEATHER,.022,tilt=-.285)
    for s in (-1,1):
        t.bar((-.452+s*.118,.809,1.327),(.109,.041,.048),STEEL)
        for i in range(3):
            t.bar((-.452+s*(.094+i*.016),.784,1.329),(.013,.012,.023),BLACK)
        t.box((s*.728,1.022,1.268),(.114,.077,.111),BLACK,.011)
        for i in range(5): t.bar((s*.728,.98,1.229+.019*i),(.097,.014,.006),STEEL)
        t.tube([(s*.81,.82,1.379),(s*.816,.786,1.408),(s*.777,.644,1.717),(s*.767,.655,1.75)],.014,RUBBER)
    t.bar((-.452,.75,1.318),(.073,.008,.009),SILVER)
    t.box((0,.718,1.04),(.197,.21,.03),RUBBER)
    t.tube([(0,.71,1.049),(0,.71,1.097)],.054,STEEL,24)
    t.tube([(0,.71,1.094),(0,.71,1.102)],.048,BLACK,24)
    t.bar((0,.743,1.104),(.006,.019,.004),AMBER)


def fascia(t):
    for i in range(5):
        z=.956+i*.055
        y=2.758-.085*(z-.95)-max(0,z-1.08)*.28
        for s in (-1,1):
            t.bar((s*.24,y-.013,z),(.482,.038,.032),BLACK,-s*.052)
            t.bar((s*.24,y+.006,z+.008),(.48,.008,.006),STEEL,-s*.052)
    faces=list(t.mesh.faces)
    uv=next(f.loops[0][t.uv].uv.copy() for f in faces if f.material_index==1 and f.calc_center_median().y>2.6)
    shell={}
    for f in faces:
        c=f.calc_center_median()
        if not (c.y< -2.569 and abs(c.x)>.802 and .93<c.z<1.401 and (f.normal.y<-.4 or abs(f.normal.x)>.7)): continue
        if not all(.925<v.co.z<1.405 and v.co.y< -2.56 and abs(v.co.x)>.80 for v in f.verts): continue
        verts=[]
        for v in f.verts:
            if v not in shell:
                x,y,z=v.co
                a=max(0,min(1,(abs(x)-.91)/.06))
                shell[v]=t.mesh.verts.new((x+math.copysign(.005*a,x),y-.006*(1-a),z))
            verts.append(shell[v])
        cover=t.mesh.faces.new(verts)
        cover.material_index=1
        cover.smooth=True
        for l in cover.loops:
            x,y,z=l.vert.co
            l[t.uv].uv=uv+Vector(((abs(x)+y+1.8)*.04,(z-1.16)*.04))
    for s in (-1,1):
        angle = -s*.258
        t.bar((s*.697,2.677,.966),(.281,.042,.063),BLACK,angle)
        t.bar((s*.697,2.696,.974),(.276,.013,.017),WHITE,angle)
        t.bar((s*.827,2.66,.997),(.016,.017,.058),WHITE,angle)
        for z,y,x in ((.934,-2.747,.92),(1.095,-2.765,.925),(1.268,-2.763,.91),(1.397,-2.736,.89)):
            t.tube([(s*.815,y,z),(s*x,y+.007,z),(s*(x+.029),y+.014,z),(s*(x+.045),y+.033,z),(s*(x+.051),y+.063,z)],.003,RUBBER,6)


def doors(t,s):
    for y in (-.934,.054,1.294):
        t.tube([(s*x,y,z) for x,z in [(.934,.546),(.972,.7),(.987,.84),(.988,1.025),(.981,1.146),(.97,1.232),(.96,1.31),(.95,1.371)]],.005,BLACK,6)
    for y in (-.705,.284):
        t.box((s*.975,y,1.217),(.031,.248,.061),BLACK,.011)
        t.box((s*.994,y,1.226),(.035,.221,.031),STEEL,.009)
        t.bar((s*1.013,y+.065,1.226),(.005,.011,.021),SILVER)
    for y,length in [(-.446,.927),(.666,1.182)]:
        t.bar((s*.974,y,.692),(length,.036,.087),RUBBER,pi/2)
        t.bar((s*.995,y,.716),(length-.017,.009,.012),STEEL,pi/2)
    t.tube([(s*.949,y,h) for y,h in [(-2.542,1.414),(-1.014,1.412),(-.824,1.377),(.08,1.375),(1.186,1.375)]],.012,BLACK)
    t.bar((s*1.005,.074,.401),(1.975,.118,.053),STEEL,pi/2)
    t.bar((s*1.063,.074,.411),(1.9,.009,.009),SILVER,pi/2)
    for i in range(26):
        t.bar((s*1.004,-.846+i*.073,.43),(.093,.029,.008),BLACK)
    if s<0: return
    t.box((s*.947,-2.31,1.111),(.045,.232,.191),BLACK,.011)
    t.box((s*.951,-2.31,1.111),(.044,.211,.17),PAINT,.01)


def exterior(obj):
    separate_glass(obj)
    t=Trim(obj)
    strip_legacy(t)
    surround(t)
    bodywork(t)
    for s in (-1,1):
        doors(t,s)
        fenders(t,s)
    rear_trim(t)
    cabin(t)
    cabin_chairs(t)
    screens(t)
    fascia(t)
    t.finish()


def rims(obj):
    t=Trim(obj)
    t.mesh.clear()
    t.uv=t.mesh.loops.layers.uv.verify()
    t.ring([(.038,.238),(.019,.253),(.008,.29),(.003,.328),(.008,.368),(.021,.397),(.044,.415),(.064,.424),(.245,.424),(.274,.414),(.299,.389),(.313,.341),(.31,.296),(.296,.25),(.275,.233)],TIRE,64)
    for r in (.273,.356,.376):
        x=.006 if r<.37 else .011
        t.ring([(x+.008,r-.003),(x-.002,r),(x,r+.003),(x+.01,r+.004)],RUBBER,48)
    for i in range(48):
        a=tau*i/48
        t.solid([[(x,r*cos(a)-w*sin(a),r*sin(a)+w*cos(a)) for x,w in ((.012,-.003),(.004,-.003),(.004,.003),(.012,.003))] for r in (.362,.385)],RUBBER)
    for i in range(44):
        a=tau*i/44
        for j in range(4):
            start=.034+j*.062
            def lug(depth):
                points=[]
                for u,v in ((0,-.036),(.77,-.049),(1,-.031),(1,.047),(.22,.054),(0,.031)):
                    x=start+u*.059
                    ang=a+v+(.024 if j%2 else 0)+(.031 if j<2 else -.031)*u
                    r=.404+depth-.011*max(0,(abs(x-.156)-.092)/.033)
                    points.append((x,r*cos(ang),r*sin(ang)))
                return points
            t.solid([lug(0),lug(.031)],TIRE)
    t.ring([(.006,.251),(.004,.235),(.014,.215),(.042,.207),(.254,.207),(.274,.218),(.274,.243)],STEEL,48)
    t.ring([(.007,.248),(.001,.245),(.002,.239),(.012,.236)],SILVER,48)
    t.ring([(.094,.183),(.089,.176),(.089,.058),(.123,.058),(.123,.183)],STEEL,40)
    t.ring([(.012,.074),(.02,.091),(.142,.088),(.145,.004),(.012,.004)],RUBBER,32)
    t.ring([(.006,.041),(.002,.035),(.002,.001),(.022,.001),(.022,.044)],STEEL,24)
    for i in range(8):
        a=i*tau/8
        def polar(x,y,r):
            return (x,r*cos(a)-y*sin(a),r*sin(a)+y*cos(a))
        for sign in (-1,1):
            t.solid([[polar(x+d,sign*(offset+y),r) for d,y in ((0,-w),(-.004,-w*.68),(-.004,w*.68),(0,w),(.035,w),(.035,-w))] for r,x,offset,w in [(.071,.018,.012,.014),(.123,.02,.018,.014),(.202,.012,.046,.012),(.225,.014,.052,.016)]],STEEL)
        t.solid([[polar(x,.01*sin(k*tau/6),.059+.01*cos(k*tau/6)) for k in range(6)] for x in (.004,.025)],SILVER)
        t.solid([[polar(x,y,r) for x,y in ((.084,-.006),(.084,.006),(.092,.006),(.092,-.006))] for r in (.118,.165)],BLACK)
    t.finish()


def surround(t):
    boundary=[]
    t.mesh.normal_update()
    for e in t.mesh.edges:
        if not e.is_boundary: continue
        f=e.link_faces[0]
        if f.material_index!=1: continue
        c=f.calc_center_median()
        if c.z<1.31 or f.normal.dot(c-Vector((0,-.55,1.35)))<0: continue
        boundary.append(e)
    adj={}
    for e in boundary:
        for v in e.verts:
            adj.setdefault(v,[]).append(e.other_vert(v))
    while adj:
        v=next(iter(adj))
        path=[]
        while v in adj:
            path.append(v.co.copy())
            options=adj.pop(v)
            v=next((x for x in options if x in adj),None)
        if len(path)>4 and (path[0]-path[-1]).length<1.6:
            t.tube(path+[path[0]],.0125,RUBBER,6)


def bodywork(t):
    for s in (-1,1):
        t.box((s*.505,1.037,1.307),(.382,.064,.056),WALNUT,.009)
        t.bar((s*.507,1.003,1.297),(.383,.01,.006),SADDLE)
    t.box((0,-2.786,1.217),(.45,.065,.097),RUBBER,.017)
    for i in range(3):
        t.bar((-.039+i*.039,-2.823,1.218),(.025,.01,.036),SILVER if i<2 else AMBER)
    t.box((0,-2.77,1.064),(.325,.048,.155),STEEL,.013)
    t.bar((0,-2.8,1.064),(.3,.015,.128),BLACK)
    for x in (-.127,.127):
        t.tube([(x,-2.809,1.112),(x,-2.817,1.112)],.006,SILVER,8)
    t.box((0,1.036,1.307),(.655,.075,.058),WALNUT,.009)
    t.bar((0,.996,1.297),(.663,.008,.006),SADDLE)


def distances(source,collection):
    for level,ratio in ((1,.49),(2,.18)):
        obj=source.copy()
        obj.name=source.name.replace("LOD0",f"LOD{level}")
        obj.data=source.data.copy()
        collection.objects.link(obj)
        bm=bmesh.new()
        bm.from_mesh(obj.data)
        verts=set(bm.verts)
        remove=[]
        wheel=source.name.startswith("Wheel")
        while verts:
            group=[verts.pop()]
            for v in group:
                for edge in v.link_edges:
                    other=edge.other_vert(v)
                    if other in verts:
                        group.append(other)
                        verts.remove(other)
            points=[obj.matrix_world@v.co for v in group]
            extent=max(max(a)-min(a) for a in zip(*points))
            if extent<((.085 if wheel else .055) if level==1 else (.135 if wheel else .165)):
                remove.extend(group)
        bmesh.ops.delete(bm,geom=remove,context="VERTS")
        bm.to_mesh(obj.data)
        bm.free()
        mod=obj.modifiers.new("Distance simplification","DECIMATE")
        obj.modifiers.move(len(obj.modifiers)-1,0)
        mod.ratio=ratio
        mod.use_collapse_triangulate=True
        bpy.context.view_layer.update()
        with bpy.context.temp_override(object=obj,active_object=obj):
            bpy.ops.object.modifier_apply(modifier=mod.name)
        bm=bmesh.new()
        bm.from_mesh(obj.data)
        bmesh.ops.dissolve_degenerate(bm,dist=.000001,edges=list(bm.edges))
        bm.to_mesh(obj.data)
        bm.free()
        obj.data.validate(clean_customdata=False)
        print(obj.name,len(obj.data.loop_triangles))
