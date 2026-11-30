import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CATALOG = ROOT / "Scripts/Game/Ashfall/Admin/ASH_ItemCatalog.c"
OUTPUT = ROOT / "Scripts/Game/Ashfall/Loot/ASH_LootTables.c"

TABLES = {
    "RESIDENTIAL": [
        ("Baked Beans", 10), ("Canned Pasta", 10), ("Sardines", 8), ("Soda", 12), ("Army Crackers", 4),
        ("Dried Meat", 3), ("Heat Pack", 5), ("Towel", 3), ("Firewood", 4), ("Canteen US 01", 3), ("Canteen Soviet 01", 3),
        ("FieldDressing US 01", 6), ("Gauze 01", 4), ("AspirinBottle", 3), ("Antibiotics", 1),
        ("Flashlight Soviet 01", 4), ("Flashlight MX991", 2), ("Compass Adrianov", 2), ("Watch Vostok", 2),
        ("PaperMap 01 folded", 2), ("Binoculars B8", 1),
        ("Hat FlatCap 01 blue", 2), ("Hat Knitted 01 red", 2), ("Hat TruckerCap 01 everon", 2),
        ("Jacket Denim 01 brownShirt", 2), ("Jacket Raincoat 01 orange", 2), ("Pants Trousers 01 DarkBrown", 2),
        ("Shirt CottonShirt 01 V1", 2), ("Backpack Kolobok", 1), ("Backpack M70 Swiss", 1),
        ("Handgun PM", 1, "Magazine 9x18 PM 8rnd Ball"), ("Magazine 9x18 PM 8rnd Ball", 2),
    ],
    "INDUSTRIAL": [
        ("Soda", 6), ("House Kit Small", 1), ("House Kit Medium", 1), ("Towel", 2), ("Canned Pasta", 4), ("Heat Pack", 4), ("Firewood", 6), ("Canteen US 01", 3),
        ("ETool ALICE", 4), ("ETool MPL50", 4), ("Hat Hard 01 yellow", 3), ("Hat Hard 01 green", 3),
        ("Flashlight Soviet 01", 5), ("Flashlight MX991", 3), ("Radio RF10", 1), ("Jacket Raincoat 01 orange", 3),
        ("Pants Fisherman 01 orange", 3), ("Wood Saw", 2), ("Stash Crate", 1), ("Jerrycan 01 item", 4), ("RepairKit 01 wrench", 3), ("Barbed Tape", 2), ("Backpack Veshmeshok", 2), ("Backpack ALICE Medium", 1),
        ("FieldDressing US 01", 3), ("Binoculars B8", 1),
    ],
    "COMMERCIAL": [
        ("Baked Beans", 10), ("Canned Pasta", 10), ("Sardines", 10), ("Soda", 14), ("Army Crackers", 4),
        ("Dried Meat", 4), ("Purification Tablets", 2), ("Heat Pack", 3), ("Firewood", 2), ("Canteen US 01", 2),
        ("Hat FlatCap 01 blue", 2), ("Hat Knitted 01 red", 2), ("Hat TruckerCap 01 everon", 2),
        ("Jacket Denim 01 brownShirt", 2), ("Jacket Raincoat 01 orange", 2), ("Pants Trousers 01 DarkBrown", 2),
        ("Shirt CottonShirt 01 V1", 2), ("Backpack Kolobok", 2), ("Flashlight Soviet 01", 2), ("Watch Vostok", 2),
    ],
    "MEDICAL": [
        ("FieldDressing US 01", 10), ("FieldDressing USSR 01", 8), ("Gauze 01", 8), ("AspirinBottle", 8),
        ("Antibiotics", 6), ("MorphineInjection 01", 4), ("SalineBag US 01", 3), ("SalineBag USSR 01", 3),
        ("Tourniquet US 01", 3), ("Purification Tablets", 4), ("Blood Bag", 2), ("Tourniquet USSR 01", 3), ("Heat Pack", 3), ("Backpack Medical M5", 1),
    ],
    "CRASH": [
        ("Rifle SVD", 3, "Magazine 762x54 SVD 10rnd Sniper"), ("Rifle M21", 3, "Magazine 762x51 M14 20rnd M80"),
        ("Rifle M16A2", 4, "Magazine 556x45 STANAG 30rnd M855 Ball"), ("Rifle AK74", 4, "Magazine 545x39 AK 30rnd Ball"),
        ("Rifle VZ58P", 3, "Magazine 762x39 Vz58 30rnd Ball"), ("Handgun M9", 3, "Magazine 9x19 M9 15rnd Ball"),
        ("Vest ALICE AR", 2), ("Vest 6B2", 2), ("Helmet PASGT 01", 2), ("Helmet SSh68 01 cover", 2),
        ("Backpack ALICE Medium", 3), ("Binoculars M22", 2), ("Radio ANPRC68", 2), ("Field Ration", 4),
        ("MorphineInjection 01", 3), ("SalineBag US 01", 2), ("Blood Bag", 2), ("Antibiotics", 3), ("Grenade M67", 2), ("Grenade RGD5", 2),
    ],
    "MILITARY": [
        ("House Kit Large", 1), ("Field Ration", 6), ("Army Crackers", 6), ("ArmyCrackers Soviet 01", 4), ("Canteen US 01", 4), ("Canteen Soviet 01", 4),
        ("FieldDressing US 01", 6), ("FieldDressing USSR 01", 6), ("MorphineInjection 01", 3), ("Tourniquet US 01", 2),
        ("SalineBag US 01", 1), ("Blood Bag", 1), ("Antibiotics", 2),
        ("Rifle AK74", 2, "Magazine 545x39 AK 30rnd Ball"), ("Rifle AKS74U", 2, "Magazine 545x39 AK 30rnd Ball"), ("Rifle M16A2", 2, "Magazine 556x45 STANAG 30rnd M855 Ball"), ("Rifle M16A2 carbine", 2, "Magazine 556x45 STANAG 30rnd M855 Ball"), ("Rifle VZ58P", 2, "Magazine 762x39 Vz58 30rnd Ball"),
        ("Rifle M21", 1, "Magazine 762x51 M14 20rnd M80"), ("Rifle SVD", 1, "Magazine 762x54 SVD 10rnd Sniper"), ("Handgun M9", 2, "Magazine 9x19 M9 15rnd Ball"), ("Handgun PM", 2, "Magazine 9x18 PM 8rnd Ball"),
        ("Magazine 545x39 AK 30rnd Ball", 6), ("Magazine 556x45 STANAG 30rnd M855 Ball", 6),
        ("Magazine 762x39 Vz58 30rnd Ball", 4), ("Magazine 762x54 SVD 10rnd Sniper", 2),
        ("Magazine 9x19 M9 15rnd Ball", 4), ("Magazine 9x18 PM 8rnd Ball", 4),
        ("Grenade M67", 1), ("Grenade RGD5", 1), ("Smoke M18 Green", 2), ("Smoke RDG2", 2),
        ("Vest ALICE AR", 1), ("Vest SovietHarness assembled", 1), ("Vest Lifchik", 1), ("Vest 6B2", 1),
        ("Helmet PASGT 01", 1), ("Helmet SSh68 01 cover", 1), ("Hat Boonie US olive", 2), ("Hat Panama Soviet 01 v2", 2),
        ("Jacket US BDU 02", 1), ("Jacket M88", 1), ("Backpack ALICE Medium", 2), ("Backpack Veshmeshok", 2),
        ("Binoculars M22", 1), ("Stash Crate", 2), ("Jerrycan 01 item", 2), ("RepairKit 01 wrench", 2), ("Barbed Tape", 2), ("Compass SY183", 2), ("Radio ANPRC68", 1), ("Flashlight MX991", 3),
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
