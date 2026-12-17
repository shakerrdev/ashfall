"""Build the Uni Copter pulley study from the first editable aircraft study."""

import argparse
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector


script_dir = Path(__file__).resolve().parent
sys.path[:0] = [str(script_dir), str(script_dir.parent)]
from uni_copter import box, collection, finish, material, tube


def revolved_rim(group, name, x, y, z, radius, metal, groove):
    profile = [(-0.035, -0.034), (-0.035, -0.006), (-0.027, 0.002),
               (-0.020, 0.002), (-0.011, -0.014), (0.011, -0.014),
               (0.020, 0.002), (0.027, 0.002), (0.035, -0.006), (0.035, -0.034)]
    segments = 48
    vertices = []
    faces = []
    for offset, inset in profile:
        for i in range(segments):
            angle = math.tau * i / segments
            vertices.append((x + offset, y + (radius + inset) * math.cos(angle),
                             z + (radius + inset) * math.sin(angle)))
    for j in range(len(profile)):
        a = j * segments
        b = ((j + 1) % len(profile)) * segments
        for i in range(segments):
            k = (i + 1) % segments
            faces.append((a + i, a + k, b + k, b + i))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    group.objects.link(obj)
    finish(obj, name, metal, group, smooth=True)
    mesh.materials.append(groove)
    for index in range(3 * segments, 6 * segments):
        mesh.polygons[index].material_index = 1


def cable_loop(group, x, pulleys, mat):
    # External tangents meet the visible groove arcs without a kink.
    (front_y, front_z, front_r), (aft_y, aft_z, aft_r) = pulleys
    dy, dz = aft_y - front_y, aft_z - front_z
    center_angle = math.atan2(dz, dy)
    tangent_angle = math.acos((front_r - aft_r) / math.hypot(dy, dz))
    low, high = center_angle - tangent_angle, center_angle + tangent_angle
    curve = bpy.data.curves.new("Boom cable loop", "CURVE")
    curve.dimensions = "3D"
    curve.bevel_depth = 0.011
    curve.bevel_resolution = 2
    spline = curve.splines.new("POLY")
    steps = 32
    spline.points.add(2 * (steps + 1) - 1)
    arcs = [(front_y, front_z, front_r, high, low + math.tau),
            (aft_y, aft_z, aft_r, low, high)]
    for j, (y, z, radius, start, end) in enumerate(arcs):
        for i in range(steps + 1):
            angle = start + (end - start) * i / steps
            spline.points[j * (steps + 1) + i].co = (x, y + radius * math.cos(angle),
                                                     z + radius * math.sin(angle), 1)
    spline.use_cyclic_u = True
    obj = bpy.data.objects.new("Boom cable loop", curve)
    group.objects.link(obj)
    curve.materials.append(mat)
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.convert(target="MESH")


def add_pulleys(tail):
    group = collection("Exposed boom pulleys", tail)
    steel = bpy.data.materials["Oiled dark steel"]
    alloy = bpy.data.materials["Oxide on cast aluminum"]
    ochre = bpy.data.materials["Worn equipment yellow"]
    cable = material("Weathered steel cable", (0.092, 0.082, 0.065), 0.52, 0.75)
    x = -0.235
    centers = [(-1.77, 1.29, 0.218), (-3.72, 1.96, 0.161)]
    for name, (y, z, radius) in zip(("Mid-boom pulley", "Tail pulley"), centers):
        revolved_rim(group, f"{name} rim", x, y, z, radius, steel, cable)
        tube(group, f"{name} hub", (x - 0.046, y, z), (x + 0.046, y, z),
             radius * 0.29, ochre, 24, 0.006)
        for i in range(5):
            angle = math.tau * (i + 0.14) / 5
            center = radius * 0.58
            box(group, f"{name} spoke", (x, y + center * math.cos(angle), z + center * math.sin(angle)),
                (0.035, radius * 0.21, radius * 0.77), ochre, 0.008, angle - math.pi / 2)
        tube(group, f"{name} transverse axle", (x - 0.057, y, z), (0.15, y, z), 0.03, steel, 20, 0.007)
        tube(group, f"{name} axle nut", (x - 0.067, y, z), (x - 0.047, y, z),
             0.037, alloy, 6, 0.004)
        tube(group, f"{name} support collar", (-0.179, y, z), (-0.116, y, z),
             0.06, steel, 18, 0.006)
    cable_loop(group, x, [(y, z, radius - 0.006) for y, z, radius in centers], cable)


def render(scene, camera, path):
    scene.camera = camera
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)


def main(source, output, render_images):
    output.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=str(source))
    scene = bpy.context.scene
    model = bpy.data.collections["02 | Uni Copter"]
    tail = next(group for group in model.children if group.name.startswith("Tail boom"))
    camera = bpy.data.objects["Power bay"].copy()
    camera.data = camera.data.copy()
    camera.name = "Boom detail"
    bpy.data.collections["Studio"].objects.link(camera)
    camera.location = (-9, -5.3, 3.8)
    camera.rotation_euler = (Vector((0, -2.44, 1.58)) - camera.location).to_track_quat("-Z", "Y").to_euler()
    camera.data.ortho_scale = 4.12

    if render_images:
        render(scene, camera, output / "Before-Boom.jpg")
    for obj in list(tail.objects):
        if obj.name.startswith(("Tail drive housing", "Drive cover", "Aft bay diagonal")):
            bpy.data.objects.remove(obj, do_unlink=True)
    add_pulleys(tail)
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active = None
    scene.camera = bpy.data.objects["Three-quarter"]
    scene.render.filepath = "//"
    for image in list(bpy.data.images):
        if image.type == "RENDER_RESULT":
            bpy.data.images.remove(image)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(output / "Uni-Copter.blend"), compress=True)
    for obj in model.all_objects:
        obj.select_set(True)
    bpy.ops.export_scene.fbx(filepath=str(output / "Uni-Copter.fbx"), use_selection=True,
                             object_types={"EMPTY", "MESH"}, bake_anim=False, apply_unit_scale=True,
                             mesh_smooth_type="FACE")
    if render_images:
        for shot, filename in [(camera, "After-Boom.jpg"),
                               (bpy.data.objects["Three-quarter"], "After-Three-quarter.jpg"),
                               (bpy.data.objects["Profile"], "After-Profile.jpg")]:
            render(scene, shot, output / filename)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--render", action="store_true")
    arguments = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    main(arguments.source.resolve(), arguments.output.resolve(), arguments.render)
