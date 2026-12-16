from pathlib import Path
import re,zipfile,hashlib,shutil
import numpy as np
from praga_surfaces import png
p=Path(__file__).parent.resolve()
r=Path('D:/ashfall')
a=Path('Assets/Vehicles/Helicopters/ASH_PragaCopter')
dst=p/'stage'/a
data=dst/'Data';data.mkdir(exist_ok=True)
src=r/'Assets/Vehicles/Wheeled/ASH_ArmoredSUV/Data'
def uid(n):return '{'+hashlib.sha256(n.encode()).hexdigest()[:16].upper()+'}'
def ref(n):return uid(n)+(a/'Data'/n).as_posix()
for k in ['Refit','GlassRefit']:
 name='ASH_PragaCopter_'+k
 orig='ASH_ArmoredSUV_'+('Glass' if k.startswith('Glass') else 'Finish')
 for suffix in ['.emat.meta','_BCR.edds.meta','_NMO.edds.meta','.emat']:
  txt=(src/(orig+suffix)).read_text()
  for ext in ['.emat','_BCR.edds','_NMO.edds']:
   txt= re.sub(r'\{[0-9A-F]+\}Assets/Vehicles/Wheeled/ASH_ArmoredSUV/Data/'+re.escape(orig+ext),ref(name+ext),txt)
  assert 'SUV' not in txt
  (data/(name+suffix)).write_text(txt.replace('AlphaMul 0.45','AlphaMul 0.24'))
 for suffix,col in [('_BCR.png',[80,117,131,255]),('_NMO.png',[128,128,0,255])]:
  if k=='Refit':shutil.copyfile(p/(name+suffix),data/(name+suffix))
  else:png(data/(name+suffix),np.full((32,32,4),col,dtype=np.uint8))
for f in dst.glob('*.fbx'):
 old=(r/a/(f.stem+'.xob.meta')).read_text()
 block='   MaterialAssigns {\n'
 for k in (['Refit'] if 'Rotor' in f.name else ['Refit','GlassRefit']):
  n='ASH_PragaCopter_'+k
  block+='    MaterialAssignClass "'+uid(f.name+k)+'" {\n     SourceMaterial "'+n+'"\n     AssignedMaterial "'+ref(n+'.emat')+'"\n    }\n'
 i=old.index('   MaterialAssigns {');j=old.index('\n   }',i)
 new=old[:i]+block.rstrip()+old[j:]
 assert new.count('{')==new.count('}')
 (dst/(f.stem+'.xob.meta')).write_text(new)
out=Path('outputs/Praga-II')
with zipfile.ZipFile(out/'Praga-Refit.zip','w',zipfile.ZIP_DEFLATED) as z:
 for f in dst.rglob('*'):
  if f.is_file():z.write(f,f.relative_to(p/'stage').as_posix())
 for n in ('praga_airframe.py','praga_dimensions.json','mesh_kit.py','praga_refit.py','praga_finish.py','praga_surfaces.py','studio.py','after.py','export.py','package.py'):
  z.write(p/n,'Source/'+n)
 z.write(p/'Ochre_BCR.png','Source/Ochre_BCR.png')
 z.writestr('README.md',"""# Ashfall Praga refit
Staged for review. Preserve the current project and use an isolated Ashfall checkout. Overlay only Assets into that checkout, then import the PNG files in Workbench before recompiling all three FBX resources. The metadata keeps the existing model IDs. Check window transparency, LOD transitions, cabin view, seating, rotor motion and collisions in game before adopting. The extra rear seats are visual only. The optional ochre finish is a Blender material and alternate map. No compiled output or prefab changes are included.

For an optional rebuild use Blender 4.5.17 with the original Ashfall work/ASH_PragaCopter.blend from the fallback. Run from the unpacked package root after creating outputs/Praga-II. Use Blender bundled Python with NumPy for praga_surfaces.py and package.py. Adjust local paths to Ashfall and Enfusion Blender Tools if needed.

    python Source/praga_surfaces.py
    blender -b D:/ashfall/work/ASH_PragaCopter.blend -t 3 -P Source/after.py -- --final
    blender -b --factory-startup -t 3 -P Source/export.py
    python Source/package.py

The source builds from the baseline file. Rebuilding will overwrite generated outputs in this working directory. Manual mesh edits in the refit blend are independent of this generator.
""")
with zipfile.ZipFile(out/'Praga-Refit.zip') as z:assert not z.testzip();print(len(z.namelist()))
