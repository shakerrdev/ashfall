# Humanity, heroes and bandits

## Levels

Survivor start value is 2500 humanity [F:en/Humanity] [G:joenilan @dayz_1.origins.tavi/addons/dayz_server/compile/server_playerDied.sqf] (`getVariable["humanity",2500]`).

| Level | en/Humanity | en/Building | en/Humanity System | Salvation FAQ |
|---|---|---|---|---|
| Hero 1 | > 2900 | 2900+ | 2900-6499 | +2900 |
| Hero 2 | > 6500 | 6500+ | 6500-14999 | +6500 |
| Hero 3 | > 15000 | 15000+ | "50000" (typo) | +15000 |
| Hero 4 | > 25000 | 20,000+ | - | - |
| Bandit 1 | < 2000 | 2000 or less | 1900 to -2000 | -2900 |
| Bandit 2 | < -6500 | -6500 or less | -2000 to -6499 | -6500 |
| Bandit 3 | < -15000 | -15000 or less | -6500 to -14999 | -15000 |
| Bandit 4 | < -25000 | -20,000 or less | - | - |

Sources: [F:en/Humanity] [F:en/Building] [F:en/Humanity System] [S:salvation-faq] [S:steam-de] (German guide: L1 > 2900 / < -2000, L4 > 25000 / < -25000).
Conflicts: bandit L1 is "below 2000" in two en pages and "-2000" in the German Steam guide and -2900 in the Salvation FAQ (server-specific). Hero/bandit L4 is 25000 in [F:en/Humanity] and [S:steam-de], 20000 in [F:en/Building]. Most sources agree on 2900 / 6500 / 15000 / 25000 for heroes and 2000 / -6500 / -15000 / -25000 for bandits.

Below 2500 humanity regenerates slowly up to 2500 [F:en/Humanity].

## Gaining and losing (tested values marked * were tested in 1.7.6) [F:en/Humanity]

| Action | Humanity |
|---|---|
| Give blood bag | +20* |
| Give bandage | +20* |
| Give morphine | +20* |
| Give painkillers | +99 |
| 10+ zombies within about a minute | +300* |
| Kill Dr. Ivan | about +300 [F:en/Doctor Ivan] |
| Kill bandit L1 / L2 / L3 | +500* / +1000* / +1500 |
| Kill survivor | -100 |
| Kill hero L1 / L2 / L3 | -500* / -1000* / -1500 |
| Kill bandit as a bandit, L1/L2/L3 | -500 / -1000 / -1500 |

- Level 1 bandits lose humanity for every kill; at bandit L2 survivor kills give 0; at bandit L3 survivor kills give humanity. Hero kills always cost the normal amount [F:en/Humanity].
- Dying as a level 2 bandit gives +500; dying as a level 2 hero costs -500 [F:en/Humanity].
- A formula table on the same page (marked by the editors as "False code") gives e.g. bandit kills survivor: -(200-100*banditLevel), hero kills survivor: -(100+100*heroLevel)*heroLevel [F:en/Humanity]. Treat as unconfirmed.
- [F:en/Humanity System] has partly different numbers: hero L1 kills bandit L1 +300, bandit L2 +600; bandit L1 kills bandit L1 -400, bandit L2 kills bandit L1 -200; survivor kill -100 for bandits.
- Server code applies a humanity change sent by the client on death to the killer (`_humanity + _humm_s`) and broadcasts "<victim> killed by <killer> using (Weapon:<weapon>) from (Distance:<m>)" as a title text to the killer [G:joenilan .../compile/server_playerDied.sqf].
- Database stores Humanity, KillsZ, HeadshotsZ, KillsH (hero/human kills), KillsB (bandit kills), distanceFoot, duration (minutes alive), Generation (lives) [G:joenilan sqlfile/dayz_origins.sql].

## Skins

Survivors get a random skin from 12 models (Survivor2/4/8 and variants) [G:joenilan .../compile/server_playLogni.sqf]. Heroes have Hero1_x (7), Hero2_x (5+1), Hero3_x (6) skins, bandits Bandit1_x, Bandit2_x (5), Bandit3_1, Bandit_S; women have 6 survivor, 6 hero and 6 bandit skins (`ori_vil_woman_<type>_<n>`) [same file]. So each hero/bandit level gets its own outfit set, and there are female characters.
GameStar notes players get random, partly odd skins [N:gamestar].
Ghillie suit looks different by humanity: bandits keep their own trousers, heroes get a full ghillie with black boots [F:en/Customization].

## German and Russian wiki additions

- Start 2500. Killing a hero or survivor as a survivor makes you a bandit at once (2000). Killing a bandit as a survivor gives +400 [F:de/Humanity]. Amounts depend on the victim's level.
- Russian wiki (1.7.9.5 change) [F:ru/Герои и бандиты]: giving painkillers +20 (en says +99). Killing 15 zombies within 2-3 min gives humanity that falls with your level: survivor +300, hero L1 +225, L2 +120, L3 +45, L4 0, bandit L1-3 +75, bandit L4 0.
- Death [F:ru/Герои и бандиты]: hero L1 loses 200, bandit L1 gains 200; hero L2 loses 500, bandit L2 gains 500.
- Each level changes the player's skin [F:ru/Персонажи]. On respawn you pick a starting character (own backstory, gender, look) and a spawn town or random [F:ru/Персонажи].
- Heroes run faster than zombies, bandits and survivors (so Dr. Ivan cannot catch them) [F:de/Dr. Ivan Hofman].

## Skills (1.8) [F:ru/Персонажи] [F:en/Building Supplies] [F:en/Medical Equipment]

Version 1.8 added character progression with two skills: Medic and Mechanic. Skill is gained from books and scientific literature (Sabina library, parliament, museum, Ivan's institute) and from actions (unknown pills). Medic skill lets you combine half-dose pills and make better splints. Details on the Russian page "Навыки/Умения" (to be read).
- Level 4 is ≥ 30000 / ≤ -30000 on [S:survival-sandbox] (others: 25000).
- Stronghold church: praying gives +1000 humanity as a hero, -1000 as a bandit [S:steam-de].

## Japanese wiki: full kill table (v1.8) [J:294]

Level thresholds: hero L1 > 2900, L2 > 6500, L3 > 15000, L4 > 25000; survivor = 2500; bandit L1 < 2000, L2 < -6500, L3 < -15000, L4 < -25000. Healing others changed humanity up to 1.7.9.5 but no longer does from 1.8.

| Killer | Victim | Humanity |
|---|---|---|
| Survivor | Survivor | -500 |
| Survivor | Bandit Ln | +400 x n |
| Survivor | Hero Ln | -500 x n |
| Bandit L1 / L2 / L3 / L4 | Survivor | -200 / -100 / 0 / +100 |
| Bandit L1 | Bandit L1..L4 | -600 / -1200 / -1800 / -2400 |
| Bandit L2 | Bandit L1..L4 | -400 / -800 / -1200 / -1600 |
| Bandit L3 | Bandit L1..L4 | -200 / -400 / -600 / -800 |
| Bandit L4 | Bandit L1..L4 | -200 / 0 / 0 / 0 |
| Bandit (any) | Hero L1..L4 | -500 / -1000 / -1500 / -2000 |
| Hero L1 / L2 / L3 / L4 | Survivor | -200 / -500 / -1000 / -1700 |
| Hero (any) | Bandit L1..L4 | +300 / +600 / +900 / +1200 |
| Hero (any) | Hero L1..L4 | -500 / -1000 / -1500 / -2000 |

Zombie kills (counted per 15 kills, so a survivor gets +300 at the 15th kill): survivor +20 each, hero L1 +15, L2 +8, L3 +3, L4 0, bandit L1-3 +5, bandit L4 0. Pure zombie killing gets you from hero L1 to L2 in 240 kills, L3 in another 1065, L4 in another 3345 (4650 without dying).
Death: hero L1 -200, L2 -500, L3 -800, L4 -900, above 35000 -1800; bandit L1 +300, L2 +600, L3 +800, L4 +900, below -35000 +1800.
Buildings vanish together with their contents if the owner does not log in for a certain number of days [J:294].

## Surrender and restraint (1.7.7/1.7.8) [J:294] [F:ru/Припасы]

- Action "Surrender" (key 0 since 1.7.8): drop weapons on the spot and put hands on head; moving ends it, but the weapons stay on the ground.
- 1.7.7 added the MiniVH crossbow with tranquilizer bolts to knock players out instead of killing them, then loot them.
- "Tie survivor" with an old rope on a surrendered or unconscious player (rope is used up). "Untie survivor" frees someone. "Try to untie yourself": 90% with a hunting knife, otherwise a random chance; failing makes you tired and you must wait before trying again.

## Clothing (1.8.2) [J:294]

Dedicated slots: head, face, upper body, lower body, gloves, shoes, 2 accessories; all-in-one skins too. Clothing items spawn in civilian buildings. Mostly cosmetic, but the helmet from military sites cuts pistol and SMG headshot damage by 95%. Items are male, female or unisex.

## Friends [J:294]

With a walkie-talkie in the tool slot, right-click it to add a friend; both have to add each other; friends see each other on the map.

## Official wiki [O:Humanity System] [O:Bandits] [O:Heroes] [O:Survivors]

Same kill/zombie/death tables as [J:294] (the Japanese page is a translation). Bands: survivor 2000-2900; bandit L1 2000 to -6500, L2 -6500 to -15000, L3 -15000 to -25000, L4 -25000 to -35000; hero L1 2900-6500, L2 6500-15000, L3 15000-25000, L4 25000-35000. Zombie kill humanity: bandit L1-L3 +5 each, L4 0. Zombie count and humanity update on screen every 15 kills. NPC kill humanity is a server setting. Skins are random per level from all-in-one skin sets (female and male, several per level).
