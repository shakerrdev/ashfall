import json
import pathlib
import re
import sys

REPO = pathlib.Path(__file__).resolve().parents[1]
BASE = REPO / "Prefabs/Vehicles/Ashfall/ASH_ScrapBuggy_Base.et"
PARTS = REPO / "Prefabs/Vehicles/Ashfall/Parts"
ITEM = REPO / "Prefabs/Items/Misc/ReinforcingMaterial/ASH_ReinforcingMaterial.et"

PLOW_GUIDS = {
    "ASH_ScrapBuggy": {"Ram": "3B9D52A0C71E46F1", "Dozer": "3B9D52A0C71E46F2"},
    "ASH_ScrapBuggyOrigins": {"Ram": "3B9D52A0C71E46F3", "Dozer": "3B9D52A0C71E46F4"},
}
PLATES_GUID = "3B9D52A0C71E46F5"
WHEEL_GUID = "3B9D52A0C71E46F6"
SAMPLE_WHEEL = "{02CBBCB9922CA006}Prefabs/Vehicles/Wheeled/SampleCar_01/VehParts/SampleCar_01_wheel.et"
WHEEL_PART = """GenericEntity : "{{8DB4EEC64B2C8A08}}Prefabs/Vehicles/Core/VehicleWheel_base.et" {{
 ID "{id}"
 components {{
  MeshObject "{{4B42E716914465B9}}" {{
   Object "{xob}"
  }}
  SCR_DamageManagerComponent "{{3EBB276D48AFFF41}}" {{
   "Additional hit zones" {{
    SCR_WheelHitZone Wheel : "{{47C1960CC52E85C0}}Prefabs/Vehicles/Core/Configs/HitZones/Wheel_Offroad.conf" {{
     HZDefault 1
     m_pDestructionHandler SCR_DestructionBaseHandler "{{5E48F99DF73EEE8C}}" {{
      m_bAllowHideWreck 0
     }}
    }}
   }}
  }}
 }}
}}
"""
ORIGINS_BASE = REPO / "Prefabs/Vehicles/Ashfall/ASH_ScrapBuggyOrigins_Base.et"
ORIGINS = REPO / "Prefabs/Vehicles/Ashfall/ASH_ScrapBuggyOrigins.et"
ORIGINS_BASE_GUID = "5C2E8B1D7A4F3961"
ORIGINS_GUID = "5C2E8B1D7A4F3962"
CLASSIC_XOB = "{00DA7C1A12326F55}Assets/Vehicles/Wheeled/ASH_ScrapBuggy/ASH_ScrapBuggy.xob"
ITEM_GUID = "6F0B2C9E4A7D1835"

META = """MetaFileClass {{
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

PLOW_PART = """GenericEntity {{
 ID "{id}"
 components {{
  MeshObject "{{{id}}}" {{
   Object "{xob}"
  }}
  RigidBody "{{{rb}}}" {{
   Mass 120
   SimState Collision
   ModelGeometry 1
  }}
  Hierarchy "{{{hi}}}" {{
  }}
 }}
}}
"""

ITEM_PREFAB = """GenericEntity : "{{C95E11C60810F432}}Prefabs/Items/Core/Item_Base.et" {{
 ID "{guid}"
 components {{
  InventoryItemComponent "{{6F0B2C9E4A7D1836}}" {{
   Attributes SCR_ItemAttributeCollection "{{6F0B2C9E4A7D1837}}" {{
    ItemDisplayName SCR_InventoryUIInfo "{{6F0B2C9E4A7D1838}}" {{
     Name "Reinforcing Material"
     Description "A bundle of scrap steel plates. Weld two of them onto a Scrap Buggy to fit a plow that shields its tires."
    }}
    ItemPhysAttributes ItemPhysicalAttributes PhysicalAttributes {{
     SizeSetupStrategy Manual
     ItemDimensions 56 4 36
     ItemVolume 3000
     Weight 8
    }}
   }}
  }}
  MeshObject "{{6F0B2C9E4A7D1839}}" {{
   Object "{xob}"
  }}
  RigidBody "{{6F0B2C9E4A7D183A}}" {{
   Mass 8
   LinearDamping 0.5
   AngularDamping 0.5
   ModelGeometry 1
  }}
 }}
}}
"""

COMPONENT = """  ASH_BuggyPlowComponent "{{4E1C7A2B9D3F5061}}" {{
   m_sRamPrefab "{ram}"
   m_sDozerPrefab "{dozer}"
  }}
"""

CONTEXT = """    UserActionContext "{4E1C7A2B9D3F5062}" {
     ContextName "plow"
     Position PointInfo "{4E1C7A2B9D3F5063}" {
      Offset 0 0.6 2.05
     }
     Radius 1.4
     Omnidirectional 1
    }
"""

ACTIONS = """    ASH_AttachPlowAction "{4E1C7A2B9D3F5064}" {
     ParentContextList {
      "plow"
     }
     UIInfo UIInfo "{4E1C7A2B9D3F5065}" {
      Name "Weld on ram plow"
     }
     Duration 8
     m_ePlow RAM
    }
    ASH_AttachPlowAction "{4E1C7A2B9D3F5066}" {
     ParentContextList {
      "plow"
     }
     UIInfo UIInfo "{4E1C7A2B9D3F5067}" {
      Name "Weld on dozer plow"
     }
     Duration 8
     m_ePlow DOZER
    }
    ASH_RemovePlowAction "{4E1C7A2B9D3F5068}" {
     ParentContextList {
      "plow"
     }
     UIInfo UIInfo "{4E1C7A2B9D3F5069}" {
      Name "Cut off plow"
     }
     Duration 6
    }
"""

SLOT = """    RegisteringComponentSlotInfo Plow {
     MergePhysics 1
    }
"""

PLATES_SLOT = """    RegisteringComponentSlotInfo Plates {
     MergePhysics 1
    }
"""

PLATES_ACTIONS = """    ASH_AttachPlatesAction "{4E1C7A2B9D3F506A}" {
     ParentContextList {
      "plow"
     }
     UIInfo UIInfo "{4E1C7A2B9D3F506B}" {
      Name "Weld plates over the engine"
     }
     Duration 8
    }
    ASH_RemovePlatesAction "{4E1C7A2B9D3F506C}" {
     ParentContextList {
      "plow"
     }
     UIInfo UIInfo "{4E1C7A2B9D3F506D}" {
      Name "Cut off engine plates"
     }
     Duration 6
    }
"""


def xob_resource(fbx_path):
    meta = fbx_path.with_suffix(".xob.meta")
    if not meta.exists():
        return None
    match = re.search(r'Name "(\{[0-9A-F]{16}\}[^"]+)"', meta.read_text())
    return match.group(1) if match else None


def write(path, text, guid=None):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, newline="\n")
    if guid:
        rel = path.relative_to(REPO).as_posix()
        path.with_name(path.name + ".meta").write_text(META.format(guid=guid, path=rel), newline="\n")


def plow_parts(assets, name):
    prefabs = {}
    for plow, guid in PLOW_GUIDS[name].items():
        xob = xob_resource(assets / f"{name}_Plow{plow}.fbx")
        if not xob:
            sys.exit(f"missing xob for {name}_Plow{plow}, export the buggy first")
        path = PARTS / f"{name}_Plow{plow}.et"
        write(path, PLOW_PART.format(id=guid[:-1] + "A", xob=xob, rb=guid[:-1] + "B", hi=guid[:-1] + "C"), guid)
        prefabs[plow] = "{" + guid + "}" + path.relative_to(REPO).as_posix()
        print(prefabs[plow])
    return prefabs


def main():
    assets = REPO / "Assets/Vehicles/Wheeled/ASH_ScrapBuggy"
    prefabs = plow_parts(assets, "ASH_ScrapBuggy")

    item_xob = xob_resource(REPO / "Assets/Items/Misc/ReinforcingMaterial/ASH_ReinforcingMaterial.fbx")
    if not item_xob:
        sys.exit("missing xob for the reinforcing material")
    write(ITEM, ITEM_PREFAB.format(guid=ITEM_GUID, xob=item_xob), ITEM_GUID)

    text = BASE.read_text()
    text = re.sub(r'  ASH_BuggyPlowComponent "\{4E1C7A2B9D3F5061\}" \{\n.*?\n  \}\n', "", text, flags=re.S)
    component = COMPONENT.format(ram=prefabs["Ram"], dozer=prefabs["Dozer"])
    text = text.replace("  ActionsManagerComponent ", component + "  ActionsManagerComponent ", 1)
    if '"plow"' not in text:
        marker = "   }\n   additionalActions {\n    SCR_PushVehicleAction"
        text = text.replace(marker, CONTEXT + marker, 1)
        text = text.replace("   additionalActions {\n    SCR_PushVehicleAction", "   additionalActions {\n" + ACTIONS + "    SCR_PushVehicleAction", 1)
    if "RegisteringComponentSlotInfo Plow" not in text:
        text = text.replace("   Slots {\n    EntitySlotInfo ShadowAO", "   Slots {\n" + SLOT + "    EntitySlotInfo ShadowAO", 1)
    BASE.write_text(text, newline="\n")

    origins_xob = xob_resource(assets / "ASH_ScrapBuggyOrigins.fbx")
    if not origins_xob:
        print("origins buggy not exported yet, skipping it")
        return
    origins_plows = plow_parts(assets, "ASH_ScrapBuggyOrigins")
    origins = text.replace(CLASSIC_XOB, origins_xob)
    origins = origins.replace(prefabs["Ram"], origins_plows["Ram"]).replace(prefabs["Dozer"], origins_plows["Dozer"])
    origins = origins.replace("      Offset 0 0.6 2.05\n", "      Offset 0 0.6 1.8\n")
    plates_xob = xob_resource(assets / "ASH_ScrapBuggyOrigins_EnginePlates.fbx")
    if not plates_xob:
        sys.exit("missing xob for the engine plates")
    plates_path = PARTS / "ASH_ScrapBuggyOrigins_EnginePlates.et"
    write(plates_path, PLOW_PART.format(id=PLATES_GUID[:-1] + "A", xob=plates_xob, rb=PLATES_GUID[:-1] + "B", hi=PLATES_GUID[:-1] + "C"), PLATES_GUID)
    plates_ref = "{" + PLATES_GUID + "}" + plates_path.relative_to(REPO).as_posix()
    origins = origins.replace('   m_sDozerPrefab "' + origins_plows["Dozer"] + '"\n', '   m_sDozerPrefab "' + origins_plows["Dozer"] + '"\n   m_sPlatesPrefab "' + plates_ref + '"\n')
    origins = origins.replace("   Slots {\n" + SLOT, "   Slots {\n" + SLOT + PLATES_SLOT, 1)
    wheel_xob = xob_resource(assets / "ASH_ScrapBuggyOrigins_Wheel.fbx")
    if wheel_xob:
        wheel_path = PARTS / "ASH_ScrapBuggyOrigins_Wheel.et"
        write(wheel_path, WHEEL_PART.format(id=WHEEL_GUID[:-1] + "A", xob=wheel_xob), WHEEL_GUID)
        origins = origins.replace(SAMPLE_WHEEL, "{" + WHEEL_GUID + "}" + wheel_path.relative_to(REPO).as_posix())
        dims = json.loads((REPO / "tools/blender/buggy_origins_dimensions.json").read_text())
        radius = round(dims["wheel_radius"] * dims.get("scale", 1.0), 3)
        origins = origins.replace("       Radius 0.32\n", f"       Radius {radius}\n")
    origins = origins.replace("    ASH_RemovePlowAction ", PLATES_ACTIONS + "    ASH_RemovePlowAction ", 1)
    write(ORIGINS_BASE, origins, ORIGINS_BASE_GUID)
    base_ref = "{" + ORIGINS_BASE_GUID + "}" + ORIGINS_BASE.relative_to(REPO).as_posix()
    write(ORIGINS, 'Vehicle : "' + base_ref + '" {\n ID "' + ORIGINS_GUID[:-1] + 'A"\n}\n', ORIGINS_GUID)
    print("{" + ORIGINS_GUID + "}" + ORIGINS.relative_to(REPO).as_posix())


if __name__ == "__main__":
    main()
