import math

from mathutils import Matrix, Vector

import bathmobile_geometry as original
from mesh_kit import bake, bevel, temp_object

X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)


def rounded(builder, center, size, material, radius=0.01, rotation=None):
    part = temp_object("Formed panel", lambda b: b.box(center, size, material, rot=rotation))
    bevel(part, radius, 2, 34)
    builder.absorb(bake(part), material)


def tub(builder, d):
    rear, front = d["tub_rear_y"], d["tub_front_y"]
    # One continuous wall turns over at the rim and into the basin.
    sections = [
        (.505, rear+.24, front-.115, .165, .420, "Enamel"),
        (.535, rear+.21, front-.095, .184, .430, "Enamel"),
        (.551, rear+.18, front-.079, .188, .456, "Enamel"),
        (.569, rear+.112, front-.056, .198, .535, "Enamel"),
        (.608, rear+.027, front-.013, .219, .907, "Enamel"),
        (.623, rear+.005, front+.006, .228, .947, "Rim"),
        (.644, rear-.019, front+.020, .243, .948, "Rim"),
        (.651, rear-.028, front+.028, .249, .964, "Rim"),
        (.649, rear-.027, front+.026, .243, .985, "Rim"),
        (.634, rear-.013, front+.011, .230, 1.001, "Rim"),
        (.586, rear+.041, front-.044, .200, .999, "Rim"),
        (.566, rear+.066, front-.067, .191, .983, "Basin"),
        (.560, rear+.078, front-.077, .183, .952, "Basin"),
        (.521, rear+.183, front-.128, .163, .636, "Basin"),
        (.483, rear+.237, front-.172, .148, .515, "Basin"),
        (.450, rear+.284, front-.212, .136, .481, "Basin"),
        (.415, rear+.309, front-.241, .123, .474, "Basin"),
    ]
    rings = [[builder.bm.verts.new((x, y, z)) for x, y in
              original._rounded_outline(width, y0, y1, radius, steps=10)]
             for width, y0, y1, radius, z, _ in sections]
    for lower, upper, section in zip(rings, rings[1:], sections):
        size = len(lower)
        for i in range(size):
            j = (i + 1) % size
            material = section[-1]
            if material == "Enamel" and i not in (21, 43):
                material = "Rim"
            builder.face([lower[i], lower[j], upper[j], upper[i]], material, True)
    builder.face(list(reversed(rings[0])), "Rim", False)
    builder.face(rings[-1], "Basin", False)

    builder.lathe((.286, -.405, .475), Z, [(0, .002), (.027, .002), (.040, .006),
                                           (.041, .011), (.034, .016), (0, .012)], "Alloy", 28)
    for i in range(6):
        angle = math.tau*i/6
        builder.disc((.286+.021*math.cos(angle), -.405+.021*math.sin(angle), .488),
                     Z, .004, .002, "Engine", 8)
    for side in (-1, 1):
        for y in (-1.43, -.405):
            rounded(builder, (side*.475, y, .410), (.126, .18, .056), "Tire", .013)
            builder.box((side*.49, y, .385), (.155, .195, .027), "FrameGrey")
            for yy in (y-.059, y+.059):
                builder.disc((side*.507, yy, .369), Z, .014, .012, "Alloy", 6)
    # The original Ashfall bathtub has two tap knobs at the rear.
    builder.bent([(0, -1.657, .991), (0, -1.657, 1.139), (0, -1.530, 1.139),
                  (0, -1.509, 1.092)], .018, "Alloy", .036, 12, caps=False)
    builder.lathe((0, -1.653, .990), Z, [(.036, 0), (.036, .012), (.021, .021)], "Alloy", 20)
    for side in (-1, 1):
        x = side*.079
        builder.disc((x, -1.643, 1.020), Z, .027, .044, "Alloy", 20)
        builder.box((x, -1.642, 1.054), (.057, .018, .013), "Alloy")
        builder.disc((x, -1.642, 1.063), Z, .011, .005, "Red" if side < 0 else "Green", 12)


def chassis(builder, d):
    original._chassis(builder, d)
    for side in (-1, 1):
        x = side*.465
        builder.bent([(x,-.32,.389), (side*.434,.28,.390), (side*.411,1.52,.400)],
                     .034, "FrameGrey", .08, 12)
        builder.tube((x,.68,.394), (side*.369,1.46,.658), .026, "FrameGrey")
        builder.tube((side*.398,1.47,.405), (side*.398,1.47,.744), .027, "FrameGrey")
        builder.tube((side*.433,1.472,.373),(side*.474,1.621,.373),.029,"FrameGrey",12)
        builder.box((side*.45, 1.633, .36), (.140,.036,.160), "Engine")
        for z in (.315,.405):
            builder.disc((side*.45,1.656,z), Y,.016,.012,"Alloy",8)
        for y in (d["wheel_front_y"], d["wheel_rear_y"]):
            builder.tube((0,y,.32),(side*.794,y,.32),.036,"Engine",12)
            builder.lathe((side*.662,y,.32), (side,0,0), [(0,0),(.085,0),(.091,.027),
                              (.091,.045),(.073,.073),(0,.073)],"Rust",24)
            for offset in (-.175,.175):
                builder.tube((side*.43,y+offset,.385),(side*.664,y,.298),.020,"FrameGrey")
            top = Vector((side*.468,y+.067,.542 if y>0 else .49))
            bottom = Vector((side*.629,y+.067,.329))
            builder.tube(bottom, top, .016, "Alloy", 12)
            builder.tube(bottom,bottom.lerp(top,.56),.028,"Engine", 12)
            builder.sweep([bottom.lerp(top,.12+.77*j/48)+
                           Vector((.035*math.cos(j*math.tau/8),.035*math.sin(j*math.tau/8),0))
                           for j in range(49)],.006,"Rust",7)
        # Side pipes tuck under the basin, where the archive silhouette shows a rail.
        builder.bent([(side*.276,.54,.456), (side*.453,.435,.387),
                      (side*.504,.295,.324), (side*.53,-.40,.301), (side*.53,-.76,.299)],
                     .027,"Rust",.075,12)
        builder.lathe((side*.53,-.677,.300),Y,[(.028,-.085),(.055,-.059),(.059,-.035),
                              (.059,.19),(.052,.213),(.027,.235)],"Alloy",24)
        builder.lathe((side*.53,-.775,.299),Y,[(.023,-.113),(.031,-.112),(.033,-.074),
                               (.029,.12)],"Engine",20,True,False,False)
    for y in (.40, .90, 1.5):
        builder.tube((-.425,y,.394),(.425,y,.394),.032,"FrameGrey",12)
    builder.tube((-.50,1.61,.374),(.50,1.61,.374),.031,"FrameGrey",12)
    tray=Vector((0,.086,.254))
    rounded(builder,tray,(.946,.362,.024),"Engine",.008)
    rounded(builder,(0,.247,.360),(.944,.024,.216),"FrameGrey",.008)
    for side in (-1,1):
        rounded(builder,(side*.486,.075,.348),(.026,.380,.196),"FrameGrey",.008)
        builder.tube((side*.464,.111,.255),(side*.438,.215,.387),.018,"FrameGrey")


def cockpit(builder, d):
    x, y = -d["seat_x"], d["seat_y"]
    rounded(builder,(x,y-.002,.521),(.420,.39,.085),"Engine",.026)
    rounded(builder,(x,y+.025,.575),(.385,.355,.072),"Seat",.027)
    back = Vector((x,y-.184,.758))
    recline = Matrix.Rotation(.23,3,"X")
    rounded(builder,back,(.386,.088,.455),"Engine",.033,recline)
    rounded(builder,back+recline@Vector((0,.047,.005)),(.354,.068,.411),"Seat",.030,recline)
    for i in range(5):
        rounded(builder,back+recline@Vector((0,.083,-.140+i*.072)),
                (.298,.020,.064),"Seat",.009,recline)
        rounded(builder,(x,y-.102+i*.058,.613),(.310,.049,.018),"Seat",.007)
    for side in (-1,1):
        xx=x+side*.157
        builder.tube((xx,y-.155,.537),(xx,y+.181,.535),.015,"Alloy",10)
        builder.bent([(xx,y-.082,.554),(xx,y-.039,.633),(x+side*.052,y+.053,.632)],
                     .014,"Ochre",.028,8)
    rounded(builder,(x+.018,y+.059,.637),(.069,.048,.021),"Alloy",.008)
    rounded(builder,(.090,-.178,.906),(.399,.057,.135),"FrameGrey",.016)
    for j,xx in enumerate((-.034,.090,.214)):
        builder.disc((xx,-.211,.912),Y,.051 if j==1 else .043,.020,"Alloy",32)
        radius=.040 if j==1 else .033
        builder.disc((xx,-.224,.912),Y,radius,.008,"Engine",32)
        for i in range(11):
            angle=math.radians(218-25.7*i)
            p=Vector((xx,-.230,.912))
            off=Vector((math.cos(angle),0,math.sin(angle)))*radius
            builder.tube(p+off*.74,p+off*.92,.0018,"Rim",5)
        angle=math.radians(68+42*j)
        builder.tube((xx,-.233,.912),(xx+radius*.8*math.cos(angle),-.233,.912+radius*.8*math.sin(angle)),
                     .0023,"Red",6)
    rounded(builder,(.061,-.177,.826),(.206,.043,.045),"Engine",.009)
    for x in (.005,.061,.118):
        builder.disc((x,-.201,.826),Y,.013,.020,"Alloy",12)
        builder.tube((x,-.213,.826),(x,-.238,.840),.005,"Engine",8)
    # Preserve the animated steering wheel and pedals from the base rig.
    sx, sy, sz = d["steering"]
    builder.tube((sx,-.069,.852),(sx,sy-.018,sz+.008),.022,"Engine",12)
    builder.bent([(.205,-.105,.802),(.205,-.187,.822),(.440,-.187,.822),(.440,-.105,.802)],
                 .014,"Alloy",.028,10)
    builder.tube((.255,-.188,.822),(.387,-.188,.822),.021,"Tire",12)


def hose(builder):
    corners = [Vector(p) for p in [(-.496,-.124,.895),(-.58,.075,1.24),
                                   (-.505,.294,.532),(-.272,.524,.546)]]
    points = []
    widths = []
    for i in range(145):
        t=i/144
        s=1-t
        points.append(corners[0]*s**3+corners[1]*3*s*s*t+corners[2]*3*s*t*t+corners[3]*t**3)
        widths.append(.024+.007*(.5+.5*math.cos(i*math.tau/4)))
    builder.sweep(points,.03,"Tire",12,radii=widths)
    for idx, nxt in ((0,6),(-1,-7)):
        builder.tube(points[idx],points[nxt],.036,"Alloy",18)


def engine(builder):
    rounded(builder,(0,.680,.549),(.480,.617,.292),"Engine",.035)
    rounded(builder,(0,.663,.421),(.378,.564,.094),"Rust",.022)
    rounded(builder,(0,.715,.717),(.362,.548,.123),"Alloy",.023)
    rounded(builder,(0,.710,.791),(.315,.484,.085),"Green",.024)
    for side in (-1,1):
        for j in range(4):
            y=.505+j*.123
            rounded(builder,(side*.215,y,.668),(.090,.091,.080),"Alloy",.013)
            builder.disc((side*.136,y,.838), Z,.012,.014,"Alloy",8)
            builder.bent([(side*.118,y-.032,.825),(side*.208,y-.028,.838),
                          (side*.276,y-.006,.726),(side*.229,y,.689)],.010,"Tire",.029,9)
        rounded(builder,(side*.239,.693,.583),(.067,.465,.092),"Alloy",.02)
        for z in (.653,.669,.685,.701):
            builder.box((side*.188,.717,z),(.042,.499,.008),"Alloy")
    builder.disc((.086,.850,.844),Z,.040,.026,"Rust",24)
    builder.disc((.086,.850,.858),Z,.031,.009,"Alloy",20)
    for x,z,r in ((0,.482,.105),(-.111,.644,.058),(.110,.665,.050)):
        builder.disc((x,1.015,z),Y,r,.043,"Rust",28)
        builder.disc((x,1.045,z),Y,r*.72,.012,"Alloy",20)
        builder.disc((x,1.057,z),Y,r*.28,.016,"Engine",12)
    builder.bent([(-.095,1.045,.651),(-.109,1.044,.716),(.103,1.044,.714),
                  (.168,1.044,.653),(.070,1.044,.404),(-.058,1.044,.401),(-.095,1.045,.651)],
                 .009,"Tire",.032,8)
    rounded(builder,(0,1.355,.562),(.686,.139,.464),"FrameGrey",.024)
    rounded(builder,(0,1.434,.559),(.587,.032,.359),"Mesh",.014)
    for i in range(19):
        builder.box(((i-9)*.029,1.455,.561),(.009,.014,.327),"Engine")
    for z in (.379,.745):
        builder.box((0,1.459,z),(.615,.021,.027),"Rust")
    for side in (-1,1):
        x=side*.311
        builder.box((x,1.450,.559),(.041,.032,.396),"FrameGrey")
        for z in (.391,.727):
            builder.disc((x,1.473,z),Y,.014,.013,"Alloy",6)
    builder.disc((.157,1.369,.802),Z,.038,.028,"Alloy",24)
    builder.bent([(0,1.298,.746),(0,1.180,.803),(0,1.063,.774),(0,.958,.727)],
                 .028,"Tire",.045,12)
    hose(builder)


def rear(builder):
    rounded(builder,(.260,-1.835,.765),(.364,.146,.328),"Red",.033)
    rounded(builder,(.260,-1.916,.765),(.279,.033,.246),"Red",.020)
    for angle in (-.71,.71):
        rounded(builder,(.260,-1.939,.765),(.024,.012,.242),"Rust",.004,
                Matrix.Rotation(angle,3,"Y"))
    builder.bent([(.164,-1.839,.912),(.164,-1.839,.964),(.347,-1.839,.964),(.347,-1.839,.913)],
                 .014,"Rust",.020,9)
    builder.disc((.387,-1.822,.932),Z,.031,.034,"Engine",16)
    for z in (.684,.849):
        builder.box((.261,-1.940,z),(.351,.022,.035),"FrameGrey")
        builder.box((.261,-1.958,z),(.064,.021,.054),"Alloy")
    for side in (-1,1):
        xx=side*.406
        rounded(builder,(xx,-1.806,.489),(.131,.072,.077),"Engine",.014)
        rounded(builder,(xx,-1.854,.489),(.108,.029,.056),"Red",.009)
        builder.box((xx+side*.028,-1.873,.490),(.030,.012,.048),"Amber")


def body(builder,d):
    chassis(builder,d)
    tub(builder,d)
    cockpit(builder,d)
    engine(builder)
    rear(builder)
