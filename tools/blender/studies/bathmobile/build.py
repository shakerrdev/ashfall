import argparse
import math
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector


def build(repo,source,output,render):
    scripts=repo/"tools/blender"
    sys.path[:0]=[str(Path(__file__).resolve().parent),str(scripts),str(scripts/"studies/buggy")]
    arguments=sys.argv
    try:
        sys.argv=[__file__,"--","bathmobile"]
        import scrap_buggy as factory
    finally:
        sys.argv=arguments
    import detail as buggy_detail
    import finish
    import geometry

    output.mkdir(parents=True,exist_ok=True)
    maps=output/"Maps"
    maps.mkdir(exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=str(source))
    bpy.context.preferences.filepaths.save_version=0
    scene=bpy.context.scene
    d=factory.DIMENSIONS
    bpy.context.view_layer.update()

    def preview_material(name):
        mat=bpy.data.materials.get(name)
        if mat is None:
            mat=bpy.data.materials.new(name)
            mat.diffuse_color=factory.geometry.PREVIEW_COLORS.get(name.rsplit("_",1)[-1],(.25,.22,.21,1))
        return mat

    factory.material=preview_material
    wheel_group=factory.build_wheel()
    body,controls,wheel=[bpy.data.objects[name] for name in ("body_LOD0","interior_LOD0","Wheel_LOD0")]
    bpy.context.view_layer.update()
    old_body,old_wheel=body.data,wheel.data
    finish.atlas(maps)
    mat=finish.material(maps)
    mesh=factory.Builder()
    geometry.body(mesh,d)
    finish.finish(body,mesh,d,mat,body=True)
    mesh=factory.Builder()
    buggy_detail.wheel(mesh,d)
    finish.finish(wheel,mesh,d,mat)
    finish.lods(body,(.049,.105),(.53,.19))
    finish.lods(wheel,(.015,.024),(.52,.20))
    for obj in bpy.data.objects:
        if obj.type=="MESH" and obj.name not in (body.name,controls.name,wheel.name):
            obj.hide_set(True)
            obj.hide_render=True
    # Keep both versions' meshes available after the source scene is reloaded.
    old_body.use_fake_user=True
    old_wheel.use_fake_user=True
    bpy.ops.wm.save_as_mainfile(filepath=str(output/"Bathmobile-Rig.blend"))

    bpy.context.view_layer.update()
    before=make_group(scene,"Original Bathmobile")
    after=make_group(scene,"Refit Bathmobile")
    snapshots=(body.matrix_world.copy(),controls.matrix_world.copy())
    mesh_data=((old_body,old_wheel),(body.data,wheel.data))
    control_mesh=controls.data.copy()
    control_mesh.materials.clear()
    for name,color in [("Pedal rubber",(.04,.041,.039,1)),
                       ("Steering grip",(.049,.041,.034,1)),
                       ("Control hardware",(.25,.243,.21,1))]:
        preview=bpy.data.materials.new(name)
        preview.diffuse_color=color
        control_mesh.materials.append(preview)
    for group,(body_data,wheel_data) in zip((before,after),mesh_data):
        duplicate(group,"Chassis and bathtub",body_data,snapshots[0])
        duplicate(group,"Animated controls (static preview)",control_mesh,snapshots[1])
        for side in (-1,1):
            for name in ("front","rear"):
                world=Matrix.Translation((side*d["wheel_x"]*d["scale"],
                                          d[f"wheel_{name}_y"]*d["scale"],d["wheel_radius"]*d["scale"]))
                world @= Matrix.Rotation(math.pi if side>0 else 0,4,"Z")
                duplicate(group,f"{name.title()} {'left' if side<0 else 'right'} wheel",wheel_data,world)
    for group in (body.users_collection[0],wheel_group):
        for obj in list(group.objects):
            bpy.data.objects.remove(obj,do_unlink=True)
        bpy.data.collections.remove(group)
    cameras=set_studio(scene)
    before.hide_render=before.hide_viewport=True
    scene.camera=cameras["Front-quarter"]
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active=None
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=="VIEW_3D":
                area.spaces.active.region_3d.view_perspective="CAMERA"
    bpy.ops.wm.save_as_mainfile(filepath=str(output/"Bathmobile-Studio.blend"))
    if render:
        variants=[(after,before,"Refit")]
        if render=="all":
            variants.append((before,after,"Original"))
        for visible,hidden,label in variants:
            visible.hide_render=visible.hide_viewport=False
            hidden.hide_render=hidden.hide_viewport=True
            for name,camera in cameras.items():
                scene.camera=camera
                scene.render.filepath=str(output/f"{label}-{name}.jpg")
                bpy.ops.render.render(write_still=True)


def make_group(scene,name):
    group=bpy.data.collections.new(name)
    scene.collection.children.link(group)
    return group


def duplicate(group,name,mesh,world):
    obj=bpy.data.objects.new(name,mesh)
    group.objects.link(obj)
    obj.matrix_world=world
    return obj


def set_studio(scene):
    group=make_group(scene,"Studio")
    scene.world=bpy.data.worlds.new("Overcast studio")
    scene.world.use_nodes=True
    world=scene.world.node_tree.nodes["Background"]
    world.inputs[0].default_value=(.37,.43,.48,1)
    world.inputs[1].default_value=.48
    mesh=bpy.data.meshes.new("Studio floor")
    mesh.from_pydata([(-350,-350,-.014),(350,-350,-.014),(350,350,-.014),(-350,350,-.014)],
                     [],[(0,1,2,3)])
    floor=duplicate(group,"Studio floor",mesh,Matrix.Identity(4))
    mat=bpy.data.materials.new("Dark blue-grey studio floor")
    mat.diffuse_color=(.089,.108,.122,1)
    floor.data.materials.append(mat)
    for name,pos,power,size,color in [
        ("Warm key",(-3.8,4.2,6),870,4.8,(1,.89,.73)),
        ("Cool fill",(4,3.8,4),570,5,(.77,.88,1)),
        ("Rear edge",(1,-4.7,4.5),1090,3.5,(1,.84,.71)),
    ]:
        data=bpy.data.lights.new(name,"AREA")
        light=bpy.data.objects.new(name,data)
        group.objects.link(light)
        light.location=pos
        light.rotation_euler=(Vector((0,0,.5))-light.location).to_track_quat("-Z","Y").to_euler()
        data.energy,data.size,data.color=power,size,color
    cameras={}
    for name,pos,target,span in (
        ("Front-quarter",(-5.65,7,3.72),(0,-.035,.72),5.45),
        ("Profile",(-9,0,3.28),(0,-.09,.62),5.10),
        ("Rear-quarter",(4.8,-6.8,3.45),(0,-.14,.72),5.47),
        ("Cabin",(-3.7,-2.62,4.5),(-.08,-.83,.88),2.95),
    ):
        data=bpy.data.cameras.new(name)
        camera=bpy.data.objects.new(name,data)
        group.objects.link(camera)
        camera.location=pos
        camera.rotation_euler=(Vector(target)-camera.location).to_track_quat("-Z","Y").to_euler()
        data.type,data.ortho_scale,data.clip_end="ORTHO",span,450
        cameras[name]=camera
    scene.render.engine="CYCLES"
    scene.cycles.samples=15
    scene.cycles.use_denoising=True
    scene.render.resolution_x=1200
    scene.render.resolution_y=750
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format="JPEG"
    scene.render.image_settings.quality=94
    scene.view_settings.view_transform="AgX"
    return cameras


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("repo",type=Path)
    parser.add_argument("source",type=Path)
    parser.add_argument("output",type=Path)
    parser.add_argument("--render",dest="render",action="store_const",const="all")
    parser.add_argument("--render-refit",dest="render",action="store_const",const="refit")
    args=parser.parse_args(sys.argv[sys.argv.index("--")+1:])
    build(args.repo.resolve(),args.source.resolve(),args.output.resolve(),args.render)
