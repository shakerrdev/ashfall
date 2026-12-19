# Ashfall

A hardcore survival mod for Arma Reforger, inspired by the classic Arma 2 zombie survival mods.

You wash up with nothing. Keep yourself fed, hydrated, warm and healthy, or bleed out alone in a field.

The [Origins wiki](https://shakerrdev.github.io/ashfall/) collects everything we could find about the mod that inspired Ashfall, with an interactive map, a vehicle browser and a building planner.

## Status

Early development. The first milestone is the core survival layer and admin tools, tested on Arland.

| System | State |
| --- | --- |
| Hunger, thirst, 12 000 blood, temperature, wetness, infection | playable |
| Survival HUD, F7 survivor monitor | playable |
| [Legacy Mode](docs/legacy.md) with the action wheel, Gear and configurable slot limits | tested locally on Arland, [off by default](docs/legacy-status.md#enable-disable-or-tune) |
| Food, drinks, heat pack, firewood campfires, wells | playable |
| Random beach spawns with civilian clothes, a bandage, painkillers, a flashlight and a Makarov with one spare magazine; zombies ignore you for the first minute | playable |
| Loot in houses, sheds and military buildings, cut down to a DayZ Origins style item pool | playable |
| Zombies that chase, hit, cause bleeding and infection | rough, off by default (`zombiesEnabled`) |
| L1–L3 blueprints, deliveries, house PINs and persistence | awaiting game tests |
| Humanity, murders, bandit and hero standing | first version |
| Abandoned low-fuel vehicles in towns | first version |
| Helicopter crash sites with military loot | first version |
| Saving survival stats and humanity (native persistence) | first version |
| Dev menu and `#ash` admin commands | playable |
| Server settings file (`profile/Ashfall/settings.json`) | first version |
| Faster days, short nights, changing weather | first version |

## Required mods

Ashfall uses these Workshop mods for its Origins-era guns. They are dependencies, so the game downloads them with Ashfall. For local builds, subscribe to them in the game first.

| Mod | ID | Adds |
| --- | --- | --- |
| ARMA-RY CORE | 6614B4EBC1A63458 | shared parts the other ARMA-RY mods need |
| ARMA-RY M1911A1 PISTOL | 665B1AF5996EB7AA | M1911A1 |
| ARMA-RY SINGLE-SHOT SHOTGUN | 667338D2FBBCE7AB | single-shot 12 gauge and shell boxes |
| ARMA-RY AK47 ASSAULT RIFLE | 669EFCE1C4C6C864 | AK-47, AKM, AKMS, RPK |
| ARMA-RY M14 BATTLE RIFLE | 663525C5DFA68E7A | M14 |

## How it plays

- **Blood** is the vanilla Reforger blood pool shown on a 12 000 scale. Vanilla bleeding, bandages, tourniquets and saline still work. Ashfall adds more ways to lose blood and stops it from regenerating unless you are fed, watered, warm and healthy.
- **Food and water** drain over time, faster when you run or sprint. An empty stomach or empty canteen drains blood, and being hungry, thirsty or cold makes you tire faster.
- **Temperature** sits between 27 °C and 42 °C. Rain, swimming, wet clothes and nights outdoors cool you down. Moving, shelter and vehicles warm you up. Staying cold can make you sick, and hypothermia drains blood.
- **Zombies** that spot you alert the others within 20 m.
- **Zombie hits** take blood, can start bleeding and sometimes hurt a leg so you limp until you treat it.
- **Infection** slowly drains blood until it is cured with antibiotics. Zombie hits can infect you, and infected players can pass it on to anyone standing close. Coughing makes infected players easier for zombies to notice.
- **Clothing** slows cooling. Lit campfires (light one with firewood) warm you and dry you off, and food eaten by a fire warms you and restores more blood.
- **Hordes** of zombies sometimes head for a random player (every 30 minutes by default).
- **Water** comes from drinks, canteens and wells or water pumps. Use a well to drink and refill every canteen you carry, or crouch in a pond or river. Pond and river water can make you sick, so wells are safer. Purification tablets make it safe for 30 minutes.
- **Firewood** lights a campfire for 20 minutes. A camp shovel cuts more firewood when you use it next to a tree.
- **Blood bags** restore 4000 blood. Find them in hospitals, military bases and crash sites.
- **Houses** use faction blueprints. Look in homes for L1, military areas for L2 and helicopter crashes for L3. Finish the previous level before placing a higher one. Use the blueprint or drop it and choose **Place cement mixer**. The preview shows the finished house. Rotate with the mouse wheel, place with left click or Enter and cancel with right click or Backspace.
- **Construction** starts at the mixer. Unlock the site and choose **Deliver building supplies** to hand over only what the current stage needs. **Build stage** lists missing items. Carry a camp shovel and wrench to finish each stage. On dedicated servers the foundation normally needs one restart before you can continue. See the [building guide](docs/server.md#building-a-house).
- **Buried safes** hold 150 general items, 7 weapons and 2 backpacks. [Set a PIN and bury a safe](docs/server.md#buried-safes) with a camp shovel and lock battery.
- **Camping** lets you pitch a public tent, store supplies and sleep. [Pitching and packing](docs/server.md#tents-and-stash-crates) covers tools and storage limits.
- **House storage** is available at finished L1–L3 entrances. Anyone nearby can access it while unlocked. See [storage limits and save requirements](docs/server.md#house-storage).
- **House access** uses a four-digit initial PIN. The owner can change it to 4–6 digits. Guests need the new code after a change. Houses and partial deliveries are saved in `profile/Ashfall/houses.json`.
- **Stash crates** you place show up on your map until you pack them up (markers are kept until you leave the server).
- **Towels** dry you off when you are wet. They can be reused.
- **Loot** spawns on the floors of houses, shops, pubs, drugstores, farms, sheds, fuel stations and military buildings near players and refills after a while. Weapons come with a magazine or two. Civilian buildings near the coast rarely have guns; head inland or to military sites.
- **Vehicles** sit abandoned in towns with little fuel and damaged parts. Repair kits and jerrycans turn up in sheds, farms, fuel stations and military buildings.
- **Crash sites**: every 45 minutes or so a helicopter wreck with military loot appears somewhere on the map. Look for the smoke, and expect soldier zombies guarding it.
- **Helicopters**: one flyable helicopter (UH-1H or Mi-8) sits somewhere in the open with little fuel and damaged parts. A new one appears when it is destroyed.
- **Stash crates** set up a wooden storage box wherever you use them. Empty boxes can be packed up again.
- **Zombies** roam around buildings near players, soldiers around military sites. They need to see you unless you are close, and see less far at night. Crouching or going prone makes them notice you later, sprinting earlier, and gunshots draw every zombie within 120 m. You are safe from their hits inside a vehicle, but a running engine draws them from twice as far.
- **Humanity** starts at 2 500. Above 2 900 you are a hero, below 2 000 a bandit, with four levels each (hero at 2 900, 6 500, 15 000 and 25 000, bandit below 2 000, -6 500, -15 000 and -25 000). What a kill costs or gives depends on both players' side and level, zombie kills count in batches of 15, and dying moves you back towards the middle. Giving someone a blood bag or antibiotics (look at their chest) gives 20. Heroes regenerate blood faster and respawn with a ration, a canteen and a bandage, bandits with two spare pistol magazines. Press F7 for the survivor monitor: humanity, kills, time alive and how easily zombies can see and hear you.

## Dev menu

Admins can press **F6** (rebindable under Ashfall in the keybindings) or use the **Ashfall Dev Menu** button in the pause menu. Q and E switch tabs.

| Tab | What it does |
| --- | --- |
| Player | Live stats of the selected player, heal, reset, god mode, kill, infect, cure, bleed, sliders for blood, food, water, temperature and wetness |
| Teleport | Pick a spot on the map, enter coordinates, go to or bring other players |
| Items | Search Ashfall and vanilla items and spawn them into the inventory or on the ground |
| World | Time, weather, survival drain rate and pause, loot, zombies, vehicles, free camera, Game Master, photo mode |

## Admin commands

Type in chat. Admin only on servers; open to everyone when playing from Workbench.

| Command | Effect |
| --- | --- |
| `#ash help` | list commands |
| `#ash stats [player]` | print survival stats |
| `#ash heal [player]` | full heal, reset all stats |
| `#ash set <food\|water\|blood\|temp\|wet> <value> [player]` | set a stat (food/water/wet in %, blood 0-12000, temp in °C) |
| `#ash infect [player]` / `#ash cure [player]` | toggle infection |
| `#ash bleed [player]` | add a random bleeding wound |
| `#ash god [player]` | toggle god mode (no damage, no stat drain, zombies ignore you) |
| `#ash kill [player]` | kill |
| `#ash rate <multiplier>` | global stat drain speed, e.g. `10` for fast testing |
| `#ash pause` | pause or resume stat drain for everyone |
| `#ash tp <x> <z> [player]` | teleport to map coordinates |
| `#ash goto <player>` / `#ash bring <player>` | teleport to a player, or a player to you |
| `#ash time <hour>` | set the time of day |
| `#ash spawn <prefab> [count]` | spawn a prefab at your feet |
| `#ash weather <clear\|cloudy\|overcast\|rainy\|dynamic>` | set the weather |
| `#ash reset [player]` | reset survival stats |
| `#ash loot [clear\|debug]` | spawn loot nearby now, remove all loot, or report loot spots |
| `#ash zombies [count\|clear\|toggle]` | spawn zombies near you, remove them, or switch spawning |
| `#ash vehicles` | refill abandoned vehicles |
| `#ash crash [player]` | spawn a crash site near a player |
| `#ash say <message>` | show a message to every player |
| `#ash who` | list online players with humanity, kills and time alive |
| `#ash horde [player]` | send a zombie horde at a player |
| `#ash healall` | heal every player |
| `#ash beach [player]` | send a player to a random beach |
| `#ash kit [player]` / `#ash strip [player]` | give a test kit or empty the inventory |
| `#ash humanity <amount> [player]` | change humanity |
| `#ash debug` | toggle the local debug overlay |

Players can be given by name (partial match) or player ID.

## Development

See [docs/workbench-setup.md](docs/workbench-setup.md) for loading the mod in Arma Reforger Tools and testing it on Arland.
