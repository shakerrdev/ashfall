import collections,bpy as b,pathlib,shutil,sys,json,math
P=pathlib.Path(sys.argv[-1]).resolve()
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

from mathutils.bvhtree import BVHTree
for name in ['SmallGarage','LargeGarage']:
 folder=P/name
 b.ops.wm.open_mainfile(filepath=str(folder/(name+'.blend')))
 s=b.context.scene;s.frame_set(1)
 ref,stats=scan();print(name,stats)
 def tree(k):
  ob=b.data.objects[k];me=ob.evaluated_get(b.context.evaluated_depsgraph_get()).data
  return BVHTree.FromPolygons([ob.matrix_world@v.co for v in me.vertices],[tuple(f.vertices) for f in me.polygons])
 gates=['Gate.L','Gate.R']
 fixed={k:tree(k) for k in ref if k not in gates}
 hits=collections.defaultdict(list)
 for i in range(1,50):
  s.frame_set(i);b.context.view_layer.update()
  a,c=map(tree,gates)
  if a.overlap(c):hits['Pair'].append(i)
  for k,tr in fixed.items():
   if k=='Yard removable' and i>1:continue
   if a.overlap(tr) or c.overlap(tr):hits[k].append(i)
 print('Intersections',dict(hits),flush=True)
 stats['contacts']=dict(hits)


 print(name,flush=True)
 b.ops.wm.read_factory_settings(use_empty=True)
 q=pathlib.Path('test.fbx').resolve()
 shutil.copyfile(folder/(name+'.fbx'),q)
 b.ops.import_scene.fbx(filepath=str(q),use_image_search=False)
 test,st=scan()
 assert ref.keys()==test.keys(),ref.keys()^test.keys()
 assert all(st[k]==stats[k] for k in stats if k not in ['extent','contacts']),st
 mx=0
 for k,(p,m,origin) in ref.items():
  a,u,pivot=test[k];assert len(p)==len(a) and m==u,(k,len(p),len(a),len(m),len(u),set(m),set(u))
  err=max(abs(x-y) for v,w in zip(p+[origin],a+[pivot]) for x,y in zip(v,w));mx=max(mx,err);assert err<.00005,(k,err)
 print('PASS',mx)
 (pathlib.Path('.')/(name+'.json')).write_text(json.dumps(dict(**stats,error=mx)))
