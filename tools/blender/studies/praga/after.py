from pathlib import Path
exec((Path(__file__).parent/'studio.py').read_text())
import mesh_kit,praga_refit as g,bmesh
mat=bpy.data.materials.new('ASH_PragaCopter_Refit')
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
glass=bpy.data.materials.new('ASH_PragaCopter_GlassRefit');glass.use_nodes=True
gb=glass.node_tree.nodes.get('Principled BSDF')
gb.inputs['Base Color'].default_value=(.13,.162,.151,1);gb.inputs['Alpha'].default_value=.24;gb.inputs['Roughness'].default_value=.17
tiles='Cab CabDark BarrelA BarrelB BarrelC Truss Wood Steel Seat Rubber Alloy Amber Mesh Gauge Lens Tank'.split()
for o in objs:
 b=mesh_kit.Builder()
 rotor='Rotor' in o.name
 (g.main_rotor if 'Main' in o.name else g.tail_rotor if rotor else g.body)(b,d)
 print(o.name,b.slots,flush=True)
 o.data=bpy.data.meshes.new(o.name)
 bmesh.ops.dissolve_degenerate(b.bm,edges=list(b.bm.edges),dist=.000001)
 b.finish(o,lambda name:bpy.data.materials.get(name) or bpy.data.materials.new(name),'v_rotor' if rotor else 'v_body')
 m=o.data
 bm=bmesh.new();bm.from_mesh(m);uv=bm.loops.layers.uv[0]
 for f in bm.faces:
  k=b.slots[f.material_index]
  t=tiles.index(k) if k in tiles else 4 if k=='TailBlade' else 1
  f.material_index=int(k=='Glass')
  axis=max(range(3),key=lambda j:abs(f.normal[j]))
  points=[]
  for l in f.loops:
   x,y,z=l.vert.co
   if t==10 and -1.27<y< -1.175 and z>.72:
    u=.5+x/1.53;v=(z-.66)/1.57
   elif t==15:
    u,v=[(.5+(y+2.145)/.94,.5+(z-1.038)/.7),(.5+x/.7,.5+(z-1.038)/.7),(.5+(y+2.145)/.94,.5+x/.7)][axis]
   elif t>=12:
    u,v=[(y if x>0 else -y,z),(x,z),(x,y)][axis]
   elif z<.61 and abs(x)>.745 and t in (0,1,2,3) and not rotor and axis!=1:
    u=.5+(y+.85-.905*round((y+.85)/.905))/.93;v=.5+math.atan2(z-.29,abs(x)-1.05)/math.tau
   else:
    X=.5+x/(9.2 if rotor else 2.85);Y=.5+(y+1.6)/8.6;Z=z/3.6
    if t in (0,1,8) and not rotor and y>-.62:Y=.5+(y-.45)/2.4;Z=(z-.4)/2.1
    u,v=[(Y,Z),(X,Z),(Y,X)][axis]
   points.append((u,v))
  for j,vals in enumerate(zip(*points)):
   lo=min(vals);hi=max(vals)
   for l,w in zip(f.loops,vals):
    if 12<=t<=14:w=(w-lo)/max(.000001,hi-lo)
    elif j and t in (0,1,2,3) and z<.61 and hi-lo>.5 and w<.5:w+=1
    l[uv].uv[j]=([t%4,3-t//4][j]+.022+.956*min(1,max(0,w)))/4
 bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4])
 m.materials.clear();m.materials.append(mat)
 if not rotor:m.materials.append(glass)
 bm.to_mesh(m);bm.free()
 if len(m.uv_layers)>1:m.uv_layers.remove(m.uv_layers[1])
 m.update()
 print('check',m.validate(),sum(f.area<1e-10 for f in m.polygons),sum(not v.groups for v in m.vertices))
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
        wheel=False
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
            if extent<((.085 if wheel else .055) if level==1 else (.135 if wheel else .165)):
                remove.extend(group)
        bmesh.ops.delete(bm,geom=remove,context="VERTS")
        bm.to_mesh(obj.data)
        bm.free()
        mod=obj.modifiers.new("Distance simplification","DECIMATE")
        obj.modifiers.move(len(obj.modifiers)-1,0)
        mod.ratio=ratio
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



body=bpy.data.objects['body_LOD0']
distances(body,body.users_collection[0])
for o in bpy.data.objects:
 o.hide_set(o not in objs);o.hide_render=o not in objs
bpy.data.orphans_purge(do_recursive=True)
ochre=mat.copy();ochre.name='ASH_PragaCopter_Ochre';ochre.use_fake_user=True
for tex in ochre.node_tree.nodes:
 if tex.type=='TEX_IMAGE' and 'BCR' in tex.image.name:
  tex.image=bpy.data.images.load(str(p/'Ochre_BCR.png'));tex.image.alpha_mode='CHANNEL_PACKED';tex.image.pack()
final='--final' in sys.argv
if final:bpy.ops.wm.save_as_mainfile(filepath=str(out/'Praga-Rig.blend'),copy=True)
studio();aim('Praga')
if final:bpy.ops.wm.save_as_mainfile(filepath=str(out/'Praga-Studio.blend'),copy=True)
else:s.render.resolution_percentage=36;s.cycles.samples=3
s.cycles.samples=8 if final else 3
for v in views:
 if '--only' in sys.argv and v not in sys.argv:continue
 shot(v,(out if final else p)/(v+'.png'))
body.data.materials[0]=ochre
shot('Praga',(out if final else p)/'Ochre.png')
