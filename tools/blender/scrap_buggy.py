import math
import pathlib
import sys
import traceback

import bmesh
import bpy
from mathutils import Matrix, Vector

REPO = pathlib.Path(__file__).resolve().parents[2]
SOURCE = REPO / "tools" / "blender" / "SampleCar_01.fbx"
TARGET = REPO / "Assets" / "Vehicles" / "Wheeled" / "ASH_ScrapBuggy" / "ASH_ScrapBuggy.fbx"
PREVIEW = REPO / "work" / "buggy"

MATERIALS = {
    "Frame": "{E4F6CF88518CFBFB}Assets/Vehicles/Wheeled/ASH_ScrapBuggy/Data/ASH_ScrapBuggy_Frame.emat",
    "Paint": "{9D02453554DA8411}Assets/Vehicles/Wheeled/ASH_ScrapBuggy/Data/ASH_ScrapBuggy_Paint.emat",
    "Seat": "{9C85FE8CBFD04C89}Assets/Vehicles/Wheeled/ASH_ScrapBuggy/Data/ASH_ScrapBuggy_Seat.emat",
    "Engine": "{1424BEDD079357AB}Assets/Vehicles/Wheeled/ASH_ScrapBuggy/Data/ASH_ScrapBuggy_Engine.emat",
    "Floor": "{DC9E1A38CEDC85E2}Assets/Vehicles/Wheeled/ASH_ScrapBuggy/Data/ASH_ScrapBuggy_Floor.emat",
    "Tire": "{E13F7A2AFA10ECE5}Assets/Vehicles/Wheeled/ASH_ScrapBuggy/Data/ASH_ScrapBuggy_Tire.emat",
    "Lens": "{AA1280DF2B5CD7C5}Assets/Vehicles/Wheeled/ASH_ScrapBuggy/Data/ASH_ScrapBuggy_Lens.emat",
}

SAMPLE_MATERIALS = {
    "SampleCar_01_interior_01": "{F5900904E0856A51}Assets/Vehicles/Wheeled/SampleCar_01/Data/SampleCar_01_interior_01.emat",
    "SampleCar_01_interior_02": "{AB7820475F08E45E}Assets/Vehicles/Wheeled/SampleCar_01/Data/SampleCar_01_interior_02.emat",
    "SampleCar_01_undercarriage": "{090526960161DB8E}Assets/Vehicles/Wheeled/SampleCar_01/Data/SampleCar_01_undercarriage.emat",
}

REMOVE = [
    "glass2_LOD0",
    "UTM_FG_Door_L01",
    "UTM_FG_Door_L02",
    "UTM_FG_Door_R01",
    "UTM_FG_Door_R02",
    "UTM_FG_Hood",
    "UTM_FG_Trunk",
    "UTM_FG_Trunk2",
    "UTM_FG_Body_02",
]

KEEP_INTERIOR_GROUPS = {"v_steering_wheel", "v_gearshift", "v_handbrake", "v_pedal_throttle", "v_pedal_brake", "v_pedal_clutch"}


class Builder:
    def __init__(self):
        self.bm = bmesh.new()
        self.uv = self.bm.loops.layers.uv.new("UVChannel_1")
        self.uv2 = self.bm.loops.layers.uv.new("UVChannel_2")
        self.slots = []

    def slot(self, name):
        if name not in self.slots:
            self.slots.append(name)
        return self.slots.index(name)

    def face(self, verts, material, smooth):
        face = self.bm.faces.new(verts)
        face.material_index = self.slot(material)
        face.smooth = smooth
        return face

    def tube(self, a, b, radius, material="Frame", segments=10, caps=True):
        a = Vector(a)
        b = Vector(b)
        axis = (b - a).normalized()
        helper = Vector((0, 0, 1)) if abs(axis.z) < 0.9 else Vector((1, 0, 0))
        u = axis.cross(helper).normalized()
        v = axis.cross(u).normalized()
        ring_a = []
        ring_b = []
        for i in range(segments):
            angle = 2 * math.pi * i / segments
            offset = (u * math.cos(angle) + v * math.sin(angle)) * radius
            ring_a.append(self.bm.verts.new(a + offset))
            ring_b.append(self.bm.verts.new(b + offset))
        for i in range(segments):
            j = (i + 1) % segments
            self.face([ring_a[i], ring_a[j], ring_b[j], ring_b[i]], material, True)
        if caps:
            self.face(list(reversed(ring_a)), material, False)
            self.face(ring_b, material, False)

    def path(self, points, radius, material="Frame", segments=10):
        for a, b in zip(points, points[1:]):
            self.tube(a, b, radius, material, segments)
        for p in points[1:-1]:
            self.ball(p, radius, material)

    def ball(self, center, radius, material="Frame"):
        result = bmesh.ops.create_uvsphere(self.bm, u_segments=8, v_segments=6, radius=radius, matrix=Matrix.Translation(Vector(center)))
        for face in {f for v in result["verts"] for f in v.link_faces}:
            face.material_index = self.slot(material)
            face.smooth = True

    def hexa(self, corners, material, smooth=False):
        verts = [self.bm.verts.new(Vector(c)) for c in corners]
        faces = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
        for f in faces:
            self.face([verts[i] for i in f], material, smooth)

    def box(self, center, size, material, tilt_x=0.0):
        cx, cy, cz = center
        sx, sy, sz = size[0] / 2, size[1] / 2, size[2] / 2
        rot = Matrix.Rotation(math.radians(tilt_x), 3, "X")
        corners = []
        for z in (-sz, sz):
            for x, y in ((-sx, -sy), (sx, -sy), (sx, sy), (-sx, sy)):
                p = rot @ Vector((x, y, z))
                corners.append((cx + p.x, cy + p.y, cz + p.z))
        self.hexa(corners, material)

    def disc(self, center, axis, radius, depth, material, segments=16, rim_material=None):
        c = Vector(center)
        ax = Vector(axis).normalized()
        self.tube(c - ax * depth / 2, c + ax * depth / 2, radius, rim_material or material, segments, caps=False)
        helper = Vector((0, 0, 1)) if abs(ax.z) < 0.9 else Vector((1, 0, 0))
        u = ax.cross(helper).normalized()
        v = ax.cross(u).normalized()
        for sign in (-1, 1):
            ring = [self.bm.verts.new(c + ax * sign * depth / 2 + (u * math.cos(2 * math.pi * i / segments) + v * math.sin(2 * math.pi * i / segments)) * radius) for i in range(segments)]
            self.face(ring if sign > 0 else list(reversed(ring)), material, False)

    def finish(self, obj):
        bm = self.bm
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        for face in bm.faces:
            n = face.normal
            axis = max(range(3), key=lambda i: abs(n[i]))
            for loop in face.loops:
                p = loop.vert.co
                if axis == 0:
                    uv = (p.y, p.z)
                elif axis == 1:
                    uv = (p.x, p.z)
                else:
                    uv = (p.x, p.y)
                loop[self.uv].uv = uv
                loop[self.uv2].uv = (0.5, 0.5)
        inverse = obj.matrix_world.inverted()
        bm.transform(inverse)
        mesh = obj.data
        bm.to_mesh(mesh)
        bm.free()
        mesh.materials.clear()
        for name in self.slots:
            mesh.materials.append(material("ASH_ScrapBuggy_" + name))
        for group in list(obj.vertex_groups):
            obj.vertex_groups.remove(group)
        group = obj.vertex_groups.new(name="v_body")
        group.add(list(range(len(mesh.vertices))), 1.0, "REPLACE")


def material(name):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name)
    short = name.replace("ASH_ScrapBuggy_", "")
    mat.ebt_enfusion_shader_type = "MatPBRBasic"
    mat.ebt_resource_name = MATERIALS[short]
    colors = {"Frame": (0.35, 0.25, 0.18, 1), "Paint": (0.45, 0.08, 0.05, 1), "Seat": (0.6, 0.05, 0.04, 1), "Engine": (0.08, 0.08, 0.08, 1), "Floor": (0.3, 0.3, 0.28, 1), "Tire": (0.02, 0.02, 0.02, 1), "Lens": (1, 0.95, 0.8, 1)}
    mat.diffuse_color = colors.get(short, (0.5, 0.5, 0.5, 1))
    return mat


def build_body(b):
    rail_z = 0.34
    for x in (-0.62, 0.62):
        b.tube((x, -1.9, rail_z), (x, 1.78, rail_z), 0.04)
    for y in (-1.9, -0.62, 0.62, 1.78):
        b.tube((-0.62, y, rail_z), (0.62, y, rail_z), 0.035)

    hoop_y = -0.64
    top_z = 1.44
    for s in (-1, 1):
        b.path([(s * 0.66, hoop_y, rail_z), (s * 0.64, hoop_y, top_z - 0.08), (s * 0.56, hoop_y, top_z)], 0.032)
        b.path([(s * 0.7, 0.62, 0.5), (s * 0.66, 0.45, 0.88), (s * 0.58, 0.08, top_z)], 0.032)
        b.tube((s * 0.58, 0.08, top_z), (s * 0.56, hoop_y, top_z), 0.032)
        b.tube((s * 0.56, hoop_y, top_z), (s * 0.55, -1.9, 0.62), 0.03)
        b.tube((s * 0.62, -1.9, rail_z), (s * 0.55, -1.9, 0.62), 0.03)
        b.tube((s * 0.62, 0.62, rail_z), (s * 0.7, 0.62, 0.5), 0.032)
        b.tube((s * 0.71, 0.55, 0.6), (s * 0.71, -0.55, 0.6), 0.03)
        b.tube((s * 0.62, 0.55, rail_z), (s * 0.71, 0.55, 0.6), 0.025)
        b.tube((s * 0.62, -0.55, rail_z), (s * 0.71, -0.55, 0.6), 0.025)
        b.path([(s * 0.66, 0.45, 0.88), (s * 0.52, 1.55, 0.7), (s * 0.5, 1.78, rail_z)], 0.03)
        b.tube((s * 0.62, 1.78, rail_z), (s * 0.5, 1.78, rail_z), 0.03)
        b.tube((s * 0.62, -0.62, rail_z), (s * 0.66, hoop_y, rail_z), 0.03)
    b.tube((-0.56, hoop_y, top_z), (0.56, hoop_y, top_z), 0.032)
    b.tube((-0.58, 0.08, top_z), (0.58, 0.08, top_z), 0.032)
    b.tube((-0.58, 0.08, top_z), (0.56, hoop_y, top_z), 0.028)
    b.tube((-0.64, hoop_y, 0.95), (0.64, hoop_y, 0.95), 0.03)
    b.tube((-0.64, hoop_y, 0.95), (0.56, hoop_y, top_z), 0.026)
    b.tube((-0.66, 0.45, 0.88), (0.66, 0.45, 0.88), 0.03)
    b.tube((-0.55, -1.9, 0.62), (0.55, -1.9, 0.62), 0.03)

    for s in (-1, 1):
        b.tube((s * 0.55, 2.0, 0.3), (s * 0.55, 2.0, 0.88), 0.035)
        b.tube((s * 0.55, 2.0, 0.36), (s * 0.5, 1.78, rail_z), 0.03)
        b.tube((s * 0.55, 2.0, 0.78), (s * 0.52, 1.6, 0.7), 0.028)
    b.path([(-0.55, 2.0, 0.88), (-0.35, 2.02, 0.94), (0.35, 2.02, 0.94), (0.55, 2.0, 0.88)], 0.035)
    for z in (0.5, 0.66):
        b.tube((-0.55, 2.0, z), (0.55, 2.0, z), 0.025)
    for x in (-0.2, 0.2):
        b.tube((x, 2.0, 0.36), (x, 2.0, 0.92), 0.022)

    b.hexa([(-0.48, 0.5, 0.62), (0.48, 0.5, 0.62), (0.48, 1.62, 0.6), (-0.48, 1.62, 0.6),
            (-0.5, 0.48, 0.86), (0.5, 0.48, 0.86), (0.48, 1.62, 0.68), (-0.48, 1.62, 0.68)], "Paint")
    b.box((0, 1.68, 0.5), (0.8, 0.05, 0.34), "Frame")
    for z in (0.38, 0.45, 0.52, 0.59, 0.66):
        b.tube((-0.38, 1.71, z), (0.38, 1.71, z), 0.012, "Engine", 6)
    b.box((0, 1.12, 0.47), (0.56, 0.7, 0.3), "Engine")
    b.box((0.18, 1.12, 0.66), (0.12, 0.5, 0.1), "Engine")
    b.disc((-0.18, 0.95, 0.68), (0, 0, 1), 0.12, 0.09, "Engine")

    for s, x in ((-1, -0.63), (1, 0.63)):
        b.disc((x, 1.86, 0.67), (0, 1, 0), 0.085, 0.12, "Lens", 14, "Engine")
        b.tube((x, 1.8, 0.67), (s * 0.52, 1.6, 0.7), 0.015, "Engine", 6)
    for x in (-0.32, 0.32):
        b.disc((x, 0.12, top_z + 0.09), (0, 1, 0), 0.07, 0.1, "Lens", 12, "Engine")
        b.tube((x, 0.08, top_z + 0.02), (x, 0.1, top_z + 0.06), 0.015, "Engine", 6)

    b.box((0, -0.2, 0.37), (1.3, 2.0, 0.03), "Floor")
    b.box((0, -1.32, 0.5), (1.18, 1.1, 0.03), "Floor")
    b.box((0, -1.32, 0.42), (0.8, 0.45, 0.14), "Paint")
    b.box((0.4, -1.5, 0.66), (0.18, 0.34, 0.3), "Paint")
    b.disc((-0.05, -1.98, 0.72), (0, 1, 0), 0.31, 0.19, "Tire", 20)
    b.disc((-0.05, -1.98, 0.72), (0, 1, 0), 0.17, 0.2, "Engine", 12)
    b.tube((-0.25, -1.9, 0.62), (-0.25, -1.9, 0.95), 0.02)
    b.tube((0.15, -1.9, 0.62), (0.15, -1.9, 0.95), 0.02)

    b.tube((-0.33, 0.62, 0.8), (-0.33, 0.36, 0.89), 0.025, "Engine", 8)
    b.box((-0.03, 0.6, 0.84), (1.3, 0.12, 0.16), "Paint")

    b.path([(0.38, 1.0, 0.36), (0.66, 0.6, 0.3), (0.62, -1.7, 0.26), (0.44, -1.86, 0.22)], 0.03, "Engine", 8)


def build_seats(b):
    for x, y in ((-0.35, -0.21), (0.35, -0.08)):
        b.box((x, y + 0.02, 0.47), (0.48, 0.5, 0.11), "Seat")
        b.box((x, y - 0.27, 0.82), (0.48, 0.1, 0.64), "Seat", tilt_x=-12)
        b.box((x, y - 0.3, 1.2), (0.26, 0.08, 0.16), "Seat", tilt_x=-12)
        for dx in (-0.2, 0.2):
            b.tube((x + dx, y + 0.2, 0.38), (x + dx, y + 0.2, 0.42), 0.02, "Engine", 6)
            b.tube((x + dx, y - 0.2, 0.38), (x + dx, y - 0.2, 0.42), 0.02, "Engine", 6)


def keep_interior_controls(obj):
    names = {g.index: g.name for g in obj.vertex_groups}
    remove = []
    for v in obj.data.vertices:
        if not v.groups:
            remove.append(v.index)
            continue
        main = max(v.groups, key=lambda g: g.weight)
        if names.get(main.group) not in KEEP_INTERIOR_GROUPS:
            remove.append(v.index)
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[bm.verts[i] for i in remove], context="VERTS")
    bm.to_mesh(obj.data)
    bm.free()


def replace_collider(obj, builder_fn):
    material_slot = obj.data.materials[0]
    b = Builder()
    builder_fn(b)
    bm = b.bm
    for face in bm.faces:
        face.material_index = 0
    bm.transform(obj.matrix_world.inverted())
    bm.to_mesh(obj.data)
    bm.free()
    obj.data.materials.clear()
    obj.data.materials.append(material_slot)


def render_previews(collection):
    PREVIEW.mkdir(parents=True, exist_ok=True)
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE_NEXT"
    scene.render.resolution_x = 960
    scene.render.resolution_y = 640
    scene.render.film_transparent = False
    world = bpy.data.worlds.new("preview") if scene.world is None else scene.world
    scene.world = world
    world.color = (0.55, 0.6, 0.65)
    for mat in bpy.data.materials:
        mat.use_nodes = True
        bsdf = mat.node_tree.nodes.get("Principled BSDF")
        if bsdf:
            bsdf.inputs["Base Color"].default_value = mat.diffuse_color
            bsdf.inputs["Roughness"].default_value = 0.7
    for obj in bpy.data.objects:
        if obj.type == "MESH" and (obj.name.startswith(("U", "OCC_")) or obj.name.startswith("COM")):
            obj.hide_render = True
    wheels = Builder()
    for x in (-0.81, 0.81):
        for y in (1.18, -1.28):
            wheels.disc((x, y, 0.32), (1, 0, 0), 0.31, 0.2, "Tire", 20)
    wheel_obj = bpy.data.objects.new("preview_wheels", bpy.data.meshes.new("preview_wheels"))
    scene.collection.objects.link(wheel_obj)
    wheels.finish(wheel_obj)
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    sun.data.energy = 4
    sun.rotation_euler = (math.radians(50), 0, math.radians(35))
    scene.collection.objects.link(sun)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    cam.data.lens = 35
    scene.collection.objects.link(cam)
    scene.camera = cam
    target = Vector((0, 0, 0.7))
    for name, angle, height, dist in (("front", 30, 1.6, 6.5), ("side", 90, 1.2, 6.5), ("rear", 210, 1.8, 6.5), ("top", 60, 5.5, 4.0), ("cockpit", 150, 2.4, 2.6)):
        a = math.radians(angle)
        cam.location = target + Vector((math.sin(a) * dist, math.cos(a) * dist, height))
        cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = str(PREVIEW / f"{name}.png")
        bpy.ops.render.render(write_still=True)


def main():
    import addon_utils
    addon_utils.enable("EnfusionBlenderTools", default_set=True)
    from EnfusionBlenderTools.core.fbx import fbx_io, skeleton_import

    bpy.ops.wm.read_homefile(use_empty=True)
    before = set(bpy.data.objects)
    bpy.ops.wm.fbx_import(filepath=str(SOURCE), use_anim=False)
    skeleton_import.rebuild_skeletons_from_fbx(before, SOURCE)

    objects = {o.name: o for o in bpy.data.objects}
    print("IMPORTED", sorted(objects))

    for name in REMOVE:
        if name in objects:
            bpy.data.objects.remove(objects[name], do_unlink=True)

    for mat in bpy.data.materials:
        if mat.name in SAMPLE_MATERIALS:
            mat.ebt_enfusion_shader_type = "MatPBRBasic"
            mat.ebt_resource_name = SAMPLE_MATERIALS[mat.name]

    body = objects["body_LOD0"]
    b = Builder()
    build_body(b)
    build_seats(b)
    b.finish(body)

    keep_interior_controls(objects["interior_LOD0"])

    replace_collider(objects["UTM_FG_Body_01"], build_body)
    replace_collider(objects["UTM_FG_Interior"], build_seats)

    collection = bpy.data.collections.new("ASH_ScrapBuggy")
    bpy.context.scene.collection.children.link(collection)
    for obj in list(bpy.data.objects):
        for c in list(obj.users_collection):
            c.objects.unlink(obj)
        collection.objects.link(obj)

    TARGET.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(REPO / "work" / "ASH_ScrapBuggy.blend"))

    settings = fbx_io.FBXExportSettings(
        export_as_single_simple_collider=False,
        force_guid_usage=False,
        update_surface_materials=False,
        global_scale=1.0,
        validation_level=None,
    )
    result = fbx_io.export_collection(TARGET, collection, settings)
    for xob in result.xob_resources:
        print("XOB", xob.resource_name)

    if "--preview" in sys.argv:
        render_previews(collection)


try:
    main()
    print("status: OK")
except Exception:
    traceback.print_exc()
    print("status: FAIL")
