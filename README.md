# Ashfall

A hardcore survival mod for Arma Reforger, inspired by the classic Arma 2 zombie survival mods.

You wash up with nothing. Keep yourself fed, hydrated, warm and healthy, or bleed out alone in a field.

## Status

Early development. The first milestone is the core survival layer and admin tools, tested on Arland.

| System | State |
| --- | --- |
| Hunger and thirst | in progress |
| Blood (12 000 scale, on top of vanilla blood and bleeding) | in progress |
| Body temperature, wetness, getting sick | in progress |
| Infection and antibiotics | in progress |
| Survival HUD | in progress |
| Admin and debug commands (`#ash`) | in progress |
| Food, drinks and heat pack (canned food, rations, crackers, dried meat, soda; vanilla canteens restore water) | in progress |
| Fresh spawns on a random beach with civilian clothes, a bandage, painkillers and a flashlight | in progress |
| Ashfall Arland scenario | in progress |
| Infected (zombies), loot, persistence | later milestones |

## How it plays

- **Blood** is the vanilla Reforger blood pool shown on a 12 000 scale. Vanilla bleeding, bandages, tourniquets and saline still work. Ashfall adds more ways to lose blood and stops it from regenerating unless you are fed, watered, warm and healthy.
- **Food and water** drain over time, faster when you run or sprint. An empty stomach or empty canteen drains blood.
- **Temperature** sits between 27 °C and 42 °C. Rain, swimming, wet clothes and nights outdoors cool you down. Moving, shelter and vehicles warm you up. Staying cold can make you sick, and hypothermia drains blood.
- **Infection** slowly drains blood until it is cured with antibiotics.

## Dev menu

Admins can press **F6** (rebindable under Ashfall in the keybindings) or use the **Ashfall Dev Menu** button in the pause menu. Q and E switch tabs.

| Tab | What it does |
| --- | --- |
| Player | Live stats of the selected player, heal, reset, god mode, kill, infect, cure, bleed, sliders for blood, food, water, temperature and wetness |
| Teleport | Pick a spot on the map, enter coordinates, go to or bring other players |
| Items | Search Ashfall and vanilla items and spawn them into the inventory or on the ground |
| World | Time, weather, survival drain rate and pause, free camera, Game Master, photo mode |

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
| `#ash god [player]` | toggle god mode (no damage, no stat drain) |
| `#ash kill [player]` | kill |
| `#ash rate <multiplier>` | global stat drain speed, e.g. `10` for fast testing |
| `#ash pause` | pause or resume stat drain for everyone |
| `#ash tp <x> <z> [player]` | teleport to map coordinates |
| `#ash goto <player>` / `#ash bring <player>` | teleport to a player, or a player to you |
| `#ash time <hour>` | set the time of day |
| `#ash spawn <prefab> [count]` | spawn a prefab at your feet |
| `#ash debug` | toggle the local debug overlay |

Players can be given by name (partial match) or player ID.

## Development

See [docs/workbench-setup.md](docs/workbench-setup.md) for loading the mod in Arma Reforger Tools and testing it on Arland.
