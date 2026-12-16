import bpy,bmesh
from pathlib import Path
p=Path(__file__).parent
mat=bpy.data.materials.new('ASH_ScrapBuggyOrigins_Patina')
mat.use_nodes=True
n=mat.node_tree.nodes
L=mat.node_tree.links.new
bs=n.get('Principled BSDF')
def node(k,x,y):
 a=n.new('ShaderNode'+k);a.location=(x,y);return a
for i,k in enumerate(['BCR','NMO']):
 a=node('TexImage',-1120,300-i*380)
 a.image=bpy.data.images.load(str(p/(mat.name+'_'+k+'.png')))
 if i:a.image.colorspace_settings.name='Non-Color'
 a.image.alpha_mode='CHANNEL_PACKED';a.image.pack()
 if not i:
  L(a.outputs[0],bs.inputs['Base Color']);L(a.outputs[1],bs.inputs['Roughness'])
sep=node('SeparateXYZ',-800,-100);L(a.outputs[0],sep.inputs[0]);L(sep.outputs[2],bs.inputs['Metallic'])
inv=node('Math',-600,-220);inv.operation='SUBTRACT';inv.inputs[0].default_value=1;L(sep.outputs[1],inv.inputs[1])
c=node('CombineXYZ',-400,-200);c.inputs[2].default_value=1;L(inv.outputs[0],c.inputs[1]);L(sep.outputs[0],c.inputs[0])
nm=node('NormalMap',-200,-250);nm.inputs[0].default_value=.55;L(c.outputs[0],nm.inputs[1]);L(nm.outputs[0],bs.inputs['Normal'])
def distances(source,collection):
    for level,ratio in ((1,.49),(2,.18)):
        obj=source.copy()
        obj.name=source.name.replace("LOD0",f"LOD{level}")
        obj.data=source.data.copy()
        collection.objects.link(obj)
        bm=bmesh.new()
        bm.from_mesh(obj.data)
        verts=set(bm.verts)
        remove=[]
        wheel=source.name.startswith("Wheel")
        while verts:
            group=[verts.pop()]
            for v in group:
                for edge in v.link_edges:
                    other=edge.other_vert(v)
                    if other in verts:
                        group.append(other)
                        verts.remove(other)
            points=[obj.matrix_world@v.co for v in group]
            extent=max(max(a)-min(a) for a in zip(*points))
            if extent<((.016 if wheel else .049) if level==1 else (.024 if wheel else .109)):
                remove.extend(group)
        bmesh.ops.delete(bm,geom=remove,context="VERTS")
        bm.to_mesh(obj.data)
        bm.free()
        mod=obj.modifiers.new("Distance simplification","DECIMATE")
        obj.modifiers.move(len(obj.modifiers)-1,0)
        mod.ratio=ratio if not wheel else ratio*.9
        mod.use_collapse_triangulate=True
        bpy.context.view_layer.update()
        with bpy.context.temp_override(object=obj,active_object=obj):
            bpy.ops.object.modifier_apply(modifier=mod.name)
        bm=bmesh.new()
        bm.from_mesh(obj.data)
        bmesh.ops.dissolve_degenerate(bm,dist=.000001,edges=list(bm.edges))
        bm.to_mesh(obj.data)
        bm.free()
        obj.data.validate(clean_customdata=False)
        print(obj.name,len(obj.data.loop_triangles))
