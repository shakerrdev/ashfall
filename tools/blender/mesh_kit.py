import math
from contextlib import contextmanager

import bmesh
import bpy
from mathutils import Matrix, Vector


def basis(axis):
    axis = Vector(axis).normalized()
    helper = Vector((0, 0, 1)) if abs(axis.z) < 0.9 else Vector((1, 0, 0))
    u = axis.cross(helper).normalized()
    v = axis.cross(u).normalized()
    return axis, u, v


def fillet_path(points, bend):
    points = [Vector(p) for p in points]
    if len(points) < 3 or bend <= 0:
        return points
    out = [points[0]]
    for i in range(1, len(points) - 1):
        a, b, c = points[i - 1], points[i], points[i + 1]
        d1 = (b - a)
        d2 = (c - b)
        l1, l2 = d1.length, d2.length
        d1.normalize()
        d2.normalize()
        angle = d1.angle(d2) if d1.length and d2.length else 0
        if angle < 0.01:
            out.append(b)
            continue
        cut = min(bend * math.tan(angle / 2), l1 * 0.45, l2 * 0.45)
        p0 = b - d1 * cut
        p1 = b + d2 * cut
        steps = max(3, int(angle / math.radians(12)))
        for s in range(steps + 1):
            t = s / steps
            q = (1 - t) ** 2 * p0 + 2 * (1 - t) * t * b + t ** 2 * p1
            out.append(q)
    out.append(points[-1])
    return out


class Builder:
    def __init__(self):
        self.bm = bmesh.new()
        self.uv = self.bm.loops.layers.uv.new("UVChannel_1")
        self.uv2 = self.bm.loops.layers.uv.new("UVChannel_2")
        self.slots = []
        self.bone_ranges = []
        self.bone = None

    @contextmanager
    def bone_scope(self, bone):
        start = len(self.bm.verts)
        yield
        self.bone_ranges.append((start, len(self.bm.verts), bone))

    def slot(self, name):
        if name not in self.slots:
            self.slots.append(name)
        return self.slots.index(name)

    def face(self, verts, material, smooth):
        face = self.bm.faces.new(verts)
        face.material_index = self.slot(material)
        face.smooth = smooth
        return face

    def sweep(self, path, radius, material, segments=10, caps=True, radii=None):
        path = [Vector(p) for p in path]
        rings = []
        prev_u = None
        for i, p in enumerate(path):
            if i == 0:
                tangent = path[1] - path[0]
            elif i == len(path) - 1:
                tangent = path[-1] - path[-2]
            else:
                tangent = (path[i + 1] - path[i]).normalized() + (path[i] - path[i - 1]).normalized()
            tangent.normalize()
            if prev_u is None:
                _, u, v = basis(tangent)
            else:
                u = (prev_u - tangent * prev_u.dot(tangent)).normalized()
                v = tangent.cross(u).normalized()
            prev_u = u
            r = radii[i] if radii else radius
            rings.append([self.bm.verts.new(p + (u * math.cos(2 * math.pi * k / segments) + v * math.sin(2 * math.pi * k / segments)) * r) for k in range(segments)])
        for a, b in zip(rings, rings[1:]):
            for k in range(segments):
                j = (k + 1) % segments
                self.face([a[k], a[j], b[j], b[k]], material, True)
        if caps:
            self.face(list(reversed(rings[0])), material, False)
            self.face(rings[-1], material, False)

    def tube(self, a, b, radius, material="Frame", segments=10, caps=True):
        self.sweep([a, b], radius, material, segments, caps)

    def bent(self, points, radius, material="Frame", bend=0.12, segments=10, caps=True):
        self.sweep(fillet_path(points, bend), radius, material, segments, caps)

    def path(self, points, radius, material="Frame", segments=10):
        self.bent(points, radius, material, radius * 3, segments)

    def ball(self, center, radius, material="Frame"):
        result = bmesh.ops.create_uvsphere(self.bm, u_segments=10, v_segments=6, radius=radius, matrix=Matrix.Translation(Vector(center)))
        for face in {f for v in result["verts"] for f in v.link_faces}:
            face.material_index = self.slot(material)
            face.smooth = True

    def lathe(self, center, axis, profile, material, segments=24, smooth=True, cap_start=True, cap_end=True, materials=None):
        c = Vector(center)
        ax, u, v = basis(axis)
        rings = []
        for r, z in profile:
            rings.append([self.bm.verts.new(c + ax * z + (u * math.cos(2 * math.pi * k / segments) + v * math.sin(2 * math.pi * k / segments)) * r) for k in range(segments)])
        for i, (a, b) in enumerate(zip(rings, rings[1:])):
            mat = materials[i] if materials else material
            for k in range(segments):
                j = (k + 1) % segments
                self.face([a[k], a[j], b[j], b[k]], mat, smooth)
        if cap_start and profile[0][0] > 0:
            self.face(list(reversed(rings[0])), materials[0] if materials else material, False)
        if cap_end and profile[-1][0] > 0:
            self.face(rings[-1], materials[-1] if materials else material, False)

    def hexa(self, corners, material, smooth=False):
        verts = [self.bm.verts.new(Vector(c)) for c in corners]
        for f in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]:
            self.face([verts[i] for i in f], material, smooth)

    def box(self, center, size, material, tilt_x=0.0, rot=None):
        cx, cy, cz = center
        sx, sy, sz = size[0] / 2, size[1] / 2, size[2] / 2
        m = rot if rot is not None else Matrix.Rotation(math.radians(tilt_x), 3, "X")
        corners = []
        for z in (-sz, sz):
            for x, y in ((-sx, -sy), (sx, -sy), (sx, sy), (-sx, sy)):
                p = m @ Vector((x, y, z))
                corners.append((cx + p.x, cy + p.y, cz + p.z))
        self.hexa(corners, material)

    def disc(self, center, axis, radius, depth, material, segments=16, rim_material=None):
        rim = rim_material or material
        self.lathe(Vector(center) - Vector(axis).normalized() * depth / 2, axis, [(radius, 0), (radius, depth)], rim, segments, True, False, False)
        c = Vector(center)
        ax, u, v = basis(axis)
        for sign in (-1, 1):
            ring = [self.bm.verts.new(c + ax * sign * depth / 2 + (u * math.cos(2 * math.pi * i / segments) + v * math.sin(2 * math.pi * i / segments)) * radius) for i in range(segments)]
            self.face(ring if sign > 0 else list(reversed(ring)), material, False)

    def prism(self, outline, x0, x1, material, smooth=False):
        n = len(outline)
        left = [self.bm.verts.new((x0, y, z)) for y, z in outline]
        right = [self.bm.verts.new((x1, y, z)) for y, z in outline]
        self.face(list(reversed(left)), material, False)
        self.face(right, material, False)
        for i in range(n):
            j = (i + 1) % n
            self.face([left[i], left[j], right[j], right[i]], material, smooth)

    def strip(self, points, width, thickness, material, normal=(0, 0, 1)):
        points = [Vector(p) for p in points]
        nrm = Vector(normal).normalized()
        rows = []
        for i, p in enumerate(points):
            t = (points[min(i + 1, len(points) - 1)] - points[max(i - 1, 0)]).normalized()
            side = t.cross(nrm).normalized()
            rows.append([p - side * width / 2, p + side * width / 2, p + side * width / 2 + nrm * thickness, p - side * width / 2 + nrm * thickness])
        verts = [[self.bm.verts.new(c) for c in row] for row in rows]
        for a, b in zip(verts, verts[1:]):
            for k in range(4):
                j = (k + 1) % 4
                self.face([a[k], a[j], b[j], b[k]], material, False)
        self.face(list(reversed(verts[0])), material, False)
        self.face(verts[-1], material, False)

    def absorb(self, obj, material=None):
        depsgraph = bpy.context.evaluated_depsgraph_get()
        evaluated = obj.evaluated_get(depsgraph)
        mesh = bpy.data.meshes.new_from_object(evaluated)
        mesh.transform(obj.matrix_world)
        names = [m.name if m else material for m in mesh.materials] or [material]
        temp = bmesh.new()
        temp.from_mesh(mesh)
        offset = len(self.bm.verts)
        new_verts = [self.bm.verts.new(v.co) for v in temp.verts]
        for f in temp.faces:
            name = material or names[min(f.material_index, len(names) - 1)]
            try:
                self.face([new_verts[v.index] for v in f.verts], name, f.smooth)
            except ValueError:
                pass
        temp.free()
        bpy.data.meshes.remove(mesh)
        bpy.data.objects.remove(obj, do_unlink=True)
        return offset

    def finish(self, obj, resolve, bone="v_body"):
        bm = self.bm
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        for face in bm.faces:
            n = face.normal
            axis = max(range(3), key=lambda i: abs(n[i]))
            for loop in face.loops:
                p = loop.vert.co
                uv = (p.y, p.z) if axis == 0 else (p.x, p.z) if axis == 1 else (p.x, p.y)
                loop[self.uv].uv = uv
                loop[self.uv2].uv = (0.5, 0.5)
        bm.transform(obj.matrix_world.inverted())
        mesh = obj.data
        mesh.materials.clear()
        for name in self.slots:
            mesh.materials.append(resolve(name))
        bm.to_mesh(mesh)
        bm.free()
        for group in list(obj.vertex_groups):
            obj.vertex_groups.remove(group)
        groups = {}
        assigned = [bone] * len(mesh.vertices)
        for start, end, name in self.bone_ranges:
            for i in range(start, min(end, len(assigned))):
                assigned[i] = name
        for i, name in enumerate(assigned):
            if name:
                groups.setdefault(name, []).append(i)
        for name, indices in groups.items():
            obj.vertex_groups.new(name=name).add(indices, 1.0, "REPLACE")


def temp_object(name, builder_fn):
    mesh = bpy.data.meshes.new(name)
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    b = Builder()
    builder_fn(b)
    mats = {}
    for name_ in b.slots:
        mats[name_] = bpy.data.materials.get(name_) or bpy.data.materials.new(name_)
        mesh.materials.append(mats[name_])
    bmesh.ops.recalc_face_normals(b.bm, faces=b.bm.faces)
    b.bm.to_mesh(mesh)
    b.bm.free()
    return obj


def bevel(obj, width, segments=3, angle=30):
    mod = obj.modifiers.new("bevel", "BEVEL")
    mod.width = width
    mod.segments = segments
    mod.limit_method = "ANGLE"
    mod.angle_limit = math.radians(angle)
    mod.harden_normals = False
    return obj


def cut(obj, cutter, operation="DIFFERENCE"):
    mod = obj.modifiers.new("cut_" + cutter.name, "BOOLEAN")
    mod.object = cutter
    mod.operation = operation
    mod.solver = "EXACT"
    cutter.hide_render = True
    cutter.hide_viewport = True
    return obj


def bake(obj):
    depsgraph = bpy.context.evaluated_depsgraph_get()
    evaluated = obj.evaluated_get(depsgraph)
    mesh = bpy.data.meshes.new_from_object(evaluated)
    for mod in list(obj.modifiers):
        if mod.type == "BOOLEAN" and mod.object:
            bpy.data.objects.remove(mod.object, do_unlink=True)
    obj.modifiers.clear()
    old = obj.data
    obj.data = mesh
    bpy.data.meshes.remove(old)
    return obj
