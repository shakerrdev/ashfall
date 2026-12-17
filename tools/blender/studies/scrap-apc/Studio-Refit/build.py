import bpy
import bmesh
import math
import sys
from pathlib import Path
from mathutils import Vector

OUT = Path(sys.argv[sys.argv.index("--") + 1])


def material(name, color, metal=0, rough=.72, rust=False):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    link = mat.node_tree.links.new
    shader = nodes.get("Principled BSDF")
    shader.inputs['Base Color'].default_value = (*color, 1)
    shader.inputs['Metallic'].default_value = metal
    shader.inputs['Roughness'].default_value = rough
    if rust:
        coordinates = nodes.new('ShaderNodeTexCoord')
        noise = nodes.new('ShaderNodeTexNoise')
        noise.inputs['Scale'].default_value = 4.2
        noise.inputs['Detail'].default_value = 5
        corrosion = nodes.new('ShaderNodeTexNoise')
        corrosion.inputs['Scale'].default_value = 32
        corrosion.inputs['Detail'].default_value = 3
        link(coordinates.outputs['Object'], noise.inputs['Vector'])
        link(coordinates.outputs['Object'], corrosion.inputs['Vector'])
        breakup = nodes.new('ShaderNodeMixRGB')
        breakup.inputs[0].default_value = .33
        link(noise.outputs['Fac'], breakup.inputs[1])
        link(corrosion.outputs['Fac'], breakup.inputs[2])
        ramp = nodes.new('ShaderNodeValToRGB')
        ramp.color_ramp.elements[0].position = .27
        ramp.color_ramp.elements[0].color = (.035, .018, .012, 1)
        ramp.color_ramp.elements[1].position = .55
        ramp.color_ramp.elements[1].color = (*color, 1)
        ramp.color_ramp.elements.new(.44).color = (.125, .059, .028, 1)
        ramp.color_ramp.elements.new(.49).color = (*[v * .54 for v in color], 1)
        link(breakup.outputs[0], ramp.inputs[0])
        link(ramp.outputs[0], shader.inputs['Base Color'])
        grain = nodes.new('ShaderNodeTexNoise')
        grain.inputs['Scale'].default_value = 150
        link(coordinates.outputs['Object'], grain.inputs['Vector'])
        bump = nodes.new('ShaderNodeBump')
        bump.inputs['Strength'].default_value = .25
        bump.inputs['Distance'].default_value = .009
        link(grain.outputs['Fac'], bump.inputs['Height'])
        link(bump.outputs[0], shader.inputs['Normal'])
    return mat


def bevel(obj, width):
    if width:
        modifier = obj.modifiers.new('Edge radius', 'BEVEL')
        modifier.width = width
        modifier.segments = 2
        obj.modifiers.new('Weighted normals', 'WEIGHTED_NORMAL')


def mesh(name, verts, faces, mat, radius=.012):
    center = sum((Vector(v) for v in verts), Vector()) / len(verts)
    data = bpy.data.meshes.new(name)
    data.from_pydata([Vector(v) - center for v in verts], [], faces)
    bm = bmesh.new()
    bm.from_mesh(data)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(data)
    bm.free()
    data.update()
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    obj.location = center
    obj.data.materials.append(mat)
    bevel(obj, radius)
    return obj


def plate(name, corners, shift, mat, radius=.01):
    count = len(corners)
    verts = [*corners, *[Vector(v) + Vector(shift) for v in corners]]
    faces = [tuple(reversed(range(count))), tuple(range(count, 2 * count))]
    faces.extend((i, (i+1)%count, (i+1)%count+count, i+count) for i in range(count))
    return mesh(name, verts, faces, mat, radius)


def box(name, at, size, mat, radius=.015, angle=0):
    x,y,z = at
    a,b,c = (v/2 for v in size)
    obj = plate(name, [(x-a,y-b,z-c),(x+a,y-b,z-c),(x+a,y+b,z-c),(x-a,y+b,z-c)], (0,0,2*c), mat, radius)
    obj.rotation_euler.y = angle
    return obj


def rod(name, start, end, radius, mat, sides=12):
    delta = Vector(end) - Vector(start)
    bpy.ops.mesh.primitive_cylinder_add(vertices=sides, radius=radius, depth=delta.length,
                                       location=(Vector(start)+Vector(end))/2)
    obj = bpy.context.object
    obj.name = name
    obj.rotation_euler = delta.to_track_quat('Z','Y').to_euler()
    obj.data.materials.append(mat)
    bevel(obj, min(.009, radius*.19))
    return obj


def tire(name, x, y, mat):
    section = [(-.145,.24),(-.157,.36),(-.143,.427),(-.098,.455),
               (.098,.455),(.143,.427),(.157,.36),(.145,.24)]
    segments = 48
    verts = [(x+r*math.cos(i*math.tau/segments), y+w, .455+r*math.sin(i*math.tau/segments))
             for w,r in section for i in range(segments)]
    faces = [(j*segments+i, j*segments+(i+1)%segments,
              ((j+1)%len(section))*segments+(i+1)%segments, ((j+1)%len(section))*segments+i)
             for j in range(len(section)) for i in range(segments)]
    obj = mesh(name, verts, faces, mat, 0)
    for face in obj.data.polygons:
        face.use_smooth = True


def model(detail):
    steel = material('Oxidized brown plate', (.145,.164,.125), .52, rust=True)
    red = material('Faded red oxide', (.219,.127,.080), .46, rust=True)
    green = material('Ex-industrial sage paint', (.094,.159,.124), .48, rust=True)
    grey = material('Weathered dark steel', (.082,.092,.084), .47, rust=True)
    cream = material('Salvaged cream machinery paint', (.37,.335,.237), .28, rust=True)
    blue = material('Faded slate donor panel', (.099,.164,.170), .37, rust=True)
    zinc = material('Dulled zinc and polished edges', (.24,.248,.215), .58, .54)
    dark = material('Chassis and blackout recess', (.027,.030,.026), .28)
    rubber = material('Old rubber', (.033,.031,.026))
    lens = material('Dusty headlamp glass', (.76,.64,.41), .22, .29)
    tail = material('Dull red lens', (.30,.038,.023), .15, .37)
    canvas = material('Faded seat fabric', (.087,.083,.05))
    clay = material('Blockout plate', (.38,.43,.42))
    shadow = material('Blockout running gear', (.17,.21,.21))
    if not detail:
        steel = red = green = grey = lens = tail = canvas = clay
        rubber = dark = shadow

    box('Cab and cargo floor', (.18,0,.68), (4.72,1.44 if detail else 1.56,.14), grey)
    if detail:
        for index, (left, right) in enumerate(((-2.51,-2.20),(-1.14,.97),(2.03,2.54)), 1):
            box(f'Cab and cargo floor extension {index}',((left+right)/2,0,.68),
                (right-left,1.73,.14),grey)
    for side in (-1,1):
        suffix = 'R' if side < 0 else 'L'
        box('Frame rail '+suffix,(.01,side*.52,.49),(4.91,.12,.17),dark)
        y = side*.895
        def sheet(name, path, mat):
            return plate(name+' '+suffix, [(x,y,z) for x,z in path], (0,-side*.045,0), mat)
        cab_well = [(-1.15,.70),(-1.15,.98),(-2.19,.98),(-2.19,.72)] if detail else []
        cargo_well = [(2.02,.71),(2.02,.98),(.98,.98),(.98,.70)] if detail else []
        sheet('Wedge cab side',[(-2.51,.73),(-2.59,1.00),(-.37,2.04),(-.14,2.04),(-.14,.69),*cab_well], steel)
        sheet('Rear body side',[(-.123,.69),(-.123,2.04),(1.96,2.04),(2.54,1.30),(2.54,.72),*cargo_well],
              red if side < 0 else steel)
        for axle,x in [('Front',-1.67),('Rear',1.50)]:
            tier = ' '+axle+' '+suffix
            tire('Tire'+tier,x,side*.91,rubber)
            rod('Pressed rim'+tier,(x,side*.745,.455),(x,side*1.065,.455),.245,grey,32)
            rod('Hub'+tier,(x,side*1.05,.455),(x,side*1.091,.455),.103,steel,24)
            y_outer = side*1.183
            span = [(-.68,.35),(-.51,.23),(.39,.23),(.65,.43),(.65,1.04),(-.68,1.09)]
            plate('Wheel skirt'+tier,[(x+dx,y_outer,z) for dx,z in span],(0,-side*.042,0),(blue if side < 0 else cream) if axle=='Front' else red)
            plate('Skirt crown'+tier,[(x-.68,side*.88,1.09),(x+.65,side*.88,1.04),
                  (x+.65,y_outer,1.04),(x-.68,y_outer,1.09)],(0,0,.043),grey)
            if detail:
                for dx in (-.49,.47):
                    plate('Skirt angle strap'+tier, [
                        (x+dx-.034,y_outer+side*.007,.44),(x+dx+.034,y_outer+side*.007,.44),
                        (x+dx+.034,y_outer+side*.007,1.025),(x+dx-.034,y_outer+side*.007,1.029)],
                        (0,side*.018,0),grey,.004)
                    for height in (.50,.89):
                        rod('Skirt strap bolt'+tier,(x+dx,y_outer+side*.024,height),
                            (x+dx,y_outer+side*.042,height),.023,zinc,6)
                for i in range(28):
                    angle = i*math.tau/28
                    for row in (-1,1):
                        phase = angle+row*.025
                        box(f'Tread {axle} {suffix} {i:02} {row:+}',(x+.440*math.cos(phase),
                            side*.91+row*.062,.455+.440*math.sin(phase)),(.028,.12,.071),
                            rubber,.006,-phase)
                for dx in (-.54,-.22,.31,.53):
                    rod('Skirt rivet'+tier,(x+dx,y_outer,.94),(x+dx,y_outer+side*.022,.94),.021,grey,8)
        if detail:
            rod('Lower boarding tube '+suffix, (.71,side*.95,.58),(.71,side*1.15,.58),.035,grey)
            box('Lower boarding step '+suffix,(.72,side*1.15,.55),(.39,.17,.061),red)
            for x in (-2.32,-.88,-.32,.04,.47,.90,2.14):
                rod('Sill rivet '+suffix,(x,y,.77),(x,y+side*.017,.77),.019,grey,8)

    for x in (-1.67,1.50):
        rod('Axle', (x,-.75,.455),(x,.75,.455),.079,dark)
    plate('Sloping hood',[(-2.59,-.895,1.0),(-2.59,.895,1.0),(-.70,.895,1.886),(-.70,-.895,1.886)],(0,0,.037),steel)
    if detail:
        # A separate donor-metal service cover follows the existing wedge.
        for name, x0, x1, y0, y1, lift, mat in (
            ('Hood service gasket',-2.27,-1.15,-.54,.48,.039,dark),
            ('Hood donor service cover',-2.25,-1.17,-.52,.46,.057,blue),
        ):
            plate(name,[(x,y,1.0+(x+2.59)*.469+lift) for x,y in
                        ((x0,y0),(x1,y0),(x1,y1),(x0,y1))],(0,0,.017),mat,.008)
        for y in (-.43,.37):
            rod('Hood hinge knuckle',(-1.197,y-.070,1.734),(-1.197,y+.070,1.734),.027,grey)
            rod('Hood hinge pin',(-1.197,y-.085,1.734),(-1.197,y+.085,1.734),.011,zinc)
        rod('Service cover pull',(-2.10,-.14,1.337),(-2.10,.14,1.337),.019,grey)
        for y in (-.14,.14):
            rod('Service pull foot',(-2.10,y,1.285),(-2.10,y,1.337),.022,grey)
        for x in (-1.88,-1.78,-1.68,-1.58):
            z = 1.0+(x+2.59)*.469+.078
            box('Service cover pressed louver',(x,.113,z),(.041,.44,.037),grey,.007,-.435)
        smoke = material('Smoked salvage glazing', (.022,.031,.027), .20, .22)
        box('Cab vision center mullion',(-.53,0,1.988),(.36,.14,.059),steel,.009,-.435)
        for side in (-1,1):
            y = side*.457
            for x,width in ((-.676,.086),(-.49,.104)):
                box('Vision frame horizontal',(x,y,1.988+(x+.53)*.466), (width,.78,.06),grey,.008,-.435)
            for edge in (-1,1):
                box('Vision frame jamb',(-.579,y+edge*.355,1.965),(.142,.075,.061),grey,.008,-.435)
            box('Recessed vision glazing',(-.568,y,1.92),(.21,.67,.023),smoke,.003,-.435)
            rod('Vision drip edge',(-.497,y-.38,2.035),(-.497,y+.38,2.035),.012,steel)
    else:
        for side in (-1,1):
            box('Vision slot surround',(-.522,side*.462,1.991),(.34,.79,.07),grey,.01,-.435)
            plate('Vision slot recess',[(-.642,side*.462-.33,1.972),(-.642,side*.462+.33,1.972),
                 (-.54,side*.462+.33,2.019),(-.54,side*.462-.33,2.019)],(0,0,.013),dark,.004)
    plate('Cab brow',[(-.46,-.895,2.042),(-.46,.895,2.042),(.40,.895,2.042),(.40,-.895,2.042)],(0,0,.055),red)
    box('Cargo roof left rail', (1.18,.72,2.064),(1.55,.35,.06),steel)
    box('Cargo roof right rail',(1.18,-.72,2.064),(1.55,.35,.06),steel)
    box('Cargo roof rear bridge',(1.74,0,2.064),(.43,1.16,.06),red)
    box('Roof access lid, raised',(1.48,0,2.36),(.66,1.04,.057),steel,.015,1.23)
    locker_y = .695 if detail else .56
    locker_width = .31 if detail else .49
    box('Deck salvage locker',(1.68,locker_y,2.22),(.63,locker_width,.25),green)
    plate('Rear access upper leaf',[(1.96,-.66,2.044),(1.96,.66,2.044),(2.542,.66,1.29),(2.542,-.66,1.29)],(-.044,0,-.015),red)
    for side in (-1,1):
        plate('Rear access jamb',[(1.96,side*.68,2.044),(1.96,side*.895,2.044),(2.56,side*.895,1.27),
            (2.56,side*.68,1.27)],(-.043,0,-.019),steel)
    box('Rear lower transom',(2.535,0,1.01),(.091,1.79,.54),steel)
    box('Front grille backer',(-2.54,0,.77),(.13,1.68,.45),dark)
    plate('Front salvage apron',[(-2.91,-1.12,.36),(-2.91,1.12,.36),(-2.72,1.12,.85),
                                (-2.72,-1.12,.85)],(.061,0,0),grey)
    for side in (-1,1):
        y = .69*side
        rod('Headlamp stand',(-2.43,y,1.07),(-2.43,y,1.28),.030,grey)
        rod('Round headlamp shell',(-2.49,y,1.29),(-2.36,y,1.29),.105,dark,28)
        rod('Headlamp lens',(-2.505,y,1.29),(-2.49,y,1.29),.088,lens,28)
        box('Cab seat cushion',(-.49,side*.42,1.02),(.48,.43,.12),canvas)
        box('Cab seat back',(-.22,side*.42,1.27),(.10,.43,.46),canvas,.045,-.13)
        box('Rear cargo floor rib',(1.31,side*.39,.773),(1.52,.092,.045),grey)
        if detail:
            box('Rear light steel housing',(2.595,y,1.04),(.068,.206,.12),dark)
            box('Rear light lens',(2.635,y,1.04),(.033,.15,.068),tail)
            rod('Rear access hinge',(1.95,y*.78,2.093),(1.95,y*.78+.11,2.093),.028,grey)
            rod('Roof opening tube',(.37,side*.546,2.099),(1.55,side*.546,2.099),.025,grey)
            rod('Skirt brace',(-.28,side*.914,.79),(-.11,side*.914,1.78),.017,grey)
    if detail:
        for side in (-1,1):
            # Concealed frame crossmembers meet visible bolt-on end brackets.
            box('Rear crossmember shoe',(2.43,side*.53,.57),(.30,.22,.15),grey)
            rod('Rear bracket hex bolt',(2.589,side*.53,.57),(2.62,side*.53,.57),.031,zinc,6)
            rod('Rear leaf hinge barrel',(1.97,side*.48-.1,2.1),(1.97,side*.48+.1,2.1),.033,grey)
            rod('Rear leaf hinge pin',(1.97,side*.48-.119,2.1),(1.97,side*.48+.119,2.1),.015,zinc)
            plate('Rear hinge strap',[(1.948,side*.48-.055,2.063),(1.948,side*.48+.055,2.063),
                   (2.217,side*.48+.046,1.679),(2.217,side*.48-.046,1.679)],(.050,0,.045),grey,.008)
            for x,z in ((2.067,1.955),(2.197,1.785)):
                rod('Hinge strap rivet',(x,side*.48,z),(x+.015,side*.48,z+.016),.021,zinc,8)
            # Backing bands sit on the door face and stop before its jambs.
            rod('Rear leaf lower stiffener',(2.466,side*.070,1.41),(2.466,side*.607,1.41),.025,grey)
            box('Roof locker foot',(1.68+side*.22,.695,2.107),(.095,.28,.044),grey)
            y = side*.924
            rod('Entry grab bar',(.46,y,1.17),(.46,y,1.58),.023,grey)
            for z in (1.17,1.58):
                rod('Entry grab foot',(.46,side*.891,z),(.46,y,z),.031,steel)
            for x in (.47,1.39):
                box('Cargo inner frame', (x,side*.823,1.365),(.082,.069,1.15),grey,.01)
            box('Cargo wheel tub ceiling',(1.50,side*.785,.972),(.98,.19,.046),grey,.01)
            rod('Headlamp cage brow',(-2.486,side*.69-.089,1.373),(-2.486,side*.69+.089,1.373),.012,grey)
            box('Apron bracket',(-2.61,side*.54,.64),(.39,.115,.083),grey,.01)
            rod('Apron fastener',(-2.817,side*.54,.64),(-2.786,side*.54,.64),.034,dark,8)
            rod('Raised lid hinge',(1.583,side*.43,2.063),(1.583,side*.34,2.063),.023,grey)
        for i in range(9):
            z = .618+i*.038
            box('Radiator slat',(-2.624,0,z),(.047,1.18,.015),grey,.004)
        for i in range(24):
            x = -2.52+i*.079
            z = 1.045+(x+2.52)*.469
            for side in (-1,1):
                rod('Hood stitch weld',(x,side*.872,z),(x+.027,side*.872,z+.012),.009,grey,7)
        for x in (.47,.60,.73,.86,1.0,1.14,1.28,1.42,1.56,1.70,1.84,1.98,2.12):
            box('Cargo deck corrugation',(x,0,.765),(.033,1.49,.026),grey,.004)
        box('Cab instrument shelf',(-.84,0,1.48),(.26,1.29,.09),grey,.022,-.12)
        for y in (.22,.36,.48):
            rod('Recessed dial bezel',(-.722,y,1.47),(-.699,y,1.47),.035,dark,20)
        box('Central shifter boot',(-.32,0,.9),(.17,.15,.107),rubber,.037)
        rod('Gear lever',(-.32,0,.92),(-.41,0,1.14),.014,grey)
        rod('Gear knob',(-.41,-.026,1.14),(-.41,.026,1.14),.031,rubber,16)
        rod('Steering column',(-.98,.42,1.14),(-.80,.42,1.36),.033,dark)
        bpy.ops.mesh.primitive_torus_add(major_segments=32,minor_segments=8,location=(-.78,.42,1.38),
                                        major_radius=.16,minor_radius=.017,rotation=(0,.88,0))
        bpy.context.object.name = 'Steering wheel'
        bpy.context.object.data.materials.append(rubber)
        rod('Steering crossbar',(-.78,.26,1.38),(-.78,.58,1.38),.017,dark)
        box('Locker lid',(1.68,locker_y,2.359),(.65,locker_width+.01,.037),green)
        box('Locker catch',(1.35,locker_y,2.29),(.035,.089,.092),grey)
        rod('Rear access pull',(2.465,-.16,1.499),(2.465,.16,1.499),.021,grey)
        for i in (-1,1):
            rod('Rear pull standoff',(2.405,i*.16,1.49),(2.465,i*.16,1.499),.020,grey)


def aim(obj, point):
    obj.rotation_euler = (Vector(point)-obj.location).to_track_quat('-Z','Y').to_euler()


def studio():
    scene = bpy.context.scene
    scene.unit_settings.system = 'METRIC'
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = 20
    scene.cycles.use_denoising = True
    scene.render.resolution_x = 1080
    scene.render.resolution_y = 660
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'JPEG'
    scene.render.image_settings.quality = 92
    scene.world.use_nodes = True
    scene.world.node_tree.nodes['Background'].inputs[0].default_value = (.58,.67,.83,1)
    scene.world.node_tree.nodes['Background'].inputs[1].default_value = .27
    collection = bpy.data.collections.new('Review studio')
    scene.collection.children.link(collection)
    ground = box('Studio ground',(0,0,-.063),(2000,2000,.1),material('Warm grey studio',(.136,.151,.146)),0)
    bpy.context.collection.objects.unlink(ground)
    collection.objects.link(ground)
    ground.hide_set(True)
    for name, pos, power, size, color in [
        ('Broad daylight',(-4,-5,8),2350,6,(1,.87,.73)),
        ('Sky fill',(1,5,6),1800,7,(.74,.84,1)),
        ('Edge light',(5,-1,6),1100,4,(1,.88,.72))]:
        lamp = bpy.data.lights.new(name,'AREA')
        lamp.energy, lamp.shape, lamp.size, lamp.color = power,'DISK',size,color
        obj = bpy.data.objects.new(name,lamp)
        collection.objects.link(obj)
        obj.location = pos
        aim(obj,(0,0,1))
    camera = bpy.data.objects.new('Review camera',bpy.data.cameras.new('Review camera'))
    collection.objects.link(camera)
    camera.data.type = 'ORTHO'
    camera.data.clip_end = 500
    scene.camera = camera
    return camera


VIEWS = [
    ('Side',(-.14,-12,2.40),(-.14,0,1.29),6.70),
    ('Front-quarter',(-7,-8,3.8),(-.16,0,1.24),6.85),
    ('Rear-quarter',(7,-8,4.7),(-.05,0,1.18),6.85),
    ('Roof',(4,-4,9),(-.12,0,1.40),7.70),
    ('Access',(-3.3,1.6,7),(.94,0,1.76),3.37),
    ('Fabrication',(6,-6,2.6),(1.58,-.26,1.06),4.45),
]


for detail, label, filename in [(False,'Blockout','Scrap-APC-Blockout'),(True,'Detail','Scrap-APC')]:
    if (not detail and "--detail-only" in sys.argv) or (detail and "--blockout-only" in sys.argv):
        continue
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.world = bpy.data.worlds.new('Daylight')
    bpy.context.preferences.filepaths.save_version = 0
    model(detail)
    body = list(bpy.context.collection.objects)
    camera = studio()
    for view, at, target, size in VIEWS:
        camera.location = at
        camera.data.ortho_scale = size
        aim(camera,target)
        if view == 'Front-quarter':
            bpy.ops.object.select_all(action='DESELECT')
            for screen in bpy.data.screens:
                for area in screen.areas:
                    if area.type == 'VIEW_3D':
                        region = area.spaces.active.region_3d
                        region.view_rotation = camera.rotation_euler.to_quaternion()
                        region.view_location = target
                        region.view_distance = 7.6
                        region.view_perspective = 'ORTHO'
                        area.spaces.active.shading.color_type = 'MATERIAL'
            blend = OUT / (filename+'.blend')
            if detail or not blend.exists():
                bpy.ops.wm.save_as_mainfile(filepath=str(blend))
            if detail:
                for obj in body:
                    obj.select_set(True)
                bpy.ops.export_scene.fbx(filepath=str(OUT / 'Scrap-APC.fbx'),use_selection=True,
                    mesh_smooth_type='FACE',object_types={'MESH'},bake_anim=False,axis_forward='-Z',axis_up='Y')
        bpy.context.scene.render.filepath = str(OUT / (label+'-'+view+'.jpg'))
        bpy.ops.render.render(write_still=True)
