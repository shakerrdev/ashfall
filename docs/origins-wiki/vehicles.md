# Vehicles

Storage is items / weapons / backpacks.

## Vehicle list from the 1.7.1 server database [G:joenilan sqlfile/dayz_origins.sql]

`object_classes` gives Chance, MaxNum, Damage and part damage per class. Origins-specific classes (prefix `rth_`/`ori_`/`origins_`): rth_ScrapBuggy (max 13, parts include `front_plow`), rth_scrapbus (14; front_plow, wheel_guards, window_guards, windshield_guard), rth_ScrapApc (31), rth_copter_green (5), rth_copter_yellow (6) (Praga copters), rth_raft (15), rth_raft_small (14), rth_amphicar (15), origins_bathmobile (15), ori_p85_cucv / p85_cucv_pickup, ori_vil_volvo_fl290 (fire engine), ori_vil_truck_civ/civ1/civ2, ori_vil_lublin_truck, DC3 (1).
Armour parts `front_plow`, `wheel_guards`, `window_guards`, `windshield_guard` exist on the scrap bus, CUCVs, trucks, fire engine and bathmobile = "reinforceable" vehicles.
Base-game vehicles in the same table: ATV, hatchback, Datsun/Hilux pickups, fishing boat, Ikarus bus, old bike, S1203, Skoda (3 colours), tractor, TT650, UAZ, UH1H, Ural civil, V3S, Volha (+limo), PBX, AN2, car sedan, Lada (3), LandRover, Mi17 (civil + military), MMT bike, old moto, SUV, small boats, towing tractor, VW Golf, AH6X Little Bird, Pickup PK, UAZ MG, Zodiac.
Spawned vehicles start damaged (`Damage` 0.05 plus random part damage) and must be repaired [N:gamestar].

## Ashfall: Armored SUV (SUV MG)

The SUV MG is Bohemia's own Arma 2 PMC Armored SUV (`ArmoredSUV_PMC`: 2009 Chevy Suburban, M134 minigun on a roof ring, gull-wing shields). Ashfall ports that exact model from Bohemia's Arma Licensed Data Pack (APL: credited, non-commercial, Arma games only), instead of rebuilding it by hand. It has the original body, textures, collision shapes and wheels. The minigun is a working turret: the ring turns 360 degrees, the gun swivels on its pintle, it fires 7.62 mm at 3000 rounds a minute from a 2000-round belt (rare military and crash loot), and the barrels spin while firing. Like the original, the gun can be lowered into the car and the shields folded into a hatch cover; while it's closed nobody can take the gun. Arma 2 never cut a hole under the ring, so Ashfall cuts one through the roof and headliner. Status: exported and seen in game on 2026-12-15: textures, wheels, turret and gunner seat work. Still open: no belt is loaded at spawn, the gunner's hands miss the grips, and firing, barrel spin and the lowering gun are untested. How it was done: `docs/a2port.md`.

## Every vehicle and its Ashfall status [G:joenilan sqlfile/dayz_origins.sql] [F:en/Category:Vehicles] [F:ru/Категория:Транспорт]

Spawn counts are `object_spawns` rows in the 1.7.1 server database (fixed spawn points). Classes without a count were added after 1.7.1.

| Vehicle | Arma 2 classes | Spawns (1.7.1) | Ashfall |
|---|---|---|---|
| SUV (black) | SUV_Special | 10 | missing: mod SUV pack (5EE8436695761AEB) |
| SUV MG | later version [F:ru/Для выживания] |  | ported (original Arma 2 PMC Armored SUV), in game, gun and hatch still being tested |
| Ikarus bus | Ikarus, Ikarus_TK_CIV_EP1 | 13 | missing: Zagorus Bus mod (6AD91AF2678D5971) |
| Scrap Bus | rth_scrapbus | 14 | missing: own model (on the bus mod) |
| Scrap APC | rth_ScrapApc | 31 | missing: own model |
| Scrap Buggy | rth_ScrapBuggy | 24 | done (own model) |
| Bathmobile | origins_bathmobile | 2 | own model, exported, not seen in game yet |
| Amphicar | rth_amphicar | 15 | missing: own model |
| Praga Copter green / yellow | rth_copter_green, rth_copter_yellow | 11 | done (own model) |
| Raft / small raft | rth_raft, rth_raft_small | 29 | missing: own model |
| Car (Skoda 105, 4 colours) | Skoda, SkodaBlue, SkodaGreen, SkodaRed | 11 | done (S105) |
| Old hatchback / sedan | car_hatchback, car_sedan | 6 | done (T601) |
| Lada (incl. LM police, white) | Lada1, Lada1_TK_CIV_EP1, Lada2_TK_CIV_EP1, LadaLM | 14 | done (V2101) |
| GAZ Volga / Volga limo | Volha_2_TK_CIV_EP1, VolhaLimo_TK_CIV_EP1 | 9 | missing: mod Zagoria 89 GAZ Volga (6ACAF5CE63F8775C) |
| VW Golf | VWGolf | 4 | missing: mod Golf II (6B0C2F4E9A71D358) |
| Hilux pickup (open/covered) | hilux1_civil_1_open, hilux1_civil_2_covered, hilux1_civil_3_open_EP1 | 15 | missing: mod Toyota 1983 REVAMPED (5E4C888BB557C51E) |
| Datsun pickup (open/covered) | datsun1_civil_3_open, datsun1_civil_2_covered | 10 | missing: same Toyota mod or own |
| Pickup PK | Pickup_PK_DZ | 3 | missing: Toyota mod + PKM |
| CUCV pickup / M1008 | p85_cucv_pickup, ori_p85_cucv | 9 | missing: own or mod |
| Land Rover | LandRover_CZ_EP1, LandRover_TK_CIV_EP1 | 3 | missing: mod Phoenix Studios Defender (65EAEC3425A6A613) |
| UAZ (incl. unarmed, MG) | UAZ_RU, UAZ_Unarmed_TK_EP1, UAZ_Unarmed_TK_CIV_EP1, UAZ_MG_DZ | 21 | done (UAZ) |
| S1203 van | S1203_TK_CIV_EP1 | 3 | done (S1203) |
| V3S | V3S_Civ | 5 | done (Ural stand-in) |
| Ural civil / TK / UN | UralCivil, UralCivil2, Ural_TK_CIV_EP1, Ural_UN_EP1 | 8 | done (Ural) |
| Volvo FL290 fire engine | ori_vil_volvo_fl290 | 6 | missing: own model |
| Civilian trucks | ori_vil_truck_civ, ori_vil_truck_civ1, ori_vil_truck_civ2 | 12 | missing: Kamaz mod or own |
| Lublin truck | ori_vil_lublin_truck | 4 | missing: own |
| Tractor / towing tractor | tractor, TowingTractor | 9 | missing: mod Belarus MTZ 80 (6AAC73AE3938724D) |
| ATV | ATV_CZ_EP1, ATV_US_EP1 | 20 | missing: mod ReforgedZ ATV |
| TT650 / old moto | TT650_Civ, TT650_TK_CIV_EP1, TT650_Gue, TT650_Ins, Old_moto_TK_Civ_EP1 | 23 | missing: mod Africa Twin |
| Mountain bike / old bike | MMT_Civ, Old_bike_TK_CIV_EP1 | 57 | missing: mod WW2_Bicycle |
| UH-1H | UH1H_DZ | 7 | done |
| Mi-17 / Mi-17 civil | Mi17_DZ, Mi17_Civilian_DZ | 11 | done (Mi-8) |
| AH6X Little Bird | AH6X_DZ | 5 | missing: mod MH-6J |
| AN-2 | AN2_DZ | 3 | missing: no mod found |
| DC-3 | DC3 | 1 | missing: mod C47 Dakota |
| Fishing boat | Fishing_Boat_DZ | 7 | missing: own or boat mod |
| PBX / Zodiac / small boats | PBX_DZ, Zodiac_DZ, Smallboat_1_DZ, Smallboat_2_DZ | 7 | missing: RHIB mod (WCS) or own |
| Bimmer M3, Tavilander/Taviander, Ford Transit MG, Polonez 78, Beast, Gaika, Maniac Truck, Excavator, Nautilus, Flying Fortress, Uni Copter, HC3 Merlin, Ka-60, MiG-15, L-39, Sopwith Camel, Yak-42 | later versions [F:en/Vehicles] [F:ru/Транспорт] [F:ru/Летательные аппараты] |  | Gatling Capri: own model, exported, not seen in game yet; rest missing (see docs/vehicle-mods.md) |

## Wiki stats [F:en/<page>]

| Vehicle | Seats | Storage | Armed | Reinforceable | Notes |
|---|---|---|---|---|---|
| AN-2 | 12 | 350/70/5 | no | no | every airfield; gear only from a seat |
| ATV | 2 | 50/10/2 | no | no | flips easily |
| Bathmobile | 2 | 100/10/10 | no | yes | 16 spawns, 5 in Sabina |
| Bimmer M3 | | 50/5/3 | no | yes | 4 spawns: race track, south of Sevastopol, Alexander, Vladimir |
| Buhanka | | 100/10/10 | no | yes | |
| Bus | 24 | | | | 4 of 6 wheels enough; repair 1 engine, 1 fuel tank, 1 scrap metal, 6 wheels, 4 glass |
| Car | | 50/10/2 | | | |
| DC3 | | 500/150/150 | | | only Sector B, needs 2 big jerry cans, 327 km/h, despawns to Sector B every restart |
| Fire Engine (Volvo) | 4 | 150/15/10 | no | yes | |
| Flying Fortress | | 100/10/20 | yes | | helicopter; repair 4 heli motors, 4 rotors, 4 hydraulic pumps, 12 pipes, 12 circuits, 4 fuel tank, 8 scrap, 8 chips, avionics, central carburetor |
| Ford Transit MG | 2 | 120/15/10 | yes (PKM) | yes | |
| GAZ (grey) | 4 | 50/10/2 | | | |
| Gatling Capri 69 | 3 | 100/10/10 | yes | yes | |
| HMMWV | 4 | 150/20/5 | no | no | |
| Hatchback | | 50/10/2 | | | |
| Lada 2105 | | 100/10/10 | no | yes | |
| Lada (decorated) | 4 | 50/10/2 | | | |
| LandRover MG | | 50/10/2 | yes | yes | |
| Military Offroad | 9 | 50/10/2 | | | |
| Motorcycle | 2 | 5/-/- | | | |
| Mountain bike / old bike | 1-2 | none | | | |
| Nautilus | 8 | 300/50/7 | no | no | scrap submarine; dives; Vladimir harbour, north of Kryvozhopol, Romanov, Baranovka coasts |
| Off-road (tan) | 4 | 50/10/2 | | | |
| Offroad MG | 3 | 150/20/2 | yes | no | |
| Praga Copter | 4 | 80/50/5 | | | survivor-built, 240 km/h, 1000 L |
| Scrap APC | 5 | 70/15/6 (was 500 items before 1.7.8) | yes | yes | 65 km/h, 150 L fuel |

## Japanese vehicle records

See [all Japanese vehicle capacities](japanese.md#vehicle-data).

### Praga Copter

The Japanese list calls it the Scrap Helicopter and records two colour variants. It does not specify their colours. The 1.7.1 database names green and yellow and records five and six spawn points respectively. These counts describe the database, not the number visible in a session. [J:369] [G:joenilan sqlfile/dayz_origins.sql]

| Record | Items | Weapons | Backpacks | Seats |
|---|---:|---:|---:|---|
| [Japanese vehicle list](https://w.atwiki.jp/arma2dayz/pages/369.html) [J:369] | 140 | 20 | 6 | Omitted |
| [English Praga article](https://dayz-origins.fandom.com/wiki/Praga_Copter) [F:en/Praga Copter] | 80 | 50 | 5 | 4 |
| [English vehicle list](https://dayz-origins.fandom.com/wiki/Vehicles) [F:en/Vehicles] | 80 | 15 | 5 | 4 |

The English figures are from the Ashfall archive collected on 2026-12-13. The storage figures conflict. The Japanese editors explicitly omitted passenger counts because they were uncertain. The page revision date does not establish a mod version for these values. None of these rows establishes the position of the rear seats. [J:369] [F:en/Praga Copter] [F:en/Vehicles]

**Visual references.** The [front three-quarter screenshot](https://img.atwiki.jp/arma2dayz/attach/369/1351/Praga.jpg) shows a narrow hood, split windscreen, exposed drum floats and a raised dark cap above the rotor. Compare the [archived side view](img/orig_en_praga_helicopter.jpg) for the open space behind the cab and the taper of the frame. The [V3S truck](img/orig_en_v3s.jpg) is a secondary cab reference. [J:369] [F:en/Praga Copter] [F:en/V3S]

Additional gameplay previews show the [hood and lower grille](https://i.ytimg.com/vi/XSOLQ1uZ1DM/hq3.jpg) [V:XSOLQ1uZ1DM] and the [opposite side at night](https://i.ytimg.com/vi/5uxJm0o3wRE/hq2.jpg) [V:5uxJm0o3wRE].

### Other vehicle records [J:369]

Selected storage comparisons in items / weapons / backpacks. Keep these separate from the English table below. [J:369] [F:en/Vehicles]

| Vehicle | Japanese list | English list |
|---|---|---|
| SUV Special | 110/16/6 | 100/10/5 |
| SUV MG | 160/25/4 | 90/15/4 |
| AH6X | 100/20/4 | 70/20/2 |
| UH-1H | 250/20/5 | 250/30/6 |
| Uni Copter | 100/10/3 | 100/10/3 |

The Japanese list gives the V3S 220/50/15 and the Flying Fortress 100/10/20. It dates the Camel, L-39M and MiG-15 additions to 1.8.3 and records two Camel colours. [J:369]

### Stencils in 1.7.9.5 [J:386]

The [Japanese stencil catalogue](https://w.atwiki.jp/arma2dayz/pages/386.html) explicitly marks its lists as incomplete. It records **Fluttershy** for the Praga Copter. This is a stencil entry, separate from the two base colours. The listing gives no Praga paint quantities or illustration. [J:386]

The generic SUV entry lists Flowers, Marijuana, Fire and Pirate. It does not specify which SUV variants accept them. The UH-1H list includes Newspaper, Marine Camo and Melon. Newspaper is listed with five white and three black cans. [J:386]

The guide says multiple patterns can share an inventory name. The description identifies the required paint. Carry the stencil and cans in personal inventory outside the backpack or vehicle. The guide also reports an urban camouflage option using three black and three white cans on some vehicles without a stencil. Applicability to the Praga is unconfirmed. [J:386]

## Vehicle features

- Paint and stencils (1.7.8): about six spray cans per paint job, stencils (Novistrana, Sector B) for patterns [F:en/Customization].
- Vehicle locks from 1.7.9 need an electrical circuit (hidden crates; a radio beeps near them) [F:en/Electrical Circuit].
- EILSC locker (Sector B mayor, ~8%) can crack the lock on any vehicle or gate [F:en/Salvation City].
- Loot does not spawn if you arrive by car; stop 100-200 m away [F:en/Bug List] [F:en/Loot].
- Parts (slots, weight) [F:en/Building Supplies]: car wheel (4, 10 kg), engine parts (4, 20 kg), fuel tank parts (3, 10 kg), main rotor assembly (5, 20 kg), scrap metal (2, 3 kg), windscreen glass (1, 4 kg), airplane engine parts, avionics, helicopter motor, rear rotor, truck fuel tank / engine / wheel, motor oil, motorcycle wheel, bicycle chain/frame/wheel (folded bike), acetone glue, roll of rubber, moto engine parts (folded boat), big jerry can (4 jerry cans + old rope, 80 L, 20 kg), fuel hose [F:en/Fuelhose].

## Full vehicle table [F:en/Vehicles]

Two-wheeled: motorcycle (2 seats, 5 items), mountain bike, foldable bike (takes a backpack slot), old moto.
Cars (seats, items/weapons/backpacks, reinforceable, armed): ATV 2 20/10/2; Bathmobile 2 100/10/10 R; Bimmer M3 2 65/10/3 R; Buhanka 100/10/10 R; Car 4 50/10/2; Ford Transit MG 2 120/15/10 R A; GAZ 4 50/10/2; Gatling Capri 69 3 100/10/10 R A; HMMWV 4 150/20/5; Hatchback 4 50/10/2; Lada decorated 4 50/10/2; Lada 2105 4 100/10/10 R; LandRover MG 80/10/4 A; M1008 CUCV 2 100/10/10 R; Military Offroad 9 50/10/2; Off-road tan 4; Offroad MG 3 90/16/4 A; Old hatchback 4; Pick-Up/Pickup 2 50/10/2; Pickup PK 3 150/20/2 A; Polonez 78 (+Taxi) 4 100/10/10 R; S1203 6; SUV MG 5 90/15/4 A; SUV Special 6 100/10/5; Scrap APC 2 70/15/6; Scrap Buggy 100/10/10 R; Sedan; Taviander 2 75/5/5 R; UAZ 5 50/10/7; UAZ Militia/White 4; UAZ MG 3 90/14/4 A; ZAZ968M 70/10/3 R.
Utility: Excavator 2 120/15/10; Fire engine 4 150/15/10 R; Kamaz 2 100/15/5 R; Lublin truck 2 100/10/10 R; Maniac Truck 150/15/10; Ren Truck 2 150/15/10; Rodina 62 (fuel truck, refuel with fuel hose) 2 110/10/6 R; Scrap Bus 120/20/10 R A; Towing tractor 1; Tractor 2 (position not saved, respawns full and green); Ural civil 12 250/50/15; Ural civil 2 12 200/50/8; Utility truck (+open) 2 250/50/10; V3S 14 220/50/15 R.
Planes: AN2 16 350/70/5; DC3 500/150/150 (respawns on Sector B every restart).
Helicopters: AH6X Little Bird 2 70/20/2; Flying Fortress 5 400/160/10 (tents on it add space) A; HC3 Merlin 150/15/5 (de: 250/100/15, repair 1 engine, 1 main rotor, 2 scrap, 8 glass, 2 on the map [F:de/HC3 Merlin]); Ka60C 250/20/5 A; MH60S 250/50/5 A; MH6J 4 70/20/2; Mi-17 19 250/100/10 A; Mi-171Sh A; Mi-17c 19 unarmed; Praga Copter 4 80/15/5; UH-1H 250/30/6 A (2 M240 door guns, 8 seats, stencils Old School, Newspaper, Marine Camo [F:en/UH-1H]); Uni Copter 1 100/10/3.
Boats: Nautilus 8 300/50/7; PBX 50/10/1; RHIB 11 250/100/10 A; Raft 6 200/50/10; Scrap Ferry 3 120/15/5; Small Raft 3 150/25/4.
Vehicles respawn after restart only if destroyed before it.

Locking a vehicle (1.7.9+) [F:en/Vehicles]: car/truck 1 electrical circuit + 1 battery + 1 code lock; helicopter 3 circuits, 3 batteries, 1 code lock, 3 hydraulic pipes, 2 computer chips.

Details:
- Scrap Buggy: one of the most common vehicles, about 84 mph, open (no doors/glass), weak; repair 1 scrap metal, 4 wheels, 1 engine part, 1 fuel tank part; reinforcing material adds a front plow that makes popping tyres nearly impossible [F:en/Scrap Buggy].
- Taviander: 2 spawns (Sabina entrance, small island airport), 122 mph road / 56 off road, needs 4 wheels, scrap, engine, fuel tank, jerry can; reinforce windows, wheels, plow; one stencil (5 blue, 2 white, 2 red cans) [F:en/Tavilander].
- Polonez 78: skull on the hood, 4 reinforcing materials to fully upgrade [F:en/Polonez 78].
- UAZ DShKM: 95/55 km/h, 100 L, 90/14/4; DShKM can down helicopters and pierce the scrap APC; were on Sector B rooftops, later replaced by M2 tripods [F:en/UAZ-(DShKM)].
- Ural: knocks down trees, 75/45 mph, 6 wheels, mostly at army bases [F:en/Ural].
- de vehicle list also names: Bus with MG, GAZ limo, tank(?) "Tankl", gunner pickup, Polonez black [F:de/Flug-/Fahrzeuge].

## German and Russian additions

- Self-built (craftable) vehicles, each needing special parts: Bathmobile, Classic Capri 69, Scrap APC, Scrap Buggy, Scrap Bus, Scrap Pickup, "Wheeled Titanic" (6-wheel boat) [F:de/Selbstbaubare Fahrzeuge].
- Old (2013) storage numbers: Scrap APC 500/50/50, rafts 500/50/10, fishing boat 500/200/8, Urals 200/50/8 [F:de/Landfahrzeuge] [F:de/Wasserfahrzeuge].
- Helicopters (de): Mi-17 17 seats, 250/100/10, 300 km/h, 1000 L, 600 km range, 2 PKT, repair 1 engine, 1 main rotor, 4 scrap, 3 glass, fuel [F:de/Mi-17 (Zivil/Militär)]; UH-1H 8 seats 250/20/1, 250 km/h, 2 M240, repair since 1.7.7 2 scrap and 3-6 glass; groups of 2-3 Hueys standing in a field are NPC helicopters that ran out of fuel and explode if entered; 2 Hueys on the Sector B airfield can be repaired [F:de/UH-1H Huey]; Little Bird black 70/20/2, 2 inside + 4 outside, 150 km/h, quiet [F:de/LittleBird Black]; Uni Copter 1 seat, 100/10/3, 130 km/h, quiet, ~250 L, repair 1 engine, 1 rotor, 3 scrap [F:de/Uni Copter]; Mi-171Sh armed, 3 guns [F:de/MI-171Sh].
- Russian infoboxes give speeds and repair parts [F:ru/<vehicle>]: Bimmer M3 123/45 km/h, 50 L; Car 103/33, 50 L; Buhanka 8 seats 120/16/10 103/51; Maniac Truck 4 seats 180/35/10 103/51 (truck parts, 3 glass); Gatling Capri 69 6 seats 110/59 with PKT; Ford Transit MG 7 seats 123/40 PKT; Gaika 7 seats 88/56; Beast 96/75 (truck); Excavator 100/15/5; HMMWV 96/59; Old moto 7/1/0 88/58 (motorcycle engine, 2 motorcycle wheels); Taviander 117/49. Typical car repair: 1 car engine, 4 car wheels, 1 spare parts, 1 car fuel tank; trucks use truck engine, 6 truck wheels, truck fuel tank and glass.

## Russian wiki: more vehicles and planes [F:ru/Для выживания] [F:ru/Летательные аппараты] [F:ru/<vehicle>]

- Full list adds: M1030 bike, TT650, Car colours, Gaika, Lada white, Land Rover, VAZ militia/white, VW Golf, UAZ-3151, Colonel truck (tent and fuel), Ural-4320 blue, Beast, Mi17c, Praga green and yellow, a generic "Plane".
- Planes: MiG-15 (Mikhaelov airport hangar, ~490 km/h, 7.62 MG 500 rounds + 3 bombs, repair aircraft engine + spare parts), L-39M (Vladimir airport, ~490, same arms, better clear gunsight), Sopwith Camel (Krasnoznamensk hangar and near Doriyanov, ~200 km/h, needs 200-300 m runway, armed), Yak-42D (Dubovo airfield, ~430 km/h, 120 seats), AN-2 (Dubovo and Krasnoznamensk, ~230 km/h, 12 seats, takes off at 50 km/h), DC-3 (Sector B runway, ~350, back to Sector B every restart). A plane only needs its aircraft engine to fly; avionics and glass do not change performance. Aircraft engines spawn in 3 factories (with avionics, parts, glass).
- Ural civil 250/50/15, 81/51 km/h; TT650 7/1/0, 78/54; SUV MG 5 seats 110/16/6, 123/59, PKT; Scrap Bus 180/20/10, 96/59, PKT, repair truck engine, 4 truck wheels, parts, truck fuel tank.
- Bicycle: assembled from 2 bicycle wheels, takes the backpack slot.

## Official wiki: locking and painting [O:Locking/Unlocking Vehicles] [O:Painting Vehicles]

- Lock a car: engine, hull and fuel tank at least 35% health; screwdriver set + old pliers in tool belt; battery + code lock + electronic circuit; "Install Locker", set a 4-6 digit code; then "Lock Vehicle" / "Unlock vehicle". Locked cars can still be drained and have wheels stolen.
- Lock an aircraft: engine, avionics, main and tail rotor at least 48%; 3 batteries, code lock, electronic circuit, 3 hydraulic pipes, 2 computer chips.
- Decoder + 1 battery: "Crack Locker" on a locked vehicle.
- Paint: 6 colours (red, blue, green, pink, black, yellow), 5 cans of one colour per paint job ("Paint in ... color"); trucks have front and rear parts painted separately. Stencils per vehicle model (e.g. V3S pirate: 5 black + 1 white) via "Special: <stencil name>"; white cans are for stencils. Not every vehicle can be painted.

## Folded bikes and boats

- Folded bike: old hammer, screwdriver set, adjustable wrench in tool belt; 1 bicycle frame, 1 chain, 2 wheels, 1 scrap metal; worn on the back instead of a backpack; "Unfold Bike" / "Fold Bike"; 2 seats, no storage [O:Crafting Bicycles & Boats].
- Folded boat: hunting knife, old pliers, screwdriver set; 2 acetone glue, 1 roll of rubber, 1 moto engine parts, 1 scrap metal; worn as a backpack; "Inflate Boat" in shallow water, needs fuel; 4 people, 50/10/1; deflating loses fuel and cargo left inside [O:Crafting Bicycles & Boats].
