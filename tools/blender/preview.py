import json
import math
import pathlib
import sys

import bpy
from mathutils import Vector

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from mesh_kit import Builder

VIEWS = {
    "praga": (Vector((0, -1.2, 1.4)), [("front", 35, 2.2, 9), ("side", 90, 1.2, 10), ("rear", 215, 3.0, 10), ("top", 140, 8, 6), ("front_low", 10, 0.6, 6), ("cab", 60, 1.2, 4)]),
    "origins": (Vector((0, 0.0, 0.7)), [("front", 35, 1.6, 6), ("side", 90, 0.8, 6.5), ("rear", 215, 2.0, 6), ("top", 140, 5, 4), ("front_low", 10, 0.5, 4.5), ("side_left", 270, 0.8, 6.5), ("ram", 28, 0.9, 4.8)]),
    "bathmobile": (Vector((0, -0.2, 0.7)), [("front", 35, 1.6, 6), ("side", 90, 0.8, 6.5), ("rear", 215, 2.0, 6), ("top", 140, 5, 4), ("front_low", 10, 0.5, 4.5)]),
    "suv": (Vector((0, -0.1, 1.0)), [("front", 35, 1.8, 7.5), ("side", 90, 0.9, 8), ("rear", 215, 2.2, 7.5), ("top", 140, 5, 5.5), ("front_low", 10, 0.6, 6)]),
    "capri": (Vector((0, -0.1, 0.8)), [("front", 35, 1.6, 6.5), ("side", 90, 0.8, 7), ("rear", 215, 2.0, 6.5), ("top", 140, 5, 4.5), ("front_low", 10, 0.5, 5)]),
    "buggy": (Vector((0, 0.1, 0.7)), [("front", 35, 1.6, 6), ("side", 90, 0.8, 6.5), ("rear", 215, 2.0, 6), ("top", 140, 5, 4), ("ram", 28, 0.9, 4.8), ("front_low", 10, 0.5, 4.5), ("cockpit", 160, 1.8, 2.6)]),
}

POV = {
    "praga": (Vector((0.45, 0.1, 1.85)), Vector((0.3, 3.0, 1.45))),
    "buggy": (Vector((-0.36, -0.25, 1.22)), Vector((-0.3, 3.0, 0.85))),
    "origins": (Vector((-0.35, -0.71, 1.18)), Vector((-0.3, 3.0, 0.8))),
    "bathmobile": (Vector((-0.35, -0.8, 1.25)), Vector((-0.3, 3.0, 0.8))),
    "capri": (Vector((-0.33, -0.8, 1.3)), Vector((-0.3, 3.0, 0.9))),
    "suv": (Vector((-0.38, -0.8, 1.35)), Vector((-0.3, 3.0, 1.0))),
}


def render(kind, out, only=None):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if kind == "praga":
        import praga_geometry as geometry
        d = json.loads((HERE / "praga_dimensions.json").read_text())
        parts = [geometry.body, geometry.main_rotor, geometry.tail_rotor]
    else:
        if kind.startswith("suv"):
            import suv_geometry as geometry
            d = json.loads((HERE / "suv_dimensions.json").read_text())
        elif kind.startswith("capri"):
            import capri_geometry as geometry
            d = json.loads((HERE / "capri_dimensions.json").read_text())
        elif kind.startswith("bathmobile"):
            import bathmobile_geometry as geometry
            d = json.loads((HERE / "bathmobile_dimensions.json").read_text())
        elif kind.startswith("origins"):
            import buggy_origins_geometry as geometry
            d = json.loads((HERE / "buggy_origins_dimensions.json").read_text())
        else:
            import buggy_geometry as geometry
            d = json.loads((HERE / "buggy_dimensions.json").read_text())
        parts = [geometry.body, geometry.wheel_preview]
        if "_ram" in kind:
            parts.append(geometry.plow_ram)
        elif kind.endswith("_dozer"):
            parts.append(geometry.plow_dozer)
        if "_plates" in kind:
            parts.append(geometry.engine_plates)
    scene = bpy.context.scene
    for i, fn in enumerate(parts):
        obj = bpy.data.objects.new(f"part{i}", bpy.data.meshes.new(f"part{i}"))
        scene.collection.objects.link(obj)
        b = Builder()
        fn(b, d)

        def resolve(name):
            mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
            mat.use_nodes = True
            bsdf = mat.node_tree.nodes.get("Principled BSDF")
            color = geometry.PREVIEW_COLORS.get(name, (0.5, 0.5, 0.5, 1))
            bsdf.inputs["Base Color"].default_value = color
            bsdf.inputs["Roughness"].default_value = 0.65
            bsdf.inputs["Metallic"].default_value = 0.3 if name in ("Steel", "Truss", "Frame") else 0.0
            return mat

        b.finish(obj, resolve)
        print(kind, i, "verts", len(obj.data.vertices), "faces", len(obj.data.polygons))
    for name, mat in list(bpy.data.materials.items()):
        if mat.users == 0:
            bpy.data.materials.remove(mat)
    ground = bpy.data.objects.new("ground", bpy.data.meshes.new("ground"))
    gb = Builder()
    gb.box((0, 0, -0.01), (40, 40, 0.02), "Ground")
    scene.collection.objects.link(ground)
    gb.finish(ground, lambda n: bpy.data.materials.get(n) or bpy.data.materials.new(n))
    ground.data.materials[0].diffuse_color = (0.35, 0.37, 0.3, 1)
    ground.data.materials[0].use_nodes = True
    ground.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.3, 0.32, 0.26, 1)
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 24
    scene.cycles.use_denoising = False
    scene.render.resolution_x = 900
    scene.render.resolution_y = 600
    world = bpy.data.worlds.new("w")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (0.55, 0.62, 0.7, 1)
    world.node_tree.nodes["Background"].inputs[1].default_value = 0.8
    scene.world = world
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    sun.data.energy = 3.5
    sun.rotation_euler = (math.radians(45), math.radians(10), math.radians(40))
    scene.collection.objects.link(sun)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    cam.data.lens = 32
    scene.collection.objects.link(cam)
    scene.camera = cam
    target, views = VIEWS[kind.split("_")[0]]
    out.mkdir(parents=True, exist_ok=True)
    for name, angle, height, dist in views:
        if only and name not in only:
            continue
        a = math.radians(angle)
        cam.location = target + Vector((math.sin(a) * dist, math.cos(a) * dist, height))
        cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = str(out / f"{name}.png")
        bpy.ops.render.render(write_still=True)
    if not only or "pov" in only:
        eye, look = POV[kind.split("_")[0]]
        cam.data.lens = 18
        cam.location = eye
        cam.rotation_euler = (look - eye).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = str(out / "pov.png")
        bpy.ops.render.render(write_still=True)


args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
render(args[0], pathlib.Path(args[1]), args[2:] or None)
