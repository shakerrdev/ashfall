"""Generate blueprint items, construction supplies and build sites before catalog/loot generation."""

import gen_houses as houses
import gen_items as items
from gen_catalog import ashfall_items

ROOT = houses.ROOT
MIXER = "{CA3DFAC52081D6F2}Assets/Props/Construction/ConcreteMixer_01/ConcreteMixer_01.xob"
PLAN = "{E443663E5241622A}Assets/Items/Equipment/Maps/Map_Paper_01/Map_Paper_01_folded.xob"

# Counts per delivery item, ordered as in ASH_HouseMaterials. Rock and block packs hold five.
# L3 covers the main house only. Its non-block costs use the L2 schedule.
RECIPES = {
    1: [(3, 25, 2, 2, 0, 0, 0), (5, 35, 4, 4, 0, 1, 1)],
    2: [(3, 25, 2, 2, 0, 0, 0), (5, 35, 4, 4, 0, 0, 0),
        (6, 45, 4, 4, 0, 1, 1), (7, 55, 4, 4, 0, 0, 0)],
}
SUPPLIES = [
    ("ElectricalCircuit", "Electrical Circuit", "Salvaged electronics in a protective pouch.", 0.2, "12 3 8",
     "{3BBDBC37E8C27129}Assets/Items/Equipment/Accessories/Pouch_ALICE_200rnd_M249/Pouch_ALICE_200rnd_M249_Item.xob"),
    ("RockSack", "Rock Sack", "Five rocks for a house foundation or walls.", 6, "30 20 24",
     "{5A8FB8F81E2ECC9D}Assets/Props/Civilian/SackUniversal_01/SackUniversal_01.xob"),
    ("CementBag", "Cement Bag", "Dry cement for a house mixer or foundation.", 5, "32 10 24",
     "{F4A6B9CC408CD0F4}Assets/Props/Military/Sandbags/Sandbag_01_single.xob"),
    ("CinderBlocks", "Cinder Blocks", "Five masonry blocks for level 3 houses.", 8, "40 20 25",
     "{3793EA9778B2CF82}Assets/Props/Garbage/Generic/Junk_01/Junk_01_bricks.xob"),
    ("LockBattery", "Lock Battery", "Power supply for a house keypad.", 1, "14 9 10",
     "{01D3DD5E5B983C18}Assets/Props/Industrial/ToolBox_02/ToolBox_02.xob"),
    ("CodeLock", "Code Lock", "An electronic lock for a house door.", 0.6, "14 6 10",
     "{16B8DF2B48A440A2}Assets/Props/Civilian/RadioSmall_01/RadioSmall_01.xob"),
]


def recipes(level, hero):
    if level != 3:
        return RECIPES[level]
    result = []
    for stage, (base, packs) in enumerate(zip(RECIPES[2], (1, 2, 3, 5)), 1):
        lock = int(stage == (2 if hero else 3))
        result.append((*base[:4], packs, lock, lock))
    return result


def write_item(key, body):
    rel = f"Prefabs/Items/Building/{key}/ASH_{key}.et"
    dest = ROOT / rel
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(body)
    dest.with_suffix(".et.meta").write_text(items.meta(f"{{{items.guid(key, 'prefab')}}}{rel}"))


def supply(key, name, desc, mass, dims, mesh):
    volume = 1
    for side in dims.split():
        volume *= int(side)
    def uid(field):
        return "{" + items.guid(key, field) + "}"
    return f"""GenericEntity : "{items.ITEM_BASE}" {{
 ID "{uid('root')[1:-1]}"
 components {{
  InventoryItemComponent "{{5222EB4D0C73006B}}" {{
   Attributes SCR_ItemAttributeCollection "{{5222EB4D0A2B466B}}" {{
    ItemDisplayName SCR_InventoryUIInfo "{{5222EB4D07D865FA}}" {{
     Name "{name}"
     Description "{desc}"
    }}
    ItemPhysAttributes ItemPhysicalAttributes PhysicalAttributes {{
     SizeSetupStrategy Manual
     ItemDimensions {dims}
     ItemVolume {volume}
     Weight {mass}
    }}
   }}
  }}
  MeshObject "{uid('mesh')}" {{
   Object "{mesh}"
  }}
  RigidBody "{uid('body')}" {{
   Mass {mass}
   LinearDamping 0.5
   AngularDamping 0.5
   ModelGeometry 1
  }}
 }}
}}
"""


def generate_house(house):
    kind = house["type"]
    faction, digit = kind.split("L")
    level = int(digit)
    costs = recipes(level, faction == "Hero")
    names = [f"ASH_Site_{kind}_S{i}" for i in range(len(costs))] + [house["name"]]
    for stage, cost in enumerate(costs):
        name = names[stage]
        site = dict(house, recipe=",".join(map(str, cost)), next_stage=houses.ref(names[stage + 1]))
        if stage == 0:
            site.update(root_xob=MIXER, contexts=[("ash_mixer", (0, 1, 0), 2.5)])
        lines = houses.root(name, site, stage, len(costs), False)
        path = houses.OUT / f"{name}.et"
        path.write_text("\n".join(lines + [" {", " }", "}"]) + "\n")
        path.with_suffix(".et.meta").write_text(houses.meta(houses.guid_for(name), f"{houses.FOLDER}/{name}.et"))
    key = f"{faction}BlueprintL{level}"
    plan = dict(id=key, name=f"{faction} House Blueprint L{level}",
                description="Place a cement mixer on open ground. Unlock it and deliver supplies. Bring a camp shovel and wrench to build each stage.",
                house_prefab=houses.ref(names[0]), preview_prefab=houses.ref(house["name"]),
                clear_radius=7 + level, mesh=PLAN, dimensions=[16, 2, 12], volume=384, mass=0.1, use_seconds=1)
    write_item(key, items.prefab(plan).replace('Name "Place house"', 'Name "Place cement mixer"'))


def main():
    pick = dict(id="MiningPick", name="Mining Pick", mines_rock=True, reusable=True,
                description="Use within four metres of granite to collect a sack of five rocks. Can break.",
                mesh="{57E87FB49DD07398}Assets/Props/Industrial/Mining/MiningPick_01/MiningPick_01.xob",
                dimensions=[45, 10, 8], volume=2000, mass=2.5, use_seconds=8)
    write_item(pick["id"], items.prefab(pick))
    for row in SUPPLIES:
        write_item(row[0], supply(*row))
    for house in houses.HOUSES:
        if house["name"] == "ASH_House_" + house["type"]:
            generate_house(house)

    # Preserve the local catalog's custom aliases and third-party entries.
    catalog = ROOT / "Scripts/Game/Ashfall/Admin/ASH_ItemCatalog.c"
    text = catalog.read_text()
    entries = [f'\t\t"{group}|{name}|{resource}",\n' for group, name, resource in ashfall_items()
               if "/Building/" in resource and "/HouseKit" not in resource and resource not in text]
    if entries:
        pos = text.index('\t\t"Ashfall|House Kit Large|')
        catalog.write_text(text[:pos] + "".join(entries) + text[pos:])


if __name__ == "__main__":
    main()
