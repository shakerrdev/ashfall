"""Validate generated construction chains without launching Reforger."""
import re

from gen_construction import ROOT, recipes


def field(text, key):
    match = re.search(rf'^\s*{key} "([^"]+)"', text, re.M)
    assert match, key
    return match[1]


def resolve(resource):
    path = ROOT / resource[18:]
    assert field(path.with_suffix(".et.meta").read_text(), "Name") == resource, resource
    return path.read_text()


def check_storage():
    from gen_houses import HOUSES, STORAGE_LIMITS, storage_lines

    limits = {1: (500, 15, 5), 2: (500, 30, 10), 3: (500, 55, 15), 4: (580, 70, 16)}
    assert STORAGE_LIMITS == limits
    folder = ROOT / "Prefabs/Structures/Ashfall"
    for house in HOUSES:
        name = house["name"]
        level = int(house["type"][-1])
        finished = (folder / f"{name}.et").read_text()
        assert "\n".join(storage_lines(name, level)) in finished, name
        assert finished.count("ASH_HouseStorageComponent") == 1
        assert finished.count("ASH_OpenHouseStorageAction") == 1
        action = finished.split("ASH_OpenHouseStorageAction")[1].split("UIInfo")[0]
        assert '"ash_house"' in action and '"ash_gate"' not in action
        for key, value in zip(("Cargo", "Weapon", "Pack"), limits[level]):
            assert f"m_i{key}Limit {value}\n" in finished
    for site in [*folder.glob("ASH_House_*_S*.et"), *folder.glob("ASH_Site_*.et")]:
        assert "ASH_HouseStorageComponent" not in site.read_text(), site
    print(f"Checked storage on {len(HOUSES)} finished houses and excluded construction sites.")


def main():
    check_storage()
    for item in (ROOT / "Prefabs/Items/Building").glob("*/ASH_*.et"):
        text = item.read_text()
        assert 'InventoryItemComponent "{5222EB4D0C73006B}"' in text, item
        assert text.count("InventoryItemComponent ") == 1, item
    scripts = ROOT / "Scripts/Game/Ashfall"
    loot = (scripts / "Loot/ASH_LootTables.c").read_text()
    catalog = (scripts / "Admin/ASH_ItemCatalog.c").read_text()
    locker = (scripts / "Vehicles/ASH_VehicleLockComponent.c").read_text()
    wheeled = resolve("{62F416029692CE40}Prefabs/Vehicles/Core/Wheeled_Base.et")
    for action in ("ASH_VehicleLockComponent", "ASH_VehiclePinAction", "ASH_DecodeVehicleAction"):
        assert wheeled.count(action) == 1
    car = ROOT / "Configs/Systems/Persistence/Configuration/Vehicle/Car.conf"
    assert "ASH_VehicleLockComponentSerializer" in car.read_text()
    assert field(car.with_suffix(".conf.meta").read_text(), "Name") == "{1F9D595A322F3843}" + car.relative_to(ROOT).as_posix()
    heli = resolve("{CBD8C2393BE87581}Prefabs/Vehicles/Core/Helicopter_Base.et")
    assert heli.count("m_bAircraft 1") == 2 and "m_bAircraft 1" not in wheeled
    assert "ASH_DecodeVehicleAction" in heli and "ASH_VehiclePinAction" in heli
    air = car.with_name("Helicopter.conf")
    assert "ASH_VehicleLockComponentSerializer" in air.read_text()
    assert field(air.with_suffix(".conf.meta").read_text(), "Name") == "{1A0E198E0E9444E9}" + air.relative_to(ROOT).as_posix()
    parts = dict(re.findall(r'ResourceName (\w+) = "([^"]+)"', locker))
    assert set(parts) == {"DECODER", "PLIERS", "DRIVERS", "KEYPAD", "PIPE", "CHIP"}
    for resource in parts.values():
        assert resolve(resource) and resource in catalog and resource in loot
    for vehicle, config in ((wheeled, car), (heli, air)):
        assert "m_bCrashSite 0" in vehicle and vehicle.count("ASH_StripWreckAction") == 1
        assert "ASH_WreckSalvageComponentSerializer" in config.read_text()
    crashes = (scripts / "CrashSites/ASH_CrashSiteManagerComponent.c").read_text()
    wrecks = re.findall(r'"(\{[0-9A-F]{16}\}Prefabs/Props/Ashfall/ASH_.*wreck.*?\.et)"', crashes)
    assert len(set(wrecks)) == 3
    for resource in wrecks:
        wreck = resolve(resource)
        assert "m_bCrashSite 1" in wreck and "m_bAircraft 1" in wreck
        assert "RplComponent" in wreck and wreck.count("ASH_StripWreckAction") == 1
    print("Validated vehicle locker actions, serializer registration, supplies and wreck salvage.")
    from gen_items import ITEMS, prefab as generate_item
    tester = next(i for i in ITEMS if i["id"] == "IllnessTester")
    resource = re.search(r'Illness Tester\|([^"]+)', catalog)[1]
    diagnostic = resolve(resource)
    assert diagnostic == generate_item(tester) and resource in loot
    assert "m_bTestsIllness 1" in diagnostic and "m_bDeleteOnUse 0" not in diagnostic
    assert "m_bCures" not in diagnostic and "m_bOnlyWhenNeeded" not in diagnostic
    print("Validated single-use illness tester and loot registration.")
    salvage = (scripts / "Zombies/ASH_SalvageAction.c").read_text()
    for variant in ("", "_US", "_USSR"):
        zombie = (ROOT / f"Prefabs/Characters/Zombies/ASH_Zombie{variant}.et").read_text()
        assert zombie.count("ASH_SalvageAction") == 3
        assert re.findall(r"m_iMode (\d+)", zombie) == ["0", "1", "2"]
    supplies = dict(re.findall(r'ResourceName (\w+) = "([^"]+)"', salvage))
    assert set(supplies) == {"ARCHIVE", "BOOK", "BAG", "GLOVES", "RAGS", "PART", "SAMPLE"}
    for kind, resource in supplies.items():
        prefab = resolve(resource)
        assert resource in catalog
        assert (resource in loot) == (kind in {"ARCHIVE", "BOOK", "BAG", "GLOVES"})
        if kind == "RAGS":
            assert "FieldDressing_US_01.et" in prefab
    blades = re.findall(r'"([^"]+Prefabs/Weapons/Attachments/Bayonets/[^"]+)"', salvage)
    assert len(blades) == 5 and all(b in catalog for b in blades) and sum(b in loot for b in blades) >= 2
    print("Validated three zombie variants, salvage prerequisites and exclusive drops.")
    caches = (scripts / "Loot/ASH_CircuitCaches.c").read_text()
    box, item = [re.search(rf'{key} = "([^"]+)"', caches)[1] for key in ("BOX", "CIRCUIT")]
    crate = resolve(box)
    assert re.fullmatch(r"\{[A-F0-9]{16}\}", field(crate, "MeshObject"))
    assert field(crate, "Object").endswith(".xob")
    assert "Persistence " not in crate and "RplComponent " in crate
    assert crate.count("ASH_SearchCircuitCacheAction") == 1
    assert field(resolve(item), "Name") == "Electrical Circuit"
    assert item in catalog and item not in loot and box not in loot
    radios = re.findall(r'"([^"]*?Prefabs/Items/Equipment/Radios/[^"]+)"', caches)
    assert len(set(radios)) == 8 and all(r in catalog for r in radios)
    assert sum(r in loot for r in radios) >= 2
    print("Validated transient circuit crate, exclusive reward and radio sources.")
    materials = (scripts / "Houses/ASH_HouseMaterials.c").read_text()
    supplies = re.findall(r'"(\{[A-F0-9]{16}\}Prefabs/Items/[^"]+)"', materials)
    assert len(set(supplies)) == len(supplies) == 9
    for resource in supplies:
        assert resource in loot and resource in catalog, resource
        if "/ASH_" in resource:
            resolve(resource)
    assert "ASH_MiningPick.et" in loot and "ASH_HouseKit" not in loot
    assert "m_bMinesRock 1" in resolve(re.search(r'\{[A-F0-9]{16}\}Prefabs/[^"|]+/ASH_MiningPick.et', loot)[0])
    for key, limits in (("CampCrate", (75, 20, 7)), ("PitchedTent", (50, 10, 5))):
        camp = resolve(field((ROOT / f"Prefabs/Props/Ashfall/ASH_{key}.et.meta").read_text(), "Name"))
        assert camp.count("ASH_CampStorageComponent") == 1
        assert camp.count('  Persistence "') == 1
        assert "ASH_PackStashAction" in camp and "SCR_OpenStorageAction" in camp
        assert ("ASH_TentSleepAction" in camp) == (key == "PitchedTent")
        for label, count in zip(("Cargo", "Weapon", "Pack"), limits):
            assert f"m_i{label}Limit {count}\n" in camp
    stash = (scripts / "Consumables/ASH_ConsumableEffect.c").read_text()
    assert "m_iCargoLimit 75" in resolve(re.search(r'STASH_PREFAB = "([^"]+)"', stash)[1])
    tent = (scripts / "Consumables/ASH_TentActions.c").read_text()
    kit = re.search(r'KIT = "([^"]+)"', tent)[1]
    assert kit in loot and kit in catalog and "ASH_PitchTentAction" in resolve(kit)
    assert "ASH_TentSleepAction" in resolve(re.search(r'TENT = "([^"]+)"', tent)[1])
    print("Validated stash and tent quotas, actions and packed tent loot.")
    safe_actions = (scripts / "Houses/ASH_SafeActions.c").read_text()
    kit = re.search(r'KIT = "([^"]+)"', safe_actions)[1]
    placed = re.search(r'PLACED = "([^"]+)"', safe_actions)[1]
    assert kit in loot.split(" COMMERCIAL = {")[1].split("};")[0] and kit in catalog
    assert "ASH_SafePinAction" in resolve(kit)
    safe = resolve(placed)
    assert field(safe, "m_sHouseType") == "Safe"
    assert safe.count('  Persistence "') == 1 and safe.count('  ASH_HouseStorageComponent "') == 1
    for label, count in zip(("Cargo", "Weapon", "Pack"), (150, 7, 2)):
        assert f"m_i{label}Limit {count}\n" in safe
    for action in ("ASH_SafePinAction", "ASH_SafeOpenAction", "ASH_ChangeSafePinAction"):
        assert action in safe and f"class {action} " in safe_actions
    for forbidden in ("ASH_ToggleLockAction", "ASH_PackStashAction", "ASH_EnterCodeAction", "ASH_ShowCodeAction"):
        assert forbidden not in safe
    for key in ("SHOVEL", "BATTERY"):
        supply = re.search(key + r' = "([^"]+)"', safe_actions)[1]
        assert supply in loot and resolve(supply)
    print("Validated safe placement supplies, inventory, PIN actions and loot.")
    visited = set()
    for faction in ("Hero", "Bandit"):
        for level, table in enumerate(("RESIDENTIAL", "MILITARY", "CRASH"), 1):
            name = f"{faction}BlueprintL{level}"
            path = ROOT / f"Prefabs/Items/Building/{name}/ASH_{name}.et.meta"
            resource = field(path.read_text(), "Name")
            assert resource in loot.split(f" {table} = {{")[1].split("};")[0]
            assert resource in catalog
            item = resolve(resource)
            current = field(item, "m_sHousePrefab")
            expected = recipes(level, faction == "Hero")
            totals = [0] * 7
            for index, amounts in enumerate(expected):
                assert current not in visited
                visited.add(current)
                site = resolve(current)
                assert "ASH_CraftBlocksAction" not in site
                assert field(site, "m_sHouseType") == f"{faction}L{level}"
                assert f"m_iStage {index}\n" in site and f"m_iStageCount {len(expected)}\n" in site
                assert ("ConcreteMixer_01.xob" in site) == (index == 0)
                assert "ASH_DeliverMaterialsAction" in site and "ASH_BuildStageAction" in site
                assert tuple(map(int, field(site, "m_sRecipe").split(","))) == amounts
                assert len(amounts) == 7 and min(amounts) >= 0
                totals = [a + b for a, b in zip(totals, amounts)]
                current = field(site, "m_sNextStage")
            assert current == field(item, "m_sPreviewPrefab")
            finished = resolve(current)
            assert finished.count("ASH_CraftBlocksAction") == int(level == 2)
            assert field(finished, "m_sHouseType") == f"{faction}L{level}"
            assert "m_sNextStage" not in finished and "m_sRecipe" not in finished
            assert totals == {1: [8, 60, 6, 6, 0, 1, 1], 2: [21, 160, 14, 14, 0, 1, 1],
                              3: [21, 160, 14, 14, 11, 1, 1]}[level]
    assert len(visited) == 20
    print("Validated six blueprint paths, 20 construction stages, material totals and loot sources.")


if __name__ == "__main__":
    main()
