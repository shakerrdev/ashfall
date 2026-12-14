import math
import pathlib
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import mlod

MATERIALS = {
    "body": "ASH_ArmoredSUV_Body",
    "glass": "ASH_ArmoredSUV_Glass",
    "gun": "ASH_ScrapBuggy_Gun",
}
WHEELS = {"L01": "wheel_1_1", "L02": "wheel_1_2", "R01": "wheel_2_1", "R02": "wheel_2_2"}
SEAT_DROP = 0.15
TURRET_RING = ("otocvez", "poklop1", "poklop2", "gunholder")
GUN_PARTS = ("otochlavensuv",)
GUN_PROXIES = ("minigun", "minigun_gatling")
GRIP_ABOVE_FEET = 1.3
HATCH_RADIUS = 0.535
HATCH_CUT = (1.8, 2.1)
HATCH_WALL_UV = (0.5, 0.25)
BROKEN_SIGHT_EDGE = 0.25
BROKEN_SIGHT_BEHIND = 0.3
TURRET_BONES = {"otocvez": "v_turret_01", "gunholder": "v_gunholder", "poklop1": "v_hatch_1", "poklop2": "v_hatch_2"}
STOW = {
    "v_gunholder": ("HideGun_01", "gunholder"),
    "v_gun_possition": ("HideGun_02", "otochlavensuv"),
    "v_hatch_1": ("CloseCover1", "poklop1"),
    "v_hatch_2": ("CloseCover2", "poklop2"),
}
BARREL_ANIM = "MachineGun"
DOOR_X = 0.98
DOOR_Z = 0.8
GEOMETRY_SKIP = ("damper_land",)
FIRE_WHEEL_COMPONENTS = ("component01", "component02", "component03", "component04")


def arma_to_blender(p):
    return Vector((p[0], p[2], p[1]))


def read_animations(path):
    center = None
    classes = {}
    axes = {}
    for line in open(path):
        if line.startswith("CENTER") and center is None:
            center = Vector(map(float, line.split()[1:4]))
        elif line.startswith("ANIM "):
            name, kind, source, phase, value, _, angles = line[5:].strip().split("|")
            classes[name] = (source, [float(x) for x in phase.split()], [float(x) for x in angles.split()])
        elif line.startswith("ANIMAXIS "):
            name, _, point, direction = line[9:].strip().split("|")
            axes.setdefault(name, (Vector(map(float, point.split())) + center, Vector(map(float, direction.split()))))
    return classes, axes


def to_enfusion(v):
    return Vector((v.x, v.z, v.y))


def read_proxies(path):
    center = None
    found = []
    for line in open(path):
        if line.startswith("CENTER") and center is None:
            center = Vector(map(float, line.split()[1:4]))
        elif line.startswith("PROXY"):
            name, _, c0, c1, c2, pos = line[6:].strip().split("|")
            if name.endswith("driver") and any(n == name for n, _, _ in found):
                break
            found.append((name, [Vector(map(float, c.split())) for c in (c0, c1, c2)], Vector(map(float, pos.split()))))
    return [(name.replace("\\", "/").rsplit("/", 1)[-1], cols, pos + center) for name, cols, pos in found]


def repair(lod):
    pts = [Vector(p) for p in lod.points]
    shortest = {}
    partners = {}
    for fv, tex, rv in lod.faces:
        if not tex:
            continue
        idx = [v[0] for v in fv]
        n = len(idx)
        for k, vi in enumerate(idx):
            e = min((pts[vi] - pts[idx[(k + 1) % n]]).length, (pts[vi] - pts[idx[(k - 1) % n]]).length)
            shortest[vi] = min(shortest.get(vi, 9e9), e)
            partners.setdefault(vi, set()).update(x for x in idx if x != vi)
    fixed = []
    for vi, e in shortest.items():
        if e < 1.2:
            continue
        ys = sorted(pts[x].y for x in partners[vi])
        if abs(pts[vi].y - ys[len(ys) // 2]) < 1.0:
            continue
        near = min(partners[vi], key=lambda x: (pts[x].x - pts[vi].x) ** 2 + (pts[x].z - pts[vi].z) ** 2)
        p = lod.points[vi]
        lod.points[vi] = (p[0], pts[near].y, p[2])
        fixed.append(vi)
    return fixed


def selected_points(lod, name):
    weights = lod.selections.get(name, (b"", b""))[0]
    return {i for i, w in enumerate(weights) if w}


class Port:
    def __init__(self, model):
        self.model = pathlib.Path(model)
        self.lods = mlod.read(self.model)
        self.lod = self.lods[0]
        self.repaired = repair(self.lod)
        info = self.model.with_name(self.model.name.replace("_mlod.p3d", "_proxies.txt"))
        self.proxies = read_proxies(info)
        self.anim_classes, self.anim_axes = read_animations(info)
        wheel_points = set().union(*(selected_points(self.lod, f"{w}_hide") for w in WHEELS.values()))
        self.wheel_points = wheel_points
        self.ring_points = set().union(*(selected_points(self.lod, n) for n in TURRET_RING))
        self.gun_points = set().union(*(selected_points(self.lod, n) for n in GUN_PARTS))
        self.ground = -min(self.lod.points[i][1] for i in wheel_points)
        self.to_vehicle = Matrix.Translation((0, 0, self.ground)) @ Matrix.Rotation(math.pi, 4, "Z")

    def point(self, p):
        return self.to_vehicle @ arma_to_blender(p)

    def lod_by_resolution(self, resolution):
        return next(l for l in self.lods if abs(l.resolution - resolution) < resolution * 1e-3)

    def _material_key(self, tex, rvmat):
        tex = tex.lower()
        if not tex or "flare" in tex or "flash" in rvmat.lower():
            return None
        if "glass" in tex:
            return "glass"
        if "minigun" in tex or "eotech" in tex:
            return "gun"
        return "body"

    @staticmethod
    def sight_ok(lod, face):
        verts, tex, _ = face
        if "eotech" not in tex.lower():
            return True
        pts = [Vector(lod.points[v[0]]) for v in verts]
        if any(p.z > BROKEN_SIGHT_BEHIND for p in pts):
            return False
        return all((pts[i] - pts[i - 1]).length <= BROKEN_SIGHT_EDGE for i in range(len(pts)))

    def _add_lod(self, bm, uv, lod, matrix, slots, keep_face=lambda fi: True, group=None):
        deform = bm.verts.layers.deform.verify() if group is not None else None
        verts = [bm.verts.new(matrix @ arma_to_blender(p)) for p in lod.points]
        if group is not None:
            for i, v in enumerate(verts):
                v[deform][group(i)] = 1.0
        flip = matrix.to_3x3().determinant() < 0
        for fi, (fv, tex, rvmat) in enumerate(lod.faces):
            key = self._material_key(tex, rvmat)
            if key is None or not keep_face(fi) or not self.sight_ok(lod, lod.faces[fi]):
                continue
            order = list(reversed(fv)) if flip else list(fv)
            idx = [v[0] for v in order]
            if len(set(idx)) < 3:
                continue
            try:
                face = bm.faces.new([verts[i] for i in idx])
            except ValueError:
                continue
            face.material_index = slots.index(MATERIALS[key])
            face.smooth = True
            for loop, v in zip(face.loops, order):
                loop[uv].uv = (v[2], 1 - v[3])
        unused = [v for v in verts if not v.link_faces]
        bmesh.ops.delete(bm, geom=unused, context="VERTS")

    def _mesh_object(self, name, fill, groups=()):
        slots = list(MATERIALS.values())
        bm = bmesh.new()
        uv = bm.loops.layers.uv.new("UVChannel_1")
        fill(bm, uv, slots)
        mesh = bpy.data.meshes.new(name)
        bm.to_mesh(mesh)
        bm.free()
        for slot in slots:
            mesh.materials.append(bpy.data.materials.get(slot) or bpy.data.materials.new(slot))
        used = {p.material_index for p in mesh.polygons}
        for index in sorted(set(range(len(slots))) - used, reverse=True):
            mesh.materials.pop(index=index)
        mesh.shade_smooth()
        obj = bpy.data.objects.new(name, mesh)
        for group in groups:
            obj.vertex_groups.new(name=group)
        return obj

    def body(self, name="ArmoredSUV_Body"):
        lod = self.lod
        wheel_points = self.wheel_points

        moving = wheel_points | self.ring_points | self.gun_points

        def keep(fi):
            return not all(v[0] in moving for v in lod.faces[fi][0])

        def fill(bm, uv, slots):
            self._add_lod(bm, uv, lod, self.to_vehicle, slots, keep)

        obj = self._mesh_object(name, fill)
        self.cut_hatch(obj)
        return obj

    def cut_hatch(self, obj):
        ring = self.memory("osaveze")
        low, high = HATCH_CUT
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=64, radius1=HATCH_RADIUS, radius2=HATCH_RADIUS, depth=high - low)
        bmesh.ops.translate(bm, verts=bm.verts, vec=(ring.x, ring.y, (low + high) / 2))
        uv = bm.loops.layers.uv.new("UVChannel_1")
        for face in bm.faces:
            for loop in face.loops:
                loop[uv].uv = HATCH_WALL_UV
        cutter = bpy.data.objects.new("hatch_cutter", bpy.data.meshes.new("hatch_cutter"))
        bm.to_mesh(cutter.data)
        bm.free()
        cutter.data.materials.append(bpy.data.materials.get(MATERIALS["body"]) or bpy.data.materials.new(MATERIALS["body"]))
        scene = bpy.context.scene
        scene.collection.objects.link(cutter)
        linked = obj.name not in scene.collection.objects
        if linked:
            scene.collection.objects.link(obj)
        modifier = obj.modifiers.new("hatch", "BOOLEAN")
        modifier.operation = "DIFFERENCE"
        modifier.solver = "EXACT"
        modifier.use_hole_tolerant = True
        modifier.object = cutter
        depsgraph = bpy.context.evaluated_depsgraph_get()
        cut = bpy.data.meshes.new_from_object(obj.evaluated_get(depsgraph))
        obj.modifiers.remove(modifier)
        for index in reversed(range(len(cut.materials))):
            if cut.materials[index] is None:
                cut.materials.pop(index=index)
        bm = bmesh.new()
        bm.from_mesh(cut)
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4], quad_method="BEAUTY", ngon_method="BEAUTY")
        bm.to_mesh(cut)
        bm.free()
        old = obj.data
        obj.data = cut
        bpy.data.meshes.remove(old)
        bpy.data.objects.remove(cutter, do_unlink=True)
        if linked:
            scene.collection.objects.unlink(obj)

    def _proxy_matrix(self, cols, pos):
        x, y, z = (arma_to_blender(c) for c in cols)
        rotation = Matrix((x, z, y)).transposed().to_4x4()
        return Matrix.Translation(arma_to_blender(pos)) @ rotation

    def memory(self, name):
        lod = self.lod_by_resolution(1e15)
        pts = [self.point(lod.points[i]) for i in selected_points(lod, name)]
        return sum(pts, Vector()) / len(pts)

    def turret_frames(self):
        ring = self.memory("osaveze")
        gun = self.memory("osahlavne")
        muzzle = self.memory("muzzle_1")
        chamber = self.memory("chamber_1")
        gun_proxy = next(self.point(pos) for proxy, _, pos in self.proxies if proxy == "minigun")
        grips = []
        lod = mlod.read(self.model.parent / "data" / "minigun_mlod.p3d")[0]
        cols, pos = next((c, p) for proxy, c, p in self.proxies if proxy == "minigun")
        matrix = self.to_vehicle @ self._proxy_matrix(cols, pos)
        rear = [matrix @ arma_to_blender(p) for p in lod.points if -0.05 < p[2] < 0.05 and 0.15 < p[1] < 0.33]
        left = [p for p in rear if p.x < gun.x - 0.03]
        right = [p for p in rear if p.x > gun.x + 0.03]
        left_grip = sum(left, Vector()) / len(left)
        right_grip = sum(right, Vector()) / len(right)
        gunner = next(self.point(pos) for proxy, _, pos in self.proxies if proxy == "gunner")
        feet = Vector((gunner.x, gunner.y, (left_grip.z + right_grip.z) / 2 - GRIP_ABOVE_FEET))
        top = max((matrix @ arma_to_blender(p)).z for p in lod.points if p[2] < 0.3)
        holder = self.point(self.anim_axes["HideGun_01"][0])
        hatch_1 = self.point(self.anim_axes["CloseCover1"][0])
        hatch_2 = self.point(self.anim_axes["CloseCover2"][0])
        turret = {
            "v_turret_01": (None, Vector()),
            "gunner_idle": ("v_turret_01", feet - ring),
            "v_gunholder": ("v_turret_01", holder - ring),
            "v_gun_possition": ("v_gunholder", gun - holder),
            "v_hatch_1": ("v_turret_01", hatch_1 - ring),
            "v_hatch_2": ("v_turret_01", hatch_2 - ring),
            "gunner_getIn": ("v_turret_01", Vector((-1.9, gunner.y - ring.y, -ring.z))),
        }
        weapon = {
            "w_root": (None, Vector()),
            "w_turret_vertical": ("w_root", Vector()),
            "barrel_muzzle": ("w_turret_vertical", muzzle - gun),
            "barrel_chamber": ("w_turret_vertical", chamber - gun),
            "w_sight": ("w_turret_vertical", Vector((muzzle.x - gun.x, left_grip.y - gun.y + 0.12, top - gun.z + 0.02))),
            "v_hand_l_target": ("w_turret_vertical", left_grip - gun),
            "v_hand_r_target": ("w_turret_vertical", right_grip - gun),
            "slot_ammoBox": ("w_turret_vertical", Vector((0.22, chamber.y - gun.y, -0.12))),
            "slot_optics": ("w_turret_vertical", Vector((0.0, left_grip.y - gun.y + 0.12, top - gun.z))),
            "w_gatling": ("w_turret_vertical", self.point(self.anim_axes[BARREL_ANIM][0]) - gun),
        }
        return ring, gun, turret, weapon

    def turret(self, name="ArmoredSUV_Turret"):
        lod = self.lod
        ring, _, _, _ = self.turret_frames()
        matrix = Matrix.Translation(-ring) @ self.to_vehicle
        points = self.ring_points

        names = list(TURRET_BONES.values())
        owner = {}
        for part, bone in TURRET_BONES.items():
            for i in selected_points(lod, part):
                owner[i] = names.index(bone)

        def keep(fi):
            return all(v[0] in points for v in lod.faces[fi][0])

        def fill(bm, uv, slots):
            self._add_lod(bm, uv, lod, matrix, slots, keep, lambda i: owner.get(i, 0))

        return self._mesh_object(name, fill, names)

    def turret_part_points(self, part):
        ring, _, _, _ = self.turret_frames()
        return [self.point(self.lod.points[i]) - ring for i in selected_points(self.lod, part)]

    def weapon(self, name="M134_SUV"):
        lod = self.lod
        _, gun, _, _ = self.turret_frames()
        base = Matrix.Translation(-gun) @ self.to_vehicle
        points = self.gun_points

        def keep(fi):
            return all(v[0] in points for v in lod.faces[fi][0])

        def fill(bm, uv, slots):
            self._add_lod(bm, uv, lod, base, slots, keep, lambda i: 0)
            for proxy, cols, pos in self.proxies:
                if proxy in GUN_PROXIES:
                    part = mlod.read(self.model.parent / "data" / f"{proxy}_mlod.p3d")[0]
                    group = 1 if proxy == "minigun_gatling" else 0
                    self._add_lod(bm, uv, part, base @ self._proxy_matrix(cols, pos), slots, group=lambda i, g=group: g)

        return self._mesh_object(name, fill, ["w_turret_vertical", "w_gatling"])

    def stow_rig(self):
        rotation = self.to_vehicle.to_3x3()
        rig = {}
        for bone, (anim, _) in STOW.items():
            axis_b = rotation @ arma_to_blender(self.anim_axes[anim][1])
            rig[bone] = to_enfusion(axis_b).normalized()
        steps = []
        for name in ("HideGun_02", "HideGun_03", "HideGun_04"):
            _, phase, angles = self.anim_classes[name]
            steps.append((phase[0], phase[1], math.degrees(angles[1] - angles[0])))
        return {
            "holder_axis": rig["v_gunholder"],
            "holder_angle": math.degrees(self.anim_classes["HideGun_01"][2][1]),
            "gun_axis": rig["v_gun_possition"],
            "gun_steps": steps,
            "hatch_1_axis": rig["v_hatch_1"],
            "hatch_2_axis": rig["v_hatch_2"],
            "hatch_angle": math.degrees(self.anim_classes["CloseCover1"][2][1]),
            "barrel_axis": to_enfusion(rotation @ arma_to_blender(self.anim_axes[BARREL_ANIM][1])).normalized(),
        }

    def wheel_frame(self, key):
        pts = [self.point(self.lod.points[i]) for i in selected_points(self.lod, f"{WHEELS[key]}_hide")]
        xs = [p.x for p in pts]
        outer = min(xs) if key.startswith("L") else max(xs)
        cy = (min(p.y for p in pts) + max(p.y for p in pts)) / 2
        cz = (min(p.z for p in pts) + max(p.z for p in pts)) / 2
        radius = max(math.hypot(p.y - cy, p.z - cz) for p in pts)
        return Vector((outer, cy, cz)), radius, max(xs) - min(xs)

    def wheel(self, name="ArmoredSUV_Wheel"):
        lod = self.lod
        points = selected_points(lod, f"{WHEELS['L01']}_hide")
        origin, radius, width = self.wheel_frame("L01")
        matrix = Matrix.Translation(-origin) @ self.to_vehicle

        def keep(fi):
            return all(v[0] in points for v in lod.faces[fi][0])

        def fill(bm, uv, slots):
            self._add_lod(bm, uv, lod, matrix, slots, keep)

        return self._mesh_object(name, fill), radius, width

    def _centre(self, name, side=0):
        pts = [self.point(self.lod.points[i]) for i in selected_points(self.lod, name)]
        if side:
            pts = [p for p in pts if p.x * side > 0]
        return sum(pts, Vector()) / len(pts) if pts else None

    def anchors(self):
        result = {}
        for key in WHEELS:
            result[f"v_wheel_{key.lower()}"] = self.wheel_frame(key)[0]
        seats = {}
        for proxy, cols, pos in self.proxies:
            seats.setdefault(proxy, self.point(pos) - Vector((0, 0, SEAT_DROP)))
        driver = seats["driver"]
        result["driver_idle"] = driver
        result["codriver_idle"] = seats["cargo"]
        result["passengerl_idle"] = seats["cargo02"] if seats["cargo02"].x < 0 else seats["cargo01"]
        result["passengerr_idle"] = seats["cargo01"] if seats["cargo01"].x > 0 else seats["cargo02"]
        middle = (result["passengerl_idle"] + result["passengerr_idle"]) / 2
        result["passengerm_idle"] = middle
        result["passengerc_idle"] = middle
        side = max(abs(self.point(p).x) for p in self.lod.points) + 0.7
        for seat, getin in (("driver_idle", "driver_getin"), ("codriver_idle", "codriver_getin"),
                            ("passengerl_idle", "passengerl_getin"), ("passengerr_idle", "passengerr_getin")):
            p = result[seat]
            result[getin] = Vector((math.copysign(side, p.x), p.y, 0.0))
        result["v_steering_wheel"] = driver + Vector((0, 0.45, 0.33))
        rear = result["passengerl_idle"]
        for side, sign in (("l", -1), ("r", 1)):
            result[f"v_door_{side}01"] = Vector((sign * DOOR_X, driver.y + 0.75, DOOR_Z))
            result[f"v_door_{side}02"] = Vector((sign * DOOR_X, rear.y + 0.6, DOOR_Z))
        result["v_light_FL"] = self._centre("l svetlo")
        result["v_light_FR"] = self._centre("p svetlo")
        result["v_light_RL"] = self._centre("zadni svetlo", -1)
        result["v_light_RR"] = self._centre("zadni svetlo", 1)
        tail = min(self.point(p).y for p in self.lod.points)
        result["v_fx_exhaust"] = Vector((0.55, tail + 0.12, 0.32))
        return {k: v for k, v in result.items() if v is not None}

    def components(self, resolution, skip):
        lod = self.lod_by_resolution(resolution)
        out = []
        for name, (weights, _) in sorted(lod.selections.items()):
            if not name.startswith("component") or name in skip:
                continue
            idx = [i for i, w in enumerate(weights) if w]
            if any(s in other for other, (w2, _) in lod.selections.items() for s in GEOMETRY_SKIP if any(w2[i] for i in idx)):
                continue
            out.append((name, [self.point(lod.points[i]) for i in idx]))
        return out

    def physics(self):
        return self.components(1e13, ())

    def fire_faces(self):
        lod = self.lod_by_resolution(6e15)
        skip = set().union(*(selected_points(lod, c) for c in FIRE_WHEEL_COMPONENTS))
        verts = [self.point(p) for p in lod.points]
        faces = [[v[0] for v in fv] for fv, _, _ in lod.faces if not all(v[0] in skip for v in fv)]
        return verts, faces
