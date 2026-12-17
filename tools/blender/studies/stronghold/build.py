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
    part(9,"Gate posts and lanterns",geo.gate_frame)
    gate=part(9,"Timber gate leaf",geo.gate_panel)
    pivot=bpy.data.objects.new("Main gate pivot | closed 1, open 48",None)
    stages[9].objects.link(pivot)
    pivot.location=(0,geo.FRONT,geo.GATE_TOP)
    pivot.empty_display_size=.55
    gate.data.transform(Matrix.Translation(-pivot.location))
    gate.parent=pivot
    pivot.rotation_euler.x=0
    pivot.keyframe_insert(data_path="rotation_euler",frame=1,index=0)
    pivot.rotation_euler.x=math.radians(78)
    pivot.keyframe_insert(data_path="rotation_euler",frame=48,index=0)
    scene.timeline_markers.new("Gate closed",frame=1)
    scene.timeline_markers.new("Gate open",frame=48)
    scene.frame_start=1
    scene.frame_end=48
    scene.frame_set(1)
    part(10,"Upper deck and access stair",geo.deck)
    part(10,"Garage supply crates",geo.garage_details)
    part(11,"Well, winch and bucket",lambda b:geo.well(b,2.52,-3.66))
    buildings=(
        (12,(-5.91,4.51,4.53,4.42),"block","roof",8.01),
        (16,(-4.83,-.76,5.21,3.83),"green","rust",8.06),
        (20,(4.69,5.14,4.79,5.94),"wood","roof",8.89),
    )
    for first,plan,material_name,roof_style,ridge in buildings:
        chapel=first==20
        part(first,STAGE_NAMES[first-1],lambda b:geo.room_base(b,*plan))
        part(first+1,STAGE_NAMES[first],lambda b:geo.room_walls(b,*plan,material_name,chapel))
        part(first+2,STAGE_NAMES[first+1],lambda b:geo.gable_frame(b,*plan,ridge,chapel))
        if chapel:
            part(first+2,"Chapel roof covering",lambda b:geo.gable_roof(b,*plan,ridge,roof_style,chapel))
        else:
            part(first+3,STAGE_NAMES[first+2],lambda b:geo.gable_roof(b,*plan,ridge,roof_style))
    part(23,"Chapel bell spire",lambda b:geo.spire(b,4.69,4.47,8.89))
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


def main(repo,destination,render):
    sys.path.insert(0,str(repo/"tools/blender"))
    destination.mkdir(parents=True,exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    mats=palette()
    model,stages=assemble(scene,mats)
    cameras=studio(scene,mats)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.object.select_all(action="DESELECT")
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=="VIEW_3D":
                area.spaces.active.region_3d.view_perspective="CAMERA"
    bpy.ops.wm.save_as_mainfile(filepath=str(destination/"Stronghold.blend"),compress=True)
    for obj in model.all_objects:
        obj.select_set(True)
    bpy.ops.export_scene.fbx(filepath=str(destination/"Stronghold.fbx"),use_selection=True,
                             object_types={"EMPTY","MESH"},bake_anim=False,mesh_smooth_type="FACE")
    if render:
        for name in ("Overview","Gate","Deck"):
            shot(scene,cameras[name],destination/f"Complete-{name}.jpg")
        shot(scene,cameras["Garage"],destination/"Open-Gate-Garage.jpg",48)
        for level in stages[11:]:
            level.hide_render=True
        shot(scene,cameras["Overview"],destination/"Stage10-Overview.jpg")


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("repo",type=Path)
    parser.add_argument("destination",type=Path)
    parser.add_argument("--render",action="store_true")
    args=parser.parse_args(sys.argv[sys.argv.index("--")+1:])
    main(args.repo.resolve(),args.destination.resolve(),args.render)
