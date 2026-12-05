import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FOLDER = "Prefabs/Vehicles/Ashfall"
OUT = ROOT / FOLDER

HIDDEN = "{8FBC3A6E946F056E}Common/Materials/Default_Transparent.emat"
MESH_ID = "{51DAA09FEFBFC0E7}"
SLOTS_ID = "{55BCE45E438E4CFF}"

XOB = {
    "crane_cabin": "{BD464F28742DD539}Assets/Props/Industrial/CrawlerCraneWreck_01/CrawlerCraneWreck_01_cabin.xob",
    "crane_arm_a": "{95DEE4E8EB6A2853}Assets/Props/Industrial/CrawlerCraneWreck_01/CrawlerCraneWreck_01_arm_a.xob",
    "crane_arm_b": "{0CC05D71F68D19C3}Assets/Props/Industrial/CrawlerCraneWreck_01/CrawlerCraneWreck_01_arm_b.xob",
    "barrel": "{D73D5FE0EEFBCD9B}Assets/Props/Industrial/BarrelMetal_01/BarrelMetal_01.xob",
    "pallet": "{A37F3027FD5051FD}Assets/Props/Industrial/Pallets/Pallet_01.xob",
    "sheets": "{3AE84FE154A6459A}Assets/Props/Military/Camps/ConstructionMaterialPacked_01/ConstructionMaterialPacked_MetalSheets_01.xob",
    "roof_frame": "{F373CB3A40DAC979}Assets/Vehicles/Wheeled/UAZ469/VehParts/UAZ469_roof_frame.xob",
    "bench": "{86C88944D7673B84}Assets/Vehicles/Wheeled/UAZ469/VehParts/UAZ469_seats_rear.xob",
    "brushguard": "{349DC332EC520D66}Assets/Vehicles/Wheeled/M998/VehParts/M998_Brushguard.xob",
    "rollbar": "{E3C54966F779B3D1}Assets/Vehicles/Wheeled/M998/VehParts/M998_Rollbar.xob",
}


def hex_id(*parts):
    return hashlib.sha1("/".join(str(p) for p in parts).encode()).hexdigest()[:16].upper()


RUST_BARREL = {
    "BarrelMetal_01": "{4A8694FF26DA3078}Assets/Props/Industrial/BarrelMetal_01/Data/BarrelMetal_01_rust.emat",
    "Color_palette_01_AZURE_11_S2_R1": "{4A8694FF26DA3078}Assets/Props/Industrial/BarrelMetal_01/Data/BarrelMetal_01_rust.emat",
}


RED_TRUSS = {
    "CrawlerCraneWreck_01_cabin_yellow_arm": "{0DD48328B1527756}Assets/Props/Industrial/BarrelMetal_01/Data/BarrelMetal_01_red.emat",
}


def prop(kind, x, y, z, yaw=0, pitch=0, roll=0, scale=1, materials=None):
    return {"kind": kind, "pos": (x, y, z), "angles": (pitch, yaw, roll), "scale": scale, "materials": materials or {}}


PRAGA = {
    "name": "ASH_PragaCopter",
    "parent": "{70BAEEFC2D3FEE64}Prefabs/Vehicles/Helicopters/UH1H/UH1H.et",
    "hide": [
        "UH_1H_Body01_6224CA051369DE45", "UH_1H_Interior01_04455994F64CAB1E", "UH_1H_Interior02_5AAD70D749C12511",
        "UH1H_Decals_8F0C257CDF7A2363", "UH1H_Decals_int_929DCC979659C6BC", "UH1H_Text_Decals_Ext_30EC8A12786836F9",
        "m_PRT_Doors_half_CE936A913B4C878C", "m_PRT_NoLight_Block_BF0B3ECDF2E314C0", "m_PRT_DoubleDoors_half_182B20BE4A5DF38E",
        "Color_palette_02", "Ural_4320_Lights_int", "UH_1H_Text_Decals", "m_PRT_Windows",
    ],
    "empty_slots": [
        "Glass_Windshield_Right", "Glass_Windshield_Left", "Glass_Skylight_Right", "Glass_Skylight_Left",
        "Glass_PostWindow_Left", "Glass_PostWindow_Right", "Glass_CrewSlider_Left", "Glass_CrewSlider_Right",
        "Glass_CrewForward_Left", "Glass_CrewForward_Right", "Glass_Crew_Left", "Glass_Crew_Right",
        "Glass_ChinBubble_Right", "Glass_ChinBubble_Left", "Glass_CargoDoor_FrontLeft", "Glass_CargoDoor_FrontRight",
        "Glass_CargoDoor_RearLeft", "Glass_CargoDoor_RearRight", "USArmyDecal", "Interior_TieDownPoints",
        "Seat_Gunners",
    ],
    "props": [
        *[prop("barrel", x, 0.38, z, 0, 90, materials=RUST_BARREL) for x in (-0.95, 0.95) for z in (-1.0, 0.45, 1.9)],
        prop("pallet", 0, 0.62, -1.1, 90),
        prop("pallet", 0, 0.62, 0.1, 90),
        prop("pallet", 0, 0.62, 1.3, 90),
        prop("crane_cabin", 0, 0.05, 2.23, 0, 0, 0, 0.45),
        prop("crane_arm_a", 0, 1.9, -2.1, 0, -7.7, 0, 0.45, materials=RED_TRUSS),
        prop("crane_arm_a", 0, 2.5, -6.6, 0, -7.7, 0, 0.45, materials=RED_TRUSS),
    ],
}

BUGGY = {
    "name": "ASH_ScrapBuggy",
    "parent": "{F649585ABB3706C4}Prefabs/Vehicles/Wheeled/M151A2/M151A2.et",
    "hide": [
        "M151A2_Body", "M151A2_Body_int_EB6777DEDBC38FB3",
        "M151A2_Decals_5574C43D5C02F1C4", "M151A2_Details", "M151A2_Details_int_A1A2EA76447618A2",
        "M151A2_Glass_1EAC46CC5F26A753", "Mirror_generic_A47C5D03ADB1464C",
    ],
    "empty_slots": [],
    "props": [
        prop("sheets", 0, 0.38, 0, 0, 0, 0, 0.55),
        prop("bench", 0, -0.1, 0.55),
        prop("roof_frame", 0, -0.2, 0.25),
        prop("brushguard", 0, -0.2, -0.55),
        prop("rollbar", 0, -0.15, -0.6),
        *[prop("rollbar", x, -1.18, z, 90) for x in (-0.72, 0.72) for z in (-0.9, 0.95)],
    ],
}

VEHICLES = [PRAGA, BUGGY]


def prefab(vehicle):
    name = vehicle["name"]
    lines = [f'Vehicle : "{vehicle["parent"]}" {{', f' ID "{hex_id(name, "root")}"', " components {"]
    lines += [f'  MeshObject "{MESH_ID}" {{', "   Materials {"]
    for material in vehicle["hide"]:
        lines += [
            f'    MaterialAssignClass "{{{hex_id(name, "mat", material)}}}" {{',
            f'     SourceMaterial "{material}"',
            f'     AssignedMaterial "{HIDDEN}"',
            "    }",
        ]
    lines += ["   }", "  }"]
    if vehicle["empty_slots"]:
        lines += [f'  SlotManagerComponent "{SLOTS_ID}" {{', "   Slots {"]
        for slot in vehicle["empty_slots"]:
            lines += [f"    RegisteringComponentSlotInfo {slot} {{", '     Prefab ""', "    }"]
        lines += ["   }", "  }"]
    lines += [" }", " {"]
    for index, part in enumerate(vehicle["props"]):
        x, y, z = part["pos"]
        pitch, yaw, roll = part["angles"]
        lines += [
            "  GenericEntity {",
            f'   ID "{hex_id(name, "prop", index)}"',
            "   components {",
            f'    MeshObject "{{{hex_id(name, "prop_mesh", index)}}}" {{',
            f'     Object "{XOB[part["kind"]]}"',
        ]
        if part["materials"]:
            lines.append("     Materials {")
            for source, target in part["materials"].items():
                lines += [
                    f'      MaterialAssignClass "{{{hex_id(name, "prop_mat", index, source)}}}" {{',
                    f'       SourceMaterial "{source}"',
                    f'       AssignedMaterial "{target}"',
                    "      }",
                ]
            lines.append("     }")
        lines += [
            "    }",
            f'    Hierarchy "{{{hex_id(name, "prop_hierarchy", index)}}}" {{',
            "    }",
            "   }",
            f"   coords {x:g} {y:g} {z:g}",
        ]
        for field, value in (("angleX", pitch), ("angleY", yaw), ("angleZ", roll)):
            if value:
                lines.append(f"   {field} {value:g}")
        if part["scale"] != 1:
            lines.append(f'   scale {part["scale"]:g}')
        lines.append("  }")
    lines += [" }", "}"]
    return "\n".join(lines) + "\n"


def meta(guid, path):
    configs = ["PC", "XBOX_ONE : PC", "XBOX_SERIES : PC", "PS4 : PC", "PS5 : PC", "HEADLESS : PC"]
    lines = ["MetaFileClass {", f' Name "{{{guid}}}{path}"', " Configurations {"]
    for config in configs:
        lines += [f"  EntityTemplateResourceClass {config} {{", "  }"]
    lines += [" }", "}"]
    return "\n".join(lines) + "\n"


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for vehicle in VEHICLES:
        path = OUT / f'{vehicle["name"]}.et'
        path.write_text(prefab(vehicle), newline="\n")
        meta_path = OUT / f'{vehicle["name"]}.et.meta'
        if not meta_path.exists():
            meta_path.write_text(meta(hex_id(vehicle["name"], "guid"), f'{FOLDER}/{vehicle["name"]}.et'), newline="\n")
        guid = meta_path.read_text().split('"{', 1)[1].split("}", 1)[0]
        print(f'{{{guid}}}{FOLDER}/{vehicle["name"]}.et')


if __name__ == "__main__":
    main()
