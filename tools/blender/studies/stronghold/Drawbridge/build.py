import argparse
import math
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector


HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import geometry as geo
from surfaces import material, palette


STAGE_NAMES=(
    "Stone foundation","Southwest tower","Southeast tower","Northwest tower",
    "Northeast tower","Right palisade","Rear palisade","Left palisade","Front and main gate",
    "Upper deck and garage","Well","Storehouse foundation","Storehouse walls",
    "Storehouse roof framing","Storehouse roof","Barracks foundation","Barracks walls and bunks",
    "Barracks roof framing","Barracks roof","Chapel foundation","Chapel walls",
    "Chapel roof","Chapel bell spire",
)


def collection(name,parent):
    child=bpy.data.collections.new(name)
    parent.children.link(child)
    return child


def mesh_part(group,name,shape,mats):
    from mesh_kit import Builder
    mesh=bpy.data.meshes.new(name)
    obj=bpy.data.objects.new(name,mesh)
    group.objects.link(obj)
    builder=Builder()
    shape(builder)
    builder.finish(obj,mats.__getitem__,bone=None)
    mesh.update()
    return obj


def assemble(scene,mats):
    model=collection("Stronghold | Stage collections",scene.collection)
    stages=[None]+[collection(f"{i:02} · {name}",model) for i,name in enumerate(STAGE_NAMES,1)]

    def part(stage,name,shape):
        return mesh_part(stages[stage],name,shape,mats)

    part(1,"Stone foundation",geo.foundation)
    for i,(x,y) in enumerate(geo.TOWERS,2):
        part(i,STAGE_NAMES[i-1],lambda b:geo.tower(b,x,y))
    for i,a,end in (
        (6,(10.74,-8.13,0),(10.74,8.13,0)),
        (7,(-8.57,10.64,0),(8.57,10.64,0)),
        (8,(-10.74,-8.13,0),(-10.74,8.13,0)),
    ):
        part(i,STAGE_NAMES[i-1],lambda b:geo.stakes(b,a,end))
    part(9,"Gate jambs, lower hinges and lanterns",geo.gate_frame)
    part(9,"Pulley sheaves and cross shaft",geo.pulleys)
    gate=part(9,"Timber gate leaf",geo.gate_panel)
    pivot=bpy.data.objects.new("Drawbridge bottom hinge",None)
    stages[9].objects.link(pivot)
    pivot.location=(0,geo.HINGE_Y,geo.HINGE_Z)
    pivot.empty_display_size=.55
    gate.data.transform(Matrix.Translation(-pivot.location))
    gate.parent=pivot
    pivot.rotation_euler.x=0
    pivot.keyframe_insert(data_path="rotation_euler",frame=1,index=0)
    pivot.rotation_euler.x=math.radians(90)
    pivot.keyframe_insert(data_path="rotation_euler",frame=48,index=0)
    scene.timeline_markers.new("Gate closed",frame=1)
    scene.timeline_markers.new("Gate open",frame=48)
    scene.frame_start=1
    scene.frame_end=48
    scene.frame_set(1)
    for sign,label in ((-1,"Left"),(1,"Right")):
        x=sign*geo.CABLE_X
        lug=bpy.data.objects.new(f"{label} gate cable lug",None)
        stages[9].objects.link(lug)
        lug.parent=pivot
        lug.location=Vector((x,geo.FRONT-.247,3.78))-pivot.location
        lug.empty_display_size=.10
        cable=part(9,f"{label} drawbridge cable",
                   lambda b:b.tube((0,0,0),(0,1,0),.024,"steel",12))
        cable.location=(x,geo.PULLEY_Y-.114,geo.PULLEY_Z-.066)
        stretch=cable.constraints.new("STRETCH_TO")
        stretch.target=lug
        stretch.rest_length=1
        stretch.volume="NO_VOLUME"
    part(10,"Recessed courtyard and perimeter catwalk",geo.deck)
    part(10,"Garage posts and deck joists",geo.deck_supports)
    part(10,"Garage bay dividers and storage",geo.garage_details)
    part(11,"Well, winch and bucket",lambda b:geo.well(b,-2.61,-2.59))
    buildings=(
        (12,(-4.08,5.72,4.22,2.97),"block","roof",8.01),
        (16,(-5.70,.04,5.94,3.45),"green","rust",8.06),
        (20,(3.18,5.01,7.44,4.30),"wood","roof",8.89),
    )
    for first,plan,material_name,roof_style,ridge in buildings:
        chapel=first==20
        x,y,w,d=plan
        door=-2.37 if chapel else 1.06 if first==12 else 0
        pieces=[
            part(first,STAGE_NAMES[first-1],lambda b:geo.room_base(b,*plan,door)),
            part(first+1,STAGE_NAMES[first],lambda b:geo.room_walls(b,*plan,material_name,chapel,door)),
        ]
        roof_plan=(x,y,d,w) if first in (16,20) else plan
        roofs=[part(first+2,STAGE_NAMES[first+1],lambda b:geo.gable_frame(b,*roof_plan,ridge,chapel))]
        if chapel:
            roofs.append(part(first+2,"Chapel roof covering",lambda b:geo.gable_roof(b,*roof_plan,ridge,roof_style,chapel)))
        else:
            roofs.append(part(first+3,STAGE_NAMES[first+2],lambda b:geo.gable_roof(b,*roof_plan,ridge,roof_style)))
        center=Vector((x,y,0))
        rotation=Matrix.Translation(center)@Matrix.Rotation(math.pi/2,4,"Z")@Matrix.Translation(-center)
        for obj in (roofs if chapel else pieces if first==16 else ()):
            obj.data.transform(rotation)
    part(23,"Chapel bell spire",lambda b:geo.spire(b,1.50,5.01,8.89))
    return model,stages


def camera(group,name,pos,target,span=None,lens=45):
    data=bpy.data.cameras.new(name)
    obj=bpy.data.objects.new(name,data)
    group.objects.link(obj)
    obj.location=pos
    obj.rotation_euler=(Vector(target)-obj.location).to_track_quat("-Z","Y").to_euler()
    data.lens=lens
    data.clip_end=350
    if span is not None:
        data.type="ORTHO"
        data.ortho_scale=span
    return obj


def backdrop(group,mat):
    rings=[]
    segments=96
    for j in range(19):
        angle=min(j,17)*math.pi/34
        radius=48+24*math.sin(angle)
        z=-.136+24*(1-math.cos(angle))+(60 if j==18 else 0)
        rings.extend((radius*math.cos(i*math.tau/segments),radius*math.sin(i*math.tau/segments),z)
                     for i in range(segments))
    faces=[]
    for j in range(18):
        for i in range(segments):
            a=j*segments+i
            c=j*segments+(i+1)%segments
            faces.append((a,c,c+segments,a+segments))
    mesh=bpy.data.meshes.new("Curved studio horizon")
    mesh.from_pydata(rings,[],faces)
    mesh.materials.append(mat)
    for face in mesh.polygons:
        face.use_smooth=True
    group.objects.link(bpy.data.objects.new(mesh.name,mesh))


def studio(scene,mats):
    group=collection("Daylight studio",scene.collection)
    mats["ground"]=material("Studio ground",("494c45","51564e","5a6056"),(.16,.16,.16),.93,0,.015)
    mesh_part(group,"Ground",lambda b:b.box((0,0,-.158),(280,280,.10),"ground"),mats)
    backdrop(group,mats["ground"])
    scene.world=bpy.data.worlds.new("Cool sky")
    scene.world.use_nodes=True
    background=scene.world.node_tree.nodes["Background"]
    background.inputs[0].default_value=(.51,.64,.78,1)
    background.inputs[1].default_value=.60
    sun_data=bpy.data.lights.new("Morning sun","SUN")
    sun_data.energy=2.40
    sun_data.angle=math.radians(12)
    sun_data.color=(1,.90,.76)
    sun=bpy.data.objects.new(sun_data.name,sun_data)
    group.objects.link(sun)
    sun.rotation_euler=Vector((.45,.64,-.91)).to_track_quat("-Z","Y").to_euler()
    for name,pos,energy,size,color in [
        ("Front soft fill",(5,-23,18),5500,19,(.78,.87,1)),
        ("Sky edge",(15,17,28),4800,19,(.91,.94,1)),
    ]:
        data=bpy.data.lights.new(name,"AREA")
        light=bpy.data.objects.new(name,data)
        group.objects.link(light)
        light.location=pos
        light.rotation_euler=(Vector((0,0,3))-light.location).to_track_quat("-Z","Y").to_euler()
        data.energy,data.size,data.color=energy,size,color
    for i,(pos,energy,color) in enumerate((
        ((-1.10,-4.58,3.63),510,(1,.79,.53)),
        ((1.85,4.67,3.56),610,(.83,.87,1)),
    ),1):
        data=bpy.data.lights.new(f"Garage studio fill {i}","AREA")
        data.energy,data.size,data.color=energy,3.15,color
        light=bpy.data.objects.new(data.name,data)
        group.objects.link(light)
        light.location=pos
        light.hide_render=True
    cameras={
        "Overview":camera(group,"Overview",(33,-37,32),(0,0,4.97),44.2),
        "Gate":camera(group,"Gate approach",(11,-36,3.70),(0,-8.65,5.29),lens=34),
        "Deck":camera(group,"Upper deck",(.30,-13.70,14.48),(.18,1.90,6.20),lens=27),
        "Garage":camera(group,"Through the open gate",(1.70,-16.80,2.23),(.25,-1.7,2.49),lens=27),
    }
    scene.camera=cameras["Overview"]
    scene.render.engine="CYCLES"
    scene.cycles.samples=16
    scene.cycles.use_denoising=True
    scene.render.resolution_x=1440
    scene.render.resolution_y=920
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format="JPEG"
    scene.render.image_settings.quality=95
    scene.view_settings.view_transform="AgX"
    scene.unit_settings.system="METRIC"
    return cameras


def shot(scene,camera,path,frame=1):
    scene.frame_set(frame)
    scene.camera=camera
    for light in bpy.data.collections["Daylight studio"].objects:
        if light.name.startswith("Garage studio fill"):
            light.hide_render=camera.name!="Through the open gate"
    scene.render.filepath=str(path)
    bpy.ops.render.render(write_still=True)


def review_cameras(group):
    return {
        "Plan":camera(group,"Roof plan",(0,0,44),(0,0,0),41.8),
        "Gate":camera(group,"Drawbridge approach",(8.3,-23,6.35),(0,-10.80,2.38),lens=39),
    }


def main(repo,destination):
    sys.path.insert(0,str(repo/"tools/blender"))
    destination.mkdir(parents=True,exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    mats=palette()
    model,stages=assemble(scene,mats)
    cameras=studio(scene,mats)
    review=review_cameras(bpy.data.collections["Daylight studio"])
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.object.select_all(action="DESELECT")
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=="VIEW_3D":
                area.spaces.active.region_3d.view_perspective="CAMERA"
    bpy.ops.wm.save_as_mainfile(filepath=str(destination/"Stronghold.blend"),compress=True)
    bpy.context.view_layer.update()
    # FBX has no Blender stretch constraint. Bake the closed pose of each cable.
    for obj in stages[9].objects:
        if obj.constraints:
            matrix=obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).matrix_world.copy()
            obj.constraints.clear()
            obj.matrix_world=matrix
    for obj in model.all_objects:
        obj.select_set(True)
    bpy.ops.export_scene.fbx(filepath=str(destination/"Stronghold.fbx"),use_selection=True,
                             object_types={"EMPTY","MESH"},bake_anim=False,mesh_smooth_type="FACE")


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("repo",type=Path)
    parser.add_argument("destination",type=Path)
    args=parser.parse_args(sys.argv[sys.argv.index("--")+1:])
    main(args.repo.resolve(),args.destination.resolve())
