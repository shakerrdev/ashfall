import json
import math
import pathlib
import sys

import bpy
from mathutils import Vector

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import house_geometry as geometry
from mesh_kit import Builder

RUSTY = {"TinGreen", "TinBlue", "TinGreenInner", "DoorWhite", "SteelRust", "RoofPale", "TinPatch"}


def preview_material(name):
    mat = bpy.data.materials.get(name)
    if mat:
        return mat
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    bsdf = nodes["Principled BSDF"]
    color = geometry.PREVIEW_COLORS.get(name, (0.5, 0.5, 0.5, 1))
    noise = nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 6.0
    noise.inputs["Detail"].default_value = 6.0
    coord = nodes.new("ShaderNodeTexCoord")
    links.new(coord.outputs["Object"], noise.inputs["Vector"])
    ramp = nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.35
    ramp.color_ramp.elements[1].position = 0.75
    c0 = [min(1, c * 0.7) for c in color[:3]] + [1]
    c1 = [min(1, c * 1.25) for c in color[:3]] + [1]
    if name in RUSTY:
        c1 = (0.25, 0.1, 0.04, 1)
        ramp.color_ramp.elements[0].position = 0.55
        ramp.color_ramp.elements[1].position = 0.72
        c0 = color
    ramp.color_ramp.elements[0].color = c0
    ramp.color_ramp.elements[1].color = c1
    links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.75
    if name == "Bulb":
        bsdf.inputs["Emission Color"].default_value = (1, 0.9, 0.7, 1)
        bsdf.inputs["Emission Strength"].default_value = 3.0
    return mat


def build(name, fn, d, location=(0, 0, 0), rotation=0.0):
    obj = bpy.data.objects.new(name, bpy.data.meshes.new(name))
    bpy.context.scene.collection.objects.link(obj)
    b = Builder()
    fn(b, d)
    geometry.finish(b, obj, preview_material)
    obj.location = location
    obj.rotation_euler = (0, 0, rotation)
    print(name, "verts", len(obj.data.vertices), "faces", len(obj.data.polygons))
    return obj


def person(b, d=None):
    b.lathe((0, 0, 0), (0, 0, 1), [(0.0, 0.0), (0.14, 0.0), (0.16, 0.9), (0.22, 1.35), (0.2, 1.5), (0.06, 1.55), (0.1, 1.62), (0.1, 1.75), (0.0, 1.8)], "Mattress", 12)


HEDGEHOGS = {
    "hero_l1": [(-4.9, 3.0, 20), (-4.9, 0.0, 65), (-4.8, -2.9, 10), (-2.0, -4.2, 40), (1.0, -4.1, 75), (4.9, -3.4, 30), (4.95, 0.2, 5), (4.9, 3.2, 50), (2.4, 4.6, 15), (-3.0, 4.6, 80), (0.6, 4.7, 60)],
}
ROOF = {
    "hero_l1": [(-0.9, 0.2, 2.95, 30, 25), (1.2, -0.4, 2.95, 70, -20)],
}


def scene_setup():
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 20
    scene.cycles.use_denoising = True
    scene.render.resolution_x = 960
    scene.render.resolution_y = 600
    world = bpy.data.worlds.new("w")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (0.6, 0.66, 0.72, 1)
    world.node_tree.nodes["Background"].inputs[1].default_value = 0.9
    scene.world = world
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    sun.data.energy = 3.2
    sun.data.angle = math.radians(8)
    sun.rotation_euler = (math.radians(50), math.radians(12), math.radians(-35))
    scene.collection.objects.link(sun)
    ground = bpy.data.objects.new("ground", bpy.data.meshes.new("ground"))
    gb = Builder()
    gb.box((0, 0, -0.01), (60, 60, 0.02), "Ground")
    scene.collection.objects.link(ground)
    geometry.finish(gb, ground, preview_material)
    geometry.PREVIEW_COLORS["Ground"] = (0.33, 0.29, 0.2, 1)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    scene.collection.objects.link(cam)
    scene.camera = cam
    return scene, cam


def shoot(scene, cam, out, name, eye, look, lens=30):
    cam.data.lens = lens
    cam.location = Vector(eye)
    cam.rotation_euler = (Vector(look) - Vector(eye)).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = str(out / f"{name}.png")
    bpy.ops.render.render(write_still=True)


def main(kind, out, only):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    geometry.PREVIEW_COLORS["Ground"] = (0.33, 0.29, 0.2, 1)
    dims = json.loads((HERE / "house_dimensions.json").read_text())
    d = dims[kind]
    scene, cam = scene_setup()
    build("house", geometry.house, d)
    build("foundation", geometry.foundation, d)
    door = build("door", geometry.door_leaf, d)
    door.location = (geometry.wall_x(d, d["door_u"] + d["door_w"]) + 0.01, d["depth"] / 2 - d.get("wall_thick", 0.1) / 2, d["floor"])
    door.rotation_euler = (0, 0, math.radians(100))
    gate = build("gate", geometry.gate_for(d), d)
    gate.location = (d["gate"][0] + 0.02, d["yard"][3] + 0.04, 0.0)
    gate.rotation_euler = (0, 0, math.radians(-80))
    for i, (x, y, yaw) in enumerate(geometry.hedgehog_ring(d)):
        build(f"hh{i}", geometry.hedgehog_grounded, d, (x, y, 0), math.radians(yaw))
    if False:
        for i, (x, y, z, yaw, roll) in enumerate(ROOF.get(kind, [])):
            build(f"rh{i}", geometry.hedgehog_grounded, d, (x, y, d["floor"] + d["wall_h"] + 0.09), math.radians(yaw))
    build("person", person, d, (d["gate"][0] - 0.3, d["yard"][3] + 0.6, 0))
    out.mkdir(parents=True, exist_ok=True)
    views = {
        "wiki": ((4.5, 15.0, 7.5), (0.0, 0.0, 1.8), 30),
        "front": ((0.3, 11.0, 1.75), (0.0, 0.0, 1.4), 32),
        "side": ((12.0, 1.0, 3.0), (0.0, 0.0, 1.2), 30),
        "back": ((6.0, -10.5, 5.0), (0.0, 0.0, 1.0), 30),
        "top": ((0.0, 2.0, 18.0), (0.0, 0.0, 0.0), 30),
        "interior": (((geometry.wall_x(d, d["door_u"] + d["door_w"] / 2)), d["depth"] / 2 - 0.3, d["floor"] + 1.6), (0.0, -d["depth"] / 2, d["floor"] + 0.8), 14),
        "close": ((3.2, d["yard"][3] + 2.2, 1.7), (geometry.wall_x(d, d["door_u"]), d["depth"] / 2, 1.6), 26),
    }
    for name, (eye, look, lens) in views.items():
        if only and name not in only:
            continue
        if name == "interior":
            door.hide_render = True
            for o in bpy.data.objects:
                if o.name == "house":
                    pass
        shoot(scene, cam, out, name, eye, look, lens)
        door.hide_render = False


args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
main(args[0], pathlib.Path(args[1]), args[2:])
