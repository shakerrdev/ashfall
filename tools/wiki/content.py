RENDER = "Ashfall model, Blender render"

VIDEO_SRC = "[F:en/Special:Videos]"


def video(vid, title):
    return [vid, title]


HOUSE_VIDEOS = [
    video("sXtg15SlN5c", "Level 1 house build guide (1.8.3)"),
    video("7FClbxVWLi8", "Level 2 house build guide (1.8.3)"),
    video("KRzdTjMCbNg", "Level 3 house (1.8.3)"),
    video("-3vjgVKXLgU", "Small garage build guide (1.8.3)"),
    video("JNmDJZMDFFY", "All standard houses level 1 to 3 plus garages"),
    video("T26RJ5f_T88", "How to build hero houses (2013)"),
    video("zVc-e7-TH8I", "Stronghold building guide"),
    video("aMU3KhFEwhc", "Stronghold in 1.7.5 (Russian)"),
]
MISSION_VIDEOS = [
    video("6zxacv9B0DU", "Mission: Ambush"),
    video("ht9xJlKfRNg", "Mission: Bandits"),
    video("T3nSzVU6PH0", "Mission: Convoy"),
    video("y9FSXz7-Nr0", "Mission: Dead Bandit Loot"),
    video("JRI80VJPj0o", "Mission: Danger From The Mountain"),
    video("KVEsl9RRo8s", "Mission: Hiding Man"),
    video("Le_gXEMaoYE", "Mission: Pirates"),
    video("vKnwItj68Go", "Mission: Taviana Sniper"),
    video("83HLR53_KJw", "Mission: Helicrash"),
    video("PGmi8rU5DcM", "Mission: Bandit's base"),
    video("W6vca_2dyYQ", "Mission: Deal Of The Century"),
]
WORLD_VIDEOS = [
    video("dwJBel1D-jM", "Dr. Ivan's lab run-through (1.8.3)"),
    video("llafPlxaPDw", "Killing Dr. Ivan, Patient Zero"),
    video("ZUUmP9nUplE", "Origins 1.7.6 cinematic, part 1"),
]

KILL_COLS = ["Survivor", "Bandit 1", "Bandit 2", "Bandit 3", "Bandit 4", "Hero 1", "Hero 2", "Hero 3", "Hero 4"]
HERO_VICTIMS = [-500, -1000, -1500, -2000]
KILL_ROWS = [
    ["Survivor", [-500, 400, 800, 1200, 1600] + HERO_VICTIMS],
    ["Bandit 1", [-200, -600, -1200, -1800, -2400] + HERO_VICTIMS],
    ["Bandit 2", [-100, -400, -800, -1200, -1600] + HERO_VICTIMS],
    ["Bandit 3", [0, -200, -400, -600, -800] + HERO_VICTIMS],
    ["Bandit 4", [100, -200, 0, 0, 0] + HERO_VICTIMS],
    ["Hero 1", [-200, 300, 600, 900, 1200] + HERO_VICTIMS],
    ["Hero 2", [-500, 300, 600, 900, 1200] + HERO_VICTIMS],
    ["Hero 3", [-1000, 300, 600, 900, 1200] + HERO_VICTIMS],
    ["Hero 4", [-1700, 300, 600, 900, 1200] + HERO_VICTIMS],
]

ORIG = {
    "overview": [["end", "Official pictures", ["dayzorigins02", "dayzorigins03", "dayzorigins04", "dayzorigins05", "full_1359024208_salvationcity", "dayz_origins_wiki_banner", "origins17sc2"]]],
    "humanity": [["Skins", "Hero and bandit skins", ["dayzoriginsheroes", "dayzoriginsfemaleheroes", "dayzoriginsbandits", "dayzoriginsfemalebandits"]]],
    "gear": [["Loot", "Loot on the ground", ["lootpile"]], ["Tools", "Tools", ["etool", "toolkit"]]],
    "enemies": [["Dr. Ivan, Patient Zero", "Dr. Ivan", ["dr_ivan"]]],
    "building": [["Placing a foundation", "Mixer, blueprint and lock", ["cementmixer", "blueprints", "item_pin_ui", "item_battery_ui"]]],
    "houses": [
        ["House levels and materials", "The original houses", ["dayzhouseslevel1", "dayzhouseslevel2", "dayzhouseslevel3", "dayzhousesherolevel3", "dayzhousesbanditlevel3", "de:hero_level_3_house", "dayz_origins_1_8_3_level_3_house_thumbnail", "level4house", "ru:house1"]],
        ["Garages", "Garages", ["small_garage", "garage_large"]],
    ],
    "materials": [["Mixer, crane and parts", "Materials", ["cement_bag", "cinderblock_1", "limestone", "rock", "woodpile", "timber", "reinforced_wood", "refinedmaterial", "cementmixer", "crane00", "excavator", "circuits", "circuits_location"]]],
    "bases": [
        ["Electro nests", "Electro nests", ["nestedhouse", "nestedbuildings", "nestlevel1", "nestlevel2", "nestlevel3", "electronest_materials"]],
        ["Strongholds", "Strongholds", ["stronghold", "origins_tribes"]],
    ],
    "fortifications": [
        ["Fences", "Fences", ["wooden_fence", "reinforced_fence", "dirt_fence", "reinforced_mud_dirt_fence", "upgradedwall"]],
        ["Gates", "Gates", ["gate", "gateupgrade"]],
        ["Watchtowers", "Watchtowers", ["watchtower", "wt1", "wt2", "wt3", "wt4"]],
    ],
    "storage": [["Camping tent", "Camping tent", ["camping_tent"]], ["Storage box", "Storage box", ["storageboxbuilt"]], ["Safe", "Safe", ["safe"]]],
    "vehicles": [["Vehicle features", "Paint and stencils", ["vehicle_customization_1", "tavilander_spray_painted"]]],
    "weapons": [["end", "Weapon pictures", ["ak_74", "ak_107", "weapon_akm", "dmr", "makarov_pm", "m9", "g17", "m1911", "revolver", "pdw", "sa_61"]]],
    "places": [
        ["Taviana", "Maps", ["tavianamap", "tavianaterrainmap", "de:taviana_origins"]],
        ["Spawn towns", "Spawn towns", ["mitrovice", "byelov", "kameni", "etanosvk", "seven"]],
        ["Sector B", "Sector B", ["sectorbmap", "dayz_origins_sector_b_patrol_map", "full_1359024208_salvationcity"]],
        ["Dr. Ivan's lab", "The lab", ["ivanslab001", "ivanslab002", "ivanslab003", "ivanslab004"]],
        ["Loot spots", "Loot spots", ["novi_dvor", "racetrack", "sabinabank", "rig"]],
    ],
    "traders": [["The Tanker Exchange", "The Tanker Exchange", ["tankerguy", "tankermap", "howtotanker"]]],
    "missions": [["Mission list", "A mission on the PDA", ["danger_from_the_mountain"]]],
    "lore": [["Sector B and Mayor George", "Mayor George", ["mayor_george_origins"]]],
}

VISUALS = {
    "legacy": [
        {"at": "Browser walkthrough", "kind": "legacy-demo", "title": "Browser preview"},
        {"at": "top", "kind": "arland", "title": "Gear on Arland", "items": [
            ("gear", "Ground loot, equipped weapons and the three groups of personal slots.", False),
        ]},
        {"at": "Arland playtest", "kind": "arland", "title": "Watch the inventory actions", "items": [
            ("backpack", "Swap packs and move a soda into the ALICE pack.", True),
            ("limit", "Fill 12 slots and try to take a fifth cement bag.", True),
            ("drink", "Choose Drink and raise the canteen.", True),
            ("ration", "Choose Eat and use the field ration.", True),
        ]},
        {"at": "Server switch", "kind": "arland", "title": "With Legacy disabled", "items": [
            ("native", "The same addon opens the standard Reforger inventory after a restart with Legacy off.", False),
        ]},
    ],
    "overview": [
        {"at": "end", "kind": "videos", "title": "Watch Origins", "items": [WORLD_VIDEOS[2], HOUSE_VIDEOS[0], WORLD_VIDEOS[0], MISSION_VIDEOS[2]], "note": VIDEO_SRC},
    ],
    "humanity": [
        {"at": "Kills", "kind": "matrix", "title": "Humanity change for a kill", "rowlabel": "Killer", "collabel": "Victim", "cols": KILL_COLS, "rows": KILL_ROWS, "note": "[O:Humanity System] [J:294]"},
        {"at": "Zombie kills and dying", "kind": "bars", "title": "Zombie kills needed to level up as a hero without dying", "unit": "kills", "items": [["Hero 1 to 2", 240], ["Hero 2 to 3", 1065], ["Hero 3 to 4", 3345]], "note": "[J:294]"},
        {"at": "Zombie kills and dying", "kind": "bars", "title": "Humanity change when you die", "unit": "", "items": [["Hero 1", -200], ["Hero 2", -500], ["Hero 3", -800], ["Hero 4", -900], ["Bandit 1", 300], ["Bandit 2", 600], ["Bandit 3", 800], ["Bandit 4", 900]], "note": "[O:Humanity System]"},
    ],
    "building": [
        {"at": "What you can build", "kind": "steps", "title": "From survivor to stronghold", "items": [
            ["Survivor", "Start at 2500 humanity. No house yet, but watchtowers and fences need no level."],
            ["Level 1", "Above 2900 (hero) or below 2000 (bandit): L1 house, then the small garage, which needs the L1 house."],
            ["Level 2", "6500 / -6500 and an L1 house: L2 house, which adds limestone and reinforced wood every restart."],
            ["Level 3", "15000 / -15000 and an L2 house: L3 house with garage extension, then the large garage. At L3 stage 4 a clan leader can start a stronghold."],
            ["Level 4", "25000 / -25000 and an L3 house: the mansion with a built-in garage, a spawn point since 1.8.3."],
        ], "note": "[O:Base Building] [F:en/Garages] [F:en/Stronghold] [S:steam-de]"},
        {"at": "end", "kind": "videos", "title": "Build guides on video", "items": HOUSE_VIDEOS, "note": VIDEO_SRC},
    ],
    "houses": [
        {"at": "House levels and materials", "kind": "grouped", "title": "Materials per house level", "series": ["L1", "L2", "L3", "L4"], "rows": [["Rocks", [40, 105, 210, 300]], ["Wood piles", [60, 160, 320, 0]], ["Short planks", [0, 0, 0, 365]], ["Cinder blocks", [0, 0, 105, 240]], ["Reinforcing", [6, 14, 32, 210]], ["Cement bags", [6, 14, 28, 160]]], "note": "1.8.3 totals. L4 uses planks instead of wood piles. [F:en/Houses]"},
        {"at": "Storage", "kind": "grouped", "title": "House storage", "series": ["L1", "L2", "L3", "L4"], "rows": [["Weapons and tools", [15, 30, 55, 70]], ["Backpacks", [5, 10, 15, 16]]], "note": "Official wiki numbers; items 500 for L1-L3 and 580 for L4. Fandom gives 50 and 75 weapons, 20 backpacks for L3/L4. [O:Base Building] [F:en/House Capacities]"},
    ],
    "house-references": [
        {"at": "end", "kind": "videos", "title": "Reference videos", "items": [
            video("sXtg15SlN5c", "Level 1 house build guide"),
            video("BdOctNsG19o", "Bandit L1 build (front at 760 s)"),
            video("ahjYuDnEDv8", "House level comparison (1.7)"),
            video("Vg5ddf9gZXg", "Hero house level 1 to 3 (German)"),
            video("Cd56TePb2_w", "Bandit L1 (German)"),
        ], "note": "[V:sXtg15SlN5c]"},
    ],
    "health": [
        {"at": "Wounds and broken legs", "kind": "bars", "title": "How long morphine keeps a broken leg working", "unit": "min", "items": [["Regular", 15], ["Type 1 (medic 1)", 25], ["Type 2 (medic 2)", 35], ["Type 3 (medic 3)", 40]], "note": "[O:Healing Wounds & Broken Bones]"},
    ],
    "food": [
        {"at": "Food", "kind": "bars", "title": "Chance of food poisoning", "unit": "%", "items": [["Raw meat", 30], ["Unboiled water bottle", 25], ["Opened can", 20], ["Raw carp", 20], ["Salami sandwich", 10], ["Sandwich", 5], ["Closed sardine can", 2], ["Fried carp", 2], ["Chips", 1], ["Soda", 1], ["Boiled water, BBQ meat, survival pack", 0]], "note": "[J:400] [O:Eating & Drinking]"},
    ],
    "vehicles-data": [
        {"at": "Full vehicle table", "kind": "bars", "title": "Item storage", "unit": "items", "items": [["DC3", 500], ["AN2", 350], ["Nautilus", 300], ["Ural (Civil)", 250], ["Utility truck", 250], ["Mi-17", 250], ["UH-1H", 250], ["RHIB", 250], ["V3S", 220], ["Flying Fortress", 400], ["Raft", 200], ["HMMWV", 150], ["Scrap Bus", 120], ["Scrap Buggy", 100], ["Praga Copter", 80], ["Scrap APC", 70], ["ATV", 20]], "note": "[F:en/Vehicles]"},
        {"at": "Russian wiki: more vehicles", "kind": "bars", "title": "Top speed on road", "unit": "km/h", "items": [["Bimmer M3", 123], ["Ford Transit MG", 123], ["SUV MG", 123], ["Gatling Capri 69", 110], ["Car", 103], ["Buhanka", 103], ["Maniac Truck", 103], ["HMMWV", 96], ["Scrap Bus", 96], ["Beast", 96], ["Old moto", 88], ["Gaika", 88], ["Ural (Civil)", 81], ["TT650", 78], ["Scrap APC", 65]], "note": "Russian wiki infoboxes; Scrap APC from [F:en/Scrap APC]. [F:ru/Для выживания]"},
        {"at": "end", "kind": "videos", "title": "On video", "items": [video("OZUn11T89f4", "Building vehicles (Russian)")], "note": VIDEO_SRC},
    ],
    "places": [
        {"at": "Spawn towns", "kind": "bars", "title": "Spawn towns by PvP zone rating", "unit": "% PvP", "items": [["Mitrovice", 95], ["Byelov", 85], ["Kameni", 75], ["Etanosvk", 65], ["Seven", 25], ["Random coast", 1]], "note": "[F:en/Taviana Towns and Cities]"},
        {"at": "Dr. Ivan's lab", "kind": "videos", "title": "The lab on video", "items": WORLD_VIDEOS[:1], "note": VIDEO_SRC},
    ],
    "enemies": [
        {"at": "Dr. Ivan, Patient Zero", "kind": "videos", "title": "Dr. Ivan on video", "items": WORLD_VIDEOS[1:2], "note": VIDEO_SRC},
    ],
    "missions": [
        {"at": "Mission list", "kind": "videos", "title": "Mission run-throughs", "items": MISSION_VIDEOS, "note": VIDEO_SRC},
    ],
    "releases": [
        {"at": "top", "kind": "timeline", "title": "Origins at a glance", "items": [
            ["1.0", "January 2013", "Taviana 3.0, Salvation City, Patient Zero, survivor-made vehicles"],
            ["1.5", "", "12 zombie types, customisable vehicles, camps and tents, spawn choice"],
            ["1.6", "", "Mining, house building, blueprints, digital locks"],
            ["1.7", "", "Female characters, Bathmobile, salvage and flip vehicles, 14 weapons"],
            ["1.7.5", "", "Strongholds, M40A3"],
            ["1.7.7", "", "Fences and gates, electrical circuit, Flying Fortress"],
            ["1.7.8", "", "Electro nests, ghillie, vehicle paint and stencils"],
            ["1.7.9", "", "Vehicle locks, Tavilander, Bimmer, Beast, new humanity rules; six spawns in 1.7.9.5"],
            ["1.8", "", "Skills and books, melee weapons, big jerry can"],
            ["1.8.3", "", "Spawn in base, the build guides used here"],
        ], "note": "Only 1.0 has a dated source. [W:wikigg] [N:mp1st]"},
    ],
}

RENDERS = {
    "bases": [["top", "Ashfall Stronghold model study", ["ashfall_stronghold_overview", "ashfall_stronghold_stage10", "ashfall_stronghold_drawbridge", "ashfall_stronghold_garage", "ashfall_stronghold_courtyard", "ashfall_stronghold_plan"]]],

    "houses": [["House levels and materials", "Ashfall's own house models", ["hero_l1_wiki", "bandit_l1_wiki", "hero_l2_wiki", "bandit_l2_wiki", "hero_l3_wiki", "bandit_l3_wiki", "hero_l1_interior", "bandit_l1_interior"]]],
    "house-references": [
        ["Hero L1", "Hero level 1", ["hero_l1_wiki", "hero_l1_front", "hero_l1_side", "hero_l1_back", "hero_l1_close", "hero_l1_interior"]],
        ["Bandit L1", "Bandit level 1", ["bandit_l1_wiki", "bandit_l1_pair", "bandit_l1_close", "bandit_l1_interior"]],
        ["Level 2 and 3 as built", "Level 2", ["hero_l2_wiki", "hero_l2_side", "hero_l2_close", "hero_l2_interior", "bandit_l2_wiki", "bandit_l2_side", "bandit_l2_close", "bandit_l2_interior"]],
        ["Level 2 and 3 as built", "Level 3", ["hero_l3_wiki", "hero_l3_side", "hero_l3_close", "hero_l3_interior", "bandit_l3_wiki", "bandit_l3_side", "bandit_l3_close", "bandit_l3_interior"]],
    ],
    "v-suv-mg": [
        ["Ashfall port", "Origins on the left, Ashfall on the right", ["suv_port_compare"]],
        ["Ashfall port", "Lowering the minigun and closing the hatch", ["suv_hatch_sequence", "suv_hatch_open_closed"]],
        ["Ashfall port", "The port from all sides", ["suv_port_front_left", "suv_port_rear_right", "suv_port_side", "suv_port_front", "suv_port_top", "suv_port_turret", "suv_minigun_close", "suv_turret_traverse", "suv_port_push_bar", "suv_port_wheel", "suv_interior"]],
    ],
}

CAPTIONS = {
    "ashfall_stronghold_overview": "Completed stronghold, exterior overview",
    "ashfall_stronghold_stage10": "Stage 10 with walls, towers and upper deck",
    "ashfall_stronghold_drawbridge": "Revised drawbridge and cable mechanism",
    "ashfall_stronghold_garage": "Vehicle route through the garage",
    "ashfall_stronghold_courtyard": "Upper courtyard and raised catwalk",
    "ashfall_stronghold_plan": "Plan view of the revised stronghold",

    "suv_port_compare": "The same car in Origins and as Ashfall's port", "suv_hatch_sequence": "The gun folds down, then the shields close", "suv_hatch_open_closed": "Hatch open and closed, from inside and above",
    "dayz_origins_wiki_banner": "Origins artwork", "origins17sc2": "Weapons added in 1.7", "full_1359024208_salvationcity": "The gate of Salvation City",
    "dayzorigins02": "Scrap Buggy", "dayzorigins03": "Survivor-made raft", "dayzorigins04": "Praga Copter", "dayzorigins05": "Scrap Bus",
    "dayzoriginsheroes": "Hero skins by level", "dayzoriginsfemaleheroes": "Female hero skins", "dayzoriginsbandits": "Bandit skins by level", "dayzoriginsfemalebandits": "Female bandit skins",
    "cementmixer": "Cement mixer", "cement_bag": "Bag of cement", "cinderblock_1": "Cinder block", "woodpile": "Wood pile", "refinedmaterial": "Reinforcing material", "etool": "Entrenching tool", "toolkit": "Toolbox", "crane00": "Crane", "item_pin_ui": "Code lock", "item_battery_ui": "Battery", "circuits": "Electrical circuits", "circuits_location": "Where circuits are found",
    "dayzhouseslevel1": "Hero and bandit house, level 1", "dayzhouseslevel2": "Hero and bandit house, level 2", "dayzhouseslevel3": "Hero and bandit house, level 3", "dayzhousesherolevel3": "Hero house, level 3", "dayzhousesbanditlevel3": "Bandit house, level 3", "hero_level_3_house": "Hero house, level 3", "dayz_origins_1_8_3_level_3_house_thumbnail": "Level 3 house in 1.8.3", "level4house": "Level 4 mansion", "house1": "Level 1 house",
    "garage_large": "Large garage", "nestedhouse": "Electro nest", "nestedbuildings": "Electro nests on pylons", "nestlevel1": "Nest level 1", "nestlevel2": "Nest level 2", "nestlevel3": "Nest level 3", "electronest_materials": "Materials per nest level", "origins_tribes": "Clan stronghold",
    "wt1": "WT1", "wt2": "WT2", "wt3": "WT3", "wt4": "WT4", "gateupgrade": "Upgraded gate", "upgradedwall": "Upgraded dirt fence", "storageboxbuilt": "Storage box", "lootpile": "Loot pile",
    "vehicle_customization_1": "Painted vehicles", "weapon_akm": "AKM", "ak_74": "AK-74", "ak_107": "AK-107", "dmr": "DMR", "m9": "M9", "g17": "G17", "pdw": "PDW", "sa_61": "Sa-61", "makarov_pm": "Makarov PM", "m1911": "M1911",
    "tavianamap": "Taviana, Sector B marked", "tavianaterrainmap": "Terrain map", "taviana_origins": "Full Origins map", "sectorbmap": "Sector B", "dayz_origins_sector_b_patrol_map": "Guard patrols on Sector B",
    "ivanslab001": "Entrance", "ivanslab002": "Lab", "ivanslab003": "Lab", "ivanslab004": "Lab", "dr_ivan": "Dr. Ivan Hofman", "sabinabank": "Bank of Sabina", "rig": "Oil rig", "racetrack": "Race track",
    "tankerguy": "A trader", "tankermap": "Where the tanker is", "howtotanker": "How trading works", "mayor_george_origins": "Mayor George",
}

MAP_LAYERS = [("spawn", "Spawn towns"), ("danger", "Guarded places"), ("trade", "Traders"), ("loot", "Loot and resources"), ("air", "Airfields"), ("mission", "Mission sites")]
MAP_PLACES = [
    ("mitrovice", "Mitrovice", "spawn", 164, 789, "Spawn town rated 95% PvP, 10% survival. Truck factory nearby.", "places#spawn-towns"),
    ("byelov", "Byelov", "spawn", 747, 780, "Spawn town rated 85% PvP, 15% survival.", "places#spawn-towns"),
    ("kameni", "Kameni", "spawn", 387, 265, "Spawn town rated 75% PvP, 25% survival.", "places#spawn-towns"),
    ("etanovsk", "Etanovsk", "spawn", 545, 588, "Spawn town rated 65% PvP, 35% survival. Spelled Etanosvk on the wiki.", "places#spawn-towns"),
    ("seven", "Seven", "spawn", 478, 1067, "Spawn town rated 25% PvP, 75% survival.", "places#spawn-towns"),
    ("sector-b", "Sector B, Salvation City", "danger", 970, 257, "Walled island city with about 50 mercenaries who shoot on sight. Swimming there kills you from cold.", "places#sector-b-salvation-city"),
    ("ivans-lab", "Dr. Ivan's lab", "danger", 653, 683, "Hidden under Sabina. The entrance is the middle of three outhouses by a tall chimney.", "places#dr-ivans-lab"),
    ("survivor-camp", "Survivor camp, Dead Forest", "danger", 108, 366, "Between Vladimir and Boleslava. Very strong aliens instead of zombies. Position approximate.", "places#survivor-camp-in-the-dead-forest"),
    ("isle-krk", "Isle Krk", "danger", 284, 536, "Road link to Novistrana, held by 11 AI soldiers hidden in the trees.", "places#isle-krk-t353-and-the-tomb"),
    ("tanker", "The Tanker Exchange", "trade", 826, 985, "Wrecked tanker by the Taviana zoo. Barter only, no killing inside. Position approximate.", "traders#the-tanker-exchange"),
    ("trader-island", "Trader Island", "trade", 962, 872, "South-east island from 1.8.3, reached by boat or helicopter. Position approximate, read off the official poster.", "traders#trader-island"),
    ("sabina-bank", "Bank of Sabina", "loot", 668, 668, "The only place with old safes. Position in town approximate.", "places#loot-spots"),
    ("novi-dvor", "Novi Dvor military camp", "loot", 355, 811, "Three military trucks and tents with the rarest guns.", "places#loot-spots"),
    ("race-track", "Race track", "loot", 95, 787, "Near Shtangrad. Taviander, Bimmer and motorcycles spawn here.", "places#loot-spots"),
    ("oil-rigs", "Oil rigs", "loot", 722, 105, "Marked as high military, but loot never spawns because you can't arrive on foot.", "places#loot-spots"),
    ("t353", "T353 crash site", "loot", 50, 502, "Crashed airliner on Kres island with the central carburetor for the Flying Fortress.", "places#isle-krk-t353-and-the-tomb"),
    ("vladimir", "Vladimir", "loot", 85, 360, "Factories with watchtower blueprints, and a harbour where the Nautilus spawns.", "fortifications#watchtowers"),
    ("alexander", "Alexander", "loot", 215, 339, "Factories with truck engines, tank trap kits and watchtower blueprints.", "gear#loot"),
    ("branibor", "Branibor", "loot", 330, 914, "Truck factory with truck engines and tank trap kits.", "gear#loot"),
    ("mine-byelov", "Mine above Byelov", "loot", 752, 748, "Mine carts by the cement works. Rocks with a pickaxe. Position approximate.", "materials#gathering-rocks-and-wood"),
    ("martin", "Martin military camp", "loot", 694, 515, "Small chance of a VSS Vintorez.", "weapons"),
    ("dubovo", "Dubovo airfield", "air", 712, 640, "AN-2 and Yak-42 spawn here.", "vehicles/planes"),
    ("krasnoznamensk", "Krasnoznamensk airport", "air", 325, 752, "Sopwith Camel in the hangar, and an AN-2.", "vehicles/planes"),
    ("dalnogorsk", "Dalnogorsk", "mission", 644, 319, "Site of the Dalnogorsk siege mission.", "missions"),
    ("novy-bor", "Novy Bor", "mission", 632, 612, "Site of the Novy Bor siege mission.", "missions"),
    ("npp", "Nuclear power plant", "mission", 407, 908, "The Treblyanka plant Mayor George once ran. NPP convoy mission.", "missions"),
]

PLANNER = {
    "Level 1 house": {"Cement": 6, "Reinforcing material": 6, "Rocks": 40, "Wood piles": 60, "Battery": 1, "Code lock": 1},
    "Level 2 house": {"Cement": 14, "Reinforcing material": 14, "Rocks": 105, "Wood piles": 160, "Battery": 1, "Code lock": 1},
    "Level 3 house": {"Cement": 28, "Reinforcing material": 32, "Rocks": 210, "Wood piles": 320, "Cinder blocks": 105, "Battery": 2, "Code lock": 2},
    "Level 4 mansion": {"Cement": 160, "Reinforcing material": 210, "Rocks": 300, "Cinder blocks": 240, "Short planks": 365, "Long planks": 75, "Metal supports": 36, "Scrap connectors": 40, "Screws": 25, "Tank traps": 13},
    "Small garage": {"Cement": 20, "Reinforcing material": 20, "Rocks": 160, "Wood piles": 160, "Code lock": 1},
    "Large garage": {"Cement": 60, "Reinforcing material": 30, "Rocks": 240, "Wood piles": 240, "Cinder blocks": 100, "Battery": 1, "Code lock": 1},
}
