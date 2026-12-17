import math
import random

from mathutils import Matrix, Vector


DECK=4.31
BASE=.27
TOWER_SIDE=3.82
TOWERS=((-10.44,-9.84),(10.44,-9.84),(-10.44,9.84),(10.44,9.84))
FRONT=-10.64
GATE_HALF=2.57
GATE_TOP=3.94
X,Y,Z=(1,0,0),(0,1,0),(0,0,1)


def timber(b,start,end,width,depth=None,kind="wood"):
    start,end=Vector(start),Vector(end)
    span=end-start
    axis=span.normalized()
    normal=Vector((0,0,1))
    if abs(axis.dot(normal))>.9:
        normal=Vector((1,0,0))
    across=normal.cross(axis).normalized()
    normal=axis.cross(across)
    w=width/2
    d=(depth if depth is not None else width)/2
    e=min(w,d,.043)*.62
    outline=[(-w+e,-d),(w-e,-d),(w,-d+e),(w,d-e),(w-e,d),(-w+e,d),(-w,d-e),(-w,-d+e)]
    rings=[[b.bm.verts.new(point+across*u+normal*v) for u,v in outline] for point in (start,end)]
    material=kind+"xyz"[max(range(3),key=lambda i:abs(axis[i]))]
    b.face(list(reversed(rings[0])),material,False)
    b.face(rings[1],material,False)
    for i in range(len(outline)):
        j=(i+1)%len(outline)
        b.face([rings[0][i],rings[0][j],rings[1][j],rings[1][i]],material,False)


def foundation(b):
    b.box((0,0,.065),(25.5,24.3,.33),"mortar")
    b.box((0,0,.202),(24.70,23.50,.124),"stone")
    for side in (-1,1):
        for i in range(32):
            x=(i-15.5)*.795
            b.box((x,side*12.137,.123),(.779,.19,.228),"block")
        for i in range(30):
            y=(i-14.5)*.801
            b.box((side*12.741,y,.123),(.19,.785,.228),"block")
    b.box((0,-12.78,.045),(5.09,1.26,.13),"stone",.08)
    for x in (-2.67,2.67):
        b.box((x,-12.52,.101),(.24,.91,.20),"block")


def ladder(b,x,y,z0,z1,length=.70):
    for side in (-1,1):
        timber(b,(x+side*length/2,y,z0),(x+side*length/2,y,z1),.115,.096,"dark")
    for i in range(1,math.ceil((z1-z0)/.29)):
        z=z0+i*.29
        timber(b,(x-length*.54,y-.028,z),(x+length*.54,y-.028,z),.072,.09,"deck")


def hip_roof(b,cx,cy,ex,ey,z,apex,kind="roof"):
    corners=[Vector((cx-ex,cy-ey,z)),Vector((cx+ex,cy-ey,z)),
             Vector((cx+ex,cy+ey,z)),Vector((cx-ex,cy+ey,z))]
    top=Vector((cx,cy,apex))
    for index,a in enumerate(corners):
        c=corners[(index+1)%4]
        rows=9
        for i in range(rows):
            v=i/rows
            w=min(.995,(i+1)/rows)
            p,q=a.lerp(top,v),c.lerp(top,v)
            r,s=c.lerp(top,w),a.lerp(top,w)
            shift=Vector((0,0,-.074))
            b.hexa([p,q,r,s,p+shift,q+shift,r+shift,s+shift],kind)
            timber(b,p,q,.052,.059,"dark")
        timber(b,a-Vector((0,0,.02)),top+Vector((0,0,.045)),.112,.10,"dark")
    b.disc((cx,cy,apex+.01),Z,.10,.08,"steel",8)


def tower(b,cx,cy):
    half=TOWER_SIDE/2
    log_height=.298
    top=8.50
    b.box((cx,cy,.33),(4.13,4.13,.37),"stone")
    # One side faces the deck. That wall has an opening at ground and deck levels.
    inner_y=-1 if cy>0 else 1
    for i in range(27):
        z=.53+(i+.5)*log_height
        for face in range(4):
            along_x=face<2
            sign=1 if face%2 else -1
            opening=(along_x and sign==inner_y and (.55<z<2.41 or DECK<z<DECK+2.10))
            slit=i in (8,18) and not opening
            clear=.62 if opening else .47
            lengths=[(-half,-clear),(clear,half)] if opening or slit else [(-half,half)]
            for lo,hi in lengths:
                # The alternating timber ends are visible at the corners.
                a=lo-(.111 if lo==-half and (i+face//2)%2 else 0)
                c=hi+(.111 if hi==half and (i+face//2)%2 else 0)
                if along_x:
                    p,q=(cx+a,cy+sign*half,z),(cx+c,cy+sign*half,z)
                else:
                    p,q=(cx+sign*half,cy+a,z),(cx+sign*half,cy+c,z)
                timber(b,p,q,.278,log_height-.014,"wood" if (i+face)%9 else "dark")
            if slit:
                rail=sign*(half+.177)
                for sign_z in (-1,1):
                    zz=z+sign_z*.126
                    p,q=((cx-.58,cy+rail,zz),(cx+.58,cy+rail,zz)) if along_x else (
                        (cx+rail,cy-.58,zz),(cx+rail,cy+.58,zz))
                    timber(b,p,q,.072,.077,"dark")
    for dx in (-half,half):
        for dy in (-half,half):
            timber(b,(cx+dx,cy+dy,.39),(cx+dx,cy+dy,10.43),.22,.25,"dark")
    for z in (.55,DECK):
        for side in (-1,1):
            yy=cy+inner_y*(half-.15)
            x=cx+side*.65
            timber(b,(x,yy,z),(x,yy,z+2.12),.174,.20,"dark")
        timber(b,(cx-.75,yy,z+2.08),(cx+.75,yy,z+2.08),.205,.18,"fresh")
    for z in (.50,DECK-.09,top):
        for i in range(15):
            x=cx+(i-7)*.239
            if z>.6 and i in (0,1,2,3):
                start=cy-.65
            else:
                start=cy-half+.17
            timber(b,(x,start,z),(x,cy+half-.17,z),.227,.113,"deck")
    ladder(b,cx-1.08,cy-1.15,.51,DECK+.37)
    ladder(b,cx-1.08,cy-1.15,DECK-.04,top+.38)
    for side in (-1,1):
        for z in (8.64,8.89,9.14,9.39):
            timber(b,(cx-half,cy+side*half,z),(cx+half,cy+side*half,z),.171,.244)
            timber(b,(cx+side*half,cy-half,z),(cx+side*half,cy+half,z),.171,.244)
        for j in (-1,1):
            a=(cx+side*half,cy+j*half,9.69)
            timber(b,a,(cx+side*1.14,cy+j*half,10.34),.135,.13,"dark")
    hip_roof(b,cx,cy,2.21,2.20,10.42,11.67)


def stakes(b,start,end,gate=False):
    start=Vector(start)
    end=Vector(end)
    span=end-start
    axis=span.normalized()
    rng=random.Random(repr(tuple(start)))
    count=round(span.length/.292)
    width=span.length/count
    for i in range(count):
        point=start+axis*((i+.5)*width)
        foot=GATE_TOP+.04 if gate else .17
        shoulder=5.61+rng.uniform(-.12,.13)
        peak=shoulder+rng.uniform(.36,.57)
        rotation=rng.uniform(-.3,.3)
        profile=[(width*rng.uniform(.50,.57),0),(.164,shoulder-foot),(.014,peak-foot)]
        rings=[]
        for r,z in profile:
            rings.append([b.bm.verts.new(point+Vector((r*math.cos(rotation+j*math.tau/8),
                                                         r*math.sin(rotation+j*math.tau/8),foot+z)))
                          for j in range(8)])
        for level,(lower,upper) in enumerate(zip(rings,rings[1:])):
            for j in range(8):
                k=(j+1)%8
                b.face([lower[j],lower[k],upper[k],upper[j]],"woodz" if level==0 else "freshz",False)
        b.face(list(reversed(rings[0])),"woodz",False)
        b.face(rings[-1],"freshz",False)
    if gate:
        timber(b,start+Vector((0,0,GATE_TOP)),end+Vector((0,0,GATE_TOP)),.34,.235,"dark")
    else:
        for z in (.66,2.15,4.60):
            offset=Vector((0,-.16,z)) if span.y==0 and start.y>0 else (
                Vector((0,.16,z)) if span.y==0 else Vector((-.16 if start.x>0 else .16,0,z)))
            timber(b,start+offset,end+offset,.181,.22,"dark")
        for i in range(1,math.ceil(span.length/2.65)):
            p=start.lerp(end,i/math.ceil(span.length/2.65))
            inward=Vector((-.20*math.copysign(1,start.x),0,0)) if span.x==0 else (
                Vector((0,-.2*math.copysign(1,start.y),0)))
            timber(b,p+inward+Vector((0,0,.31)),p+inward+Vector((0,0,5.15)),.265,.28,"dark")


def gate_frame(b):
    stakes(b,(-8.57,FRONT,0),(-GATE_HALF,FRONT,0))
    stakes(b,(GATE_HALF,FRONT,0),(8.57,FRONT,0))
    stakes(b,(-GATE_HALF,FRONT,0),(GATE_HALF,FRONT,0),gate=True)
    for side in (-1,1):
        x=side*(GATE_HALF+.12)
        timber(b,(x,FRONT,.26),(x,FRONT,4.27),.395,.40,"dark")
        b.box((x,FRONT-.246,2.05),(.131,.064,3.54),"steel")
        b.box((x,FRONT-.226,.41),(.45,.44,.28),"stone")
        for z in (.74,1.45,2.20,2.99,3.72):
            b.disc((x,FRONT-.289,z),Y,.042,.044,"steel",8)
        timber(b,(x+side*1.42,FRONT-.11,.28),(x+side*.48,FRONT-.07,2.32),.153,.14,"dark")
        b.box((x+side*.36,FRONT-.211,3.02),(.25,.113,.43),"steel")
        b.box((x+side*.36,FRONT-.286,3.07),(.142,.069,.245),"amber")
        for h in (2.99,3.14):
            b.tube((x+side*.46,FRONT-.337,h),(x+side*.26,FRONT-.337,h),.019,"steel",8)
    b.box((3.59,FRONT-.214,1.38),(.28,.138,.371),"steel")
    b.box((3.59,FRONT-.290,1.46),(.15,.024,.075),"amber")
    for i in range(3):
        for j in range(3):
            b.box((3.54+i*.05,FRONT-.293,1.29+j*.046),(.029,.031,.023),"darkx")


def gate_panel(b):
    for i in range(15):
        z=.32+(i+.5)*.239
        timber(b,(-GATE_HALF+.115,FRONT,z),(GATE_HALF-.115,FRONT,z),
               .217,.229,"dark" if i%5==1 else "wood")
    for x in (-2.37,2.37):
        timber(b,(x,FRONT-.119,.29),(x,FRONT-.119,3.92),.199,.181,"wood")
        for z in (.68,1.24,2.23,3.37):
            b.disc((x,FRONT-.206,z),Y,.033,.026,"steel",8)
    for z in (.39,3.835):
        b.box((0,FRONT+.148,z),(4.91,.068,.181),"steel")
    timber(b,(-2.31,FRONT+.169,.46),(2.31,FRONT+.169,3.75),.18,.15,"dark")


def floorboards(b,x0,x1,y0,y1,z,width=.31):
    count=max(1,round((x1-x0)/width))
    spacing=(x1-x0)/count
    rng=random.Random((x0+x1)*55.0+(y0+y1)*17.0)
    for i in range(count):
        x=x0+(i+.5)*spacing
        joint=y0+(y1-y0)*rng.uniform(.24,.70)
        timber(b,(x,y0,z),(x,joint-.012,z),spacing-.013,.112,"deck")
        timber(b,(x,joint+.011,z),(x,y1,z),spacing-.013,.112,"wood" if i%13==2 else "deck")


def deck(b):
    for y in (-8.08,-5.7,-2.8,.10,3.0,5.86,8.13):
        for lo,hi in ((-10.22,-7.45),(-5.49,10.22)) if -7.78<y<-3.25 else ((-10.22,10.22),):
            timber(b,(lo,y,3.95),(hi,y,3.95),.225,.285,"dark")
    for x in (-7.81,-3.04,3.04,7.81):
        for y in (-6.84,-1.7,3.5,7.24):
            timber(b,(x,y,.27),(x,y,4.05),.242,.265,"dark")
            timber(b,(x,y,3.11),(x+.61,y,3.96),.137,.138,"wood")
    for x in (-9.8,-7.49,-5.49,-4.88,-2.45,0,2.45,4.88,7.3,9.8):
        # Recess the joist ends over the gate's hinge area.
        front=-10.04 if abs(x)<GATE_HALF else -10.51
        timber(b,(x,front,4.109),(x,10.49,4.109),.155,.178,"wood")
    deck_z=DECK-.052
    # The front walk leaves a clear opening into the lower-level stair.
    for x0,x1,y0,y1 in (
        (-10.45,-8.70,-7.97,7.97),(8.70,10.45,-7.97,7.97),
        (-8.70,8.70,8.15,10.45),(-8.70,8.70,-10.46,-7.78),
        (-8.70,-7.37,-7.78,-3.25),(-5.60,8.70,-7.78,-3.25),
        (-8.70,8.70,-3.25,8.15),
    ):
        floorboards(b,x0,x1,y0,y1,deck_z)
    b.box((1.05,1.08,DECK-.014),(8.15,7.94,.075),"dirt")
    for i in range(20):
        t=(i+1)/20
        y=-7.55+4.22*t
        z=BASE+(DECK-BASE)*t
        b.box((-6.49,y,z-.065),(1.54,.244,.134),"deckx")
    for x in (-7.24,-5.74):
        timber(b,(x,-7.55,.29),(x,-3.28,DECK),.131,.225,"dark")
        timber(b,(x,-7.55,1.14),(x,-3.28,DECK+.96),.075,.083,"wood")
        for y in (-7.45,-6.29,-4.91,-3.43):
            z=BASE+(DECK-BASE)*(y+7.55)/4.22
            timber(b,(x,y,z),(x,y,z+.98),.085,.087,"wood")


def well(b,x,y):
    z=DECK
    for ring in range(4):
        for i in range(15):
            a=(i+.5*(ring%2))*math.tau/15
            center=(x+.625*math.cos(a),y+.625*math.sin(a),z+.11+ring*.187)
            b.box(center,(.224,.246,.18),"block",
                  rot=Matrix.Rotation(a,3,"Z"))
    b.lathe((x,y,z),Z,[(.52,0),(.51,.68),(.62,.72),(.735,.72),(.735,.811),
                       (.51,.813),(.51,.59)],"stone",30,True,False,False)
    b.disc((x,y,z+.165),Z,.51,.035,"blue",30)
    for sign in (-1,1):
        xx=x+sign*.714
        timber(b,(xx,y,z+.02),(xx,y,z+1.94),.148,.155,"wood")
    timber(b,(x-.84,y,z+1.90),(x+.84,y,z+1.90),.143,.104,"dark")
    b.tube((x-.59,y,z+1.59),(x+.62,y,z+1.59),.078,"woodx",18)
    b.tube((x,y,z+.67),(x,y,z+1.58),.016,"freshz",9)
    b.lathe((x+.48,y-.73,z),Z,[(.135,0),(.159,.102),(.171,.293),(.155,.295),
                              (.151,.275),(.120,.031)],"steel",20)


def room_base(b,x,y,w,d):
    b.box((x,y,DECK+.155),(w+.09,d+.08,.28),"stone")
    floorboards(b,x-w/2,x+w/2,y-d/2,y+d/2,DECK+.267,.265)
    b.box((x,y-d/2-.16,DECK+.055),(1.51,.34,.11),"stone")


def room_walls(b,x,y,w,d,kind,chapel=False):
    z0=DECK+.28
    h=2.71 if chapel else 2.43
    top=z0+h
    half_w=w/2
    half_d=d/2
    zstep=.187
    for level in range(round(h/zstep)):
        z=z0+(level+.5)*zstep
        for side in (-1,1):
            front=side<0
            ys=y+side*half_d
            door=front and z<z0+2.00
            splits=[(-half_w,-.63),(.63,half_w)] if door else [(-half_w,half_w)]
            for u,v in splits:
                if kind=="block":
                    count=max(1,round((v-u)/.48))
                    step=(v-u)/count
                    for j in range(count):
                        b.box((x+u+(j+.5)*step,ys,z),(step-.011,.224,zstep-.011),"block")
                else:
                    timber(b,(x+u,ys,z),(x+v,ys,z),.177,zstep-.009,kind)
            window=(z0+.71<z<z0+(2.19 if chapel else 1.74))
            ysplits=[(-half_d,-.58),(.58,half_d)] if window else [(-half_d,half_d)]
            for u,v in ysplits:
                if kind=="block":
                    count=max(1,round((v-u)/.48))
                    step=(v-u)/count
                    for j in range(count):
                        b.box((x+side*half_w,y+u+(j+.5)*step,z),(.224,step-.011,zstep-.011),"block")
                else:
                    timber(b,(x+side*half_w,y+u,z),(x+side*half_w,y+v,z),.178,zstep-.010,kind)
    for side in (-1,1):
        xf=x+side*.67
        yf=y-half_d-.025
        timber(b,(xf,yf,z0),(xf,yf,z0+2.03),.17,.155,"dark")
        for side_y in (-1,1):
            yy=y+side_y*half_d
            xx=x+side*half_w
            timber(b,(xx,yy,z0-.15),(xx,yy,top+.05),.22,.205,"dark")
        xx=x+side*half_w
        for dy in (-.58,.58):
            timber(b,(xx,y+dy,z0+.63),(xx,y+dy,z0+(2.29 if chapel else 1.81)),.105,.10,"fresh")
        for dz in (.64,2.28 if chapel else 1.80):
            timber(b,(xx,y-.63,z0+dz),(xx,y+.63,z0+dz),.144,.103,"fresh")
        if chapel:
            for m in (-1,0,1):
                timber(b,(xx,y+m*.276,z0+.71),(xx,y+m*.276,z0+2.19),.041,.044,"dark")
    timber(b,(x-.76,y-half_d-.041,z0+2.04),(x+.76,y-half_d-.041,z0+2.04),.19,.17,"dark")
    if kind=="green":
        for i in range(4):
            yy=y-d*.31+i*.66
            for xx in (x-w*.31,x+w*.31):
                for dy in (-.285,.285):
                    for dx in (-.57,.57):
                        timber(b,(xx+dx,yy+dy,z0),(xx+dx,yy+dy,z0+.38),.052,.053,"dark")
                b.box((xx,yy,z0+.363),(1.33,.58,.095),"darkx")
                b.box((xx,yy,z0+.451),(1.25,.55,.084),"cloth")
                b.box((xx+.44,yy,z0+.506),(.274,.444,.084),"block")
    elif kind=="block":
        for i in range(4):
            crate(b,x-w*.24+i*.61,y+d*.26,z0,.57,.60,.48)
    else:
        for i in range(3):
            yy=y-d*.20+i*.75
            for side in (-1,1):
                xx=x+side*.84
                timber(b,(xx-.57,yy,z0+.44),(xx+.57,yy,z0+.44),.270,.099,"deck")
                for dx in (-.48,.48):
                    timber(b,(xx+dx,yy,z0),(xx+dx,yy,z0+.43),.105,.095,"dark")


def crate(b,x,y,z,w,d,h):
    b.box((x,y,z+h/2),(w,d,h),"darkx")
    for side in (-1,1):
        for end in (-1,1):
            xx=x+side*(w/2-.057)
            yy=y+end*d/2
            timber(b,(xx,yy,z+.013),(xx,yy,z+h-.012),.098,.091,"deck")
        for i in range(4):
            zz=z+(i+.5)*h/4
            timber(b,(x-w/2,y+side*d/2,zz),(x+w/2,y+side*d/2,zz),.027,h/4-.008)
    for sign in (-1,1):
        timber(b,(x-w/2,y+sign*d*.36,z+h),(x+w/2,y+sign*d*.36,z+h),.073,.052,"fresh")


def gable_frame(b,x,y,w,d,ridge,chapel=False):
    wall=DECK+(.28+2.71 if chapel else .28+2.43)
    eaves=w/2+.24
    for yy in (y-d/2-.14,y-d*.22,y+d*.22,y+d/2+.14):
        timber(b,(x-eaves,yy,wall),(x,yy,ridge),.13,.135,"dark")
        timber(b,(x,yy,ridge),(x+eaves,yy,wall),.13,.135,"dark")
        timber(b,(x-eaves,yy,wall),(x+eaves,yy,wall),.13,.112,"dark")
        timber(b,(x,yy,wall),(x,yy,ridge-.07),.13,.099,"wood")
    timber(b,(x,y-d/2-.32,ridge),(x,y+d/2+.32,ridge),.16,.155,"dark")


def gable_roof(b,x,y,w,d,ridge,style,chapel=False):
    wall=DECK+(.28+2.71 if chapel else .28+2.43)
    eaves=w/2+.32
    extent=d/2+.39
    count=math.ceil(extent*2/.36)
    for side in (-1,1):
        for i in range(count):
            y0=y-extent+i*2*extent/count
            y1=y-extent+(i+1)*2*extent/count-.006
            p=[(x,y0,ridge+.07),(x+side*eaves,y0,wall+.045),
               (x+side*eaves,y1,wall+.045),(x,y1,ridge+.07)]
            b.hexa(p+[(px,py,pz-.067) for px,py,pz in p],style)
            timber(b,(x,y0,ridge+.089),(x+side*eaves,y0,wall+.064),.031,.042,"dark")
    for end in (-1,1):
        yy=y+end*(d/2-.03)
        rows=math.ceil((ridge-wall)/.218)
        for i in range(rows):
            lo=wall+(ridge-wall)*i/rows
            hi=wall+(ridge-wall)*(i+1)/rows-.008
            r0=(w/2)*max(.009,1-(lo-wall)/(ridge-wall))
            r1=(w/2)*max(.009,1-(hi-wall)/(ridge-wall))
            points=[(x-r0,yy,lo),(x+r0,yy,lo),(x+r1,yy,hi),(x-r1,yy,hi)]
            back=[(px,py-end*.155,pz) for px,py,pz in points]
            b.hexa(points+back,"greenx" if style=="rust" else "woodx")
    for side in (-1,1):
        timber(b,(x+side*eaves,y-extent,wall+.012),(x+side*eaves,y+extent,wall+.012),
               .183,.142,"dark")
    timber(b,(x,y-extent,ridge+.095),(x,y+extent,ridge+.095),.139,.125,"dark")


def spire(b,x,y,ridge):
    start=ridge-.54
    for side_x in (-1,1):
        for side_y in (-1,1):
            px=x+side_x*.584
            py=y+side_y*.584
            timber(b,(px,py,start),(px,py,ridge+1.08),.143,.133,"dark")
    for side in (-1,1):
        for z in (ridge+.18,ridge+.97):
            timber(b,(x-.64,y+side*.63,z),(x+.64,y+side*.63,z),.123,.111,"wood")
            timber(b,(x+side*.63,y-.64,z),(x+side*.63,y+.64,z),.123,.111,"wood")
    b.lathe((x,y,ridge+.68),Z,[(0,0),(.286,0),(.288,.09),(.22,.15),(.16,.42),(.10,.44),(0,.44)],
            "steel",28)
    hip_roof(b,x,y,.81,.81,ridge+1.02,ridge+2.42,"rust")
    timber(b,(x,y,ridge+2.33),(x,y,ridge+2.88),.083,.078,"dark")
    timber(b,(x-.216,y,ridge+2.70),(x+.216,y,ridge+2.70),.067,.064,"dark")


def garage_details(b):
    for x in (-8.4,8.4):
        for j in range(3):
            crate(b,x,6.53+j*.96,BASE,1.04,.87,.85)
        b.lathe((x,3.99,BASE),Z,[(.31,0),(.34,.035),(.34,.87),(.314,.921)],
                "blue",26)
        for z in (.119,.81):
            b.disc((x,3.99,BASE+z),Z,.353,.054,"steel",26)
