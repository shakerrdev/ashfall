from pathlib import Path
import bpy,addon_utils,sys
scripts=r'D:\SteamLibrary\steamapps\common\Arma Reforger Tools\Blender\scripts'
bpy.context.preferences.filepaths.script_directories.new().directory=scripts
bpy.utils.refresh_script_paths()
addon_utils.modules(refresh=True)
addon_utils.enable("EnfusionBlenderTools", default_set=True)
from EnfusionBlenderTools.core.fbx import fbx_io
a=Path('Assets/Vehicles/Wheeled/ASH_ScrapBuggy')
dest=Path(__file__).parent.resolve()/'stage'/a
dest.mkdir(exist_ok=True,parents=True)
bpy.ops.wm.open_mainfile(filepath=str(Path('outputs/Buggy/Buggy-Rig.blend').resolve()))
for o in bpy.data.objects:
 o.hide_set(False);o.hide_render=False;o.hide_viewport=False
 if '_LOD' in o.name:
  print(o.name,len(o.data.loop_triangles),sum(not v.groups for v in o.data.vertices),sum(f.area<1e-11 for f in o.data.polygons))
  assert not o.data.validate(clean_customdata=False)
for n in ('ASH_ScrapBuggyOrigins','ASH_ScrapBuggyOrigins_Wheel','ASH_ScrapBuggyOrigins_EnginePlates','ASH_ScrapBuggyOrigins_PlowDozer','ASH_ScrapBuggyOrigins_PlowRam'):
 fbx_io._export_collection_as_fbx(dest/(n+'.fbx'),bpy.data.collections[n],1.,None)
def read(file):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.import_scene.fbx(filepath=str(file),use_anim=False)
 info={}
 for o in bpy.data.objects:
  if '_LOD' in o.name:
   print(o.name,len(o.data.loop_triangles),[v.name for v in o.vertex_groups],[m.name for m in o.data.materials])
   continue
  info[o.name]=(o.type,tuple(round(x,4) for row in o.matrix_world for x in row),tuple(sorted(tuple(round(x,4) for x in v.co) for v in o.data.vertices)) if o.type=='MESH' else tuple(b.name for b in o.data.bones) if o.type=='ARMATURE' else None)
 return info
for f in dest.glob('*.fbx'):
 old=read(Path('D:/ashfall')/a/f.name);new=read(f)
 print('COMPARE',f.name,len(old),len(new),[k for k in old.keys()|new.keys() if old.get(k)!=new.get(k)],flush=True)
