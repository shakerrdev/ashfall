import hashlib
import json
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
    "roof_green": ("GenericEntity", "@ASH_P_RoofGreen"),
    "roof_rust": ("GenericEntity", "@ASH_P_RoofRust"),
    "blocker": ("ASH_InvisibleWall", ""),
    "model_herol1": ("GenericEntity", "@ASH_P_HeroL1"),
    "model_banditl1": ("GenericEntity", "@ASH_P_BanditL1"),
    "model_hedgehog": ("GenericEntity", "@ASH_P_Hedgehog"),
    "door_herol1": ("GenericEntity", "@ASH_P_HeroL1_Door"),
    "door_banditl1": ("GenericEntity", "@ASH_P_BanditL1_Door"),
    "gate_herol1": ("GenericEntity", "@ASH_P_HeroL1_Gate"),
    "gate_banditl1": ("GenericEntity", "@ASH_P_BanditL1_Gate"),
}
for _p in ("HeroL2", "BanditL2", "HeroL3", "BanditL3"):
    P[f"model_{_p.lower()}"] = ("GenericEntity", f"@ASH_P_{_p}")
    P[f"door_{_p.lower()}"] = ("GenericEntity", f"@ASH_P_{_p}_Door")
    P[f"gate_{_p.lower()}"] = ("GenericEntity", f"@ASH_P_{_p}_Gate")

MODELS = "Assets/Structures/Ashfall/Houses"
INHERITED_HIERARCHY = {f"{kind}_{p}" for kind in ("door", "gate") for p in ("herol1", "banditl1", "herol2", "banditl2", "herol3", "banditl3")}
DIMENSIONS = json.loads((ROOT / "tools" / "blender" / "house_dimensions.json").read_text())

LENGTHS = {"tin_green": 3.06, "fence1_2": 2.06, "fence3_2": 2.01, "green2": 2.04, "green4": 4.07, "plank2": 2.06, "plank4": 4.06, "tin3": 3.06, "rust3": 3.06}
GATES = {"gate_rust", "gate_plank5", "gate_rust_big", "gate_green4", "fence1_gate", "fence3_gate", "gate_herol1", "gate_banditl1", "gate_herol2", "gate_banditl2", "gate_herol3", "gate_banditl3"}
WALLS = {"tin_green", "fence1_2", "fence3_2", "fence1_gate", "fence3_gate", "green2", "green4", "plank2", "plank4", "tin3", "rust3", "gate_rust", "gate_plank5", "gate_rust_big", "gate_green4", "door_weathered", "door_plain"}

FLOOR_TOP = 0.24
FENCE_X = 4.5
FENCE_Z = 4.5
GATE_WIDTH = 1.49
HOUSE_X = 2.6
HOUSE_Z = 2.035
BOX_X = 2.56
BOX_Z = 1.53
BOX_TOP = FLOOR_TOP + 2.48
TIN_Y = (0.1, BOX_TOP - 2.02)


def material_swap(source, target):
    return [
        ' components {',
        '  MeshObject "{5872F0EB7FA40561}" {',
        '   Materials {',
        f'    MaterialAssignClass "{{{hex_id(source, target)}}}" {{',
        f'     SourceMaterial "{source}"',
        f'     AssignedMaterial "{target}"',
        '    }',
        '   }',
        '  }',
        ' }',
    ]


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
    "ASH_P_RoofGreen": (
        "GenericEntity",
        "{C1B7AB00FF7C1424}Prefabs/Props/Industrial/ConcretePanel_01_A.et",
        "@ConcretePanel_01|{20587DE3A21024DD}Assets/Props/Construction/ContainerMetal_01/data/MetalContainer_01_Green.emat",
    ),
    "ASH_P_RoofRust": (
        "GenericEntity",
        "{C1B7AB00FF7C1424}Prefabs/Props/Industrial/ConcretePanel_01_A.et",
        "@ConcretePanel_01|{441B9CBC8CA7AAD9}Assets/Structures/Walls/Metal/TinWall_01_rusty/Data/Tinwall_01_rusty.emat",
    ),
}


def xob(name):
    meta = ROOT / MODELS / f"{name}.xob.meta"
    guid = meta.read_text().split('"{', 1)[1].split("}", 1)[0]
    return f"{{{guid}}}{MODELS}/{name}.xob"


def static_model(name, occluder=False):
    return (
        "GenericEntity",
        None,
        [
            " components {",
            f'  MeshObject "{{{hex_id(name, "mesh")}}}" {{',
            f'   Object "{xob(name)}"',
        ]
        + (["   ClutterOccluder 1"] if occluder else [])
        + [
            "  }",
            f'  RigidBody "{{{hex_id(name, "body")}}}" {{',
            '   ResponseIndex "Normal"',
            "   ModelGeometry 1",
            "   Static 1",
            "  }",
            " }",
        ],
    )


SOUND_POINTS = {
    "metal": ("{558CC8BEFB887198}", "{558CC8BEFBB47DED}", "{558CC8BEFA53F2D2}", "{558CC8BEFA77BF8F}"),
    "wood": ("{565EC4872D55E276}", "{565EC4872D55E27C}", "{565EC4872D55E261}", "{565EC4872D55E266}"),
}


def door_part(name, base, width, height):
    x = width / 2
    ids = SOUND_POINTS["metal" if base == METAL_DOOR else "wood"]
    return (
        "GenericEntity",
        base,
        [
            " components {",
            '  DoorComponent "{221C667A9F7D4B69}" {',
            "   SoundPoints {",
        ]
        + [
            line
            for sound_id, event in zip(ids, (None, "SOUND_OPEN_FINISH", "SOUND_CLOSE_START", "SOUND_CLOSE_FINISH"))
            for line in [f'    SoundPointEventInfo "{sound_id}" {{', f"     Offset {x * 1.6:g} {height * 0.55:g} 0"] + ([f"     Event {event}"] if event else []) + ["    }"]
        ]
        + [
            "   }",
            "  }",
            '  MeshObject "{309366462BDAFB24}" {',
            f'   Object "{xob(name)}"',
            "  }",
            '  ActionsManagerComponent "{F32B667C3C823800}" {',
            "   ActionContexts {",
            '    UserActionContext "{50888D37F529F720}" {',
            '     Position PointInfo "{50888D37F0EB77E0}" {',
            f"      Offset {width * 0.8:g} {min(1.1, height * 0.6):g} 0",
            "     }",
            "    }",
            "   }",
            "  }",
            " }",
        ],
    )


METAL_DOOR = "{72A74605EEEF1A8D}Prefabs/Structures/BuildingParts/Doors/Door_Metal_01_RIGHT_EXT_COV_B.et"
WOODEN_DOOR = "{F11BBC07A36F3C43}Prefabs/Structures/BuildingParts/Doors/Door_Shed_02_EXT_COV_base.et"


def model_part_prefabs():
    parts = {"ASH_P_Hedgehog": static_model("ASH_Hedgehog")}
    for d in DIMENSIONS.values():
        p = d["prefab"]
        parts[f"ASH_P_{p}"] = static_model(f"ASH_House_{p}", True)
        parts[f"ASH_P_{p}_Door"] = door_part(f"ASH_House_{p}_Door", WOODEN_DOOR if d["style"] in ("bandit", "aframe") else METAL_DOOR, d["door_w"], d["door_h"])
        parts[f"ASH_P_{p}_Gate"] = door_part(f"ASH_House_{p}_Gate", WOODEN_DOOR, d["gate"][1] - d["gate"][0], 1.3)
    return parts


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


def tin_box(wall, door, door_width, roof):
    parts = []
    gap = door_width
    for row, y in enumerate(TIN_Y):
        inset = 0.06 * row
        parts.append(piece(wall, -BOX_X, y, BOX_Z - inset, 0, 0, 2))
        parts.append(piece(wall, BOX_X, y, -BOX_Z + inset, 180, 0, 2))
        parts.append(piece(wall, -BOX_X + 3.06, y, -BOX_Z + inset + 0.03, 180, 0, 2))
        parts.append(piece(wall, -BOX_X + inset, y, -BOX_Z, -90, 0, 2))
        parts.append(piece(wall, BOX_X - inset, y, BOX_Z, 90, 0, 2))
    filler = 2 * BOX_X - 3.06 - gap
    if filler > 0.05:
        for row, y in enumerate(TIN_Y):
            parts.append(piece(wall, BOX_X - gap - 3.06, y, BOX_Z - 0.03 - 0.06 * row, 0, 0, 2))
    parts.append(piece(door, BOX_X - door_width / 2, FLOOR_TOP, BOX_Z, 0, 0, 2))
    for sx in (-1.93, 0, 1.93):
        parts.append(piece(roof, sx, BOX_TOP + 0.11, 0, 90, 0, 2))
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


def blockers(gate_width):
    out = []
    half = gate_width / 2
    run = FENCE_X - half
    for sign in (-1, 1):
        out.append(dict(piece("blocker", sign * (half + run / 2), 1.6, FENCE_Z, 0, 0, 2), size=(run, 3.2, 0.5)))
    out.append(dict(piece("blocker", 0, 1.6, -FENCE_Z, 0, 0, 2), size=(2 * FENCE_X + 0.5, 3.2, 0.5)))
    for sign in (-1, 1):
        out.append(dict(piece("blocker", sign * FENCE_X, 1.6, 0, 90, 0, 2), size=(2 * FENCE_Z + 0.5, 3.2, 0.5)))
    return out


def hedgehogs(gate_width):
    out = []
    ring = FENCE_X + 1.1
    steps = [-ring + i * ring / 2.5 for i in range(6)]
    index = 0
    for t in steps:
        out.append(piece("hedgehog", round(t, 2), 0, -ring, (index * 37) % 90, 0, 2))
        index += 1
        if abs(t) > gate_width / 2 + 1.2:
            out.append(piece("hedgehog", round(t, 2), 0, ring, (index * 37) % 90, 0, 2))
            index += 1
    for t in steps[1:-1]:
        out.append(piece("hedgehog", -ring, 0, round(t, 2), (index * 37) % 90, 0, 2))
        index += 1
        out.append(piece("hedgehog", ring, 0, round(t, 2), (index * 37) % 90, 0, 2))
        index += 1
    return out


def hero_l1():
    y = FLOOR_TOP
    parts = foundation()
    parts += tin_box("tin_green", "door_metal_a", 2.06, "roof_green")
    parts += fence(("fence3_2", "fence3_2"), "fence3_gate", 1.45)
    parts += blockers(1.45)
    parts += hedgehogs(1.45)
    parts += [
        piece("bed", -1.9, y, -0.75, 0),
        piece("bed", -0.6, y, -0.75, 0),
        piece("cabinet", 2.15, y, -0.9, -90),
        piece("sandbags", -1.6, 0, 2.5, 0),
        piece("crate_wood", -3.4, 0, 2.6, 90),
        piece("crate_green", -3.4, 0.83, 2.6, 10),
        piece("barrel_blue", 3.7, 0, -3.6, 0),
        piece("barrel_blue", 3.7, 0, -2.9, 40),
        piece("pallet", -3.6, 0, -3.4, 15),
    ]
    return parts


def bandit_l1():
    y = FLOOR_TOP
    parts = foundation()
    parts += tin_box("rust3", "door_metal", 1.49, "roof_rust")
    parts += fence(("fence1_2", "fence1_2"), "fence1_gate", 1.45)
    parts += blockers(1.45)
    parts += hedgehogs(1.45)
    parts += [
        piece("bed", -1.9, y, -0.75, 0),
        piece("stove", 1.9, y, -1.1, 180),
        piece("table", 0.2, y, -0.6, 90),
        piece("chair", 0.9, y, -0.6, -90),
        piece("sandbags", -1.6, 0, 2.5, 0),
        piece("crate_wood", -3.4, 0, 2.6, 20),
        piece("barrel_rust", 3.7, 0, -3.6, 0),
        piece("barrel_rust", 3.0, 0, -3.7, 60),
        piece("pallet", -3.6, 0, -3.4, -20),
        piece("pallet", -3.6, 0.15, -3.4, 10),
    ]
    return parts


def model_parts(d):
    p = d["prefab"].lower()
    x0, x1, y0, y1 = d["yard"]
    gx0, gx1 = d["gate"]
    half_w = d["width"] / 2
    u1 = d["door_u"] + d["door_w"]
    hinge_x = half_w - u1 + 0.01
    parts = [
        piece(f"model_{p}", 0, 0, 0, 0, 0, 2),
        piece(f"door_{p}", round(hinge_x, 3), d["floor"] + 0.01, round(d["depth"] / 2 - d["wall_thick"] / 2, 3), 0, 0, 2),
        piece(f"gate_{p}", round(gx0 + 0.02, 3), 0, round(y1 + 0.04, 3), 0, 0, 2),
    ]
    for x, y, yaw in d["hedgehogs"]:
        parts.append(piece("model_hedgehog", x, 0, y, yaw, 0, 2))
    roof = d["floor"] + d["wall_h"] + 0.06 + d.get("roof_slope", 0.0) * 0.5
    for x, y, yaw in d.get("roof_hedgehogs", []):
        parts.append(piece("model_hedgehog", x, round(roof, 3), y, yaw, 0, 2))
    gap = (gx0, gx1)
    for a, b in ((x0, gap[0]), (gap[1], x1)):
        parts.append(dict(piece("blocker", round((a + b) / 2, 3), 1.6, y1, 0, 0, 2), size=(round(b - a, 3), 3.2, 0.5)))
    parts.append(dict(piece("blocker", round((x0 + x1) / 2, 3), 1.6, y0, 0, 0, 2), size=(round(x1 - x0 + 0.5, 3), 3.2, 0.5)))
    for x in (x0, x1):
        parts.append(dict(piece("blocker", x, 1.6, round((y0 + y1) / 2, 3), 90, 0, 2), size=(round(y1 - y0 + 0.5, 3), 3.2, 0.5)))
    return parts


def model_house(key, kind):
    d = DIMENSIONS[key]
    x0, x1, y0, y1 = d["yard"]
    door_mid = d["width"] / 2 - d["door_u"] - d["door_w"] / 2
    return {
        "name": f"ASH_House_{d['prefab']}",
        "type": kind,
        "parts": lambda d=d: model_parts(d),
        "root_xob": xob(f"ASH_House_{d['prefab']}_Foundation" if d.get("own_foundation") else "ASH_House_Foundation"),
        "yard_half": (max(-x0, x1) + 0.8, max(-y0, y1) + 0.8),
        "contexts": [
            ("ash_gate", (round((d["gate"][0] + d["gate"][1]) / 2, 3), 1.3, y1 + 0.5), 2.5),
            ("ash_house", (round(door_mid, 3), 1.3, d["depth"] / 2 + 0.5), 2.5),
        ],
    }


HOUSES = [
    model_house("hero_l1", "HeroL1"),
    model_house("bandit_l1", "BanditL1"),
    model_house("hero_l2", "HeroL2"),
    model_house("bandit_l2", "BanditL2"),
    model_house("hero_l3", "HeroL3"),
    model_house("bandit_l3", "BanditL3"),
    {"name": "ASH_House_HeroL1Kit", "type": "HeroL1", "parts": hero_l1},
    {"name": "ASH_House_BanditL1Kit", "type": "BanditL1", "parts": bandit_l1},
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


def blocker(owner, index, part):
    return [
        "  ASH_InvisibleWall {",
        f'   ID "{hex_id(owner, "child", index)}"',
        f'   coords {part["x"]:g} {part["y"]:g} {part["z"]:g}',
        "   placement none",
        f'   angleY {part["yaw"]:g}',
        f'   m_vSize {part["size"][0]:g} {part["size"][1]:g} {part["size"][2]:g}',
        "  }",
    ]


def child(owner, index, part):
    if part["kind"] == "blocker":
        return blocker(owner, index, part)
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
    if part["kind"] in INHERITED_HIERARCHY:
        lines += [
            '    Hierarchy "{7642683606C70747}" {',
            "     Enabled 1",
            "    }",
        ]
    elif cls != "StaticModelEntity":
        lines += [
            f'    Hierarchy "{{{hex_id(owner, "hierarchy", index)}}}" {{',
            "     Enabled 1",
            "    }",
        ]
    lines += [
        "   }",
        f'   coords {part["x"]:g} {part["y"]:g} {part["z"]:g}',
    ]
    if cls != "GenericEntity":
        lines.append("   placement none")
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
    ("ASH_SleepAction", "Sleep"),
]

CONTEXTS = [
    ("ash_gate", (0, 1.3, FENCE_Z + 0.5), 2.5),
    ("ash_house", (0, 1.3, HOUSE_Z + 0.5), 2.5),
]


STORAGE_LIMITS = {1: (500, 15, 5), 2: (500, 30, 10), 3: (500, 55, 15), 4: (580, 70, 16)}


def storage_lines(owner, level):
    cargo, weapons, packs = STORAGE_LIMITS[level]
    return [
        f'  Persistence "{{{hex_id(owner, "persistence")}}}" {{',
        '  }',
        f'  ASH_HouseStorageComponent "{{{hex_id(owner, "storage")}}}" {{',
        f'   Attributes SCR_ItemAttributeCollection "{{{hex_id(owner, "storage_attrs")}}}" {{',
        f'    ItemDisplayName SCR_InventoryUIInfo "{{{hex_id(owner, "storage_label")}}}" {{',
        f'     Name "Level {level} house storage"',
        '     Description "Unlock the house to move items."',
        '    }',
        '   }',
        '   Priority 1000',
        '   UseCapacityCoefficient 0',
        '   MaxCumulativeVolume 100000000',
        '   m_fMaxWeight 100000',
        f'   m_iCargoLimit {cargo}',
        f'   m_iWeaponLimit {weapons}',
        f'   m_iPackLimit {packs}',
        '  }',
    ]


def root(owner, house, stage, stages, fenced):
    next_stage = ref(stage_name(house, stage + 1, stages)) if stage < stages else ""
    if house.get("recipe"):
        next_stage = house["next_stage"]
    lines = [
        "GenericEntity {",
        f' ID "{hex_id(owner, "root")}"',
        " components {",
        f'  MeshObject "{{{hex_id(owner, "mesh")}}}" {{',
        f'   Object "{house.get("root_xob") or SLAB_XOB}"',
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
    if house.get("recipe"):
        lines.append(f'   m_sRecipe "{house["recipe"]}"')
    if fenced:
        hx, hz = house.get("yard_half", (FENCE_X + 0.8, FENCE_Z + 0.8))
        lines.append(f"   m_vYardHalfSize {hx:g} 0 {hz:g}")
    lines.append("  }")
    if stage == stages:
        lines += storage_lines(owner, int(house["type"][-1]))
    lines += [
        f'  ActionsManagerComponent "{{{hex_id(owner, "actions")}}}" {{',
        "   ActionContexts {",
    ]
    contexts = house.get("contexts", CONTEXTS)
    for name, (x, y, z), radius in contexts:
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
    actions = ACTIONS
    if house.get("recipe"):
        actions = ACTIONS + [("ASH_DeliverMaterialsAction", "Deliver building supplies")]
    elif stage == stages and house["type"] in ("HeroL2", "BanditL2"):
        actions = ACTIONS + [("ASH_CraftBlocksAction", "Make five cinder blocks")]
    if stage == stages:
        actions = actions + [("ASH_OpenHouseStorageAction", "Open house storage")]
    for cls, label in actions:
        lines += [f'    {cls} "{{{hex_id(owner, cls)}}}" {{', "     ParentContextList {"]
        names = [name for name, _, _ in contexts]
        if cls == "ASH_OpenHouseStorageAction":
            names = ["ash_house"]
        lines += [f'      "{name}"' for name in names]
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
    fenced = any(p["kind"] in GATES and p["stage"] <= stage for p in parts)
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
        if part["kind"] == "blocker":
            continue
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
    for name, (cls, base, extra) in {**PART_PREFABS, **model_part_prefabs()}.items():
        if isinstance(extra, str):
            extra = material_swap(*extra[1:].split("|"))
        head = f'{cls} : "{base}" {{' if base else f"{cls} {{"
        tail = [] if cls == "GenericEntity" else [" placement none"]
        lines = [head, f' ID "{hex_id(name, "root")}"'] + extra + tail + ["}"]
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
