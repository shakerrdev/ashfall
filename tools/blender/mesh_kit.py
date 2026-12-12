import math

import bmesh
from mathutils import Matrix, Vector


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

    def finish(self, obj, resolve, bone="v_body"):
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
        mesh.materials.clear()
        for name in self.slots:
            mesh.materials.append(resolve(name))
        bm.to_mesh(mesh)
        bm.free()
        for group in list(obj.vertex_groups):
            obj.vertex_groups.remove(group)
        group = obj.vertex_groups.new(name=bone)
        group.add(list(range(len(mesh.vertices))), 1.0, "REPLACE")
