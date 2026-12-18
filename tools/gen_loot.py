import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CATALOG = ROOT / "Scripts/Game/Ashfall/Admin/ASH_ItemCatalog.c"
OUTPUT = ROOT / "Scripts/Game/Ashfall/Loot/ASH_LootTables.c"

TABLES = {
    "RESIDENTIAL": [
        ("Hero Blueprint L1", 1), ("Bandit Blueprint L1", 1),
        ("Baked Beans", 10), ("Canned Pasta", 10), ("Sardines", 8), ("Soda", 12), ("Canteen US 01", 3),
        ("FieldDressing US 01", 6), ("AspirinBottle", 4), ("Heat Pack", 4), ("Firewood", 4),
        ("Activated Charcoal", 2), ("Purification Tablets", 2), ("Old Rope", 1),
        ("Flashlight Soviet 01", 4), ("PaperMap 01 folded", 2), ("Compass Adrianov", 2), ("Watch Vostok", 2),
        ("Backpack Kolobok", 1),
        ("Handgun PM", 2, "Magazine 9x18 PM 8rnd Ball"), ("Magazine 9x18 PM 8rnd Ball", 3),
        ("Handgun 1911 Worn (mod)", 1, "Magazine 45acp 1911 7rnd (mod)"), ("Magazine 45acp 1911 7rnd (mod)", 2),
        ("Shotgun HarrySingleShot (mod)", 1, "AmmoBox ShotgunShells Birdshot (mod)"), ("AmmoBox ShotgunShells Birdshot (mod)", 2),
    ],
    "INDUSTRIAL": [
        ("Hydraulic Pipe", 2), ("Old Pliers", 3), ("Screwdriver Set", 3),
        ("Baked Beans", 3), ("Soda", 4), ("Canteen US 01", 2), ("Firewood", 6), ("Wood Saw", 3), ("ETool ALICE", 3),
        ("Jerrycan 01 item", 4), ("RepairKit 01 wrench", 4), ("Barbed Tape", 2), ("Old Rope", 3), ("Stash Crate", 1), ("Camping Tent", 2), ("Reinforcing Material", 3),
        ("Mining Pick", 3), ("Rock Sack", 2), ("Cement Bag", 5), ("Cinder Blocks", 4), ("Lock Battery", 2), ("Code Lock", 2),
        ("Flashlight Soviet 01", 3), ("Binoculars B8", 1), ("Backpack Veshmeshok", 1),
        ("Shotgun HarrySingleShot (mod)", 3, "AmmoBox ShotgunShells Buckshot (mod)"), ("AmmoBox ShotgunShells Buckshot (mod)", 3),
        ("AmmoBox ShotgunShells Slug (mod)", 2),
    ],
    "COMMERCIAL": [
        ("Old Safe", 1),
        ("Baked Beans", 10), ("Canned Pasta", 10), ("Sardines", 10), ("Soda", 14), ("Canteen US 01", 3),
        ("Heat Pack", 3), ("Firewood", 2), ("Flashlight Soviet 01", 2), ("PaperMap 01 folded", 2), ("Watch Vostok", 2),
        ("Backpack Kolobok", 2),
    ],
    "MEDICAL": [
        ("Illness Tester", 3),
        ("Ivan Archive", 1), ("Blood Groups", 2), ("Empty Blood Bag", 5), ("Medical Gloves", 4),
        ("FieldDressing US 01", 10), ("AspirinBottle", 8), ("MorphineInjection 01", 5), ("Antibiotics", 5), ("Activated Charcoal", 5), ("Purification Tablets", 3),
        ("Blood Bag", 4), ("Heat Pack", 3),
    ],
    "CRASH": [
        ("Computer Chip", 3), ("Hydraulic Pipe", 3),
        ("Hero Blueprint L3", 1), ("Bandit Blueprint L3", 1),
        ("Rifle SVD", 3, "Magazine 762x54 SVD 10rnd Sniper"), ("Rifle M21", 3, "Magazine 762x51 M14 20rnd M80"),
        ("MG M249", 2, "Box 556x45 M249 200rnd Ball"), ("Rifle M16A2 4x20", 3, "Magazine 556x45 STANAG 30rnd M855 Ball"),
        ("Rifle AK74N 1P29", 3, "Magazine 545x39 AK 30rnd Ball"), ("Handgun M9", 2, "Magazine 9x19 M9 15rnd Ball"),
        ("Backpack ALICE Medium", 3), ("Binoculars M22", 2), ("MorphineInjection 01", 2), ("Blood Bag", 2), ("Antibiotics", 2),
        ("Grenade M67", 1), ("Grenade RGD5", 1), ("Rifle M14 OpticMount (mod)", 2, "Magazine 762x51 M14 20rnd Surplus Ball (mod)"),
        ("M134 Belt", 1),
    ],
    "MILITARY": [
        ("Locker Decoder", 1), ("Computer Chip", 1),
        ("Bayonet M9", 3), ("Bayonet 6Kh4", 3),
        ("Radio ANPRC68", 2), ("Radio R148", 2),
        ("Hero Blueprint L2", 1), ("Bandit Blueprint L2", 1),
        ("Canteen Soviet 01", 3), ("FieldDressing US 01", 6), ("MorphineInjection 01", 3),
        ("Rifle AK74", 3, "Magazine 545x39 AK 30rnd Ball"), ("Rifle AKS74U", 2, "Magazine 545x39 AK 30rnd Ball"),
        ("Rifle M16A2", 3, "Magazine 556x45 STANAG 30rnd M855 Ball"), ("Rifle M16A2 carbine", 2, "Magazine 556x45 STANAG 30rnd M855 Ball"),
        ("Rifle M21", 1, "Magazine 762x51 M14 20rnd M80"), ("Rifle SVD", 1, "Magazine 762x54 SVD 10rnd Sniper"),
        ("MG M249", 1, "Box 556x45 M249 200rnd Ball"),
        ("Rifle AKM (mod)", 3, "Magazine 762x39 AKM 30rnd Ball (mod)"), ("Magazine 762x39 AKM 30rnd Ball (mod)", 4),
        ("Rifle M14 (mod)", 1, "Magazine 762x51 M14 20rnd Surplus Ball (mod)"), ("Magazine 762x51 M14 20rnd Surplus Ball (mod)", 2),
        ("Handgun 1911 (mod)", 2, "Magazine 45acp 1911 7rnd (mod)"), ("Magazine 45acp 1911 7rnd (mod)", 3),
        ("Handgun M9", 2, "Magazine 9x19 M9 15rnd Ball"), ("Handgun PM", 2, "Magazine 9x18 PM 8rnd Ball"),
        ("Magazine 545x39 AK 30rnd Ball", 6), ("Magazine 556x45 STANAG 30rnd M855 Ball", 6),
        ("Magazine 762x51 M14 20rnd M80", 2), ("Magazine 762x54 SVD 10rnd Sniper", 2), ("Box 556x45 M249 200rnd Ball", 1),
        ("Magazine 9x19 M9 15rnd Ball", 4), ("Magazine 9x18 PM 8rnd Ball", 4),
        ("Grenade M67", 1), ("Grenade RGD5", 1),
        ("Backpack ALICE Medium", 2), ("Backpack Veshmeshok", 2),
        ("Binoculars M22", 1), ("Compass SY183", 2), ("PaperMap 01 folded", 1), ("Flashlight MX991", 3),
        ("M134 Belt", 1),
    ],
}


def load_catalog():
    names = {}
    for match in re.finditer(r'"[^"|]+\|([^"|]+)\|(\{[0-9A-F]{16}\}[^"]+)"', CATALOG.read_text()):
        names.setdefault(match.group(1), match.group(2))
    return names


def main():
    catalog = load_catalog()
    missing = []
    blocks = []
    for table, entries in TABLES.items():
        rows = []
        for entry in entries:
            name, weight = entry[0], entry[1]
            resource = catalog.get(name)
            if not resource:
                missing.append(name)
                continue
            row = f"{weight}|{resource}"
            if len(entry) > 2:
                companion = catalog.get(entry[2])
                if not companion:
                    missing.append(entry[2])
                    continue
                row += f"|{companion}"
            rows.append(f'\t\t"{row}"')
        blocks.append(f"\tstatic const ref array<string> {table} = {{\n" + ",\n".join(rows) + "\n\t};")

    if missing:
        raise SystemExit("Not in the item catalog: " + ", ".join(missing))

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text("class ASH_LootTables\n{\n" + "\n\n".join(blocks) + "\n}\n")
    print(f"{sum(len(e) for e in TABLES.values())} loot entries -> {OUTPUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
