"""Editable Bathmobile proportion study using the first refit's packed finish."""

import argparse
import math
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector


SCALE = 1.15
FRONT, REAR = 1.065, -1.235
FRONT_TRACK, REAR_TRACK = .771, .847
FRONT_RADIUS, REAR_RADIUS = .365, .512
FRONT_WIDTH, REAR_WIDTH = .164, .247
TUB_FRONT, TUB_REAR = .045, -1.855
DRUM_Z = .934
X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)


def tub_shell(builder):
    # The rear bath end is raked and wider. The radiator end rounds into a
    # narrower toe, as seen in the Japanese front three-quarter screenshot.
    sections = [
        (.391,.325,.247,.111,.535,"Rim"), (.407,.342,.235,.133,.548,"Rim"),
        (.424,.354,.217,.143,.574,"Enamel"), (.45,.376,.158,.159,.669,"Enamel"),
        (.503,.415,.035,.178,1.065,"Enamel"), (.515,.426,.006,.192,1.103,"Rim"),
        (.525,.438,-.009,.199,1.112,"Rim"), (.528,.441,-.017,.204,1.125,"Rim"),
        (.524,.436,-.015,.198,1.138,"Rim"), (.514,.426,-.005,.189,1.144,"Rim"),
        (.479,.391,.027,.169,1.143,"Rim"), (.463,.379,.043,.158,1.131,"Rim"),
        (.455,.370,.049,.153,1.107,"Basin"), (.422,.337,.124,.143,.789,"Basin"),
        (.384,.301,.214,.124,.650,"Basin"), (.359,.278,.252,.106,.603,"Basin"),
        (.337,.259,.285,.097,.593,"Basin"),
    ]
    rings=[]
    for behind,ahead,inset,radius,z,_ in sections:
        low=TUB_REAR+inset*1.54
        high=TUB_FRONT-inset
        profile=rounded_outline(behind,low,high,radius,steps=12)
        ring=[]
        for x,y in profile:
            t=(y-low)/(high-low)
            width=(behind*(1-t)+ahead*t)/behind
            ring.append(builder.bm.verts.new((x*width,y,z+.022*(.5-t))))
        rings.append(ring)
    for section,lower,upper in zip(sections,rings,rings[1:]):
        for i in range(len(lower)):
            j=(i+1)%len(lower)
            mat=section[-1]
            if mat=="Enamel" and i not in (25,51):
                mat="Rim"
            builder.face([lower[i],lower[j],upper[j],upper[i]],mat,True)
    builder.face(list(reversed(rings[0])),"Rim",False)
    builder.face(rings[-1],"Basin",False)


def tub(builder,drum_scale=1.0):
    tub_part=temp_object("Tub shell",tub_shell)
    opening_radius=.185*drum_scale+.006
    opening=temp_object("Rear storage cutout",lambda b:
                       b.lathe((0,-1.850,DRUM_Z),Y,
                               [(opening_radius,-.280),(opening_radius,.310)],"Rust",48))
    cut(tub_part,opening)
    builder.absorb(bake(tub_part))
    builder.lathe((.177,-.474,.601),Z,[(0,.002),(.030,.002),(.036,.008),(.032,.014),(0,.011)],"Alloy",24)
    for i in range(6):
        angle=i*math.tau/6
        builder.disc((.177+.019*math.cos(angle),-.474+.019*math.sin(angle),.615),
                     Z,.0038,.003,"Engine",8)


def frame(builder):
    for side in (-1,1):
        x=side*.382
        builder.bent([(x,-1.784,.481),(x,-1.200,.482),(x,-.393,.437),(side*.415,.339,.425),
                      (side*.416,1.226,.414)],.029,"FrameGrey",.06,12)
        for y,z in ((-1.463,.509),(-.395,.484)):
            rounded(builder,(x,y,z),(.129,.162,.109),"FrameGrey",.010)
            builder.box((x,y,.541),(.149,.169,.020),"Tire")
            for yy in (y-.058,y+.058):
                builder.disc((x+side*.053,yy,.472),X,.014,.025,"Alloy",8)
        for y,radius,track,width in ((FRONT,FRONT_RADIUS,FRONT_TRACK,FRONT_WIDTH),
                                     (REAR,REAR_RADIUS,REAR_TRACK,REAR_WIDTH)):
            hub=track-width*.65
            builder.tube((0,y,radius),(side*hub,y,radius),.034,"Engine",14)
            builder.disc((side*(track-width),y,radius),X,.097,.097,"Rust",24)
            for offset in (-.141,.138):
                builder.tube((x,y+offset,radius+.035),(side*.576,y,radius-.043),.016,"FrameGrey",10)
            lower=Vector((side*.547,y-.023,radius-.052))
            upper=Vector((side*.402,y-.048,radius+.153))
            builder.tube(lower,upper,.015,"Alloy",12)
            builder.tube(lower,lower.lerp(upper,.50),.024,"Engine",12)
            spring=[lower.lerp(upper,.12+.74*i/40)+Vector(
                (.027*math.cos(i*math.tau/8),.027*math.sin(i*math.tau/8),0)) for i in range(41)]
            builder.sweep(spring,.0055,"Engine",7)
        builder.bent([(side*.414,1.285,.435),(side*.444,1.183,.365),
                      (side*.436,1.045,.373),(side*.416,.943,.443)],.024,"FrameGrey",.041,12)
        builder.box((side*.362,-1.794,.493),(.099,.086,.079),"FrameGrey")
        builder.disc((side*.371,-1.843,.498),Y,.024,.021,"Red",12)
    for y,z in ((-1.779,.480),(-1.24,.482),(-.425,.438),(.466,.424),(1.178,.419)):
        builder.tube((-.413,y,z),(.413,y,z),.028,"FrameGrey",12)
    builder.bent([(-.432,1.200,.380),(-.384,1.282,.375),(.383,1.282,.375),(.432,1.200,.380)],
                 .026,"Rust",.065,12)
    builder.tube((0,-1.61,.408),(0,-.328,.417),.041,"Engine",14)


def cabin(builder):
    # A thin salvaged seat peeks above the rim, with the controls to its left.
    center=Vector((-.20,-.996,1.017))
    angle=Matrix.Rotation(.23,3,"X")
    rounded(builder,(-.20,-.861,.639),(.345,.339,.063),"Engine",.019)
    rounded(builder,(-.20,-.832,.689),(.335,.315,.063),"Seat",.022)
    rounded(builder,center,(.311,.079,.440),"Engine",.024,angle)
    rounded(builder,center+angle@Vector((0,.042,-.011)),(.277,.046,.388),"Seat",.018,angle)
    for i in range(6):
        rounded(builder,center+angle@Vector((0,.066,-.125+i*.052)),(.230,.013,.046),"Seat",.005,angle)
    for x in (-.322,-.080):
        builder.tube((x,-1.096,.588),(x,-.720,.600),.013,"Alloy",10)
    builder.bent([(.187,-1.701,.936),(.187,-1.664,1.066),(.187,-1.560,1.066)],
                 .013,"Alloy",.028,10)
    builder.tube((-.226,-.151,1.103),(-.225,-.342,1.133),.016,"Alloy",12)
    builder.tube((-.219,-.153,1.088),(-.219,-.237,.681),.023,"Engine",12)
    rounded(builder,(.080,-.180,1.014),(.250,.055,.091),"Engine",.013)
    for x in (.017,.145):
        builder.disc((x,-.214,1.016),Y,.033,.016,"Alloy",20)
        builder.disc((x,-.227,1.016),Y,.024,.009,"Gauge",20)
        builder.tube((x,-.235,1.016),(x+.012,-.235,1.029),.002,"Red",6)


def powertrain(builder):
    rounded(builder,(0,.777,.658),(.461,.501,.284),"Engine",.027)
    rounded(builder,(0,.757,.479),(.308,.432,.072),"Rust",.014)
    for side in (-1,1):
        # A long rounded bank cover, with the individual manifold pipes
        # readily visible in the period player screenshot.
        pitch=Matrix.Rotation(-side*.65,3,"Y")
        rounded(builder,(side*.158,.793,.879),(.203,.534,.174),"Alloy",.052,pitch)
        rounded(builder,(side*.149,.787,.968),(.141,.455,.060),"Green",.019,pitch)
        for i in range(4):
            y=.590+i*.119
            builder.disc((side*.156,y,.995),Z,.013,.013,"Alloy",8)
            builder.bent([(side*.231,y,.812),(side*.315,y-.007,.746),
                          (side*.365,y-.031,.552),(side*.407,y-.192,.505)],.026,"Alloy",.052,12)
            builder.bent([(side*.105,y,.987),(side*.193,y+.006,1.011),
                          (side*.263,y+.019,.907)],.0078,"Engine",.024,8)
        builder.bent([(side*.419,.773,.504),(side*.447,.604,.493),
                      (side*.451,.064,.488),(side*.443,-.374,.481)],
                     .034,"Alloy",.08,14)
        builder.lathe((side*.447,-.15,.481),Y,[(.036,-.268),(.066,-.211),(.071,-.182),
                      (.070,.177),(.064,.217),(.035,.243)],"FrameGrey",28)
        builder.lathe((side*.442,-.487,.48),Y,[(.024,-.092),(.032,-.092),(.033,-.074),
                      (.030,.132)],"Engine",20,True,False,False)
    builder.disc((0,.906,1.006),Z,.039,.037,"Alloy",22)
    builder.tube((0,1.006,.622),(0,1.095,.622),.104,"Rust",24)
    builder.bent([(0,1.127,.906),(0,1.069,.909),(0,1.021,.836)],.026,"Tire",.026,12)


def radiator(builder):
    y=1.233
    rounded(builder,(0,y,.745),(.765,.113,.561),"FrameGrey",.039)
    rounded(builder,(0,y+.064,.747),(.665,.034,.467),"Mesh",.014)
    for i in range(14):
        rounded(builder,(0,y+.085,.554+i*.0295),(.653,.016,.009),"Alloy",.0035)
    for side in (-1,1):
        builder.tube((side*.347,y+.066,.505),(side*.347,y+.066,.991),.014,"Rust",12)
        builder.tube((side*.386,1.274,.467),(side*.409,1.180,.394),.021,"FrameGrey",12)
        for z in (.513,.986):
            builder.disc((side*.347,y+.085,z),Y,.012,.007,"Alloy",8)
    builder.disc((.157,y,1.036),Z,.033,.026,"Rust",18)


def hose(builder):
    knots=[(-.292,.017,1.099),(-.348,.099,1.211),(-.397,.208,1.198),
           (-.407,.253,1.105),(-.414,.286,.786),(-.376,.355,.682),
           (-.293,.492,.695),(-.216,.651,.746),(-.199,.733,.902)]
    from mesh_kit import fillet_path
    path=[Vector(v) for v in fillet_path(knots,.075)]
    points=[]
    for start,end in zip(path,path[1:]):
        segments=math.ceil((end-start).length/.006)
        points.extend(start.lerp(end,i/segments) for i in range(segments))
    points.append(path[-1])
    builder.sweep(points,.03,"Tire",12,radii=[
        .027+.0045*math.cos(i*math.tau/5) for i in range(len(points))
    ])
    for a,b in ((points[0],points[5]),(points[-7],points[-1])):
        builder.tube(a,b,.035,"Alloy",18)


def storage_drum(builder,drum_scale=1.0):
    center_y=-1.837
    depth_scale=1+.45*(drum_scale-1)
    profile=[(0,-.206),(.146,-.206),(.176,-.186),(.182,-.159),
             (.182,.227),(.175,.255),(.150,.263),(0,.263)]
    builder.lathe((0,center_y,DRUM_Z),Y,
                  [(r*drum_scale,y*depth_scale) for r,y in profile],"Red",48)
    for offset in (-.176,.229):
        y=center_y+offset*depth_scale
        builder.lathe((0,y,DRUM_Z),Y,
                      [(r*drum_scale,h) for r,h in
                       [(.175,-.016),(.184,-.014),(.185,.014),(.175,.017)]],
                      "Rust",48,True,False,False)
    lid_y=center_y-.210*depth_scale
    builder.disc((0,lid_y,DRUM_Z),Y,.128*drum_scale,.018,"Red",36,rim_material="Rust")
    handle_width=.047*drum_scale
    builder.bent([(-handle_width,lid_y-.011,.946),(-handle_width,lid_y-.037,.965),
                  (handle_width,lid_y-.037,.965),(handle_width,lid_y-.011,.946)],
                 .009,"Engine",.012,8)
    cradle_height=.794-.122*(drum_scale-1)
    for x in (-.137,.137):
        builder.bent([(x,-1.739,.469),(x,-1.797,cradle_height-.019),(x,-1.946,cradle_height)],
                     .014,"FrameGrey",.024,10)


def road_wheel(builder,rear):
    # Shape the wheel in a common profile so the rear can use the same
    # stamped-center family with a larger carcass and wider tread.
    # Deep stamped well and rounded, bias-ply sidewalls with fine shoulder cuts.
    builder.lathe((0,0,0),X,[(.204,.023),(.211,.012),(.271,0),(.326,.010),
                 (.360,.024),(.377,.044),(.383,.063),(.383,.112),
                 (.372,.135),(.344,.153),(.283,.168),(.218,.159),(.204,.143),(.204,.023)],
                  "Tire",64,True,False,False)
    for r in (.256,.307,.332):
        builder.lathe((0,0,0),X,[(r-.002,.009),(r,.004),(r+.002,.010)],
                      "Tire",64,True,False,False)
    for i in range(47):
        pitch=i*math.tau/47
        for j in range(2):
            angle=math.radians(13 if j else -13)
            rotation=Matrix.Rotation(pitch+.023*j,3,"X")
            builder.box(rotation@Vector((.052+j*.057,0,.377)),(.051,.035,.020 if rear else .012),"Tire",
                        rot=rotation@Matrix.Rotation(angle,3,"Z"))
    builder.lathe((0,0,0),X,[(0,.065),(.053,.065),(.077,.037),(.102,.026),
                 (.129,.046),(.157,.071),(.174,.059),(.185,.021),(.198,.017),
                 (.210,.021),(.210,.028),(.196,.038),(.186,.079),(.197,.148),(.180,.157),
                 (.144,.147),(.080,.120),(0,.118)],"Alloy",56)
    builder.lathe((0,0,0),X,[(0,-.007),(.034,-.007),(.044,.014),(.051,.044),(.058,.058)],
                 "Engine",28)
    for i in range(5):
        angle=i*math.tau/5
        y,z=.088*math.sin(angle),.088*math.cos(angle)
        builder.disc((.038,y,z),X,.013,.020,"Rust",10)
        builder.disc((.024,y,z),X,.009,.012,"Alloy",6)
    for i in range(8):
        angle=i*math.tau/8
        builder.disc((.069,.156*math.sin(angle),.156*math.cos(angle)),X,.020,.008,"Engine",16)


def controls(studio,group,weighted):
    previous=next(obj for obj in studio.objects if obj.name.startswith("Animated controls"))
    mesh=previous.data.copy()
    # The display mesh has no vertex groups. Read the corresponding weighted
    # source from the refit rig and move each control as a rigid piece.
    positions={
        "v_steering_wheel":Vector((.11,-.12,.323)),
        "v_gearshift":Vector((.065,-.076,.125)),
        "v_handbrake":Vector((.024,-.103,.155)),
        "v_pedal_throttle":Vector((.057,-.377,.334)),
        "v_pedal_brake":Vector((.074,-.377,.334)),
        "v_pedal_clutch":Vector((.092,-.377,.334)),
    }
    shifts={weighted.vertex_groups[name].index:offset for name,offset in positions.items()}
    world_to_mesh=previous.matrix_world.inverted().to_3x3()
    for source,target in zip(weighted.data.vertices,mesh.vertices,strict=True):
        weights=[item for item in source.groups if item.group in shifts]
        if not weights:
            raise ValueError(f"No supported control weight on vertex {source.index}")
        target.co+=world_to_mesh @ (shifts[max(weights,key=lambda item:item.weight).group]*SCALE)
    obj=bpy.data.objects.new("Cockpit controls",mesh)
    group.objects.link(obj)
    obj.matrix_world=previous.matrix_world.copy()
    return obj


def make_model(scene,mat,drum_scale):
    group=bpy.data.collections.new("Bathmobile | Reference proportions")
    scene.collection.children.link(group)
    dims={"scale":SCALE}
    components=(
        ("Tub and drain",lambda builder:tub(builder,drum_scale)),
        ("Frame and suspension",frame),("Seat and fittings",cabin),
        ("Exposed engine and headers",powertrain),("Tall radiator",radiator),
        ("Ribbed conduit",hose),("Recessed storage drum",lambda builder:storage_drum(builder,drum_scale)),
    )
    for name,fn in components:
        mesh=bpy.data.meshes.new(name)
        obj=bpy.data.objects.new(name,mesh)
        group.objects.link(obj)
        builder=Builder()
        fn(builder)
        apply_finish(obj,builder,dims,mat,body=True)
        if name=="Tub and drain":
            uv=obj.data.uv_layers.active.data
            for face in obj.data.polygons:
                if uv[face.loop_start].uv.x>=.25 or uv[face.loop_start].uv.y<=.75:
                    continue
                for idx in face.loop_indices:
                    x,y,z=obj.data.vertices[obj.data.loops[idx].vertex_index].co/SCALE
                    along=(y-TUB_REAR)/(TUB_FRONT-TUB_REAR) if x>0 else (TUB_FRONT-y)/(TUB_FRONT-TUB_REAR)
                    across=(z-.556)/.56
                    uv[idx].uv=((.02+.96*min(.999,max(.001,along)))/4,
                                (3.02+.96*min(.999,max(.001,across)))/4)
    for name,y,radius,width,track in (
        ("Front",FRONT,FRONT_RADIUS,FRONT_WIDTH,FRONT_TRACK),
        ("Rear",REAR,REAR_RADIUS,REAR_WIDTH,REAR_TRACK),
    ):
        for side in (-1,1):
            part=f"{name} {'left' if side<0 else 'right'} wheel | revised"
            obj=bpy.data.objects.new(part,bpy.data.meshes.new(part))
            group.objects.link(obj)
            builder=Builder()
            road_wheel(builder,name=="Rear")
            apply_finish(obj,builder,dims,mat)
            obj.data.transform(Matrix.Diagonal((width/.168,radius/.383,radius/.383,1)))
            obj.matrix_world=Matrix.Translation(Vector((side*track,y,radius))*SCALE) @ (
                Matrix.Rotation(math.pi if side>0 else 0,4,"Z"))
    return group


def add_cyclorama():
    studio=bpy.data.collections["Studio"]
    mat=bpy.data.objects["Studio floor"].data.materials[0]
    points,faces=[],[]
    count=72
    for j in range(17):
        angle=min(j,15)*math.pi/30
        radius=12+8*math.sin(angle)
        z=-.019+8*(1-math.cos(angle))+(14 if j==16 else 0)
        for i in range(count):
            azimuth=i*math.tau/count
            points.append((radius*math.cos(azimuth),radius*math.sin(azimuth),z))
            if j:
                a=(j-1)*count+i
                b=(j-1)*count+(i+1)%count
                faces.append((a,b,b+count,a+count))
    mesh=bpy.data.meshes.new("Curved studio sweep")
    mesh.from_pydata(points,[],faces)
    mesh.materials.append(mat)
    studio.objects.link(bpy.data.objects.new(mesh.name,mesh))


def add_camera(name,location,target,lens):
    group=bpy.data.collections["Studio"]
    data=bpy.data.cameras.new(name)
    camera=bpy.data.objects.new(name,data)
    group.objects.link(camera)
    camera.location=location
    camera.rotation_euler=(Vector(target)-camera.location).to_track_quat("-Z","Y").to_euler()
    data.lens=lens
    data.clip_end=450
    return camera


def build(repo,studio_file,rig_file,output,render,drum_scale=1.0,rear_only=False):
    base=repo/"tools/blender/studies/bathmobile"
    tools=repo/"tools/blender"
    sys.path[:0]=[str(base),str(tools),str(tools/"studies/buggy")]
    global Builder,rounded,rounded_outline,apply_finish,bake,cut,temp_object
    from mesh_kit import Builder,bake,cut,temp_object
    from geometry import rounded
    from bathmobile_geometry import _rounded_outline as rounded_outline
    from finish import finish as apply_finish
    output.mkdir(parents=True,exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=str(studio_file))
    with bpy.data.libraries.load(str(rig_file),link=False) as (source,load):
        load.objects=["interior_LOD0"]
    weighted=load.objects[0]
    weights=weighted.data
    scene=bpy.context.scene
    previous=bpy.data.collections["Refit Bathmobile"]
    original=bpy.data.collections["Original Bathmobile"]
    mat=bpy.data.materials["ASH_Bathmobile_Enamel"]
    model=make_model(scene,mat,drum_scale)
    controls(previous,model,weighted)
    bpy.data.objects.remove(weighted,do_unlink=True)
    bpy.data.meshes.remove(weights)
    for obj in model.all_objects:
        obj.vertex_groups.clear()
    bpy.data.orphans_purge(do_recursive=True)
    add_cyclorama()
    cameras={
        "Low-side":add_camera("Archive-style low side",(8.7,-3.35,1.57),(0,-.25,.80),65),
        "Front-quarter":add_camera("Archive-style front quarter",(5.64,6.75,3.29),(0,-.26,.78),54),
        "Profile":add_camera("True profile",(9.5,-.20,1.02),(0,-.20,.78),76),
        "Rear-quarter":add_camera("Storage and rear wheels",(4.65,-7.10,3.90),(0,-.32,.82),55),
    }
    cameras["Profile"].data.type="ORTHO"
    cameras["Profile"].data.ortho_scale=5.13
    scene.camera=cameras["Rear-quarter" if rear_only else "Low-side"]
    scene.render.filepath="//"
    scene.cycles.samples=16
    for group in (original,previous):
        group.hide_render=group.hide_viewport=True
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(output/"Bathmobile-Proportions.blend"),compress=True)
    for obj in model.all_objects:
        obj.select_set(True)
    bpy.ops.export_scene.fbx(filepath=str(output/"Bathmobile-Proportions.fbx"),use_selection=True,
                             object_types={"MESH"},bake_anim=False,mesh_smooth_type="FACE",
                             path_mode="COPY",embed_textures=True)
    if rear_only:
        for name in ("Rear-quarter","Low-side"):
            scene.camera=cameras[name]
            scene.render.filepath=str(output/f"Revised-{name}.jpg")
            bpy.ops.render.render(write_still=True)
    elif render:
        for group,other,label in ((model,previous,"Revised"),(previous,model,"Prior")):
            group.hide_render=group.hide_viewport=False
            other.hide_render=other.hide_viewport=True
            for name,camera in cameras.items():
                scene.camera=camera
                scene.render.filepath=str(output/f"{label}-{name}.jpg")
                bpy.ops.render.render(write_still=True)


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    for name in ("repo","studio_file","rig_file","output"):
        parser.add_argument(name,type=Path)
    parser.add_argument("--render",action="store_true")
    parser.add_argument("--drum-scale",type=float,default=1.0)
    parser.add_argument("--rear-only",action="store_true")
    args=parser.parse_args(sys.argv[sys.argv.index("--")+1:])
    build(args.repo.resolve(),args.studio_file.resolve(),args.rig_file.resolve(),args.output.resolve(),args.render,
          args.drum_scale,args.rear_only)
