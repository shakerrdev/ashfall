import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "Prefabs" / "Structures" / "Ashfall"
FOLDER = "Prefabs/Structures/Ashfall"

SLAB_XOB = "{C7E179853641985E}Assets/Props/Industrial/ConcretePanel_01/ConcretePanel_01_V1.xob"

P = {
    "slab": ("GenericEntity", "{C1B7AB00FF7C1424}Prefabs/Props/Industrial/ConcretePanel_01_A.et"),
    "green2": ("SCR_DestructibleEntity", "{82E05DC9AB962EB3}Prefabs/Structures/Walls/Wooden/WoodenWall_02/WoodenWall_02_2m_green.et"),
    "green4": ("SCR_DestructibleEntity", "{79A9D4110FDDE7AD}Prefabs/Structures/Walls/Wooden/WoodenWall_02/WoodenWall_02_4m_A_green.et"),
    "plank2": ("SCR_DestructibleEntity", "{E82F2EE016E77CD1}Prefabs/Structures/Walls/Wooden/WoodenWall_01/WoodenWall_01_weathered_2m.et"),
    "plank4": ("SCR_DestructibleEntity", "{98E2BC3984C32962}Prefabs/Structures/Walls/Wooden/WoodenWall_01/WoodenWall_01_weathered_4m.et"),
    "tin3": ("SCR_DestructibleEntity", "{DF3905E54137495D}Prefabs/Structures/Walls/Metal/TinWall_01/TinWall_01_3m.et"),
    "rust3": ("SCR_DestructibleEntity", "{D34F3DD5D61E2F71}Prefabs/Structures/Walls/Metal/TinWall_01_rusty/TinWall_01_3m_rusty.et"),
    "gate_rust": ("StaticModelEntity", "{1574FF401C377B4B}Prefabs/Structures/BuildingParts/Doors/Door_TinWall_01_rusty/DoorSet_TinWall_01_Gate_Small_rusty.et"),
    "door_weathered": ("GenericEntity", "{543112CE57DF65BA}Prefabs/Structures/BuildingParts/Doors/DoorSet_Shed_02_R_EXT_B_weathered.et"),
    "door_plain": ("GenericEntity", "{6D83404953816F23}Prefabs/Structures/BuildingParts/Doors/DoorSet_Shed_02_R_EXT_B.et"),
    "bed": ("GenericEntity", "{0164749D6EAA4518}Prefabs/Props/Furniture/Bed_01.et"),
    "table": ("GenericEntity", "{2DB729170DBCE7BE}Prefabs/Props/Furniture/TableOld_01/TableOld_01.et"),
    "chair": ("GenericEntity", "{261F10BDC068BB35}Prefabs/Props/Furniture/ChairOld_01.et"),
    "stove": ("GenericEntity", "{B538C88E57AE853D}Prefabs/Props/Civilian/Stove_02.et"),
    "cabinet": ("GenericEntity", "{934C28C99D732BDD}Prefabs/Props/Furniture/CabinetMetal_01_olive_V1.et"),
    "sandbags": ("GenericEntity", "{CFFEB23FBEA00322}Prefabs/Props/Military/Sandbags/Sandbag_01_short_burlap.et"),
    "barrel_blue": ("GenericEntity", "{7D52C517720EF2F5}Prefabs/Props/Industrial/BarrelMetal_01_blue.et"),
    "barrel_rust": ("GenericEntity", "{DF3EF41CE4D441DE}Prefabs/Props/Industrial/BarrelMetal_01_rust.et"),
    "crate_green": ("GenericEntity", "{AA3D2C0BB0D2B56B}Prefabs/Props/Crates/Crate_01_green.et"),
    "crate_wood": ("GenericEntity", "{B3283803059E2750}Prefabs/Props/Crates/CrateWooden_01_plain.et"),
    "planks": ("GenericEntity", "{67B5336A6D63CCA4}Prefabs/Props/Construction/PlankPile/PlankPile_01_Medium.et"),
    "pallet": ("GenericEntity", "{D7F69BF7D2DCA0A8}Prefabs/Props/Industrial/Pallets/Pallet_01.et"),
    "gate_green4": ("StaticModelEntity", "{A243DD5224FA72CF}Prefabs/Structures/BuildingParts/Doors/DoorSet_WoodenWall_02_Gate_green.et"),
    "gate_plank5": ("StaticModelEntity", "{A92AE33D1BA3E0B9}Prefabs/Structures/BuildingParts/Doors/DoorSet_WoodenWall_01_Gate.et"),
    "gate_rust_big": ("StaticModelEntity", "{8B6AF6E16B1FFA65}Prefabs/Structures/BuildingParts/Doors/Door_TinWall_01_rusty/DoorSet_TinWall_01_Gate_rusty.et"),
    "green_pole": ("SCR_DestructibleEntity", "{6BB2540CAAD4120B}Prefabs/Structures/Walls/Wooden/WoodenWall_02/WoodenWall_02_Pole.et"),
    "smallroof": ("GenericEntity", "{0A87B5B82979BC0A}Prefabs/Structures/BuildingParts/Misc/SmallRoof_01.et"),
    "roof_debris": ("StaticModelEntity", "{1E0BC50E7000DEFD}Prefabs/Structures/Debris/Debris_HouseVillage/Debris_HouseVillage_Metal_Roof_v1.et"),
    "wood2": ("SCR_DestructibleEntity", "{63EC0D3983F96A5C}Prefabs/Structures/Walls/Wooden/WoodenWall_02/WoodenWall_02_2m.et"),
    "wood4": ("SCR_DestructibleEntity", "{13219FE011DD3FEF}Prefabs/Structures/Walls/Wooden/WoodenWall_02/WoodenWall_02_4m_A.et"),
    "tin_green": ("SCR_DestructibleEntity", "@ASH_P_TinGreen"),
    "door_metal": ("GenericEntity", "{1E01D526381C4B60}Prefabs/Structures/BuildingParts/Doors/DoorSet_MetalDoor_01_R_EXT.et"),
    "door_prison": ("GenericEntity", "{78AAA6575E980AE4}Prefabs/Structures/BuildingParts/Doors/DoorSet_PrisonCell_L_EXT_B.et"),
    "door_bunker": ("GenericEntity", "{C3278C09EC34914A}Prefabs/Structures/BuildingParts/Doors/Door_Bunker_02/DoorSet_Bunker_02_A_RIGHT_EXT_ST_B.et"),
    "door_metal_a": ("GenericEntity", "{82705E62BB2D247E}Prefabs/Structures/BuildingParts/Doors/DoorSet_Metal_01_A_EXT_B.et"),
    "fence1_2": ("SCR_DestructibleEntity", "{3A52FC23A1DCAE53}Prefabs/Structures/Walls/Wooden/WoodenFence_01/WoodenFence_01_2m.et"),
    "fence1_pole": ("SCR_DestructibleEntity", "{FBDCA11BD8FB4220}Prefabs/Structures/Walls/Wooden/WoodenFence_01/WoodenFence_01_Pole.et"),
    "fence1_gate": ("StaticModelEntity", "{9CB0B2BE02D86B08}Prefabs/Structures/BuildingParts/Doors/DoorSet_WoodenFence_01_Gate.et"),
    "fence3_2": ("SCR_DestructibleEntity", "{F73B3CF3E29A1ED8}Prefabs/Structures/Walls/Wooden/WoodenFence_03/WoodenFence_03_2m.et"),
    "fence3_pole": ("SCR_DestructibleEntity", "{F03726940E5EB74C}Prefabs/Structures/Walls/Wooden/WoodenFence_03/WoodenFence_03_Pole.et"),
    "fence3_gate": ("StaticModelEntity", "{975B3531D47D9E64}Prefabs/Structures/BuildingParts/Doors/DoorSet_WoodenFence_03_Gate.et"),
    "hedgehog": ("StaticModelEntity", "{AE28D47CF26E91EA}Prefabs/Props/Military/Fortification/CzechHedgehog_01_rusty.et"),
}

LENGTHS = {"tin_green": 3.06, "fence1_2": 2.06, "fence3_2": 2.01, "green2": 2.04, "green4": 4.07, "plank2": 2.06, "plank4": 4.06, "tin3": 3.06, "rust3": 3.06}
WALLS = {"green2", "green4", "plank2", "plank4", "tin3", "rust3", "gate_rust", "gate_plank5", "gate_rust_big", "gate_green4", "door_weathered", "door_plain"}

FLOOR_TOP = 0.24
FENCE_X = 4.45
FENCE_Z = 4.5
GATE_WIDTH = 1.49
HOUSE_X = 2.6
HOUSE_Z = 2.035


PART_PREFABS = {
    "ASH_P_TinGreen": (
        "SCR_DestructibleEntity",
        "{DF3905E54137495D}Prefabs/Structures/Walls/Metal/TinWall_01/TinWall_01_3m.et",
        [
            ' components {',
            '  MeshObject "{56DE7C8DCD0F4E0A}" {',
            '   Materials {',
            '    MaterialAssignClass "{5A3C1E7B2D4F6081}" {',
            '     SourceMaterial "TinWall_01"',
            '     AssignedMaterial "{20587DE3A21024DD}Assets/Props/Construction/ContainerMetal_01/data/MetalContainer_01_Green.emat"',
            '    }',
            '   }',
            '  }',
            ' }',
        ],
    ),
}


def hex_id(*parts):
    return hashlib.sha1("/".join(str(p) for p in parts).encode()).hexdigest()[:16].upper()


def piece(kind, x, y, z, yaw=0, pitch=0, stage=2):
    return {"kind": kind, "x": x, "y": y, "z": z, "yaw": yaw, "pitch": pitch, "stage": stage}


def side(kinds, a, b, fixed, where, y, stage, step=0.04):
    long, short = kinds
    out = []
    pos = a
    flip = 0
    while b - pos > 0.05:
        kind = long if b - pos >= LENGTHS[long] - 0.1 else short
        length = LENGTHS[kind]
        start = min(pos, b - length)
        inset = flip * step
        if where == "front":
            out.append(piece(kind, start, y, fixed - inset, 0, 0, stage))
        elif where == "back":
            out.append(piece(kind, -start, y, fixed + inset, 180, 0, stage))
        elif where == "left":
            out.append(piece(kind, fixed + inset, y, start, -90, 0, stage))
        else:
            out.append(piece(kind, fixed - inset, y, -start, 90, 0, stage))
        flip = 1 - flip
        pos = start + length
    return out


def foundation():
    return [piece("slab", sx, 0.13, 0, 90, 0, 1) for sx in (-1.93, 0, 1.93)]


def shell(wall, door, roof):
    y = FLOOR_TOP
    parts = []
    parts += side(wall, -HOUSE_X, -0.56, HOUSE_Z, "front", y, 2)
    parts.append(piece(door, 0, y, HOUSE_Z, 0, 0, 2))
    parts += side(wall, 0.56, HOUSE_X, HOUSE_Z, "front", y, 2)
    parts += side(wall, -HOUSE_X, HOUSE_X, -HOUSE_Z, "back", y, 2)
    parts += side(wall, -HOUSE_Z, HOUSE_Z, -HOUSE_X, "left", y, 2)
    parts += side(wall, -HOUSE_Z, HOUSE_Z, HOUSE_X, "right", y, 2)
    roof_y = y + 2.06 + 0.07
    for rx in (-3.06, 0):
        parts.append(piece(roof, rx, roof_y + 0.04, 1.67, 0, 90, 2))
        parts.append(piece(roof, rx, roof_y, -0.33, 0, 90, 2))
    return parts


def fence(kinds, gate, gate_width):
    parts = []
    half = gate_width / 2
    parts += side(kinds, -FENCE_X, -half, FENCE_Z, "front", 0, 2)
    parts.append(piece(gate, -half, 0, FENCE_Z, 0, 0, 2))
    parts += side(kinds, half, FENCE_X, FENCE_Z, "front", 0, 2)
    parts += side(kinds, -FENCE_X, FENCE_X, -FENCE_Z, "back", 0, 2)
    parts += side(kinds, -FENCE_Z, FENCE_Z, -FENCE_X, "left", 0, 2)
    parts += side(kinds, -FENCE_Z, FENCE_Z, FENCE_X, "right", 0, 2)
    return parts


def hedgehogs(gate_width):
    out = []
    ring_x = FENCE_X + 1.4
    ring_z = FENCE_Z + 1.4
    xs = [-ring_x + i * (2 * ring_x) / 4 for i in range(5)]
    zs = [-ring_z + i * (2 * ring_z) / 4 for i in range(5)]
    index = 0
    for x in xs:
        out.append(piece("hedgehog", round(x, 2), 0, -ring_z, (index * 37) % 90, 0, 2))
        index += 1
        if abs(x) > gate_width / 2 + 0.9:
            out.append(piece("hedgehog", round(x, 2), 0, ring_z, (index * 37) % 90, 0, 2))
            index += 1
    for z in zs[1:-1]:
        out.append(piece("hedgehog", -ring_x, 0, round(z, 2), (index * 37) % 90, 0, 2))
        index += 1
        out.append(piece("hedgehog", ring_x, 0, round(z, 2), (index * 37) % 90, 0, 2))
        index += 1
    return out


def hero_l1():
    y = FLOOR_TOP
    parts = foundation()
    parts += shell(("green4", "green2"), "door_weathered", "tin3")
    parts += fence(("plank4", "plank2"), "gate_plank5", 4.78)
    parts += hedgehogs(4.78)
    parts += [
        piece("bed", -1.9, y, -0.7, 0),
        piece("table", 1.3, y, -1.5, 0),
        piece("chair", 1.3, y, -0.75, 180),
        piece("cabinet", 2.25, y, 0.9, -90),
        piece("sandbags", -2.2, 0, 3.2, 0),
        piece("crate_wood", 2.0, 0, 3.3, 90),
        piece("crate_green", 2.0, 0.83, 3.3, 10),
        piece("crate_green", 3.0, 0, 3.6, -20),
        piece("barrel_blue", 3.9, 0, -3.7, 0),
        piece("barrel_blue", 3.9, 0, -2.9, 40),
        piece("planks", 0, 0, -3.3, 90),
        piece("pallet", 3.8, 0, 2.6, 15),
    ]
    return parts


def bandit_l1():
    y = FLOOR_TOP
    parts = foundation()
    parts += shell(("plank4", "plank2"), "door_plain", "rust3")
    parts += fence(("rust3", "rust3"), "gate_rust", 1.49)
    parts += hedgehogs(1.49)
    parts += [
        piece("bed", 1.9, y, -0.7, 0),
        piece("stove", -1.7, y, -1.6, 0),
        piece("table", -1.2, y, 0.6, 90),
        piece("chair", -0.5, y, 0.6, -90),
        piece("sandbags", 2.2, 0, 3.2, 0),
        piece("crate_wood", -2.1, 0, 3.4, 20),
        piece("barrel_rust", -3.9, 0, -3.7, 0),
        piece("barrel_rust", -3.1, 0, -3.8, 60),
        piece("planks", 0.5, 0, -3.3, 90),
        piece("pallet", -3.8, 0, 2.6, -20),
        piece("pallet", -3.8, 0.15, 2.6, 10),
    ]
    return parts


HOUSES = [
    {"name": "ASH_House_HeroL1", "type": "HeroL1", "parts": hero_l1},
    {"name": "ASH_House_BanditL1", "type": "BanditL1", "parts": bandit_l1},
]


def stage_name(house, stage, stages):
    if stage == stages:
        return house["name"]
    return f"{house['name']}_S{stage}"


def guid_for(name):
    meta = OUT / f"{name}.et.meta"
    if meta.exists():
        text = meta.read_text()
        return text.split('"{', 1)[1].split("}", 1)[0]
    return hex_id(name, "guid")


def ref(name):
    return f"{{{guid_for(name)}}}{FOLDER}/{name}.et"


def child(owner, index, part):
    cls, prefab = P[part["kind"]]
    prefab = resolve(prefab)
    lines = [
        f'  {cls} : "{prefab}" {{',
        f'   ID "{hex_id(owner, "child", index)}"',
        "   components {",
    ]
    if part["kind"] == "slab":
        lines += [
            '    MeshObject "{5872F0EB7FA40561}" {',
            "     ClutterOccluder 1",
            "    }",
        ]
    if part["kind"] in WALLS:
        lines += [
            f'    ClimbingDataComponent "{{{hex_id(owner, "climb", index)}}}" {{',
            "     CanClimbOver 0",
            "    }",
        ]
    if cls != "StaticModelEntity":
        lines += [
            f'    Hierarchy "{{{hex_id(owner, "hierarchy", index)}}}" {{',
            "     Enabled 1",
            "    }",
        ]
    lines += [
        "   }",
        f'   coords {part["x"]:g} {part["y"]:g} {part["z"]:g}',
        "   placement none",
    ]
    if part["pitch"]:
        lines.append(f'   angleX {part["pitch"]:g}')
    if part["yaw"]:
        lines.append(f'   angleY {part["yaw"]:g}')
    if cls == "SCR_DestructibleEntity":
        lines += ["   MaxHealth 1000000", "   DamageThreshold 1000000"]
    lines.append("  }")
    return lines


ACTIONS = [
    ("ASH_EnterCodeAction", "Enter code"),
    ("ASH_ToggleLockAction", "Lock"),
    ("ASH_ShowCodeAction", "Show code"),
    ("ASH_ChangeCodeAction", "Change code"),
    ("ASH_BuildStageAction", "Build next stage"),
]

CONTEXTS = [
    ("ash_gate", (0, 1.3, FENCE_Z + 0.5), 2.5),
    ("ash_house", (0, 1.3, HOUSE_Z + 0.5), 2.5),
]


def root(owner, house, stage, stages, fenced):
    next_stage = ref(stage_name(house, stage + 1, stages)) if stage < stages else ""
    lines = [
        "GenericEntity {",
        f' ID "{hex_id(owner, "root")}"',
        " components {",
        f'  MeshObject "{{{hex_id(owner, "mesh")}}}" {{',
        f'   Object "{SLAB_XOB}"',
        "   ClutterOccluder 1",
        "  }",
        f'  RigidBody "{{{hex_id(owner, "body")}}}" {{',
        '   ResponseIndex "Normal"',
        "   ModelGeometry 1",
        "   Static 1",
        "  }",
        f'  RplComponent "{{{hex_id(owner, "rpl")}}}" {{',
        "   Enabled 1",
        "  }",
        f'  Hierarchy "{{{hex_id(owner, "root_hierarchy")}}}" {{',
        "  }",
        f'  ASH_HouseLockComponent "{{{hex_id(owner, "lock")}}}" {{',
        f'   m_sHouseType "{house["type"]}"',
        f"   m_iStage {stage}",
        f"   m_iStageCount {stages}",
    ]
    if next_stage:
        lines.append(f'   m_sNextStage "{next_stage}"')
    if fenced:
        lines.append(f"   m_vYardHalfSize {FENCE_X + 0.8:g} 0 {FENCE_Z + 0.8:g}")
    lines += [
        "  }",
        f'  ActionsManagerComponent "{{{hex_id(owner, "actions")}}}" {{',
        "   ActionContexts {",
    ]
    for name, (x, y, z), radius in CONTEXTS:
        lines += [
            f'    UserActionContext "{{{hex_id(owner, "context", name)}}}" {{',
            f'     ContextName "{name}"',
            f'     Position PointInfo "{{{hex_id(owner, "point", name)}}}" {{',
            f"      Offset {x:g} {y:g} {z:g}",
            "     }",
            f"     Radius {radius:g}",
            "    }",
        ]
    lines += ["   }", "   additionalActions {"]
    for cls, label in ACTIONS:
        lines += [f'    {cls} "{{{hex_id(owner, cls)}}}" {{', "     ParentContextList {"]
        lines += [f'      "{name}"' for name, _, _ in CONTEXTS]
        lines += [
            "     }",
            f'     UIInfo UIInfo "{{{hex_id(owner, cls, "ui")}}}" {{',
            f'      Name "{label}"',
            "     }",
            "     VisibilityRange 4",
            "    }",
        ]
    lines += ["   }", "  }", " }", " Flags 0x80403 0"]
    return lines


def meta(guid, path):
    configs = ["PC", "XBOX_ONE : PC", "XBOX_SERIES : PC", "PS4 : PC", "PS5 : PC", "HEADLESS : PC"]
    lines = ["MetaFileClass {", f' Name "{{{guid}}}{path}"', " Configurations {"]
    for c in configs:
        lines += [f"  EntityTemplateResourceClass {c} {{", "  }"]
    lines += [" }", "}"]
    return "\n".join(lines) + "\n"


def build(house, stage, stages, parts):
    owner = stage_name(house, stage, stages)
    fenced = any(p["kind"].startswith("gate") and p["stage"] <= stage for p in parts)
    lines = root(owner, house, stage, stages, fenced)
    lines.append(" {")
    for index, part in enumerate(parts):
        if part["stage"] <= stage:
            lines += child(owner, index, part)
    lines += [" }", "}"]
    return "\n".join(lines) + "\n"


def export_layout(house, parts, folder):
    (folder / "parts.txt").write_text("\n".join(f"{k}|{resolve(v[1])}" for k, v in P.items()) + "\n", newline="\n")
    lines = []
    for part in parts:
        lines.append(f'{part["kind"]} {part["x"]:g} {part["y"]:g} {part["z"]:g} {part["yaw"]:g} {part["pitch"]:g} 0')
    (folder / f'{house["type"].lower()}.txt').write_text("\n".join(lines) + "\n", newline="\n")


def resolve(prefab):
    if prefab.startswith("@"):
        name = prefab[1:]
        return f"{{{guid_for_part(name)}}}{FOLDER}/Parts/{name}.et"
    return prefab


def guid_for_part(name):
    meta = OUT / "Parts" / f"{name}.et.meta"
    if meta.exists():
        return meta.read_text().split('"{', 1)[1].split("}", 1)[0]
    return hex_id(name, "guid")


def write_parts():
    folder = OUT / "Parts"
    folder.mkdir(exist_ok=True)
    for name, (cls, base, extra) in PART_PREFABS.items():
        lines = [f'{cls} : "{base}" {{', f' ID "{hex_id(name, "root")}"'] + extra + [" placement none", "}"]
        (folder / f"{name}.et").write_text("\n".join(lines) + "\n", newline="\n")
        meta_path = folder / f"{name}.et.meta"
        if not meta_path.exists():
            meta_path.write_text(meta(guid_for_part(name), f"{FOLDER}/Parts/{name}.et"), newline="\n")


def main():
    import sys
    if len(sys.argv) > 1:
        folder = Path(sys.argv[1])
        folder.mkdir(parents=True, exist_ok=True)
        for house in HOUSES:
            export_layout(house, house["parts"](), folder)
        return

    write_parts()
    for house in HOUSES:
        parts = house["parts"]()
        stages = max(p["stage"] for p in parts)
        for stage in range(1, stages + 1):
            name = stage_name(house, stage, stages)
            meta_path = OUT / f"{name}.et.meta"
            if not meta_path.exists():
                meta_path.write_text(meta(hex_id(name, "guid"), f"{FOLDER}/{name}.et"), newline="\n")
            (OUT / f"{name}.et").write_text(build(house, stage, stages, parts), newline="\n")
            print(ref(name), sum(1 for p in parts if p["stage"] <= stage), "pieces")


if __name__ == "__main__":
    main()
