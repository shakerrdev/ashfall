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


def main():
    scripts = ROOT / "Scripts/Game/Ashfall"
    loot = (scripts / "Loot/ASH_LootTables.c").read_text()
    catalog = (scripts / "Admin/ASH_ItemCatalog.c").read_text()
    materials = (scripts / "Houses/ASH_HouseMaterials.c").read_text()
    supplies = re.findall(r'"(\{[A-F0-9]{16}\}Prefabs/Items/[^"]+)"', materials)
    assert len(set(supplies)) == len(supplies) == 9
    for resource in supplies:
        assert resource in loot and resource in catalog, resource
        if "/ASH_" in resource:
            resolve(resource)
    assert "ASH_MiningPick.et" in loot and "ASH_HouseKit" not in loot
    assert "m_bMinesRock 1" in resolve(re.search(r'\{[A-F0-9]{16}\}Prefabs/[^"|]+/ASH_MiningPick.et', loot)[0])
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
