import sys
from pathlib import Path

import bmesh
import bpy

sys.path.insert(0,str(Path(__file__).resolve().parent))
from build import camera, review_cameras, shot


def section(obj,height):
    mesh=bmesh.new()
    mesh.from_mesh(obj.data)
    geometry=list(mesh.verts)+list(mesh.edges)+list(mesh.faces)
    bmesh.ops.bisect_plane(mesh,geom=geometry,dist=.0001,plane_co=(0,0,height),
                         plane_no=(0,0,1),clear_outer=True)
    mesh.to_mesh(obj.data)
    mesh.free()


def main(source, destination, version, views):
    bpy.ops.wm.open_mainfile(filepath=str(source))
    scene=bpy.context.scene
    group=bpy.data.collections["Daylight studio"]
    review=review_cameras(group)
    review["Deck"]=bpy.data.objects["Upper deck"]
    review["Garage"]=bpy.data.objects["Through the open gate"]
    scene.cycles.samples=12
    for name in (name for name in views if name!="Cutaway"):
        frame=48 if name in ("Gate","Garage") else 1
        shot(scene,review[name],destination/f"{version}-{name}.jpg",frame)
    if "Cutaway" in views:
        stages=bpy.data.collections["Stronghold | Stage collections"]
        for stage in stages.children:
            if int(stage.name[:2])>=11:
                stage.hide_render=True
        bpy.data.objects["Recessed courtyard and perimeter catwalk"].hide_render=True
        for obj in list(stages.all_objects):
            if obj.type!="MESH":
                continue
            if obj.name.endswith("drawbridge cable") or obj.name=="Pulley sheaves and cross shaft":
                obj.hide_render=True
            elif (obj.name.endswith(("tower","palisade"))
                  or obj.name in ("Garage posts and deck joists","Gate jambs, lower hinges and lanterns")):
                section(obj,3.10)
        cutaway=camera(group,"Garage plan cutaway",(0,-1.15,44),(0,-1.15,0),44.5)
        shot(scene,cutaway,destination/"Revised-Garage-Plan.jpg",48)


if __name__=="__main__":
    source,destination,version,*views=sys.argv[sys.argv.index("--")+1:]
    if not views:
        views=["Plan","Deck","Gate","Garage"]
        if version=="Revised":
            views.append("Cutaway")
    main(Path(source).resolve(),Path(destination).resolve(),version,views)
