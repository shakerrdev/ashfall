# How Ashfall is put together

## Legacy interaction and inventory

The [Legacy v1 guide](legacy-status.md) covers opt-in server policy, player-controller requests, storage hooks, Gear and the wheel. The [catalog](legacy-coverage.md) records prefab coverage. A scripted local Arland run exercised both master settings. Dedicated-server behavior and save recovery remain open.

## Entities and components

| Where | Component | Job |
| --- | --- | --- |
| Every character (`Character_Base.et` override) | `ASH_SurvivalComponent` | food, water, blood, temperature, wetness, infection, fire, drinking, regeneration (server tick, replicated) |
| Player controller (`DefaultPlayerController.et` override) | `ASH_AdminComponent` | admin RPCs, F6 / F7 input |
| | `ASH_PlayerStatsComponent` | humanity, kills, lives, longest life, stash markers, hints to the owner |
| | `ASH_PlayerRequestsComponent` | player requests that need the server (drinking at wells) |
| | `ASH_SurvivalHUD` | HUD and survivor monitor |
| Game mode (`Worlds/Ashfall_Arland_Layers/default.layer`) | `ASH_FreshSpawnComponent` | beach spawn, starting gear |
| | `ASH_LootManagerComponent` | building loot, cleanup |
| | `ASH_ZombieManagerComponent` | zombie spawning, noise, drops, hordes |
| | `ASH_HumanityManagerComponent` | kill bookkeeping, `players.json` records, join/leave notices, tips |
| | `ASH_VehicleManagerComponent` | abandoned vehicles |
| | `ASH_CrashSiteManagerComponent` | crash sites, their guards, the flyable helicopter |
| | `ASH_RestartComponent` | scheduled restarts |
| Zombie prefabs | `ASH_ZombieComponent` | per-zombie AI: target, chase, attack, wander |

Static helpers: `ASH_AdminActions` (all admin actions, used by chat and menu), `ASH_ServerSettings` (settings file), `ASH_WorldUtils`, `ASH_FreeCamera`, `ASH_Debug`.

## Generated code

| Script | Output |
| --- | --- |
| `tools/gen_items.py` (+ `item_table.py`) | Ashfall item prefabs |
| `tools/gen_catalog.py <rdb-index.txt>` | `ASH_ItemCatalog.c` for the item spawner |
| `tools/gen_loot.py` | `ASH_LootTables.c` (needs the catalog first) |

Run them in that order after changing items.

## Vanilla overrides

Same path and GUID as vanilla, holding only the additions: `Character_Base.et`, `DefaultPlayerController.et`, `chimeraMenus.conf`, `chimeraInputCommon.conf`, `keyBindingMenu.conf`, persistence `Player.conf` and `PlayerController.conf`, the well and water pump prefabs.

## Network

Survival values are `RplProp`s on the character. Admin actions and well drinking go through RPCs on the player controller, which only exists on the server and its owner. Everything that changes the world runs on the server.
