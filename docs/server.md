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
 "humanityHelpReward": 20,
 "survivalDrainRate": 1,
 "toolBreakChance": 0.03,
 "survivalFoodMinutes": 90,
 "survivalWaterMinutes": 60,
 "survivalInfectedBloodLossPerSecond": 3,
 "survivalPondSickChancePerMinute": 0.05,
 "diseaseFluEnabled": 1,
 "diseaseFluColdBelow": 34,
 "diseaseFluChancePerMinuteWhenCold": 0.08,
 "diseaseFluBloodLossPerSecond": 1,
 "diseasePoisoningEnabled": 1,
 "diseasePoisoningHungerMultiplier": 2,
 "diseasePoisoningThirstMultiplier": 2,
 "diseasePoisoningBloodLossPerSecond": 0,
 "diseasePoisoningWearsOffMinutes": 0,
 "waterBoilingRequired": 1,
 "waterUnboiledPoisonChance": 0.25,
 "waterBoilSecondsAtFire": 20,
 "waterWellNeedsBoiling": 1,
 "waterFoundCanteensAreSafe": 1,
 "foodPoisonChanceBakedBeans": 0.03,
 "foodPoisonChanceCannedPasta": 0.03,
 "foodPoisonChanceSardines": 0.02,
 "foodPoisonChanceFieldRation": 0,
 "foodPoisonChanceArmyCrackers": 0.01,
 "foodPoisonChanceDriedMeat": 0.02,
 "foodPoisonChanceSoda": 0.01,
 "zombieKnockoutEnabled": 1,
 "zombieKnockoutBloodBelow": 9000,
 "zombieKnockoutChance": 0.15,
 "houseWaitForRestart": 1,
 "houseAbandonDays": 14,
 "houseTownDistance": 150,
 "houseTownMinBuildings": 8,
 "tentSleepEnabled": 1,
 "sleepDurationSeconds": 10,
 "sleepCampfireProtection": 1,
 "houseSleepEnabled": 1,
 "houseSleepNeedsLock": 1,
 "houseSleepBlood": 6000,
 "houseSleepFalloff": 0.6,
 "houseSleepCooldownMinutes": 30,
 "fuelSiphonEnabled": 1,
 "fuelSiphonLitersPerUse": 20,
 "fuelBigJerrycanEnabled": 1,
 "fuelBigJerrycanCans": 4,
 "woodPilesPerChop": 3,
 "restrainEnabled": 1,
 "restrainSelfUntieChance": 0.1,
 "restrainSelfUntieKnifeChance": 0.9,
 "restrainStruggleSeconds": 30,
 "spawnWithPistol": 1,
 "spawnExtraItems": "",
 "welcomeMessage": "",
 "tipsIntervalMinutes": 20,
 "announceJoins": 1,
 "announceKills": 1,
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

### Diseases, water and food

Origins-style diseases can each be turned off or tuned:

- **Flu** (`diseaseFlu*`): staying below `diseaseFluColdBelow` degrees gives a `diseaseFluChancePerMinuteWhenCold` chance per minute to catch it. You lose `diseaseFluBloodLossPerSecond` blood and don't heal until you take antibiotics.
- **Food poisoning** (`diseasePoisoning*`): hunger and thirst drain faster by the two multipliers, plus optional blood loss. Activated charcoal cures it; with `diseasePoisoningWearsOffMinutes` above 0 it also wears off on its own.
- **Unboiled water**: with `waterBoilingRequired` on, canteens filled at ponds, rivers (and wells, unless `waterWellNeedsBoiling` is 0) hold unboiled water. Each sip has a `waterUnboiledPoisonChance` chance to poison you. Standing at a fire for `waterBoilSecondsAtFire` seconds boils every canteen you carry; purification tablets do it at once. `waterFoundCanteensAreSafe` decides whether canteens found as loot start boiled. Drinking straight from a pond still uses `survivalPondSickChancePerMinute`.
- **Food**: each Ashfall food or drink has its own `foodPoisonChance<Item>` (0 to 1). Defaults follow the Origins food table: closed cans 1-3%, ration 0%.

Zombies can knock you out (`zombieKnockout*`): below `zombieKnockoutBloodBelow` blood each hit has a `zombieKnockoutChance` chance. This only works if the game mode allows unconsciousness.

### Tents and stash crates

Look for packed tents and stash crates in industrial loot. Drop the tent, face a flat clearing and choose **Pitch tent**. Carry a camp shovel, wrench and one firewood. Pitching spends the wood. Empty the tent or crate before packing it. If the kit does not fit, it drops at your feet.

Anyone can use either container. A tent holds 50 general items, 10 weapons and 5 packs. A crate holds 75, 20 and 7. Both use the native world save. Previously placed crates keep their old prefab. Empty, pack and place one again to switch to the new limits.

Rest takes `sleepDurationSeconds` (0–60, default 10). Set it to 0 for instant recovery. Stay within one metre of your starting spot. Losing access, packing the tent, getting into a vehicle or firing while zombie shot detection is active interrupts rest without spending the cooldown.

With `sleepCampfireProtection` enabled, Ashfall zombies ignore a resting player at night within four metres of a lit fireplace. The fire and time of day are checked each second. Other players in camp remain targets. Extinguishing the fire removes protection while rest continues.

Tent sleep uses the same diminishing recovery and cooldown as house sleep. Set `tentSleepEnabled` to 0 to disable tent sleep independently. Resting at full blood leaves the next recovery available.

### Buried safes

Old Safes are rare commercial loot. Drop one on flat, dry ground away from other safes. Carry a camp shovel and a lock battery, choose **Set PIN and bury**, then enter 4 to 6 digits. Placement consumes the battery and keeps the shovel. Each player can place one safe. Remember its location and use a game-only PIN. Server files contain these codes in plain text.

At the mound, use **Dig up and unlock safe** with the shovel and PIN. An exposed safe is public. It stores 150 items, 7 weapons and 2 backpacks. The owner can change the PIN while exposed. Anyone with the PIN and shovel can lock and bury it again. Each operation requires a fresh PIN entry. No house guest access carries over.

Safes use the same paired world save and ownership file as houses. House expiry and house cleanup commands skip safes. An in-game admin can use `#ash safe remove` within 2 m of a single empty safe. Safes cannot be packed.

### House storage

At a finished house entrance, unlock the house and choose **Open storage**. Anyone nearby can access an unlocked house. Lock it again after use. The limits apply to direct inventory entries. A loaded backpack takes one pack slot and its contents stay inside it. Normal engine fit checks still apply.

| House | General items | Weapons | Backpacks |
|---|---:|---:|---:|
| L1 | 500 | 15 | 5 |
| L2 | 500 | 30 | 10 |
| L3 | 500 | 55 | 15 |

House contents use the native mission save. Keep the world save and `profile/Ashfall/houses.json` together. The JSON file alone restores ownership, PINs, deliveries and workshop counts but cannot restore stored gear. Restarting into a fresh world or replacing a destroyed house can lose inventory. Test a save and reload before storing valuable gear. Scheduled shutdown alone does not guarantee a world save.

### Building a house

A blueprint places a mixer and reserves one house slot for its level. It includes the mixer. L1 plans spawn in residential loot, L2 in military loot and L3 at helicopter crashes. Hero and bandit plans require the matching humanity rank. Finish the preceding level first. Old kits and their foundations keep their original build path and remain available to admins.

Unlock the site and choose **Deliver building supplies**. This spends matching items from your inventory permanently, up to the unpaid amount for this stage. Extra items stay with you. Authorized guests can help. **Build stage** reports shortages without spending anything. Carry a camp shovel and a repair wrench for the build. Both tools stay with you. The finished house locks with the same code.

Industrial loot supplies the tools, cement, reinforcing material, masonry, batteries and code locks. Use the camp shovel at trees for wood. Use a mining pick within 4 m of granite for one sack of five rocks. A full inventory drops the sack at your feet. Mining uses `toolBreakChance`. One cinder block pack contains five blocks.

| Stage | Rock sacks | Firewood | Cement | Reinforcing | L3 block packs |
|---|---:|---:|---:|---:|---:|
| 1 | 3 | 25 | 2 | 2 | 1 |
| 2 | 5 | 35 | 4 | 4 | 2 |
| 3 | 6 | 45 | 4 | 4 | 3 |
| 4 | 7 | 55 | 4 | 4 | 5 |

L1 ends at stage 2. L2 and L3 end at stage 4. Only L3 uses blocks. Add one battery and one code lock at stage 2 for L1 and hero L3, or stage 3 for L2 and bandit L3. L3 uses estimated main-house costs based on L2 and excludes the garage. Intermediate stages share the foundation model. Several supply items use temporary prop models.

A finished L2 house stores up to 20 limestone and 20 reinforced wood in its workshop. Each server start adds two limestone and one reinforced wood for heroes, or one limestone and two reinforced wood for bandits. These are site counters. Unlock the house and use **Make five cinder blocks** to spend ten of each for one pack. The official recipe in [Building materials](origins-wiki/materials.md) uses two of each per block. A full inventory leaves the stock untouched.

On dedicated servers, new foundations must wait for the next server restart before stage 2. Reconnecting does not count. Set `houseWaitForRestart` to 0 for immediate building, especially if your server runs continuously. Local play, forced admin placement and later stages skip the wait.

Owners can change the initial four-digit door code to any 4 to 6 digits. Leading zeros count. Guests must enter the new code again. Locking a finished house also tells its doors and gate to close. Check for obstructions before leaving. Unlocking leaves the panels in place.

`houseAbandonDays` removes a player house nobody has opened, locked or supplied for that many days (checked at start and every hour). 0 keeps houses forever.

### Houses, fuel and restraint

- Houses can't be built where `houseTownMinBuildings` or more town buildings stand within `houseTownDistance` m (0 turns the check off).
- "Sleep" in a finished house (locked first, unless `houseSleepNeedsLock` is 0) restores `houseSleepBlood`, multiplied by `houseSleepFalloff` for every earlier sleep in the same life, at most once per `houseSleepCooldownMinutes`.
- With an empty or part-full jerrycan in your inventory, the vehicle's "Check fuel" action also siphons up to `fuelSiphonLitersPerUse` litres into it.
- "Craft big jerry can" on a jerry can lying on the ground turns `fuelBigJerrycanCans` jerry cans (carried or within 2 m) and an Old Rope into an 80 L Big Jerry Can that keeps their fuel.
- Chopping with the camp shovel gives `woodPilesPerChop` firewood.
- `#surrender` (any player) lowers your weapon and lets others "Tie up" you with an Old Rope; unconscious players can be tied up too. Tied players can't move or use weapons. "Untie" frees them; `#struggle` tries alone every `restrainStruggleSeconds` with `restrainSelfUntieChance` (or `restrainSelfUntieKnifeChance` with a knife or bayonet).

`spawnExtraItems` is a comma-separated list of prefabs every fresh spawn also gets, for example `{13772C903CB5E4F7}Prefabs/Items/Equipment/Maps/Map_Paper_01/PaperMap_01_folded.et`.

Humanity, lives and longest life are also kept in `profile/Ashfall/players.json` (every 5 minutes and when a player leaves), so they survive restarts even without native persistence. Set `saveHumanityFile` to 0 to turn this off.

Arland runs at 6x throughout the day and night. One full day takes four real hours from the randomized starting time. To match restarts to that cycle, configure your host to relaunch the server on exit, then set `restartEveryHours` to 4. Each launch rolls a new starting time.

`restartEveryHours` (dedicated servers only, 0 = off) warns players 30, 15, 5 and 1 minutes ahead and then shuts the server down. Run the server under a tool that starts it again (a service, a scheduled task or your host's panel).

## Legacy Mode

The experimental wheel, Gear and inventory rules are off by default. For a test profile set `legacyEnabled` to 1 in `Ashfall/settings.json` and restart. Set it back to 0 and restart to disable. The [operator guide](legacy-status.md#enable-disable-or-tune) covers independent switches, slot counts, cargo access, controls and rollback. See [the Arland playtest](legacy.md#arland-playtest) for the in-game results with Legacy on and off. Use a disposable save until multiplayer and persistence tests pass.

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
