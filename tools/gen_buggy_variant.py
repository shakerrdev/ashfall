import hashlib
import pathlib
import sys

REPO = pathlib.Path(__file__).resolve().parents[1]
ASSETS = REPO / "Assets/Vehicles/Wheeled/ASH_ScrapBuggy"
PREFABS = REPO / "Prefabs/Vehicles/Ashfall"
BASE = "{5C2E8B1D7A4F3961}Prefabs/Vehicles/Ashfall/ASH_ScrapBuggyOrigins_Base.et"
TEMPLATE_META = ASSETS / "ASH_ScrapBuggyOrigins.xob.meta"
ORIGINS_XOB = "{39551ECDD37985A6}Assets/Vehicles/Wheeled/ASH_ScrapBuggy/ASH_ScrapBuggyOrigins.xob"
MESH_COMPONENT = "51DAA09FEFBFC0E7"

PREFAB_META = """MetaFileClass {{
 Name "{{{guid}}}{path}"
 Configurations {{
  EntityTemplateResourceClass PC {{
  }}
  EntityTemplateResourceClass XBOX_ONE : PC {{
  }}
  EntityTemplateResourceClass XBOX_SERIES : PC {{
  }}
  EntityTemplateResourceClass PS4 : PC {{
  }}
  EntityTemplateResourceClass PS5 : PC {{
  }}
  EntityTemplateResourceClass HEADLESS : PC {{
  }}
 }}
}}
"""


def guid(*parts):
    return hashlib.sha1("/".join(("ashfall-vehicle",) + parts).encode()).hexdigest()[:16].upper()


EXTRA_MATERIALS = {
    "Bath": "B47A2E61C05D9F31", "BathInside": "B47A2E61C05D9F32",
    "Rust": "B47A2E61C05D9F33", "Glass": "B47A2E61C05D9F34", "Chrome": "B47A2E61C05D9F35",
    "SuvBlack": "B47A2E61C05D9F36", "Trim": "B47A2E61C05D9F37", "Gun": "B47A2E61C05D9F38",
}


def material_assigns(name):
    lines = ""
    for i, (material, material_guid) in enumerate(EXTRA_MATERIALS.items()):
        assign = guid(name, "assign", material)
        lines += f"""    MaterialAssignClass "{{{assign}}}" {{
     SourceMaterial "ASH_ScrapBuggy_{material}"
     AssignedMaterial "{{{material_guid}}}Assets/Vehicles/Wheeled/ASH_ScrapBuggy/Data/ASH_ScrapBuggy_{material}.emat"
    }}
"""
    return lines


def main(name):
    xob_guid = guid(name, "xob")
    xob_path = f"Assets/Vehicles/Wheeled/ASH_ScrapBuggy/{name}.xob"
    meta = ASSETS / f"{name}.xob.meta"
    if not meta.exists():
        text = TEMPLATE_META.read_text().replace(ORIGINS_XOB, "{" + xob_guid + "}" + xob_path)
        text = text.replace("   MaterialAssigns {\n", "   MaterialAssigns {\n" + material_assigns(name), 1)
        meta.write_text(text)
    else:
        xob_guid = meta.read_text().split("{", 2)[1].split("}")[0]

    prefab_guid = guid(name, "prefab")
    rel = f"Prefabs/Vehicles/Ashfall/{name}.et"
    (REPO / rel).write_text(f"""Vehicle : "{BASE}" {{
 ID "{prefab_guid[:-1]}A"
 components {{
  MeshObject "{{{MESH_COMPONENT}}}" {{
   Object "{{{xob_guid}}}{xob_path}"
  }}
 }}
}}
""")
    prefab_meta = REPO / (rel + ".meta")
    if not prefab_meta.exists():
        prefab_meta.write_text(PREFAB_META.format(guid=prefab_guid, path=rel))
    print("{" + prefab_guid + "}" + rel)


if __name__ == "__main__":
    main(sys.argv[1])
