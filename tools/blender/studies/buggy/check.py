import bpy
from pathlib import Path
for k in ['Rig','Studio']:
 bpy.ops.wm.open_mainfile(filepath=str(Path('outputs/Buggy/Buggy-'+k+'.blend').resolve()))
 m=bpy.data.materials['ASH_ScrapBuggyOrigins_Patina']
 maps=[n.image for n in m.node_tree.nodes if n.type=='TEX_IMAGE']
 print(k,[(i.name,i.size[:],bool(i.packed_file)) for i in maps])
 assert len(maps)==2 and all(i.packed_file for i in maps)
 for o in bpy.data.objects:
  if '_LOD' in o.name and 'interior' not in o.name:
   assert all(0<=v<=1 for l in o.data.uv_layers.active.data for v in l.uv),o.name
 assert not bpy.data.objects['PlowRam_LOD0'].hide_render and bpy.data.objects['PlowDozer_LOD0'].hide_render
 print('UV and default OK')
