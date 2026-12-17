import bmesh
import bpy
import numpy as np
from mathutils import Matrix

from surfaces import build as build_scrap_atlas, png


NAME = "ASH_Bathmobile_Enamel"
TILES = "Enamel Engine Red Ochre FrameGrey Rust Basin Alloy Seat Tire Green Amber Mesh Gauge Rim Plow".split()


def atlas(folder):
    build_scrap_atlas(folder)
    images = []
    for suffix in ("BCR", "NMO"):
        source = folder / f"ASH_ScrapBuggyOrigins_Patina_{suffix}.png"
        image = bpy.data.images.load(str(source))
        image.colorspace_settings.name = "Non-Color"
        image.alpha_mode = "CHANNEL_PACKED"
        pixels = np.empty(2048*2048*4, np.float32)
        image.pixels.foreach_get(pixels)
        images.append(np.rint(pixels.reshape(2048,2048,4)[::-1]*255).astype(np.uint8))
        bpy.data.images.remove(image)
        source.unlink()
    bcr,nmo = images
    rng=np.random.default_rng(62580)
    size=512
    span=np.linspace(0,1,size)
    x,y=np.meshgrid(span,span)

    def noise(cells):
        scale=span*cells
        idx=np.minimum(scale.astype(int),cells-1)
        frac=scale-idx
        frac=frac**2*(3-2*frac)
        seed=rng.standard_normal((cells+1,cells+1))
        grid=seed[idx]*(1-frac[:, None])+seed[idx+1]*frac[:,None]
        return grid[:,idx]*(1-frac)+grid[:,idx+1]*frac

    for tile,color in [(0,(220,221,199)),(6,(207,211,194)),(10,(91,104,72)),(14,(224,225,209))]:
        macro,patch,small,grain=noise(8),noise(31),noise(106),rng.standard_normal(x.shape)
        grime=np.clip((.36*macro+.39*patch+.19*small+.10*grain-.47)*1.3,0,.62)
        if tile==0:
            gravity=np.repeat(noise(74)[0:1],size,axis=0)
            grime=np.maximum(grime,np.clip((y-.63)*1.66,0,.5)+np.clip(gravity*.11*y,0,.17))
        pitted=np.clip((.38*macro+.43*patch+.20*small+.14*grain-.75)*5,0,1)
        neutral=(macro*2.7+patch*3+small*3.2+grain*1.6)[...,None]
        rgb=np.array(color)+neutral-grime[...,None]*np.array([107,100,77])
        rusty=np.array([104,57,38])+neutral*2
        rgb=rgb*(1-pitted[...,None])+rusty*pitted[...,None]
        if tile==0:
            # A hand-painted workshop mark, laid out on the long side of the tub.
            letters=[
                [[(.04,.04),(.78,.04)],[(.05,.05),(.05,.94),(.68,.94),(.82,.76),(.75,.55),(.57,.48),(.09,.48)]],
                [[(.02,.94),(.42,.05),(.55,.05),(.96,.94)],[(.22,.58),(.76,.58)]],
                [[(.08,.05),(.08,.95)],[(.08,.48),(.83,.46)],[(.84,.05),(.84,.94)]],
                [[(.86,.95),(.86,.06),(.24,.06),(.09,.22),(.19,.42),(.38,.49),(.85,.48)],[(.42,.51),(.04,.95)]],
            ]
            mask=np.zeros(x.shape)
            for n, strokes in enumerate(letters):
                for stroke in strokes:
                    pts=[(.247+n*.139+u*.091,.255+v*.315+(.009 if n%2 else 0)) for u,v in stroke]
                    for (x0,y0),(x1,y1) in zip(pts,pts[1:]):
                        fraction=np.clip(((x-x0)*(x1-x0)+(y-y0)*(y1-y0))/((x1-x0)**2+(y1-y0)**2),0,1)
                        distance=np.hypot(x-(x0+(x1-x0)*fraction),(y-(y0+(y1-y0)*fraction))*.49)
                        mask=np.maximum(mask,np.clip((.007+small*.0018-distance)*480,0,1))
            ink=np.clip(mask*(1-pitted)*(.88+patch*.08+small*.052),0,1)[...,None]
            rgb=rgb*(1-ink)+(np.array([122,28,21])+neutral*2)*ink
        rough=(76 if tile!=10 else 132)+grime*106+pitted*91+grain*2
        height=small*.044+grain*.022-pitted*.44
        dy,dx=np.gradient(height)
        region=np.s_[tile//4*size:(tile//4+1)*size,tile%4*size:(tile%4+1)*size]
        bcr[region]=np.clip(np.dstack((rgb,rough)),0,255)
        metal=np.clip(7+pitted*49+(34 if tile==10 else 0),0,255)
        nmo[region]=np.clip(np.dstack((128-dx*133,128-dy*133,metal,255-grime*21)),0,255)
    for suffix,image in zip(("BCR","NMO"),images):
        png(folder/f"{NAME}_{suffix}.png",image)


def material(folder):
    mat=bpy.data.materials.new(NAME)
    mat.use_nodes=True
    nodes=mat.node_tree.nodes
    link=mat.node_tree.links.new
    bsdf=nodes.get("Principled BSDF")
    textures={}
    for suffix,xy in (("BCR",(-840,230)),("NMO",(-840,-170))):
        tex=nodes.new("ShaderNodeTexImage")
        tex.location=xy
        tex.image=bpy.data.images.load(str(folder/f"{NAME}_{suffix}.png"))
        if suffix=="NMO":
            tex.image.colorspace_settings.name="Non-Color"
        tex.image.alpha_mode="CHANNEL_PACKED"
        tex.image.pack()
        textures[suffix]=tex
    link(textures["BCR"].outputs[0],bsdf.inputs["Base Color"])
    link(textures["BCR"].outputs[1],bsdf.inputs["Roughness"])
    channels=nodes.new("ShaderNodeSeparateXYZ")
    channels.location=(-610,-115)
    link(textures["NMO"].outputs[0],channels.inputs[0])
    link(channels.outputs[2],bsdf.inputs["Metallic"])
    green=nodes.new("ShaderNodeMath")
    green.location=(-450,-275)
    green.operation="SUBTRACT"
    green.inputs[0].default_value=1
    link(channels.outputs[1],green.inputs[1])
    vector=nodes.new("ShaderNodeCombineXYZ")
    vector.location=(-290,-110)
    vector.inputs[2].default_value=1
    link(channels.outputs[0],vector.inputs[0])
    link(green.outputs[0],vector.inputs[1])
    normal=nodes.new("ShaderNodeNormalMap")
    normal.location=(-90,-110)
    normal.inputs[0].default_value=.65
    link(vector.outputs[0],normal.inputs["Color"])
    link(normal.outputs[0],bsdf.inputs["Normal"])
    return mat


def finish(obj,builder,dimensions,mat,body=False):
    bm=builder.bm
    bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.000001)
    bmesh.ops.dissolve_degenerate(bm,edges=list(bm.edges),dist=.000001)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.normal_update()
    bm.loops.layers.uv.remove(builder.uv2)
    uv=bm.loops.layers.uv.active
    for face in bm.faces:
        key=builder.slots[face.material_index]
        tile=TILES.index(key) if key in TILES else {"Barrel":2,"Canister":7,"Lens":11,"SeatDark":9}.get(key,4)
        axis=max(range(3),key=lambda j:abs(face.normal[j]))
        a,c=[j for j in range(3) if j!=axis]
        for loop in face.loops:
            x,y,z=loop.vert.co
            coords=(.5+x/2,.5+y/4.2,z/1.26) if body else (x/.23,.5+y/.68,.5+z/.68)
            u,v=coords[a],coords[c]
            if key=="Enamel":
                u=-y/1.77 if x<0 else (y+1.77)/1.77
                v=(z-.42)/.55
            elif key=="Basin":
                u,v=.5+x/1.3,(y+1.75)/1.75
                if axis!=2:
                    v=.5+.4*z
            u,v=[max(.001,min(.999,value)) for value in (u,v)]
            loop[uv].uv=((tile%4+.02+.96*u)/4,(3-tile//4+.02+.96*v)/4)
        face.material_index=0
    bmesh.ops.triangulate(bm,faces=[face for face in bm.faces if len(face.verts)>4])
    bm.transform(obj.matrix_world.inverted() @ Matrix.Scale(dimensions["scale"],4))
    mesh=bpy.data.meshes.new(obj.name)
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(mat)
    mesh.update()
    if mesh.validate(clean_customdata=False):
        raise ValueError(f"{obj.name} contained invalid topology")
    for group in list(obj.vertex_groups):
        obj.vertex_groups.remove(group)
    obj.data=mesh
    if body:
        obj.vertex_groups.new(name="v_body").add(list(range(len(mesh.vertices))),1.,"REPLACE")


def lods(source,limits,ratios):
    for level,(limit,ratio) in enumerate(zip(limits,ratios),1):
        obj=source.copy()
        obj.data=source.data.copy()
        obj.name=source.name.replace("LOD0",f"LOD{level}")
        source.users_collection[0].objects.link(obj)
        bm=bmesh.new()
        bm.from_mesh(obj.data)
        unsorted=set(bm.verts)
        remove=[]
        while unsorted:
            island=[unsorted.pop()]
            for vertex in island:
                for edge in vertex.link_edges:
                    other=edge.other_vert(vertex)
                    if other in unsorted:
                        island.append(other)
                        unsorted.remove(other)
            bounds=zip(*[tuple(obj.matrix_world @ vertex.co) for vertex in island])
            if max(max(axis)-min(axis) for axis in bounds)<limit:
                remove.extend(island)
        bmesh.ops.delete(bm,geom=remove,context="VERTS")
        bm.to_mesh(obj.data)
        bm.free()
        modifier=obj.modifiers.new("Distance simplification","DECIMATE")
        obj.modifiers.move(len(obj.modifiers)-1,0)
        modifier.ratio=ratio
        modifier.use_collapse_triangulate=True
        bpy.context.view_layer.update()
        with bpy.context.temp_override(object=obj,active_object=obj):
            bpy.ops.object.modifier_apply(modifier=modifier.name)
        bm=bmesh.new()
        bm.from_mesh(obj.data)
        bmesh.ops.dissolve_degenerate(bm,dist=.000001,edges=list(bm.edges))
        bm.to_mesh(obj.data)
        bm.free()
        obj.data.validate(clean_customdata=False)
        if obj.data.validate(clean_customdata=False):
            raise ValueError(f"{obj.name} contained invalid topology")
