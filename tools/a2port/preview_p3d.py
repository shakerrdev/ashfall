import math
import os
import sys

import bpy
import bmesh
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mlod

ROOT = ""


def to_blender(p):
    return Vector((p[0], p[2], p[1]))


def texture_file(path):
    name = path.replace("\\", "/").rsplit("/", 1)[-1].rsplit(".", 1)[0]
    png = os.path.join(ROOT, "data", name + ".png")
    return png if os.path.exists(png) else None


_materials = {}


def material(tex, rvmat):
    key = (tex, rvmat)
    if key in _materials:
        return _materials[key]
    name = (tex.replace("\\", "/").rsplit("/", 1)[-1] or "none") + "|" + rvmat.replace("\\", "/").rsplit("/", 1)[-1]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    png = texture_file(tex)
    if png:
        img = bpy.data.images.load(png, check_existing=True)
        node = nt.nodes.new("ShaderNodeTexImage")
        node.image = img
        nt.links.new(node.outputs["Color"], bsdf.inputs["Base Color"])
        if tex.endswith("_ca.paa"):
            nt.links.new(node.outputs["Alpha"], bsdf.inputs["Alpha"])
            m.blend_method = "BLEND" if hasattr(m, "blend_method") else None
    elif tex.startswith("#(argb"):
        bsdf.inputs["Base Color"].default_value = (0.6, 0.05, 0.05, 1)
    else:
        bsdf.inputs["Base Color"].default_value = (0.05, 0.05, 0.05, 1)
    low = rvmat.lower()
    if "chrom" in low or "mirror" in low:
        bsdf.inputs["Metallic"].default_value = 1.0
        bsdf.inputs["Roughness"].default_value = 0.15
    elif "glass" in low:
        bsdf.inputs["Roughness"].default_value = 0.05
        bsdf.inputs["Alpha"].default_value = 0.35
        m.blend_method = "BLEND"
    else:
        bsdf.inputs["Roughness"].default_value = 0.45
    _materials[key] = m
    return m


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
    return sorted(fixed)


def build(lod, name, skip_flares=True):
    repaired = repair(lod)
    if repaired:
        print("repaired", name, repaired)
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    verts = [bm.verts.new(to_blender(p)) for p in lod.points]
    bm.verts.ensure_lookup_table()
    uv = bm.loops.layers.uv.new("UVMap")
    proxy_faces = set()
    for sel, (pw, fw) in lod.selections.items():
        if sel.startswith("proxy:"):
            chosen = {i for i, w in enumerate(pw) if w}
            proxy_faces.update(i for i, f in enumerate(lod.faces) if len(f[0]) == 3 and {v[0] for v in f[0]} <= chosen)
    mats = []
    for fi, (fv, tex, rv) in enumerate(lod.faces):
        if fi in proxy_faces:
            continue
        if skip_flares and ("flare" in tex.lower() or "flash" in rv.lower()):
            continue
        if not tex and len(fv) == 3:
            continue
        idx = [v[0] for v in reversed(fv)]
        if len(set(idx)) < 3:
            continue
        try:
            f = bm.faces.new([verts[i] for i in idx])
        except ValueError:
            continue
        m = material(tex, rv)
        if m not in mats:
            mats.append(m)
        f.material_index = mats.index(m)
        for loop, v in zip(f.loops, reversed(fv)):
            loop[uv].uv = (v[2], 1 - v[3])
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    for poly in me.polygons:
        poly.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    return ob


def lod0_proxies(path):
    center = None
    out = []
    for line in open(path):
        if line.startswith("CENTER") and center is None:
            center = Vector(map(float, line.split()[1:4]))
        elif line.startswith("PROXY"):
            name, _, c0, c1, c2, pos = line[6:].strip().split("|")
            if any(o[0] == name for o in out) and name.endswith("driver"):
                break
            cols = [Vector(map(float, c.split())) for c in (c0, c1, c2)]
            out.append((name, cols, Vector(map(float, pos.split()))))
    result = []
    for name, cols, pos in out:
        p = pos + center
        x, y, z = (to_blender(c) for c in cols)
        bx, by, bz = x, z, y
        m = Matrix((bx, by, bz)).transposed().to_4x4()
        m.translation = to_blender(p)
        result.append((name.replace("\\", "/").rsplit("/", 1)[-1], m))
    return result


def import_model(path, name):
    lods = mlod.read(path)
    lod = lods[0]
    ob = build(lod, name)
    return ob, lod


def main(model, out_prefix):
    global ROOT
    ROOT = os.path.dirname(os.path.abspath(model))
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    suv, lod = import_model(model, os.path.basename(model).replace("_mlod.p3d", ""))
    for target, m in lod0_proxies(model.replace("_mlod.p3d", "_proxies.txt")):
        path = os.path.join(ROOT, "data", target + "_mlod.p3d")
        if not os.path.exists(path) or target == "damagewheel":
            continue
        ob, _ = import_model(path, target)
        ob.matrix_world = m
    render(out_prefix)


VIEWS = None


def render(prefix):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 24
    scene.cycles.use_denoising = True
    scene.render.resolution_x = 960
    scene.render.resolution_y = 600
    scene.render.image_settings.file_format = "JPEG"
    world = bpy.data.worlds.new("w")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.55, 0.6, 0.65, 1)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 1.0
    scene.world = world
    sun = bpy.data.lights.new("sun", "SUN")
    sun.energy = 3.5
    so = bpy.data.objects.new("sun", sun)
    so.rotation_euler = (math.radians(50), 0, math.radians(35))
    bpy.context.collection.objects.link(so)
    cam = bpy.data.cameras.new("cam")
    cam.lens = 50
    co = bpy.data.objects.new("cam", cam)
    bpy.context.collection.objects.link(co)
    scene.camera = co
    target = Vector((0.1, 0.0, 1.0))
    views = VIEWS or {
        "front34": (35, 14, 9.5),
        "rear34": (215, 14, 9.5),
        "side": (90, 3, 10.5),
        "top": (0, 80, 11),
    }
    for vname, (az, el, dist) in views.items():
        a, e = math.radians(az), math.radians(el)
        pos = target + Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e))) * dist
        co.location = pos
        co.rotation_euler = (target - pos).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = f"{prefix}_{vname}.jpg"
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
