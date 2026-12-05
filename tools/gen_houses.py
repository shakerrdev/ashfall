import hashlib
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "Prefabs" / "Structures" / "Ashfall"

FENCE = ("SCR_DestructibleEntity", "{403A3EB785E80867}Prefabs/Structures/Walls/Wooden/WoodenFence_02/WoodenFence_02_4m.et")
HEDGEHOG = ("StaticModelEntity", "{AE28D47CF26E91EA}Prefabs/Props/Military/Fortification/CzechHedgehog_01_rusty.et")
BARREL = ("GenericEntity", "{7D52C517720EF2F5}Prefabs/Props/Industrial/BarrelMetal_01_blue.et")
CRATE_PLAIN = ("GenericEntity", "{B3283803059E2750}Prefabs/Props/Crates/CrateWooden_01_plain.et")
CRATE_GREEN = ("GenericEntity", "{AA3D2C0BB0D2B56B}Prefabs/Props/Crates/Crate_01_green.et")
PLANKS = ("GenericEntity", "{67B5336A6D63CCA4}Prefabs/Props/Construction/PlankPile/PlankPile_01_Medium.et")

HOUSES = [
    {
        "file": "ASH_House_HeroL1",
        "base": "{1439DAF1055016CD}Prefabs/Structures/Military/Houses/ShedMilitary_01/ShedMilitary_E_01.et",
        "yard": 6,
        "ring": 8,
        "props": [
            (BARREL, 4.4, -4.4, 0),
            (BARREL, 4.4, -3.3, 35),
            (CRATE_GREEN, -4.3, -4.2, 10),
            (CRATE_GREEN, -4.3, -3.0, -5),
        ],
    },
    {
        "file": "ASH_House_BanditL1",
        "base": "{F08D8E78433D713A}Prefabs/Structures/Houses/Shed/Shed_01/Shed_01.et",
        "yard": 6,
        "ring": 8,
        "props": [
            (BARREL, 4.4, -4.4, 0),
            (BARREL, -4.4, 4.2, 70),
            (CRATE_PLAIN, -4.2, -4.3, 15),
            (PLANKS, 3.8, 3.6, 90),
        ],
    },
]


def hex_id(*parts):
    return hashlib.sha1("/".join(str(p) for p in parts).encode()).hexdigest()[:16].upper()


def fence_ring(yard):
    pieces = []
    starts = [-yard + 4 * i for i in range(int(2 * yard / 4))]
    for x in starts:
        pieces.append((x, -yard, 0))
        if not (x < 2 and x + 4 > -2):
            pieces.append((x, yard, 0))
    for z in starts:
        pieces.append((-yard, z + 4, 90))
        pieces.append((yard, z + 4, 90))
    return pieces


def hedgehog_ring(ring):
    spots = []
    steps = [-ring + 4 * i for i in range(int(2 * ring / 4) + 1)]
    for x in steps:
        spots.append((x, -ring))
        if abs(x) > 3:
            spots.append((x, ring))
    for z in steps[1:-1]:
        spots.append((-ring, z))
        spots.append((ring, z))
    return spots


def child(name, index, kind, x, z, yaw):
    cls, prefab = kind
    lines = [
        f'  {cls} : "{prefab}" {{',
        f'   ID "{hex_id(name, "child", index)}"',
        "   components {",
        f'    Hierarchy "{{{hex_id(name, "hierarchy", index)}}}" {{',
        "     Enabled 1",
        "    }",
        "   }",
        f"   coords {x:g} 0 {z:g}",
    ]
    if yaw:
        lines.append(f"   angleY {yaw:g}")
    lines.append("  }")
    return lines


def lock_block(name):
    actions = [
        ("ASH_EnterCodeAction", "Enter door code"),
        ("ASH_ToggleLockAction", "Lock doors"),
        ("ASH_ShowCodeAction", "Show door code"),
        ("ASH_ChangeCodeAction", "Change door code"),
    ]
    lines = [
        " components {",
        f'  ASH_HouseLockComponent "{{{hex_id(name, "lock")}}}" {{',
        "  }",
        f'  ActionsManagerComponent "{{{hex_id(name, "actions")}}}" {{',
        "   ActionContexts {",
        f'    UserActionContext "{{{hex_id(name, "context")}}}" {{',
        '     ContextName "ash_house"',
        f'     Position PointInfo "{{{hex_id(name, "point")}}}" {{',
        "      Offset 0 1.5 0",
        "     }",
        "     Radius 6",
        "    }",
        "   }",
        "   additionalActions {",
    ]
    for cls, label in actions:
        lines += [
            f'    {cls} "{{{hex_id(name, cls)}}}" {{',
            "     ParentContextList {",
            '      "ash_house"',
            "     }",
            f'     UIInfo UIInfo "{{{hex_id(name, cls, "ui")}}}" {{',
            f'      Name "{label}"',
            "     }",
            "     VisibilityRange 10",
            "    }",
        ]
    lines += ["   }", "  }", " }"]
    return lines


def meta(guid, path):
    configs = ["PC", "XBOX_ONE : PC", "XBOX_SERIES : PC", "PS4 : PC", "PS5 : PC", "HEADLESS : PC"]
    lines = ["MetaFileClass {", f' Name "{{{guid}}}{path}"', " Configurations {"]
    for c in configs:
        lines += [f"  EntityTemplateResourceClass {c} {{", "  }"]
    lines += [" }", "}"]
    return "\n".join(lines) + "\n"


def build(house):
    name = house["file"]
    lines = [f'SCR_DestructibleBuildingEntity : "{house["base"]}" {{', f' ID "{hex_id(name, "root")}"']
    lines += lock_block(name)
    lines.append(" {")
    index = 0
    for x, z, yaw in fence_ring(house["yard"]):
        lines += child(name, index, FENCE, x, z, yaw)
        index += 1
    for x, z in hedgehog_ring(house["ring"]):
        yaw = (index * 37) % 90
        lines += child(name, index, HEDGEHOG, x, z, yaw)
        index += 1
    for kind, x, z, yaw in house["props"]:
        lines += child(name, index, kind, x, z, yaw)
        index += 1
    lines += [" }", "}"]
    return "\n".join(lines) + "\n"


def main():
    for house in HOUSES:
        name = house["file"]
        path = f"Prefabs/Structures/Ashfall/{name}.et"
        guid = hex_id(name, "guid")
        (OUT / f"{name}.et").write_text(build(house), newline="\n")
        meta_path = OUT / f"{name}.et.meta"
        if not meta_path.exists():
            meta_path.write_text(meta(guid, path), newline="\n")
        existing = meta_path.read_text()
        print(existing.split('"')[1])


if __name__ == "__main__":
    main()
