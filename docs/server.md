# Running an Ashfall server

Ashfall runs on the normal Arma Reforger dedicated server. Until it is on the Workshop, copy the packed addon (`work/build`) into the server's addons folder.

## server.json

```json
{
  "bindAddress": "",
  "bindPort": 2001,
  "publicAddress": "",
  "publicPort": 2001,
  "game": {
    "name": "Ashfall | Arland",
    "password": "",
    "passwordAdmin": "change-me",
    "admins": [],
    "scenarioId": "{EE5BF01CECC9F3B4}Missions/Ashfall_Arland.conf",
    "maxPlayers": 32,
    "visible": true,
    "gameProperties": {
      "serverMaxViewDistance": 2500,
      "networkViewDistance": 1500,
      "disableThirdPerson": true,
      "battlEye": true
    },
    "mods": [
      {
        "modId": "E5EC9E1C2AB2B3B3",
        "name": "Ashfall"
      }
    ]
  },
  "operating": {
    "playerSaveTime": 120,
    "aiLimit": 80
  }
}
```

## Admins

Players in `admins` (or logged in with `#login <passwordAdmin>`) can use the F6 dev menu and the `#ash` chat commands.

## Persistence

The scenario uses the game's own persistence system (`Configs/Systems/AshfallSystems.conf`). Survival stats and humanity are saved with the player and come back after a reconnect or a server restart, together with the character and its inventory.

## Settings file

On first start the server writes `profile/Ashfall/settings.json` with every tunable value and its default. Edit it and restart the server. `welcomeMessage` is shown to players above the tip on every fresh spawn:

```json
{
 "lootEnabled": 1,
 "lootSpawnRadius": 120,
 "lootMaxPerBuilding": 4,
 "lootRespawnMinutes": 20,
 "lootCleanupMinutes": 25,
 "lootMaxItems": 1500,
 "zombiesEnabled": 0,
 "zombiesPerPlayer": 8,
 "zombiesMax": 60,
 "zombiesGunshotRange": 120,
 "zombiesDropChance": 0.35,
 "zombiesSprintExperimental": 0,
 "zombiesHordeIntervalMinutes": 30,
 "zombiesHordeSize": 8,
 "zombiesDamageScale": 1,
 "zombiesSenseScale": 1,
 "zombiesInfectScale": 1,
 "zombiesSpawnGraceSeconds": 60,
 "vehiclesEnabled": 1,
 "vehiclesCount": 14,
 "vehiclesMilitaryCount": 5,
 "vehiclesHelicopterCount": 2,
 "vehiclesBoatCount": 2,
 "vehiclesMaxFuel": 0.25,
 "humanityMurderPenalty": -2000,
 "humanityBanditKillReward": 500,
 "humanityHelpReward": 250,
 "survivalDrainRate": 1,
 "survivalFoodMinutes": 90,
 "survivalWaterMinutes": 60,
 "survivalInfectedBloodLossPerSecond": 3,
 "survivalPondSickChancePerMinute": 0.05,
 "spawnWithPistol": 1,
 "spawnExtraItems": "",
 "welcomeMessage": "",
 "tipsIntervalMinutes": 20,
 "announceJoins": 1,
 "combatLogSeconds": 30,
 "saveHumanityFile": 1,
 "restartEveryHours": 0,
 "crashSitesEnabled": 1,
 "crashSitesIntervalMinutes": 45,
 "crashSitesLifetimeMinutes": 60,
 "crashSitesMax": 2,
 "crashSitesGuards": 4,
 "helicoptersCount": 1
}
```

`spawnExtraItems` is a comma-separated list of prefabs every fresh spawn also gets, for example `{13772C903CB5E4F7}Prefabs/Items/Equipment/Maps/Map_Paper_01/PaperMap_01_folded.et`.

Humanity, lives and longest life are also kept in `profile/Ashfall/players.json` (every 5 minutes and when a player leaves), so they survive restarts even without native persistence. Set `saveHumanityFile` to 0 to turn this off.

`restartEveryHours` (dedicated servers only, 0 = off) warns players 30, 15, 5 and 1 minutes ahead and then shuts the server down. Run the server under a tool that starts it again (a service, a scheduled task or your host's panel).

## Tuning in Workbench

Everything below lives as attributes on the game mode entity in `Worlds/Ashfall_Arland_Layers/default.layer` and can be changed in Workbench:

| Component | What you can tune |
| --- | --- |
| `ASH_FreshSpawnComponent` | beach spawns, stripping the loadout, starting items |
| `ASH_LootManagerComponent` | spawn radius, items per building, respawn and cleanup times, world cap |
| `ASH_ZombieManagerComponent` | zombies per player, world cap, spawn and despawn distances, gunshot range, drop chance |
| `ASH_HumanityManagerComponent` | murder penalty, bandit kill reward, recovery per minute |
| `ASH_VehicleManagerComponent` | civilian, military, helicopter and boat counts, fuel range, refill interval (the vehicle list is `tools/vehicle_table.py`) |
| `ASH_CrashSiteManagerComponent` | interval, lifetime, number of sites, loot per site |
