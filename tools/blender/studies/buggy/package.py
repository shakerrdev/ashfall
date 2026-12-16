from pathlib import Path
import re,zipfile,hashlib,shutil


p=Path(__file__).parent.resolve()
r=Path('D:/ashfall')
a=Path('Assets/Vehicles/Wheeled/ASH_ScrapBuggy')
dst=p/'stage'/a
data=dst/'Data';data.mkdir(exist_ok=True)
src=r/'Assets/Vehicles/Wheeled/ASH_ArmoredSUV/Data'
def uid(n):return '{'+hashlib.sha256(n.encode()).hexdigest()[:16].upper()+'}'
def ref(n):return uid(n)+(a/'Data'/n).as_posix()
for k in ['Patina']:
 name='ASH_ScrapBuggyOrigins_'+k
 orig='ASH_ArmoredSUV_'+'Finish'
 for suffix in ['.emat.meta','_BCR.edds.meta','_NMO.edds.meta','.emat']:
  txt=(src/(orig+suffix)).read_text()
  for ext in ['.emat','_BCR.edds','_NMO.edds']:
   txt= re.sub(r'\{[0-9A-F]+\}Assets/Vehicles/Wheeled/ASH_ArmoredSUV/Data/'+re.escape(orig+ext),ref(name+ext),txt)
  assert 'SUV' not in txt
  (data/(name+suffix)).write_text(txt)

 for suffix in ['_BCR.png','_NMO.png']:shutil.copyfile(p/(name+suffix),data/(name+suffix))
files=list(dst.glob('*.fbx'))
assert len(files)==4
for f in files:
 old=(r/a/(f.stem+'.xob.meta')).read_text()
 i=old.index('   MaterialAssigns {');j=old.index('\n   }',i)
 block='   MaterialAssigns {\n'
 if f.stem=='ASH_ScrapBuggyOrigins':
  for assign in re.findall(r'    MaterialAssignClass .*?\n    }',old[i:j],re.S):
   if any('"'+n+'"' in assign for n in ('SampleCar_01_interior_01','ASH_ScrapBuggy_Engine','ASH_ScrapBuggy_Canister')):block+=assign+'\n'
  assert block.count('SourceMaterial')==3
 block+='    MaterialAssignClass "'+uid(f.name+k)+'" {\n     SourceMaterial "'+name+'"\n     AssignedMaterial "'+ref(name+'.emat')+'"\n    }'
 new=old[:i]+block+old[j:]
 assert new.count('{')==new.count('}')
 (dst/(f.stem+'.xob.meta')).write_text(new)
out=Path('outputs/Buggy')
with zipfile.ZipFile(out/'Buggy-Refit.zip','w',zipfile.ZIP_DEFLATED) as z:
 for f in dst.rglob('*'):
  if f.is_file():z.write(f,f.relative_to(p/'stage').as_posix())
 for n in ['build.py','detail.py','paint.py','studio.py','uv.py','surfaces.py','export.py','package.py','check.py','buggy_origins_dimensions.json','README.md']:
  z.write(p/n,('Source/' if n!='README.md' else '')+n)
 z.write(p/'README.md','Source/README.md')
with zipfile.ZipFile(out/'Buggy-Refit.zip') as z:assert not z.testzip();print(len(z.namelist()))
