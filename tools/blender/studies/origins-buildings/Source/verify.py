import bpy as b,pathlib,shutil,sys,json,math
P=pathlib.Path('Rebuilt').resolve()
def scan():
 b.context.view_layer.update();dg=b.context.evaluated_depsgraph_get();obs={};pts=[];maps=set();mats=set();tri=0
 for o in b.context.scene.objects:
  if o.type!='MESH' or o.name.startswith('Studio floor'):continue
  me=o.evaluated_get(dg).data
  p=[tuple(o.matrix_world@v.co) for v in me.vertices];pts+=p
  assert me.uv_layers.active and me.materials
  for mat in me.materials:
   mats.add(mat.name)
   for n in mat.node_tree.nodes:
    if n.type=='TEX_IMAGE':
     i=n.image;assert i.packed_file and i.size[0],i.name
     maps.add((i.name,i.size[0]))
  tri+=len(me.loop_triangles)
  obs[o.name]=(p,[me.materials[f.material_index].name for f in me.polygons],tuple(o.matrix_world.translation))
 return obs,dict(meshes=len(obs),vertices=len(pts),triangles=tri,materials=len(mats),textures=len(maps),extent=[round(max(a)-min(a),4) for a in zip(*pts)])
for name in sys.argv[sys.argv.index('--')+1:]:
 folder=P/name
 b.ops.wm.open_mainfile(filepath=str(folder/'Blockout.blend'))
 def cams():return {o.name:(tuple(o.location),tuple(o.rotation_euler),o.data.ortho_scale) for o in b.context.scene.objects if o.type=='CAMERA'}
 c=cams();_,base=scan()
 b.ops.wm.open_mainfile(filepath=str(folder/(name+'.blend')))
 assert cams()==c
 ref,stats=scan()
 print(name,stats,flush=True)
 b.ops.wm.read_factory_settings(use_empty=True)
 q=pathlib.Path('Tiles/round.fbx').resolve()
 shutil.copyfile(folder/(name+'.fbx'),q)
 b.ops.import_scene.fbx(filepath=str(q),use_image_search=False)
 test,st=scan()
 assert ref.keys()==test.keys(),ref.keys()^test.keys()
 assert all(st[k]==stats[k] for k in stats if k!='extent'),st
 mx=0
 for k,(p,m,origin) in ref.items():
  a,u,pivot=test[k];assert len(p)==len(a) and m==u,(k,len(p),len(a),len(m),len(u),set(m),set(u))
  err=max(abs(x-y) for v,w in zip(p+[origin],a+[pivot]) for x,y in zip(v,w));mx=max(mx,err);assert err<.00005,(k,err)
 print('PASS',mx)
 (pathlib.Path('Tiles')/(name+'.json')).write_text(json.dumps(dict(**stats,error=mx,blockout=base['triangles'])))
