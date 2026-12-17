import argparse
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector


def material(name, color, roughness, metal=0, wear=None):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1)
    mat.use_nodes = True
    tree = mat.node_tree
    shader = tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (*color, 1)
    shader.inputs["Roughness"].default_value = roughness
    shader.inputs["Metallic"].default_value = metal
    if wear:
        coords = tree.nodes.new("ShaderNodeTexCoord")
        noise = tree.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = wear[1]
        noise.inputs["Roughness"].default_value = 0.75
        tree.links.new(coords.outputs["Object"], noise.inputs["Vector"])
        ramp = tree.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].position = 0.28
        ramp.color_ramp.elements[0].color = (*wear[0], 1)
        ramp.color_ramp.elements[1].position = 0.51
        ramp.color_ramp.elements[1].color = (*color, 1)
        ramp.color_ramp.elements.new(0.7).color = (*(v * 1.18 for v in color), 1)
        tree.links.new(noise.outputs["Fac"], ramp.inputs[0])
        tree.links.new(ramp.outputs[0], shader.inputs["Base Color"])
        texture = tree.nodes.new("ShaderNodeTexNoise")
        texture.inputs["Scale"].default_value = 155
        tree.links.new(coords.outputs["Object"], texture.inputs["Vector"])
        bump = tree.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.21
        bump.inputs["Distance"].default_value = 0.006
        tree.links.new(texture.outputs["Fac"], bump.inputs["Height"])
        tree.links.new(bump.outputs[0], shader.inputs["Normal"])
    return mat


def collection(name, parent=None):
    group = bpy.data.collections.new(name)
    (parent or bpy.context.scene.collection).children.link(group)
    return group


def finish(obj, name, mat, group, bevel=0, smooth=False):
    obj.name = name
    if group not in obj.users_collection:
        for current in list(obj.users_collection):
            current.objects.unlink(obj)
        group.objects.link(obj)
    obj.data.materials.append(mat)
    if smooth:
        for face in obj.data.polygons:
            face.use_smooth = True
    if bevel:
        edge = obj.modifiers.new("Edge radius", "BEVEL")
        edge.width = bevel
        edge.segments = 2
        edge.profile = 0.5
        edge.harden_normals = True
        normal = obj.modifiers.new("Face normals", "WEIGHTED_NORMAL")
        normal.keep_sharp = True
    return obj


def box(group, name, location, size, mat, bevel=0.012, tilt=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    obj = bpy.context.object
    obj.dimensions = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.rotation_euler.x = tilt
    return finish(obj, name, mat, group, min(bevel, min(size) * 0.4))


def tube(group, name, start, end, radius, mat, sides=16, bevel=0):
    start, end = Vector(start), Vector(end)
    direction = end - start
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=sides, radius=radius, depth=direction.length, location=(start + end) / 2
    )
    obj = bpy.context.object
    obj.rotation_euler = direction.to_track_quat("Z", "Y").to_euler()
    return finish(obj, name, mat, group, bevel, True)


def path(group, name, coords, radius, mat):
    # Sweep a round section through each point with a continuous miter.
    points = [Vector(point) for point in coords]
    rings = []
    for i, point in enumerate(points):
        tangent = (points[min(i + 1, len(points) - 1)] - points[max(i - 1, 0)]).normalized()
        frame = tangent.to_track_quat("Z", "Y")
        rings.append([point + frame @ Vector((radius * math.cos(j * math.tau / 12),
                                               radius * math.sin(j * math.tau / 12), 0))
                      for j in range(12)])
    return loft(group, name, rings, mat, smooth=True)


def loft(group, name, rings, mat, bevel=0, smooth=False):
    size = len(rings[0])
    vertices = [vertex for ring in rings for vertex in ring]
    faces = [tuple(reversed(range(size)))]
    for i in range(len(rings) - 1):
        a = i * size
        b = a + size
        for j in range(size):
            k = (j + 1) % size
            faces.append((a + j, a + k, b + k, b + j))
    faces.append(tuple(range(len(vertices) - size, len(vertices))))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    # Orient custom closed profiles consistently for studio and export.
    import bmesh
    editable = bmesh.new()
    editable.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(editable, faces=list(editable.faces))
    editable.to_mesh(mesh)
    editable.free()
    obj = bpy.data.objects.new(name, mesh)
    group.objects.link(obj)
    return finish(obj, name, mat, group, bevel, smooth)


def empty(group, name, location):
    obj = bpy.data.objects.new(name, None)
    group.objects.link(obj)
    obj.location = location
    obj.empty_display_size = 0.12
    return obj


def attach(group, parent):
    bpy.context.view_layer.update()
    inverse = parent.matrix_world.inverted()
    for obj in group.objects:
        if obj != parent:
            obj.parent = parent
            obj.matrix_parent_inverse = inverse


def blade(group, name, origin, axis, chord_axis, sections, face, tip):
    axis, chord_axis = Vector(axis), Vector(chord_axis)
    normal = axis.cross(chord_axis)
    rings = []
    for length, center, width, sag, thickness in sections:
        ring = []
        for chord, height in [(-0.49, 0), (-0.31, 0.55), (0.18, 0.42), (0.5, 0),
                              (0.16, -0.36), (-0.33, -0.42)]:
            ring.append(Vector(origin) + axis * length + chord_axis * (center + chord * width)
                        + normal * (sag + height * thickness))
        rings.append(ring)
    obj = loft(group, name, rings, face, 0.001)
    obj.data.materials.append(tip)
    for poly in list(obj.data.polygons)[-7:]:
        poly.material_index = 1


def build(name, detailed, mats):
    top = collection(name)
    frame = collection("Frame and skids", top)
    cockpit = collection("Seat and controls", top)
    engine = collection("Power bay", top)
    tail = collection("Tail boom", top)
    main_rotor = collection("Main rotor", top)
    tail_rotor = collection("Tail rotor", top)
    tube_sides = 16 if detailed else 8
    steel, teal, ochre, rust = (mats[k] for k in ("steel", "teal", "ochre", "rust"))
    rubber, burgundy, alloy, blade_mat = (mats[k] for k in ("rubber", "seat", "alloy", "blade"))
    rear, middle, front = -0.92, 0.20, 1.27
    for side in (-1, 1):
        x = side * 0.33
        foot = side * 0.92
        path(frame, "Lower cradle", [(x, -1.08, 0.87), (x, -0.69, 0.51),
                                      (x, 1.44, 0.51), (x, 1.67, 0.76)], 0.034, teal)
        path(frame, "Landing runner", [(foot, -1.12, 0.07), (foot, 1.24, 0.07),
                                       (foot, 1.42, 0.11), (foot, 1.54, 0.22)], 0.043, steel)
        for y, base_y, mat in [(rear, -1.03, teal), (middle, 0.08, steel), (front, 1.32, ochre)]:
            tube(frame, "Splayed landing leg", (x, y, 0.54), (foot, base_y, 0.11),
                 0.029, mat, tube_sides)
            if detailed:
                box(frame, "Runner clamp", (foot, base_y, 0.105), (0.13, 0.15, 0.065), steel)
                tube(frame, "Clamp bolt", (foot, base_y, 0.121),
                     (foot, base_y, 0.154), 0.017, alloy, 6)
        tube(frame, "Mast trestle upright", (x, -0.94, 0.59),
             (side * 0.24, -0.54, 1.97), 0.041, ochre, tube_sides)
        tube(frame, "Trestle knee brace", (x, 0.05, 0.55),
             (side * 0.24, -0.54, 1.62), 0.023, teal, tube_sides)
        if detailed:
            box(frame, "Trestle backing plate", (side * 0.26, -0.54, 1.81),
                (0.045, 0.25, 0.29), ochre, 0.018)
            for z in (1.72, 1.9):
                tube(frame, "Trestle rivet", (side * 0.276, -0.48, z),
                     (side * 0.29, -0.48, z), 0.018, alloy, 10)
    for y in (rear, middle, front):
        tube(frame, "Cradle cross tube", (-0.35, y, 0.53), (0.35, y, 0.53), 0.033, steel, tube_sides)
    box(cockpit, "Foot tray", (0, 0.9, 0.554), (0.66, 1.18, 0.07), rust, 0.026)
    box(cockpit, "Toe shield", (0, 1.52, 0.72), (0.66, 0.062, 0.35), teal, 0.023, -0.32)
    box(cockpit, "Toe shield edging", (0, 1.58, 0.87), (0.71, 0.075, 0.053), steel)
    box(cockpit, "Seat pedestal", (0, 0.16, 0.65), (0.44, 0.53, 0.22), steel, 0.025)
    box(cockpit, "Seat cushion", (0, 0.27, 0.805), (0.52, 0.48, 0.13), burgundy, 0.055, 0.08)
    box(cockpit, "Seat back shell", (0, 0.016, 1.12), (0.49, 0.112, 0.65), steel, 0.056, 0.23)
    box(cockpit, "Seat back cushion", (0, 0.066, 1.13), (0.46, 0.137, 0.595),
        burgundy, 0.061, 0.23)
    tube(cockpit, "Control lever", (0.1, 0.66, 0.57), (0.1, 0.59, 1.03), 0.022, steel, tube_sides)
    tube(cockpit, "Control grip", (0.1, 0.59, 1), (0.11, 0.58, 1.14),
         0.028, rubber, tube_sides, 0.009)
    if detailed:
        for x in (-0.257, -0.171, -0.086, 0, 0.086, 0.171, 0.257):
            box(cockpit, "Toe shield pressed rib", (x, 1.554, 0.727),
                (0.031, 0.039, 0.28), teal, 0.009, -0.32)
        for x in (-0.25, 0.25):
            box(cockpit, "Pedal hinge pedestal", (x, 1.17, 0.613),
                (0.09, 0.099, 0.11), steel, 0.009)
            box(cockpit, "Pedal plate", (x, 1.22, 0.658), (0.143, 0.19, 0.035), alloy, 0.012, 0.18)
            for i in range(3):
                box(cockpit, "Pedal grip", (x, 1.17 + i * 0.05, 0.673 + i * 0.009),
                    (0.113, 0.013, 0.016), rubber, 0.003, 0.18)
        for x in (-0.14, 0, 0.14):
            box(cockpit, "Upholstery pleat", (x, 0.14, 1.11), (0.012, 0.014, 0.4), mats["seam"], 0.006, 0.23)
        for direction in (-1, 1):
            x = direction * 0.224
            path(cockpit, "Lap belt", [(x, 0.09, 0.739), (x, 0.17, 0.841),
                                       (x * 0.72, 0.28, 0.88), (x * 0.26, 0.35, 0.878)],
                 0.019, mats["canvas"])
        box(cockpit, "Lap belt clasp", (0.01, 0.347, 0.89), (0.092, 0.061, 0.026), alloy, 0.01)
        box(cockpit, "Instrument bracket", (-0.33, 0.43, 0.93), (0.164, 0.16, 0.046), steel)
        for y in (0.392, 0.472):
            a = (-0.33, y, 0.944)
            tube(cockpit, "Instrument bezel", a, (-0.33, y, 0.971), 0.036, alloy, 24)
            tube(cockpit, "Instrument face", (-0.33, y, 0.971), (-0.33, y, 0.974), 0.03, rubber, 24)
            box(cockpit, "Dial needle", (-0.332, y + 0.006, 0.9755), (0.004, 0.027, 0.002),
                mats["ivory"], 0)
        path(cockpit, "Hand lever", [(-0.27, 0.055, 0.62), (-0.42, 0.31, 0.74), (-0.42, 0.5, 0.84)],
             0.015, steel)
        tube(cockpit, "Hand lever grip", (-0.42, 0.46, 0.818), (-0.42, 0.53, 0.858),
             0.025, rubber, 16, 0.006)

    tank_y, tank_z = -0.57, 0.94
    tank_rings = []
    for x, radius in [(-0.385, 0.24), (-0.36, 0.29), (-0.31, 0.318),
                      (0.31, 0.318), (0.36, 0.29), (0.385, 0.24)]:
        tank_rings.append([(x, tank_y + radius * math.cos(j * math.tau / (32 if detailed else 12)),
                             tank_z + radius * math.sin(j * math.tau / (32 if detailed else 12)))
                            for j in range(32 if detailed else 12)])
    loft(engine, "Salvaged cylindrical tank", tank_rings, mats["tank"], smooth=detailed)
    box(engine, "Engine case", (0, -0.71, 1.35), (0.47, 0.49, 0.27), steel, 0.041)
    for x in (-0.137, 0.137):
        box(engine, "Cylinder head", (x, -0.69, 1.58), (0.237, 0.37, 0.23), alloy, 0.029)
        if detailed:
            for i in range(7):
                box(engine, "Cast cooling fin", (x, -0.69, 1.45 + i * 0.027),
                    (0.265, 0.419, 0.014), alloy, 0.004)
            box(engine, "Rocker cover", (x, -0.69, 1.718), (0.195, 0.286, 0.058), steel, 0.017)
    if detailed:
        for x in (-0.255, 0.255):
            tube(engine, "Tank band", (x - 0.024, tank_y, tank_z), (x + 0.024, tank_y, tank_z),
                 0.323, steel, 32, 0.004)
            box(engine, "Tank band lug", (x, -0.305, 0.772), (0.11, 0.11, 0.053), alloy)
        tube(engine, "Tank neck", (0.27, -0.789, 1.156), (0.27, -0.811, 1.249), 0.049, alloy, 16)
        tube(engine, "Tank cap", (0.27, -0.81, 1.235), (0.27, -0.82, 1.273), 0.061, rubber, 24, 0.007)
        for side in (-1, 1):
            x = side * 0.24
            path(engine, "Heat-stained exhaust", [(x, -0.79, 1.6), (x + side * 0.16, -0.82, 1.58),
                 (x + side * 0.23, -0.95, 1.5), (x + side * 0.23, -1.13, 1.38)], 0.037, rust)
        path(engine, "Feed line", [(0.235, -0.794, 1.26), (0.295, -0.943, 1.293),
             (0.245, -1.04, 1.42), (0.16, -0.88, 1.696)], 0.011, rubber)

    mast = (0, -0.57, 2.48)
    tail_hub = (0.15, -3.72, 1.98)
    tube(engine, "Mast housing", (0, -0.57, 1.73), (0, -0.57, 2.28), 0.093, rust, tube_sides, 0.008)
    tube(engine, "Mast spindle", (0, -0.57, 2.16), mast, 0.044, alloy, tube_sides)
    box(engine, "Transmission mount", (0, -0.57, 1.914), (0.49, 0.29, 0.102), steel)
    if detailed:
        for z, radius in [(1.812, 0.14), (2.12, 0.113), (2.29, 0.08), (2.39, 0.065)]:
            tube(engine, "Mast collar", (0, -0.57, z - 0.021), (0, -0.57, z + 0.021),
                 radius, alloy, 24, 0.008)
        box(engine, "Access cover", (-0.107, -0.556, 2.05), (0.045, 0.169, 0.25), ochre)

    tail_end = (0, -3.72, 1.96)
    for side in (-1, 1):
        upper = (side * 0.23, -0.69, 1.91)
        lower = (side * 0.32, -0.98, 0.87)
        knee = (side * 0.15, -1.77, 1.29)
        apex = (side * 0.087, -2.04, 1.93)
        tube(tail, "Upper boom chord", upper, tail_end, 0.027, teal, tube_sides)
        tube(tail, "Lower boom root", lower, knee, 0.035, teal, tube_sides)
        tube(tail, "Lower boom chord", knee, tail_end, 0.026, teal, tube_sides)
        tube(tail, "Primary diagonal", upper, knee, 0.027, rust, tube_sides)
        tube(tail, "Mid-bay post", knee, apex, 0.019, steel, tube_sides)
        tube(tail, "Aft bay diagonal", knee, tail_end, 0.009, alloy, 10)
        if detailed:
            tube(tail, "Cross-lace cable", lower, (side * -0.087, -2.04, 1.93), 0.009, steel, 10)
            tube(tail, "Aft cross-lace cable", apex, (side * -0.12, -2.86, 1.67), 0.008, steel, 10)
    for y, z, width, radius in [(-1.77, 1.29, 0.19, 0.22), (-3.72, 1.96, 0.1, 0.164)]:
        tube(tail, "Tail drive housing", (-width, y, z), (width, y, z), radius,
             mats["tank"], 28 if detailed else 12, 0.012)
        if detailed:
            for side in (-1, 1):
                x = side * width
                tube(tail, "Drive cover", (x, y, z), (x + side * 0.025, y, z),
                     radius * 0.84, alloy, 24, 0.008)
                for j in range(6):
                    angle = j * math.tau / 6
                    yy, zz = y + math.cos(angle) * radius * 0.65, z + math.sin(angle) * radius * 0.65
                    tube(tail, "Drive cover fastener", (x + side * 0.025, yy, zz),
                         (x + side * 0.038, yy, zz), 0.013, steel, 6)

    axis_angle = math.radians(-60)
    axis = Vector((math.cos(axis_angle), math.sin(axis_angle), 0))
    chord = Vector((-axis.y, axis.x, 0))
    prefix = "" if detailed else "Blockout_"
    main_pivot = empty(main_rotor, prefix + "Main_Rotor_Pivot_Z", mast)
    tube(main_rotor, "Main rotor hub", (0, -0.57, 2.43), (0, -0.57, 2.52),
         0.123, steel, 24, 0.009)
    for sign in (-1, 1):
        blade(main_rotor, "Main rotor blade", mast, sign * axis, sign * chord,
              [(0.12, 0, 0.13, 0, 0.045), (0.38, 0.012, 0.16, 0, 0.046),
               (0.7, 0.03, 0.25, -0.01, 0.044), (2.64, 0.045, 0.23, -0.054, 0.032),
               (3.17, 0.048, 0.198, -0.092, 0.023), (3.46, 0.04, 0.108, -0.117, 0.017)],
              blade_mat, mats["tip"] if detailed else blade_mat)
        if detailed:
            tube(main_rotor, "Blade grip sleeve", Vector(mast) + sign * axis * 0.06,
                 Vector(mast) + sign * axis * 0.37, 0.053, alloy, 20, 0.007)
    attach(main_rotor, main_pivot)

    tail_pivot = empty(tail_rotor, prefix + "Tail_Rotor_Pivot_X", tail_hub)
    tube(tail_rotor, "Tail rotor hub", (0.124, -3.72, 1.98), (0.208, -3.72, 1.98),
         0.066, steel, 20, 0.008)
    axis = Vector((0, -0.44, 0.898)).normalized()
    chord = Vector((0, -axis.z, axis.y))
    for sign in (-1, 1):
        blade(tail_rotor, "Tail rotor blade", (0.197, -3.72, 1.98), sign * axis, sign * chord,
              [(0.045, 0, 0.067, 0, 0.03), (0.168, 0.006, 0.096, 0, 0.033),
               (0.55, 0.014, 0.11, 0, 0.02), (0.63, 0.003, 0.059, 0, 0.014)],
              blade_mat, blade_mat)
    attach(tail_rotor, tail_pivot)
    return top


def studio():
    scene = bpy.context.scene
    group = collection("Studio")
    ground = material("Slate studio floor", (0.10, 0.116, 0.127), 0.84)
    box(group, "Studio floor", (0, 0, -0.105), (800, 800, 0.26), ground, 0)
    scene.world = bpy.data.worlds.new("Studio ambience")
    scene.world.use_nodes = True
    scene.world.node_tree.nodes["Background"].inputs[0].default_value = (0.34, 0.4, 0.49, 1)
    scene.world.node_tree.nodes["Background"].inputs[1].default_value = 0.45
    for name, pos, color, power, size in [
        ("Large warm key", (2.5, 3.2, 6), (1, 0.88, 0.72), 1050, 5),
        ("Cool fill", (-4, 1, 4), (0.71, 0.85, 1), 850, 5),
        ("Tail rim", (1.8, -4.5, 4.9), (0.78, 0.9, 1), 1350, 4),
    ]:
        data = bpy.data.lights.new(name, "AREA")
        light = bpy.data.objects.new(name, data)
        group.objects.link(light)
        light.location = pos
        light.rotation_euler = (Vector((0, -0.6, 1)) - light.location).to_track_quat("-Z", "Y").to_euler()
        data.color, data.energy, data.shape, data.size = color, power, "DISK", size
    cameras = {}
    for name, location, target, span in [
        ("Three-quarter", (9.5, 6.3, 5.2), (0, -0.55, 1.25), 7.75),
        ("Profile", (12, -0.9, 3.1), (0, -0.9, 1.35), 7.35),
        ("Power bay", (-8.4, -4.9, 4.7), (0, -0.42, 1.17), 5.45),
    ]:
        data = bpy.data.cameras.new(name)
        camera = bpy.data.objects.new(name, data)
        group.objects.link(camera)
        camera.location = location
        camera.rotation_euler = (Vector(target) - camera.location).to_track_quat("-Z", "Y").to_euler()
        data.type, data.ortho_scale = "ORTHO", span
        data.clip_end = 550
        cameras[name] = camera
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 20
    scene.cycles.use_denoising = True
    scene.render.resolution_x = 1120
    scene.render.resolution_y = 700
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "JPEG"
    scene.render.image_settings.quality = 94
    scene.view_settings.view_transform = "AgX"
    return cameras


def main(output, render):
    output.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    palette = {
        "teal": ("Oxidized green enamel", (0.057, 0.21, 0.177), 0.59, 0.39, ((0.079, 0.049, 0.038), 24)),
        "ochre": ("Worn equipment yellow", (0.61, 0.31, 0.055), 0.54, 0.28, ((0.12, 0.059, 0.024), 30)),
        "rust": ("Burnt orange primer", (0.34, 0.104, 0.049), 0.65, 0.32, ((0.125, 0.06, 0.04), 27)),
        "steel": ("Oiled dark steel", (0.07, 0.082, 0.089), 0.42, 0.7, ((0.046, 0.033, 0.028), 26)),
        "alloy": ("Oxide on cast aluminum", (0.34, 0.36, 0.36), 0.43, 0.69, ((0.12, 0.124, 0.118), 34)),
        "tank": ("Dull olive tank", (0.19, 0.205, 0.131), 0.64, 0.4, ((0.08, 0.048, 0.03), 22)),
        "rubber": ("Rubber and dark dial faces", (0.027, 0.029, 0.028), 0.79),
        "seat": ("Oxblood vinyl", (0.24, 0.053, 0.048), 0.58, 0, ((0.095, 0.022, 0.018), 40)),
        "seam": ("Vinyl welds", (0.105, 0.028, 0.023), 0.65),
        "canvas": ("Faded olive webbing", (0.245, 0.206, 0.109), 0.81),
        "ivory": ("Ivory dial paint", (0.83, 0.74, 0.48), 0.45),
        "blade": ("Graphite blade finish", (0.024, 0.029, 0.03), 0.67, 0.18, ((0.015, 0.017, 0.02), 28)),
        "tip": ("Faded rotor visibility paint", (0.57, 0.46, 0.21), 0.56, 0.27, ((0.12, 0.114, 0.08), 29)),
    }
    clay = material("Blockout clay", (0.343, 0.303, 0.253), 0.85)
    baseline = build("01 | Proportion blockout", False, dict.fromkeys(palette, clay))
    model = build("02 | Uni Copter", True, {key: material(*args) for key, args in palette.items()})
    cameras = studio()
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.camera = cameras["Three-quarter"]
    baseline.hide_render = baseline.hide_viewport = True
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.preferences.filepaths.save_version = 0
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                area.spaces.active.region_3d.view_perspective = "CAMERA"
    bpy.ops.wm.save_as_mainfile(filepath=str(output / "Uni-Copter.blend"), compress=True)
    for obj in model.all_objects:
        obj.select_set(True)
    bpy.ops.export_scene.fbx(filepath=str(output / "Uni-Copter.fbx"), use_selection=True,
                             object_types={"EMPTY", "MESH"}, bake_anim=False, apply_unit_scale=True,
                             mesh_smooth_type="FACE")
    if render:
        for top, other, label in [(model, baseline, "Model"), (baseline, model, "Blockout")]:
            top.hide_render = False
            top.hide_viewport = False
            other.hide_render = True
            other.hide_viewport = True
            for view, camera in cameras.items():
                if label == "Blockout" and view == "Power bay":
                    continue
                scene.camera = camera
                scene.render.filepath = str(output / f"{label}-{view.replace(' ', '-')}.jpg")
                bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    parser.add_argument("--render", action="store_true")
    arguments = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    main(arguments.output.resolve(), arguments.render)
