import bmesh,bpy
from mathutils import Matrix
from paint import mat
tiles='Crate Engine Barrel Ochre FrameGrey Frame Wood Canister Seat Tire Alloy Amber Mesh Gauge Lens Plow'.split()
def finish(o,b,d,name):
 bm=b.bm
 bmesh.ops.dissolve_degenerate(bm,edges=list(bm.edges),dist=.000001)
 bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
 bm.normal_update()
 bm.loops.layers.uv.remove(b.uv2)
 uv=bm.loops.layers.uv.active
 for f in bm.faces:
  k=b.slots[f.material_index].split('.')[0]
  i=tiles.index(k) if k in tiles else {'SeatDark':9,'Red':2}.get(k,4)
  axis=max(range(3),key=lambda j:abs(f.normal[j]))
  a,c=[j for j in range(3) if j!=axis]
  lo,hi=zip(*[(min(v.co[j] for v in f.verts),max(v.co[j] for v in f.verts)) for j in range(3)])
  for l in f.loops:
   pt=l.vert.co;x,y,z=pt
   q=(.5+x/2,.5+y/4.2,z/2.1)
   if name=='Wheel':q=(x/.23,.5+y/.66,.5+z/.66)
   if name=='EnginePlates':q=(.5+x/1.26,(y+.08)/1.66,(z-.3)/.72)
   if name=='PlowRam':q=(.5+x/1.76,(y-1.28)/1.42,1-(z-.038)/.71)
   if name=='PlowDozer':q=(.5+x/1.66,(y-1.2)/.84,1-(z-.06)/.64)
   if i==8:q=(.5+(abs(x)-.35)/.56,(y+1.05)/.84,(z-.33)/1.04)
   if i==0:q=((x+.6)/.6,(y+1.4)/.94,(z-1.51)/.48)
   if i in (12,13,14):q=[(pt[j]-lo[j])/max(.000001,hi[j]-lo[j]) for j in range(3)]
   u,v=[max(.001,min(.999,q[j])) for j in (a,c)]
   l[uv].uv=((i%4+.02+.96*u)/4,(3-i//4+.02+.96*v)/4)
  f.material_index=0
 bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4])
 bm.transform(o.matrix_world.inverted() @ Matrix.Scale(d["scale"],4))
 m=bpy.data.meshes.new(o.name)
 bm.to_mesh(m);bm.free();m.materials.append(mat);m.update()
 for group in list(o.vertex_groups):o.vertex_groups.remove(group)
 o.data=m
 if name=='body':o.vertex_groups.new(name="v_body").add(list(range(len(m.vertices))),1.,'REPLACE')
 print(name,b.slots,len(m.loop_triangles),m.validate(),flush=True)
