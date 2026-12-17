import argparse
import hashlib
import re
import shutil
import zipfile
from pathlib import Path


ASSETS=Path("Assets/Vehicles/Wheeled/ASH_ScrapBuggy")
TEMPLATE=Path("Assets/Vehicles/Wheeled/ASH_ArmoredSUV/Data")
TEMPLATE_NAME="ASH_ArmoredSUV_Finish"
NAME="ASH_Bathmobile_Enamel"
CONTROL_MATERIALS={"SampleCar_01_interior_01","ASH_ScrapBuggy_Engine","ASH_ScrapBuggy_Canister"}


def guid(name):
    return "{"+hashlib.sha256(name.encode()).hexdigest()[:16].upper()+"}"


def material_ref(filename):
    return guid(filename)+(ASSETS/"Data"/filename).as_posix()


def package(repo,output,stage):
    data=stage/ASSETS/"Data"
    data.mkdir(parents=True,exist_ok=True)
    for suffix in (".emat.meta","_BCR.edds.meta","_NMO.edds.meta",".emat"):
        template=(repo/TEMPLATE/(TEMPLATE_NAME+suffix)).read_text(encoding="utf-8-sig")
        for ext in (".emat","_BCR.edds","_NMO.edds"):
            pattern=r"\{[0-9A-F]+\}"+re.escape((TEMPLATE/(TEMPLATE_NAME+ext)).as_posix())
            template=re.sub(pattern,material_ref(NAME+ext),template)
        assert TEMPLATE_NAME not in template
        (data/(NAME+suffix)).write_text(template,encoding="utf-8")
    for suffix in ("_BCR.png","_NMO.png"):
        shutil.copyfile(output/"Maps"/(NAME+suffix),data/(NAME+suffix))

    for stem in ("ASH_Bathmobile","ASH_Bathmobile_Wheel"):
        meta=stem+".xob.meta"
        original=(repo/ASSETS/meta).read_text(encoding="utf-8-sig")
        start=original.index("   MaterialAssigns {")
        end=original.index("\n   }",start)
        existing=original[start:end]
        kept=[]
        if stem=="ASH_Bathmobile":
            for entry in re.findall(r"    MaterialAssignClass .*?\n    }",existing,re.S):
                source=re.search(r'SourceMaterial "([^"]+)"',entry).group(1)
                if source in CONTROL_MATERIALS:
                    kept.append(entry)
            assert len(kept)==3
        kept.append(f'    MaterialAssignClass "{guid(stem+NAME)}" {{\n'
                    f'     SourceMaterial "{NAME}"\n'
                    f'     AssignedMaterial "{material_ref(NAME+".emat")}"\n    }}')
        material_block="   MaterialAssigns {\n"+"\n".join(kept)
        revised=original[:start]+material_block+original[end:]
        assert revised.count("{")==revised.count("}")
        (stage/ASSETS/meta).write_text(revised,encoding="utf-8")
        assert (stage/ASSETS/(stem+".fbx")).stat().st_size>0
    with zipfile.ZipFile(output/"Bathmobile-Refit.zip","w",zipfile.ZIP_DEFLATED) as archive:
        for file in sorted(stage.rglob("*")):
            if file.is_file():
                archive.write(file,file.relative_to(stage).as_posix())
        archive.write(output/"README.md","README.md")
    with zipfile.ZipFile(output/"Bathmobile-Refit.zip") as archive:
        assert len(archive.namelist())==11 and archive.testzip() is None


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("repo",type=Path)
    parser.add_argument("output",type=Path)
    parser.add_argument("stage",type=Path)
    args=parser.parse_args()
    package(args.repo.resolve(),args.output.resolve(),args.stage.resolve())
