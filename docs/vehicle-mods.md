# Missing Origins vehicles: Workshop mods and own models

Compared `docs/origins-wiki/vehicles.md` with `tools/vehicle_table.py` on 2026-12-14. Workshop IDs come from reforger.armaplatform.com (search pages, same day). A mod only goes into `addon.gproj` once it is downloaded on the dev PC; until then its vehicles can't be added to the table (their prefab paths are only known after download).

## Use a Workshop mod

| Origins vehicle | Mod | Workshop ID | Size |
|---|---|---|---|
| Motorcycle / TT650 / Old moto | Sport Bike - Africa Twin (9aniin) | 6A4A9628C2E66AE3 | 49 MB |
| Mountain bike / folding bike | WW2_Bicycle (Modest23) | 62B4A8E40D31F94B | 108 MB |
| ATV | ReforgedZ ATV (Modest23) | 6A5B72A46AD89133 | 41 MB |
| AH6X Little Bird | MH-6J (Tonic) | 69372D5C78C6F51D | 130 MB |
| RHIB | RHIB (Worst Case Scenario) | 5994614FB5AD35C2 | 22 MB |
| Bus (base for the Scrap Bus) | Zagoria 89 Zagorus Bus (TandemHEAT) | 6AD91AF2678D5971 | 19 MB |
| DC3 | AeroplaneHavens C47 Dakota (AeroLabs) | 66A2A0B8531C9D2A | 261 MB |
| Kamaz | KamAZ 5350 (TraceSnowOwl) | 633343E891C1CD38 | 75 MB |
| Excavator | Lav Excavator (Fat Abu Cheese) | 6972AD4192AAC293 | 34 MB |

To add them: subscribe in the game's Workshop (or let Workbench download dependencies), add the IDs to `addon.gproj` `Dependencies`, then add the vehicle prefabs to `tools/vehicle_table.py` and run `tools/gen_vehicles.py`.

No usable mod found: Ka-60, HC3 Merlin, AN2, fire engine, Lublin truck, PBX, Nautilus, and all Origins scrap/custom cars.

## Own models (Blender, `tools/blender`)

| Vehicle | Status |
|---|---|
| Scrap Buggy (Origins and Dune) | done, in game |
| Praga Copter | done, in game |
| Bathmobile | modelled on the Origins buggy chassis (`bathmobile_geometry.py`, prefab `ASH_Bathmobile.et`, in the vehicle table); needs `tools/blender/scrap_buggy.py bathmobile` run in Blender with EBT, then a build |
| Scrap Bus, Scrap APC, Taviander, Gatling Capri 69, Polonez 78, Pickup PK, Ford Transit MG, Bimmer M3, rafts, Scrap Ferry, Flying Fortress | to do |
