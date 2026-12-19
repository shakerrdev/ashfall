# Ashfall roadmap

Updated 19 December 2026. **Done** means the feature is implemented in code. In-game and multiplayer checks are still pending unless noted. **Partial** means some work remains. **Missing** means the feature is still open.

P1 covers quick wins, P2 covers core systems and P3 covers larger additions. Effort ranges from S for a small code change to M for work involving prefabs or UI and L for larger systems or models. See the [source guide](origins-wiki/sources.md) for reference tags.

## P1 quick wins

| # | Item | Status | Effort | Source |
|---|---|---|---|---|
| 1 | ✅ Humanity levels: survivor 2000-2900, hero L1-L4 at 2900/6500/15000/25000, bandit L1-L4 below 2000/-6500/-15000/-25000 | done | S | [O:Humanity System] [J:294] |
| 2 | ✅ Official kill table by killer/victim faction and level (survivor kills survivor -500, kills bandit +400 x level, hero kills bandit +300 x level, ...) instead of flat -2000/+500 | done | S | [O:Humanity System] |
| 3 | ✅ Zombie kills give humanity (survivor +20, hero L1 +15, L2 +8, L3 +3, bandit +5, L4 0), applied every 15 kills | done | S | [O:Humanity System] |
| 4 | ✅ Death changes humanity (hero L1-L4 -200/-500/-800/-900, bandit +300/+600/+800/+900, beyond ±35000 ±1800) | done | S | [O:Humanity System] |
| 5 | ✅ Humanity HUD: faction icon with level shown as stars (hero) or crosses (bandit), always on screen | done | S | [O:Humanity System] |
| 6 | ✅ Kill message to the killer: "<victim> killed by <killer> using <weapon> from <m>" | done | S | [G:joenilan .../server_playerDied.sqf] |
| 7 | ✅ House rules from the official wiki: need hero/bandit level N for house level N, one house per level across both factions, no building within 150 m of towns | done | S | [O:Base Building] |
| 8 | ✅ Sleeping in your house restores blood, less each time | done | S-M | [O:Sleeping] [F:en/Blood] |
| 9 | ✅ Big jerry can: craft from 4 jerry cans + old rope (keeps fuel), 80 L | done | S | [O:Finding Fuel] |
| 10 | ✅ Drain fuel from vehicles into an empty jerry can | done | S | [O:Finding Fuel] |
| 11 | Hatchet and pickaxe can break while harvesting (1.7) | partial (camp shovel and mining pick can break. Hatchet still open) | S | [W:wikigg] [O:Mining Materials] |
| 12 | Harvest 15 wood piles per hatchet use (W stops), rocks only at mine sites with a pickaxe | partial (mining pick works near granite. Camp shovel gives three piles by default. Hatchet and movement cancellation pending) | S-M | [O:Mining Materials] |
| 13 | ✅ Zombies can knock you unconscious below 9000 blood | done | S | [F:ru/Нечисть] |
| 14 | ✅ Surrender action (drop weapons, hands on head) and tie up a surrendered/unconscious player with old rope; untie, try to untie yourself (90% with knife) | done | M | [J:294] |
| 15 | ✅ Unboiled water / opened cans can poison; activated charcoal cures; boil water at a fire | done | M | [J:400] [O:Finding Fresh Water] |
| 16 | ✅ Houses deleted if not unlocked+locked for 14 days | done | S | [O:Base Building] |

## P2 core Origins systems

| # | Item | Status | Effort | Source |
|---|---|---|---|---|
| 20 | Real house build flow: cement mixer item, blueprints per level, foundation stage, wait for restart, materials per stage into the house inventory, lock stage with 4-6 digit PIN, "Lock House, Close Doors" | partial (L1-L3 blueprints deploy a mixer, persistent deliveries, restart gate and 4-6 digit PIN. Locking requests door and gate closure. Separate mixer item and free-form inventory open) | M-L | [O:Base Building] [S:steam-de] |
| 21 | Building materials: rocks (mining sites), wood piles, cement bags, reinforcing material (has), cinder blocks, limestone/reinforced wood produced by L2 houses, short/long planks, scrap connectors, metal supports, screws, battery, code lock | partial (granite mining, firewood, cement, reinforcement, block packs, batteries and code locks. L2 workshops produce limestone and reinforced wood for block crafting. L4 supplies open) | M | [O:Crafting Building Supplies] [F:en/Building Supplies] |
| 22 | House storage capacities L1 500/15/5, L2 500/30/10, L3 500/55/15, L4 580/70/16 | partial (L1-L3 storage wired, native save and multiplayer tests pending. L4 limits defined for future mansion) | M | [O:Base Building] |
| 23 | L2/L3 houses in game (exported, not seen in game yet), L3 garage extension (stages 5-8), L4 mansion | partial (L2 and L3 main-house paths wired, runtime checks pending) | L | [F:en/Houses] |
| 24 | Garages (small after L1, large after L3) that store vehicles | missing | L | [F:en/Garages] |
| 25 | Fences and gates: wooden, reinforced, dirt fence with firing hole (excavator), upgraded dirt fence, gate with PIN, upgraded gate; green/red silhouette placement | partial (house yard fence only) | M-L | [O:Base Building] [F:en/Fortifications] |
| 26 | Excavator: build dirt fences/gates, demolish buildings with a wrecking-ball marker | missing | L | [O:Base Building] [S:survival-sandbox] |
| 27 | ✅ Bury and recover a safe with a 4–6 digit PIN. Exposed safes are public. Packable crates hold 75/20/7 and camping tents hold 50/10/5. Tents support sleep. Native save and multiplayer checks pending. | done | M | [O:Placing a Safe/Storage Box] [O:Sleeping] |
| 28 | [Vehicle locks](vehicle-locks.md) with a battery, code lock, circuit and PIN. Decoder bypass | partial (wheeled vehicles and helicopters support installation, locking, unlocking and decoding. Gearbox stands in for missing avionics. Multiplayer and save checks pending) | M | [O:Locking/Unlocking Vehicles] |
| 29 | ✅ Hidden crates roll a 50% chance of one electrical circuit per restart. Carried radios signal within 100 m even after looting. [Cache checks](circuit-caches.md) | done | M | [F:en/Electrical Circuit] [J:379] |
| 30 | Diseases: flu from cold (antibiotics), food poisoning (charcoal), blood infection from unsterile bandaging/transfusion (antiseptic prevents, blood bag with antibiotics cures), zombie virus, Ivan virus; illness tester | partial (cold-related flu, food poisoning, generic infection and single-use self-test in medical loot. Test reports infection, then flu, then poisoning in priority order. Distinct viruses and blood infection pending) | M-L | [J:400] [O:Healing Wounds & Broken Bones] |
| 31 | Broken legs with morphine timer and splints (homemade/medical) | partial (vanilla) | M | [O:Healing Wounds & Broken Bones] |
| 32 | Zombie body actions for cloth bandages, zombie parts and samples. [Salvage rules](salvage.md) | partial (all three actions share one attempt per body. Carried books, bayonets and standard dressings stand in for learned skills, cutting tools and cloth-specific infection risk) | M | [J:302] [O:Healing Wounds & Broken Bones] |
| 33 | Dr. Ivan / Patient Zero: rare tough zombie in a yellow coat, ~128k blood, drop table (tools, rare blueprints) | missing | M | [O:Dr. Ivan] [F:en/Doctor Ivan] |
| 34 | Hero/bandit skins per level (all-in-one), female characters, character select (gender, hair) | partial (hero/bandit respawn perks only) | L | [O:Clothing System] [W:wikigg] |
| 35 | Hunting: cows 6, sheep 4, goats 2, boars, rabbits; gut with knife; cook at fire | missing (no animals on Arland?) | M | [O:Hunting & Looking For Food] |
| 36 | Rodina fuel truck with hose (620 L) | missing | M | [O:Finding Fuel] |
| 37 | Painting vehicles (6 colours, 5 cans) and stencils | missing | M | [O:Painting Vehicles] |
| 38 | Friends system via walkie-talkie (names over heads within 1600 m, map markers) | missing | M | [O:Friends System] |
| 39 | Carry weight bar: heavy load causes passing out or broken legs | missing | M | [O:New to Origins] |
| 40 | Medical box (6 medical items), two primary weapons, armour plates (police vest, ceramic/steel/Kevlar -33/-44/-55%) | missing | L | [O:New to Origins] [F:en/Building Supplies] |
| 41 | Helmets: 95% headshot protection from pistols/SMGs | missing | S-M | [O:Clothing System] |
| 42 | [Legacy Mode](legacy.md) with an action wheel, Gear window and configurable slot limits | partial (local Arland checks passed with Legacy on and off. Dedicated multiplayer, simultaneous transfers and save recovery remain open) | L | [Arland playtest](legacy.md#arland-playtest) · [Test record](legacy-status.md#test-record-and-remaining-release-gates) |

## P3 bigger content

| # | Item | Status | Effort | Source |
|---|---|---|---|---|
| 50 | Salvation City / Sector B: walled AI town, mercenaries, mayor (stronghold/L3 blueprints), loot Urals, DC-3 | missing | L | [F:en/Salvation City] [O:Sector B] |
| 51 | Dr. Ivan's lab: hidden underground lab with ~15 scientist AI, PDA, antidote | missing | L | [J:392] [F:en/Ivans lab] |
| 52 | AI missions with PDA tracker (key 7): ambushes, convoys, heli crashes, sieges; reset every restart | missing | L | [F:en/Missions] [O:New to Origins] |
| 53 | AI helicopter patrols (2 UH-1H) hunting players | missing | M | [J:305] [F:ru/Нечисть] |
| 54 | Trader / Tanker Exchange: barter only, safe zone, stock refresh every 30 min, gunsmith Igor | missing | L | [F:en/The Tanker Exchange] [J:396] |
| 55 | Skills: medic and mechanic books, practice up to 100 times, crafted morphine/blood bags/bandages, better repairs | missing | L | [F:ru/Навыки/Умения] |
| 56 | Electro nests on power pylons with helipad | missing | L | [O:Base Building] [F:en/Nested Houses] |
| 57 | Stronghold (clan castle, 23 stages, church prayer ±1000 humanity, barracks outfits, well, spawn in base) | missing | L | [S:steam-de] [F:en/Stronghold] |
| 58 | Watchtowers WT1-WT4 and monuments | missing | L | [F:en/Watchtowers] [F:en/Monuments] |
| 59 | More survivor-made vehicles: Scrap Bus, Scrap APC, Bathmobile, Nautilus submarine, rafts, Flying Fortress, folded bike/boat | partial (Scrap Buggy, Praga) | L | [F:en/Vehicles] [O:Crafting Bicycles & Boats] |
| 60 | Mutants/aliens in a dead forest survivor camp, ghosts, The Tomb (King Solibor's sword) | missing | L | [J:304] [J:404] [N:pcgamer-1.7.7] |
| 61 | Spawn selection with PvP-zone percentages; spawn in base (L4 house/stronghold) | partial (beach spawns) | M | [F:en/Taviana Towns and Cities] [S:steam-de] |
| 62 | ✅ Lit campfires protect sleeping players from zombie targeting at night during timed house or tent rest. | done | M | [W:wikigg] |
| 63 | ✅ [Vehicle recovery](vehicle-locks.md#vehicle-recovery) with native mass-based group flipping and one salvage reward per destroyed car, helicopter or active crash site | done | M | [W:wikigg] |
| 64 | ✅ Arland runs at 6× speed for a four-hour day and night cycle. Matching restarts require a host relauncher and `restartEveryHours` set to 4. [Server setup](server.md) | done | S | [O:New to Origins] [W:wikigg] |

## Already matching Origins (for reference)

Survival stats with 12000 blood, food, water, temperature, infection; loot tables; zombies with noise/sight aggro and hordes; humanity start 2500 with recovery below 2500; hero/bandit perks; abandoned damaged vehicles (Origins vehicles start damaged [N:gamestar]); helicopter crash sites; Scrap Buggy with plow; Praga Copter; L1 hero/bandit houses as Blender models with keypad, fence, hedgehogs; house code lock; campfires; canteens and wells; restarts with warnings; persistence.
