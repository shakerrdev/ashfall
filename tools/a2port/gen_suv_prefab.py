import hashlib
import math
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import mlod

REPO = HERE.parents[1]
MODEL = REPO / "work/a2port/ca/wheeled_pmc/ArmoredSUV/ArmoredSUV_PMC_mlod.p3d"
ASSETS = "Assets/Vehicles/Wheeled/ASH_ArmoredSUV"
PREFABS = "Prefabs/Vehicles/Ashfall"
BASE = "{5C2E8B1D7A4F3961}Prefabs/Vehicles/Ashfall/ASH_ScrapBuggyOrigins_Base.et"
SUV_PREFAB_GUID = "E7ACD23D1A17367E"
OLD_XOB = "{50BEFCDCDBA1661B}Assets/Vehicles/Wheeled/ASH_ScrapBuggy/ASH_ArmoredSUV.xob"
EMATS = {
    "ASH_ArmoredSUV_Body": "7C3A1E58D24B6F01",
    "ASH_ArmoredSUV_Glass": "7C3A1E58D24B6F02",
}
GUN_EMAT = ("ASH_ScrapBuggy_Gun", "{B47A2E61C05D9F38}Assets/Vehicles/Wheeled/ASH_ScrapBuggy/Data/ASH_ScrapBuggy_Gun.emat")
EMISSIVE_SLOTS = [
    "Light_Indicator_FL", "Light_Indicator_FR", "Light_Indicator_RL", "Light_Indicator_RR",
    "Light_Rear_L", "Light_Rear_R", "Light_LB_L", "Light_LB_R", "Light_HB_L", "Light_HB_R",
    "Light_Front_L", "Light_Front_R", "Light_Brake_L", "Light_Brake_R", "Light_Reverse_L", "Light_Reverse_R",
    "Light_Interior", "Dashboard_Daylights", "Dashboard_Indicator_L", "Dashboard_Indicator_R",
]
WHEEL_SLOTS = ["Wheel_L01", "Wheel_L02", "Wheel_R01", "Wheel_R02"]
MASS = 2700
BASE_MASS = 750


def guid(*parts):
    return hashlib.sha1("/".join(("ashfall-a2port",) + parts).encode()).hexdigest()[:16].upper()


def write(rel, text):
    path = REPO / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    print(rel)


def meta(kind, name, platforms):
    lines = [f" Name \"{name}\"", " Configurations {", f"  {kind} PC {{", "  }"]
    for platform in platforms:
        lines += [f"  {kind} {platform} : PC {{", "  }"]
    return "MetaFileClass {\n" + "\n".join(lines) + "\n }\n}\n"


def prefab_meta(guid_, rel):
    return meta("EntityTemplateResourceClass", "{" + guid_ + "}" + rel, ["XBOX_ONE", "XBOX_SERIES", "PS4", "PS5", "HEADLESS"])


def emat_meta(guid_, rel):
    return meta("EMATResourceClass", "{" + guid_ + "}" + rel, ["XBOX_ONE", "PS4", "HEADLESS"])


def xob_meta(guid_, rel, materials):
    assigns = ""
    for source, resource in materials:
        assigns += (
            f"    MaterialAssignClass \"{{{guid(rel, 'assign', source)}}}\" {{\n"
            f"     SourceMaterial \"{source}\"\n"
            f"     AssignedMaterial \"{resource}\"\n"
            "    }\n"
        )
    return (
        "MetaFileClass {\n"
        f" Name \"{{{guid_}}}{rel}\"\n"
        " Configurations {\n"
        "  FBXResourceClass PC {\n"
        "   ExportSkinning 1\n"
        "   MaterialAssigns {\n"
        f"{assigns}"
        "   }\n"
        "  }\n"
        " }\n"
        "}\n"
    )


def wheel_radius():
    lod = mlod.read(MODEL)[0]
    weights = lod.selections["wheel_1_1_hide"][0]
    pts = [lod.points[i] for i, w in enumerate(weights) if w]
    cy = (min(p[1] for p in pts) + max(p[1] for p in pts)) / 2
    cz = (min(p[2] for p in pts) + max(p[2] for p in pts)) / 2
    return round(max(math.hypot(p[1] - cy, p[2] - cz) for p in pts), 3)


def main():
    materials = [(name, "{" + g + "}" + f"{ASSETS}/Data/{name}.emat") for name, g in EMATS.items()] + [GUN_EMAT]
    for name, g in EMATS.items():
        rel = f"{ASSETS}/Data/{name}.emat"
        if not (REPO / rel).exists():
            write(rel, "MatPBRBasic {\n}\n")
        write(rel + ".meta", emat_meta(g, rel))

    body_rel = f"{ASSETS}/ASH_ArmoredSUV.xob"
    body_guid = guid("body", "xob")
    write(body_rel + ".meta", xob_meta(body_guid, body_rel, materials))
    wheel_rel = f"{ASSETS}/ASH_ArmoredSUV_Wheel.xob"
    wheel_guid = guid("wheel", "xob")
    write(wheel_rel + ".meta", xob_meta(wheel_guid, wheel_rel, materials))

    wheel_prefab_rel = f"{PREFABS}/Parts/ASH_ArmoredSUV_Wheel.et"
    wheel_prefab_guid = guid("wheel", "prefab")
    template = (REPO / f"{PREFABS}/Parts/ASH_ScrapBuggyOrigins_Wheel.et").read_text()
    template = template.replace(template.split('ID "', 1)[1].split('"', 1)[0], wheel_prefab_guid[:-1] + "A", 1)
    old_object = template.split('Object "', 1)[1].split('"', 1)[0]
    write(wheel_prefab_rel, template.replace(old_object, "{" + wheel_guid + "}" + wheel_rel))
    write(wheel_prefab_rel + ".meta", prefab_meta(wheel_prefab_guid, wheel_prefab_rel))
    wheel_ref = "{" + wheel_prefab_guid + "}" + wheel_prefab_rel

    procedural_rel = f"{PREFABS}/ASH_ArmoredSUV_Procedural.et"
    procedural_guid = guid("procedural", "prefab")
    write(procedural_rel, (
        f"Vehicle : \"{BASE}\" {{\n ID \"{procedural_guid[:-1]}A\"\n components {{\n"
        f"  MeshObject \"{{51DAA09FEFBFC0E7}}\" {{\n   Object \"{OLD_XOB}\"\n  }}\n }}\n}}\n"
    ))
    write(procedural_rel + ".meta", prefab_meta(procedural_guid, procedural_rel))

    radius = wheel_radius()
    ratio = MASS / BASE_MASS
    emissive = "".join(f"    SCR_EmissiveLightSurfaceSlot {slot} {{\n     Prefab \"\"\n    }}\n" for slot in EMISSIVE_SLOTS)
    wheels = "".join(f"    SCR_WheelSlotInfo {slot} {{\n     Prefab \"{wheel_ref}\"\n    }}\n" for slot in WHEEL_SLOTS)

    def axle(axle_id, suspension_id, wheel_id, spring, compression):
        return (
            f"     Axle \"{{{axle_id}}}\" {{\n"
            f"      Suspension Suspension \"{{{suspension_id}}}\" {{\n"
            f"       SpringRate {round(spring * ratio)}\n"
            f"       CompressionDamper {round(compression * ratio)}\n"
            f"       RelaxationDamper {round(3000 * ratio)}\n"
            "       MaxTravelUp 0.12\n"
            "       MaxTravelDown 0.12\n"
            "      }\n"
            f"      Wheel Wheel \"{{{wheel_id}}}\" {{\n"
            f"       Radius {radius}\n"
            "       Mass 30\n"
            "       BrakeTorque 30000\n"
            "      }\n"
            "     }\n"
        )

    suv_rel = f"{PREFABS}/ASH_ArmoredSUV.et"
    write(suv_rel, (
        f"Vehicle : \"{BASE}\" {{\n"
        f" ID \"{SUV_PREFAB_GUID[:-1]}A\"\n"
        " components {\n"
        "  BaseLightManagerComponent \"{51E210F17D2534F7}\" {\n"
        "   EmissiveSurfaceSlots {\n"
        f"{emissive}"
        "   }\n"
        "  }\n"
        "  MeshObject \"{51DAA09FEFBFC0E7}\" {\n"
        f"   Object \"{{{body_guid}}}{body_rel}\"\n"
        "  }\n"
        "  RigidBody \"{51DAA09FECF52BBF}\" {\n"
        f"   Mass {MASS}\n"
        "  }\n"
        "  VehicleWheeledSimulation \"{731B26FCA2F19855}\" {\n"
        "   Simulation Wheeled \"{4D8B26DEA5F25978}\" {\n"
        "    Engine Engine Engine {\n"
        "     MaxPower 220\n"
        "     MaxTorque 440\n"
        "     RpmMaxPower 5200\n"
        "     RpmMaxTorque 4000\n"
        "    }\n"
        "    Axles {\n"
        f"{axle('4D8B26DF957A8E1C', '4D8B26DFF8859A7B', '4D8B26DFFE211745', 35, 6000)}"
        f"{axle('4D8B26DF8CF2F3D8', '4D8B26DF2B10AE05', '4D8B26DF30A4E4D7', 25, 4000)}"
        "    }\n"
        f"    InertiaOverride {round(2500 * ratio * 1.5)} {round(1300 * ratio * 1.5)} {round(1400 * ratio * 1.5)}\n"
        "   }\n"
        "  }\n"
        "  SlotManagerComponent \"{55BCE45E438E4CFF}\" {\n"
        "   Slots {\n"
        f"{wheels}"
        "   }\n"
        "  }\n"
        " }\n"
        "}\n"
    ))


if __name__ == "__main__":
    main()
