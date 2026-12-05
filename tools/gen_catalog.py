import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / "Scripts/Game/Ashfall/Admin/ASH_ItemCatalog.c"

VANILLA_GROUPS = [
    ("Rifles", r"Prefabs/Weapons/Rifles/"),
    ("Machine guns", r"Prefabs/Weapons/MachineGuns/"),
    ("Handguns", r"Prefabs/Weapons/Handguns/"),
    ("Launchers", r"Prefabs/Weapons/Launchers/"),
    ("Grenades", r"Prefabs/Weapons/Grenades/"),
    ("Explosives", r"Prefabs/Weapons/Explosives/"),
    ("Magazines", r"Prefabs/Weapons/Magazines/"),
    ("Attachments", r"Prefabs/Weapons/Attachments/"),
    ("Medicine", r"Prefabs/Items/Medicine/"),
    ("Food", r"Prefabs/Items/Food/"),
    ("Ammo", r"Prefabs/Items/Equipment/ARY_AmmoBox"),
    ("Equipment", r"Prefabs/Items/Equipment/(?!Tents|Mortars|Tripods|Test|BallisticTable)"),
    ("Misc", r"Prefabs/Items/Misc/"),
    ("Tools", r"Prefabs/Items/(Fuel|Equipment/Kits/RepairKit)"),
    ("Backpacks", r"Prefabs/Characters/Backpacks/"),
    ("Vests", r"Prefabs/Characters/Vests/"),
    ("Headgear", r"Prefabs/Characters/HeadGear/"),
    ("Uniforms", r"Prefabs/Characters/Uniforms/"),
    ("Footwear", r"Prefabs/Characters/Footwear/"),
]

EXCLUDE = re.compile(
    r"base|/parts/|_core|dummy|preview|/core/|proxy|_test|ammobox|_empty|destroyed|cleaning|_fake|_static|_ai\b|tutorial|_dbg|debug",
    re.IGNORECASE,
)


def pretty(path):
    name = Path(path).stem
    name = name.replace("_", " ")
    return re.sub(r"\s+", " ", name).strip()


def ashfall_items():
    entries = []
    for meta in sorted((ROOT / "Prefabs/Items").rglob("ASH_*.et.meta")):
        match = re.search(r'Name "(\{[0-9A-F]{16}\}[^"]+)"', meta.read_text())
        if match:
            resource = match.group(1)
            name = Path(resource).stem.replace("ASH_", "")
            entries.append(("Ashfall", re.sub(r"(?<=[a-z])(?=[A-Z])", " ", name), resource))
    return entries


def vanilla_items(index_path):
    entries = []
    seen = set()
    lines = Path(index_path).read_text().splitlines()
    for label, pattern in VANILLA_GROUPS:
        regex = re.compile(r"^\{[0-9A-F]{16}\}" + pattern)
        for line in sorted(lines, key=lambda l: l.split("}", 1)[-1].lower()):
            if not line.endswith(".et") or not regex.match(line) or EXCLUDE.search(line):
                continue
            if line in seen:
                continue
            seen.add(line)
            entries.append((label, pretty(line), line))
    return entries


def mod_items():
    entries = []
    index = ROOT / "tools/mods-index.txt"
    lines = [line.strip() for line in index.read_text().splitlines() if line.strip()]
    seen = set()
    for label, pattern in VANILLA_GROUPS:
        regex = re.compile(r"^\{[0-9A-F]{16}\}" + pattern)
        for line in lines:
            if regex.match(line) and line not in seen:
                seen.add(line)
                entries.append((label, pretty(line).replace("ARY ", "") + " (mod)", line))
    return entries


def vehicles():
    from vehicle_table import VEHICLES
    return [("Vehicles", name, prefab) for name, prefab, _, _ in VEHICLES]


def main():
    index_path = sys.argv[1] if len(sys.argv) > 1 else str(ROOT.parent / "ashfall-vanilla/rdb-index.txt")
    entries = ashfall_items() + mod_items() + vanilla_items(index_path) + vehicles()
    rows = ",\n".join(f'\t\t"{label}|{name}|{resource}"' for label, name, resource in entries)
    OUTPUT.write_text(
        "class ASH_ItemCatalog\n{\n"
        "\tstatic const ref array<string> ENTRIES = {\n"
        f"{rows}\n"
        "\t};\n"
        "}\n"
    )
    print(f"{len(entries)} entries -> {OUTPUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
