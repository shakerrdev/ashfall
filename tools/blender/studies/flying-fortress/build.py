import argparse
import math
from pathlib import Path
import sys
import bmesh
import bpy
from mathutils import Matrix, Vector

parser = argparse.ArgumentParser()
parser.add_argument("output", type=Path)
parser.add_argument("stage", choices=("blockout", "detail"))
parser.add_argument("--views", nargs="+",
                    choices=("front","side","rear","overhead","cargo"))
args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
out = args.output.resolve()
detail = args.stage == "detail"
out.joinpath("renders").mkdir(parents=True, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = "METRIC"
scene.unit_settings.scale_length = 1.0

def collection(name):
    result = bpy.data.collections.new(name)
    scene.collection.children.link(result)
    return result

deck_col = collection("01 Cargo deck")
cab_col = collection("02 Flight cabin")
gear_col = collection("03 Landing gear")
studio = collection("90 Review studio")
active = deck_col

def material(name, color, roughness, metal=0, worn=None, scale=12):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    bsdf = nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metal
    if detail and worn:
        coords = nodes.new("ShaderNodeTexCoord")
        noise = nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = scale
        noise.inputs["Detail"].default_value = 4
        noise.inputs["Roughness"].default_value = 0.72
        links.new(coords.outputs["Object"], noise.inputs["Vector"])
        ramp = nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].position = 0.24
        ramp.color_ramp.elements[0].color = (*worn, 1)
        ramp.color_ramp.elements[1].position = 0.59
        ramp.color_ramp.elements[1].color = (*color, 1)
        links.new(noise.outputs["Fac"], ramp.inputs[0])
        links.new(ramp.outputs[0], bsdf.inputs["Base Color"])
        grain = nodes.new("ShaderNodeTexNoise")
        grain.inputs["Scale"].default_value = 97
        links.new(coords.outputs["Object"], grain.inputs["Vector"])
        bump = nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.19
        bump.inputs["Distance"].default_value = 0.012
        links.new(grain.outputs["Fac"], bump.inputs["Height"])
        links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat

clay = material("Blockout | Frame", (.25, .31, .34), .72)
pale = material("Blockout | Volume", (.54, .58, .58), .74)
warm = material("Blockout | Access", (.58, .38, .23), .71)
steel = material("Frame | weathered gunmetal", (.085, .105, .096), .59, .58, (.21, .085, .043), 6)
bare = material("Hardware | dull zinc", (.35, .39, .38), .43, .77, (.15, .12, .09))
teal = material("Paint | faded petrol blue", (.074, .254, .253), .57, .41, (.27, .104, .047), 8)
olive = material("Paint | dry field green", (.229, .258, .123), .62, .31, (.24, .12, .057), 8)
primer = material("Paint | red oxide", (.32, .097, .052), .61, .32, (.17, .086, .044), 9)
cream = material("Paint | dirty ivory", (.65, .585, .379), .62, .28, (.29, .164, .071), 11)
yellow = material("Marking | amber", (.9, .53, .096), .55, .28, (.34, .146, .045), 16)
rubber = material("Rubber | aged black", (.033, .04, .039), .86, 0, (.084, .077, .063))
glass = material("Glazing | smoked blue", (.049, .128, .163), .22, .45)
wood = [material(f"Deck | salvaged plank {i+1}", c, .85, 0, (.12, .076, .043), 9)
        for i, c in enumerate(((.30,.239,.147),(.39,.30,.177),(.26,.205,.135),(.34,.26,.176)))]
rotor_mat = material("Rotor | graphite grey", (.082, .097, .095), .45, .35, (.19,.15,.115))
lit = material("Lens | amber glass", (.9, .34, .044), .22, .15)
back = material("Lens | red glass", (.54, .035, .021), .24, .15)
if not detail:
    steel = bare = rubber = rotor_mat = clay
    teal = olive = primer = cream = pale
    yellow = lit = back = warm
    wood = [clay]

def mesh(name, verts, faces, mat, origin=(0, 0, 0), bevel=0):
    data = bpy.data.meshes.new(name)
    data.from_pydata([Vector(point) - Vector(origin) for point in verts], [], faces)
    bm = bmesh.new()
    bm.from_mesh(data)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(data)
    bm.free()
    data.update()
    obj = bpy.data.objects.new(name, data)
    active.objects.link(obj)
    obj.location = origin
    data.materials.append(mat)
    if bevel:
        modifier = obj.modifiers.new("Edge radius", "BEVEL")
        modifier.width = bevel
        modifier.segments = 2
        modifier = obj.modifiers.new("Corner normals", "WEIGHTED_NORMAL")
        modifier.keep_sharp = True
    return obj

box_faces = [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]

def box(name, pos, size, mat, bevel=0, basis=None, origin=None):
    verts = []
    center = Vector(pos)
    for x, y, z in ((-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),
                    (-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)):
        offset = Vector((x*size[0]/2,y*size[1]/2,z*size[2]/2))
        verts.append(center + (basis @ offset if basis else offset))
    return mesh(name, verts, box_faces, mat, pos if origin is None else origin, bevel)

def beam(name, a, b, width, depth, mat, bevel=0):
    delta = Vector(b) - Vector(a)
    basis = delta.to_track_quat("Z", "Y").to_matrix()
    return box(name, (Vector(a) + Vector(b))/2, (width, depth, delta.length), mat, bevel, basis)

def tube(name, a, b, radius, mat, sides=12, taper=None):
    a, b = Vector(a), Vector(b)
    basis = (b-a).to_track_quat("Z", "Y").to_matrix()
    taper = radius if taper is None else taper
    verts = [point + basis @ Vector((r*math.cos(2*math.pi*i/sides),
              r*math.sin(2*math.pi*i/sides), 0))
             for point,r in ((a,radius),(b,taper)) for i in range(sides)]
    faces = [tuple(reversed(range(sides))), tuple(range(sides, sides*2))]
    faces += [(i,(i+1)%sides,(i+1)%sides+sides,i+sides) for i in range(sides)]
    return mesh(name, verts, faces, mat, (a+b)/2)

def loft(name, x, rings, mat, bevel=0):
    verts = [(x+dx,y,z) for y,w,lo,hi in rings
             for dx,z in ((-w*.74,lo),(w*.74,lo),(w,lo+min(.21,(hi-lo)*.27)),
                          (w,hi-min(.28,(hi-lo)*.32)),(w*.68,hi),(-w*.68,hi),
                          (-w,hi-min(.28,(hi-lo)*.32)),(-w,lo+min(.21,(hi-lo)*.27)))]
    end = len(verts)-8
    faces = [tuple(range(8)),tuple(range(end,end+8))]
    faces += [(a+i,a+(i+1)%8,a+(i+1)%8+8,a+i+8)
              for a in range(0,end,8) for i in range(8)]
    return mesh(name, verts, faces, mat, (x,rings[0][0],rings[0][2]), bevel)

def panel(name, corners, direction, mat, depth=.035):
    return mesh(name, corners + [Vector(p) + depth*Vector(direction) for p in corners],
                box_faces, mat, corners[0], .012 if detail else 0)

def group(name, origin):
    obj = bpy.data.objects.new(name, None)
    active.objects.link(obj)
    obj.location = origin
    obj.empty_display_size = .35
    return obj

def set_parent(objects, root):
    root_matrix = Matrix.Translation(root.location)
    for obj in objects:
        obj.parent = root
        obj.matrix_parent_inverse = root_matrix.inverted()

def stencil(name, text, pos, rotation, size, mat):
    data = bpy.data.curves.new(name, "FONT")
    data.body = text
    data.size = size
    data.align_x = "CENTER"
    obj = bpy.data.objects.new(name, data)
    obj.location = pos
    obj.rotation_euler = rotation
    active.objects.link(obj)
    data.materials.append(mat)
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.convert(target="MESH")
    obj.select_set(False)

# +Y is the nose. Reserve the middle for a straight-through loading path.
for side in (-1, 1):
    x = side*2.85
    box("Deck side girder", (x,.05,1.52), (.28,12.25,.62), steel, .045)
    box("Deck lower flange", (x,.05,1.22), (.39,12.26,.105), bare, .018)
    box("Walkway tread", (side*2.57,.02,1.93), (.6,12.22,.13), olive, .023)
    for y in (-5.85,-4.40,-2.95,-1.45,.05,1.55,3.05,4.52,5.95):
        if abs(abs(y)-5.25)<.78:
            continue
        tube("Rail upright", (x,y,1.94),(x,y,2.95),.053,steel)
    for a,b in ((-4.42,4.51),(-6.07,-5.88),(5.91,6.17)):
        tube("Modular rail top",(x,a,2.95),(x,b,2.95),.059,yellow)
        tube("Modular rail middle",(x,a,2.47),(x,b,2.47),.037,steel)
        for y in (a,b):
            tube("Rail end post",(x,y,1.94),(x,y,2.95),.053,steel)
    if detail:
        for i in range(5):
            y = -3.72 + 1.74*i
            box("Scab plate on side girder",(side*3.014,y,1.53),(.052,1.21,.36),
                (teal,primer,olive,teal,cream)[i],.027)
            for dy in (-.46,.46):
                for z in (1.42,1.65):
                    tube("Side girder fastener",(side*3.037,y+dy,z),(side*3.073,y+dy,z),.038,bare,6)
            beam("Underdeck diagonal",(side*2.74,y-.8,1.27),
                 (-side*.42,y+.75,1.27),.15,.095,steel,.01)
for y in (-5.97,-4.82,-3.35,-1.70,0,1.70,3.35,4.82,5.97):
    box("Deck transverse channel",(0,y,1.64),(5.82,.21,.28),steel,.026)
for i in range(22 if detail else 1):
    if detail:
        x = (i-10.5)*.216
        pieces = ((-3.1,5.92),(2.99,6.2)) if i%2 else ((-2.99,6.2),(3.1,5.92))
    else:
        x, pieces = 0, ((0,12.2),)
    for j,(y,length) in enumerate(pieces):
        box("Interleaved cargo decking",(x,y,1.9),(.209 if detail else 4.75,length,.17),
            wood[(i*3+j)%len(wood)],.018 if detail else .02)

for s in (-1,1):
    for y in (-4.2,-2.1,0,2.1,4.2):
        box("Flush cargo rail",(s*1.95,y,2.000),(.092,1.78,.036),steel,.012)
        if detail:
            for d in (-.68,0,.68):
                tube("Tie-down socket",(s*1.95,y+d,2.014),(s*1.95,y+d,2.025),.029,rubber,10)
    box("Tool locker",(s*2.52,2.7,2.28),(.50,1.67,.62),teal if s>0 else primer,.063)
    if detail:
        for y in (2.18,3.22):
            box("Locker cap strap",(s*2.52,y,2.61),(.51,.073,.068),bare,.013)

hinge_x, hinge_y, hinge_z = (0,-6.10,1.98)
ramp_root = group("ASH_FF_Ramp_Hinge", (hinge_x,hinge_y,hinge_z))
before = set(active.objects)
box("Tail ramp skin",(0,-7.03,1.82),(3.13,1.89,.16),olive,.038)
for s in (-1,1):
    box("Ramp edge beam",(s*1.51,-7.03,1.89),(.13,1.88,.21),yellow,.014)
for y in (-6.29,-6.59,-6.89,-7.19,-7.49,-7.79):
    box("Ramp traction cleat",(0,y,1.925),(2.86,.074,.061),steel,.009)
set_parent(set(active.objects)-before, ramp_root)
for x in (-1.20,0,1.20):
    tube("Ramp hinge knuckle",(x-.15,-6.11,1.98),(x+.15,-6.11,1.98),.115,bare)
for s in (-1,1):
    box("Ramp cheek",(s*2.36,-5.91,2.21),(1.05,.41,.53),steel,.03)
    box("Tail position lamp",(s*2.36,-6.14,2.25),(.31,.094,.16),back,.023)
    if detail:
        for i in range(4):
            box("Rear threshold stripe",(s*(1.79+i*.23),-6.144,2.37),(.11,.018,.18),
                yellow,.005,Matrix.Rotation(.35*s,3,"Y"))

active = cab_col
loft("Flight cabin | lower shell",0,[(4.38,1.29,1.88,2.24),
     (5.40,1.37,1.84,2.28),(7.5,1.37,1.7,2.95),(8.44,.78,1.95,2.68)],teal,.052)
loft("Flight cabin | overhanging roof",0,[(4.72,1.25,4.09,4.44),
     (5.08,1.39,4.07,4.48),(7.10,1.35,4.02,4.44),(7.49,.97,3.96,4.30)],cream,.047)
for s in (-1,1):
    tube("Cabin sill strut",(s*.95,6.0,1.06),(s*1.1,7.37,1.77),.117,steel)
    tube("Cabin sill strut",(s*2.42,5.80,1.47),(s*.95,6.58,1.71),.126,steel)
    for y in (4.92,5.92,7.37):
        top = (s*(1.23 if y<7 else 1.02), y if y<7 else 7.13, 4.12)
        low = (s*1.34,y,2.86)
        beam("Sightline frame",low,top,.122,.128,steel,.017)
    for ya,yb in ((5.05,5.81),(6.03,7.21)):
        panel("Flight cabin | side light",[(s*1.32,ya,2.98),(s*1.32,yb,2.98),
              (s*(1.23 if yb<7 else 1.075),yb-.06,4.06),(s*1.23,ya,4.06)],(s,0,0),glass)
    panel("Flight cabin | side sill skin",[(s*1.31,4.8,2.19),(s*1.34,7.46,2.55),
          (s*1.34,7.46,2.96),(s*1.31,4.8,2.99)],(s,0,0),teal)
    panel("Flight cabin | raked windshield",[(s*.055,8.07,2.82),
          (s*1.22,7.58,2.86),(s*.98,7.17,4.05),(s*.055,7.40,4.13)],(0,1,0),glass)
    beam("Windscreen top seal",(s*.02,7.44,4.13),(s*1.02,7.17,4.05),.10,.10,steel,.012)
    beam("Windscreen sill seal",(s*.02,8.11,2.83),(s*1.25,7.60,2.9),.09,.10,steel,.012)
    box("Nose flood light",(s*.47,8.411,2.38),(.31,.13,.20),lit,.03)
    box("Aft bulkhead upright",(s*1.04,4.78,3.48),(.47,.17,1.22),teal,.033)
    if detail:
        box("Side repair skin",(s*1.386,6.39,2.57),(.047,.89,.53),primer if s<0 else olive,.038)
        for y in (5.38,5.54,5.70,5.86):
            box("Nose side grille",(s*1.388,y,2.27),(.052,.073,.235),steel,.007)
        box("Seat cushion",(s*.62,5.97,2.48),(.55,.55,.13),rubber,.06)
        beam("Seat back",(s*.62,5.73,2.53),(s*.62,5.61,3.25),.59,.13,olive,.07)
        box("Analog console",(s*.59,7.18,2.93),(.99,.48,.23),steel,.045)
        for d in (-.28,-.10,.08,.26):
            tube("Instrument bezel",(s*.59+d,7.11,3.035),(s*.59+d,7.11,3.065),.059,bare,14)
            tube("Instrument face",(s*.59+d,7.11,3.065),(s*.59+d,7.11,3.074),.047,rubber,14)
        tube("Control stick",(s*.60,6.41,2.26),(s*.62,6.36,2.99),.028,steel)
beam("Windscreen center mullion",(0,8.12,2.81),(0,7.45,4.15),.13,.14,steel,.018)
box("Cockpit access step",(0,4.33,2.10),(1.29,.34,.19),yellow,.029)
box("Rear doorway header",(0,4.78,4.031),(1.78,.167,.16),steel,.02)
if detail:
    box("Roof patch",(0,5.78,4.494),(1.66,1.23,.043),olive,.023)
    tube("Antenna foot",(0,5.18,4.47),(0,5.18,4.55),.099,steel)
    tube("Short whip",(0,5.18,4.55),(.12,5.29,4.78),.018,bare,8)
    stencil("Deck direction mark","LOAD  /  KEEP CLEAR",(0,-4.70,2.002),(0,0,0),.33,cream)
# The nacelles are separate subassemblies and not donor helicopter cockpits.
for station, y, offset, hub_z in (("F",5.23,6.12,4.98),("A",-5.25,6.79,5.15)):
    for label,sign in (("L",-1),("R",1)):
        key = f"{station}{label}"
        x = offset*sign
        in_x = x-sign*1.07
        active = collection(f"04 {key} nacelle and rotor")
        nacelle = group(f"ASH_FF_Nacelle_{key}", (x,y,1.56))
        before = set(active.objects)
        shell = (teal if station=="F" else olive) if sign>0 else (olive if station=="F" else teal)
        loft(f"{key} | engine cabin shell",x,
             [(y-1.6,.72,1.63,3.21),(y-1.26,1.04,1.56,3.52),
              (y+.96,1.07,1.61,3.57),(y+1.57,.79,1.75,3.22)],shell,.065)
        loft(f"{key} | drive cover",x,[(y-.85,.63,3.48,4.21),
             (y-.60,.76,3.49,4.34),(y+.55,.76,3.49,4.34),(y+.86,.57,3.45,4.17)],cream,.047)
        tube(f"{key} | static mast collar",(x,y,4.27),(x,y,hub_z-.245),.34,steel,20,taper=.24)
        tube(f"{key} | mast spindle",(x,y,hub_z-.4),(x,y,hub_z-.145),.141,bare,16)
        box(f"{key} | inward service door",(in_x,y+.18,2.52),(.115,1.00,1.30),
            primer if sign>0 else cream,.049)
        box(f"{key} | cabin threshold",(in_x-sign*.10,y+.18,1.94),(.31,1.11,.12),yellow,.018)
        if detail:
            box(f"{key} | service door vent",(in_x-sign*.061,y+.10,2.85),(.065,.65,.27),steel,.029)
            for d in (-.20,-.10,0,.10,.20):
                box(f"{key} | vent grille",(in_x-sign*.097,y+.10+d,2.85),(.05,.037,.255),bare,.004)
            tube(f"{key} | service door pull",(in_x-sign*.094,y+.51,2.28),
                 (in_x-sign*.094,y+.51,2.57),.034,bare)
            for dy in (-.32,.51):
                box(f"{key} | hinge bracket",(in_x-sign*.075,y+dy,2.18),(.061,.16,.12),steel,.015)
            box(f"{key} | outboard access plate",(x+sign*1.067,y-.18,2.59),
                (.085,1.68,1.02),cream if sign>0 else primer,.085)
            for d in (-.59,.63):
                for z in (2.24,2.94):
                    tube(f"{key} | captive cover fastener",(x+sign*1.103,y+d,z),
                         (x+sign*1.149,y+d,z),.039,steel,6)
            rot = (math.pi/2,0,sign*math.pi/2)
            stencil(f"{key} | station stencil",key,(x+sign*1.119,y-.19,2.53),rot,.32,
                    steel if sign>0 else cream)
            for d in (-.22,.04,.30):
                box(f"{key} | nose louver",(x+d,y+1.542,2.39),(.127,.12,.43),steel,.015)
            for d in (-.24,.24):
                tube(f"{key} | exhaust collar",(x+d,y-1.32,2.86),(x+d,y-1.68,2.86),.128,steel,18)
                tube(f"{key} | exhaust rim",(x+d,y-1.65,2.86),(x+d,y-1.73,2.86),.145,bare,18)
                tube(f"{key} | exhaust throat",(x+d,y-1.733,2.86),(x+d,y-1.736,2.86),.114,rubber,18)
            for d in (-.52,.52):
                box(f"{key} | wraparound drive strap",(x,y+d,4.349),(1.04,.094,.069),bare,.019)
            box(f"{key} | electrical junction",(x+sign*.68,y-.52,3.71),(.19,.42,.29),primer,.031)
            tube(f"{key} | return conduit",(x+sign*.77,y-.52,3.72),
                 (x+sign*.93,y-.70,3.20),.034,steel)
        set_parent(set(active.objects)-before, nacelle)

        pivot = (x,y,hub_z)
        hub = tube(f"ASH_FF_Rotor_{key}", (x,y,hub_z-.14), (x,y,hub_z+.16),
                   .335,steel,24)
        # Rotation is around the mid-plane of the three blade roots.
        shift = Vector(pivot) - hub.location
        for vert in hub.data.vertices:
            vert.co -= shift
        hub.location = pivot
        hub["axis"] = "local +Z"
        hub["layout_rotation"] = "CW" if (sign>0) == (station=="F") else "CCW"
        parts = [hub]
        phase = (23 if station=="F" else 44) + (38 if sign>0 else 0)
        for i in range(3):
            angle = math.radians(phase+120*i)
            basis = Matrix.Rotation(angle,3,"Z")
            def blade_prism(name, outline, mat, offset_z=0):
                verts = [Vector(pivot)+basis @ Vector((r,t,z))
                         for z in (-.061+offset_z,.043+offset_z) for r,t in outline]
                return mesh(name,verts,box_faces,mat,pivot)
            parts.append(blade_prism("Blade spar",
                ((.36,-.09),(.99,-.18),(.99,.16),(.36,.09)),bare))
            parts.append(blade_prism("Rotor blade",
                ((.87,-.18),(4.38,-.31),(4.38,.14),(.87,.175)),rotor_mat,.009))
            parts.append(blade_prism("High visibility blade tip",
                ((4.38,-.31),(4.69,-.225),(4.69,.105),(4.38,.14)),yellow))
        if detail:
            parts.append(tube("Hub cap",(x,y,hub_z+.145),(x,y,hub_z+.238),.21,bare,18))
            for i in range(6):
                a = math.tau*i/6
                px,py = x+.246*math.cos(a),y+.246*math.sin(a)
                parts.append(tube("Hub retaining nut",(px,py,hub_z+.15),(px,py,hub_z+.202),
                                  .029,bare,6))
        for obj in parts:
            obj.select_set(True)
        bpy.context.view_layer.objects.active = hub
        bpy.ops.object.join()
        hub.select_set(False)

        active = deck_col
        sternward = -1 if station=="F" else 1
        beam(f"{key} | swept inboard brace",(sign*2.85,y+sternward*2.02,1.29),
             (x-sign*.62,y+sternward*.51,1.60),.145,.17,steel,.025)
        if detail:
            box(f"{key} | frame saddle",(sign*2.93,y+sternward*1.87,1.39),
                (.18,.44,.51),bare,.027)
        for dy in (-.52,.65):
            beam(f"{key} | upper outrigger chord",(sign*2.85,y+dy,1.72),
                 (x,y+dy,1.72),.16,.19,steel,.023)
            beam(f"{key} | lower outrigger chord",(sign*2.83,y+dy,1.22),
                 (x,y+dy,1.58),.125,.14,steel,.02)
            beam(f"{key} | diagonal outrigger brace",(sign*3.35,y+dy,1.30),
                 (x-sign*.6,y+dy,1.75),.095,.10,bare,.01)
            tube(f"{key} | gangway handrail",(sign*2.88,y+dy,2.91),
                 (in_x,y+dy,2.91),.046,yellow)
            for px in (sign*2.91,in_x):
                tube(f"{key} | gangway handrail post",(px,y+dy,1.93),(px,y+dy,2.92),
                     .046,steel)
        mid = (sign*2.88+in_x)/2
        if detail:
            count = 10
            step = abs(in_x-sign*2.88)/count
            for index in range(count):
                px = sign*2.88+sign*(index+.5)*step
                box(f"{key} | gangway cross-tread",(px,y+.060,1.92),(step-.016,1.09,.12),
                    bare if index in (0,count-1) else olive,.011)
        else:
            box(f"{key} | gangway floor",(mid,y+.060,1.92),(abs(in_x-sign*2.88),1.09,.12),
                olive,.014)
        active = gear_col
        wheel_x = x-sign*.37
        wheel_y = y-(.32 if station=="F" else .21)
        beam(f"{key} | welded A-arm",(x-sign*.72,y+.73,1.67),
             (wheel_x,wheel_y,.70),.142,.177,steel,.025)
        beam(f"{key} | welded A-arm",(x-sign*.92,y-.82,1.67),
             (wheel_x,wheel_y,.70),.145,.162,steel,.025)
        tube(f"{key} | oleo body",(x,y+.05,1.72),(wheel_x,wheel_y,.77),.127,olive)
        tube(f"{key} | exposed strut",(wheel_x,wheel_y,.66),(x-sign*.2,y-.13,1.18),.067,bare)
        tube(f"{key} | axle",(wheel_x-.42,wheel_y,.56),(wheel_x+.42,wheel_y,.56),.087,steel)
        for dx in ((-.27,.27) if station=="A" else (0,)):
            tx = wheel_x+dx
            tire = tube(f"{key} | tire",(tx-.15,wheel_y,.56),(tx+.15,wheel_y,.56),
                        .56,rubber,32 if detail else 16)
            bevel = tire.modifiers.new("Tyre shoulder","BEVEL")
            bevel.width = .077
            bevel.segments = 3
            if detail:
                for s in (-1,1):
                    tube(f"{key} | wheel dish",(tx+s*.149,wheel_y,.56),
                         (tx+s*.182,wheel_y,.56),.326,bare,24)
                    tube(f"{key} | axle end",(tx+s*.18,wheel_y,.56),
                         (tx+s*.235,wheel_y,.56),.135,steel,12)
                for i in range(20):
                    a = math.tau*i/20
                    py,pz = wheel_y+.548*math.sin(a),.56+.548*math.cos(a)
                    box(f"{key} | tread shoe",(tx,py,pz),(.18,.105,.023),
                        rubber,.008,Matrix.Rotation(-a,3,"X"))

active = studio
floor = material("Studio | warm concrete",(.192,.211,.205),.94)
ground = box("Studio ground",(0,0,-.17),(2600,2600,.29),floor)
world = bpy.data.worlds.new("Soft overcast")
world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (.58,.67,.77,1)
world.node_tree.nodes["Background"].inputs[1].default_value = .33
scene.world = world

def light(name, pos, size, power, color):
    data = bpy.data.lights.new(name,"AREA")
    data.shape = "DISK"
    data.size = size
    data.energy = power
    data.color = color
    obj = bpy.data.objects.new(name,data)
    studio.objects.link(obj)
    obj.location = pos
    obj.rotation_euler = (-obj.location).to_track_quat("-Z","Y").to_euler()

light("Warm soft key",(-9,9,16),13,3900,(1,.86,.68))
light("Cool broad fill",(12,3,11),15,2600,(.72,.83,1))
light("Rear bounce",(1,-12,13),10,3400,(.92,.93,1))

camera_specs = {
    "front": ((18,24,17), (0,.25,2.72), 28.9),
    "side": ((32,-.1,2.68), (0,-.1,2.68), 22.0),
    "rear": ((-18,-25,19), (0,-.15,2.81), 29.0),
    "overhead": ((0,0,35),(0,0,0),25.1),
    "cargo": ((-.85,-8.55,5.25), (0,1.8,2.30), None),
}
cameras = {}
for key,(pos,target,ortho) in camera_specs.items():
    data = bpy.data.cameras.new(key.title())
    data.clip_end = 3600
    cam = bpy.data.objects.new(key.title(),data)
    studio.objects.link(cam)
    cam.location = pos
    cam.rotation_euler = ((Vector(target)-cam.location).to_track_quat("-Z","Y").to_euler()
                          if key!="overhead" else (0,0,0))
    if ortho:
        data.type = "ORTHO"
        data.ortho_scale = ortho
    else:
        data.lens = 29
    cameras[key] = cam

scene.render.engine = "CYCLES"
scene.cycles.samples = 18
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 5
scene.render.resolution_percentage = 100
scene.render.threads_mode = "FIXED"
scene.render.threads = 3
scene.render.image_settings.file_format = "JPEG"
scene.render.image_settings.quality = 91
scene.view_settings.view_transform = "AgX"

def setup_view(key):
    scene.camera = cameras[key]
    ground.hide_render = key=="side"
    scene.render.resolution_x = 1100
    scene.render.resolution_y = 1030 if key=="overhead" else (540 if key=="side" else 690)
    scene.render.filepath = f"//renders/{args.stage}-{key}.jpg"

for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type == "VIEW_3D":
            space = area.spaces.active
            space.overlay.show_overlays = False
            space.region_3d.view_distance = 31.5
            space.region_3d.view_location = (0,0,2.27)
            space.region_3d.view_rotation = cameras["front"].rotation_euler.to_quaternion()
            space.shading.color_type = "MATERIAL"

setup_view("front")
filename = "Flying-Fortress.blend" if detail else "Flying-Fortress-Blockout.blend"
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(out/filename))

if detail:
    for obj in scene.objects:
        obj.select_set(obj.type in {"MESH","EMPTY"} and studio not in obj.users_collection)
    bpy.ops.export_scene.fbx(filepath=str(out/"Flying-Fortress.fbx"), use_selection=True,
        global_scale=1, apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS",
        axis_forward="-Y", axis_up="Z", object_types={"MESH","EMPTY"},
        use_mesh_modifiers=True, bake_anim=False)
    bpy.ops.object.select_all(action="DESELECT")

for key in args.views or cameras:
    setup_view(key)
    bpy.ops.render.render(write_still=True)
