import json
import pathlib
import shutil
import sys

import wiki_vehicles

ROOT = pathlib.Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
WIKI = DOCS / "origins-wiki"

PAGES = [
    ("README", "Start", "origins-wiki/README.md"),
    ("overview", "What Origins is", "origins-wiki/overview.md"),
    ("humanity", "Humanity", "origins-wiki/humanity.md"),
    ("building", "Building", "origins-wiki/building.md"),
    ("survival", "Survival", "origins-wiki/survival.md"),
    ("vehicles", "Vehicles", "origins-wiki/vehicles.md"),
    ("weapons", "Weapons", "origins-wiki/weapons.md"),
    ("world", "World and lore", "origins-wiki/world.md"),
    ("releases", "Releases", "origins-wiki/releases.md"),
    ("houses", "House references", "references/houses.md"),
    ("roadmap", "Ashfall roadmap", "roadmap.md"),
    ("sources", "Sources", "origins-wiki/sources.md"),
]

RENDER = "Ashfall model, Blender render built from the Origins references"

EXTRAS = {
    "README": {
        "gallery": ["hero_l1_wiki", "bandit_l1_wiki", "hero_l2_wiki", "bandit_l2_wiki", "hero_l3_wiki", "bandit_l3_wiki"],
        "gallery_title": "Player houses",
    },
    "humanity": {
        "scale": True,
        "infobox": {
            "title": "Humanity",
            "rows": [["Start", "2500"], ["Survivor", "2000 to 2900"], ["Hero levels", "2900 / 6500 / 15000 / 25000"], ["Bandit levels", "< 2000 / -6500 / -15000 / -25000"], ["Zombie kill", "+20 survivor, less per hero level"], ["Source", "[O:Humanity System]"]],
        },
    },
    "building": {
        "infobox": {
            "title": "Hero house level 1",
            "image": "hero_l1_wiki",
            "caption": "Large Shed. " + RENDER,
            "rows": [["Needs", "Hero or bandit level 1"], ["Stages", "2 (lock stage 2)"], ["Storage", "500 items, 15 weapons, 5 backpacks"], ["Materials", "6 cement, 6 reinforcing, 40 rocks, 60 wood, battery, code lock"], ["Source", "[O:Base Building]"]],
        },
        "figures": [
            ["## Houses", ["bandit_l1_wiki"], "Bandit house level 1 (Wooden Shed). " + RENDER],
            ["## Garages", ["hero_l3_side"], "Hero house level 3 from the side. " + RENDER],
        ],
        "gallery": ["hero_l1_wiki", "bandit_l1_wiki", "hero_l2_wiki", "bandit_l2_wiki", "hero_l3_wiki", "bandit_l3_wiki", "hero_l1_interior", "bandit_l1_interior"],
        "gallery_title": "Hero and bandit houses, levels 1 to 3",
    },
    "houses": {
        "figures": [
            ['## Hero L1', ["hero_l1_front", "hero_l1_interior"], "Hero L1, front and inside. " + RENDER],
            ['## Bandit L1', ["bandit_l1_wiki", "bandit_l1_interior"], "Bandit L1, front and inside. " + RENDER],
            ["## Level 2 and 3 as built", ["hero_l2_wiki", "bandit_l2_wiki", "hero_l3_wiki", "bandit_l3_wiki"], "Hero L2, bandit L2, hero L3, bandit L3. " + RENDER],
        ],
        "gallery": ["hero_l1_wiki", "hero_l1_front", "hero_l1_side", "hero_l1_back", "hero_l1_close", "hero_l1_interior", "bandit_l1_wiki", "bandit_l1_pair", "bandit_l1_close", "bandit_l1_interior",
                    "hero_l2_wiki", "hero_l2_side", "hero_l2_close", "hero_l2_interior", "bandit_l2_wiki", "bandit_l2_side", "bandit_l2_close", "bandit_l2_interior",
                    "hero_l3_wiki", "hero_l3_side", "hero_l3_close", "hero_l3_interior", "bandit_l3_wiki", "bandit_l3_side", "bandit_l3_close", "bandit_l3_interior"],
        "gallery_title": "All house renders",
    },
    "v-suv-mg": {
        "infobox": {
            "title": "Armored SUV (SUV MG)",
            "image": "suv_port_front_left",
            "caption": "Bohemia's Arma 2 PMC Armored SUV, ported to Ashfall. Blender render",
            "rows": [["Seats", "5 incl. gunner"], ["Weapon", "M134 minigun, 3000 rpm, 2000-round belt"], ["Turret", "360 degree ring, lowers into the car, hatch closes"], ["Mass", "2.7 t"], ["Status", "ported, needs export"], ["Source", "Arma 2 PMC, APL"]],
        },
        "figures": [
            ["## Ashfall port", ["suv_port_compare"], "Left: DayZ Origins. Right: the Ashfall port of Bohemia's original model."],
            ["## Ashfall port", ["suv_hatch_sequence", "suv_hatch_open_closed"], "Lowering the minigun and closing the hatch, posed with the game script's math; the hatch open and closed from below, above and the cargo area."],
        ],
        "gallery": ["suv_port_front_left", "suv_port_rear_right", "suv_port_side", "suv_port_front", "suv_port_top", "suv_port_turret", "suv_minigun_close", "suv_turret_traverse",
                    "suv_port_push_bar", "suv_port_wheel", "suv_hatch_sequence", "suv_hatch_open_closed", "suv_interior", "suv_port_compare"],
        "gallery_title": "Armored SUV port",
    },
}


VIDEO_SRC = "[F:en/Special:Videos]"


def video(vid, title, seconds=None, note=""):
    return [vid, title, seconds, note]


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


def roadmap_counts():
    text = (DOCS / "roadmap.md").read_text(encoding="utf-8")
    counts = []
    section = None
    for line in text.splitlines():
        if line.startswith("## P"):
            section = line[3:].split(" ")[0]
            counts.append([section, 0, 0])
        elif section and line.startswith("| ") and line[2:3].isdigit():
            counts[-1][1] += 1
            if "\u2705" in line:
                counts[-1][2] += 1
    return counts


ORIG = {
    "README": [["top", "From the original mod", ["dayz_origins_wiki_banner", "origins17sc2"]]],
    "overview": [["top", "Origins in pictures", ["full_1359024208_salvationcity", "dayzorigins02", "dayzorigins03", "dayzorigins04", "dayzorigins05"]]],
    "humanity": [["## Skins", "Hero and bandit skins", ["dayzoriginsheroes", "dayzoriginsfemaleheroes", "dayzoriginsbandits", "dayzoriginsfemalebandits"]]],
    "building": [
        ["## Tools and materials", "Tools and materials", ["cementmixer", "cement_bag", "cinderblock_1", "limestone", "rock", "woodpile", "timber", "reinforced_wood", "refinedmaterial", "blueprints", "etool", "toolkit", "crane00", "excavator", "safe", "item_pin_ui", "item_battery_ui", "circuits", "circuits_location"]],
        ["## Houses", "The original houses", ["dayzhouseslevel1", "dayzhouseslevel2", "dayzhouseslevel3", "dayzhousesherolevel3", "dayzhousesbanditlevel3", "de:hero_level_3_house", "dayz_origins_1_8_3_level_3_house_thumbnail", "level4house", "ru:house1"]],
        ["## Garages", "Garages", ["small_garage", "garage_large"]],
        ["## Nested houses", "Electro nests", ["nestedhouse", "nestedbuildings", "nestlevel1", "nestlevel2", "nestlevel3", "electronest_materials"]],
        ["## Stronghold", "Strongholds", ["stronghold", "origins_tribes"]],
        ["## Watchtowers", "Watchtowers", ["watchtower", "wt1", "wt2", "wt3", "wt4"]],
        ["## Fortifications", "Fences and gates", ["wooden_fence", "reinforced_fence", "dirt_fence", "reinforced_mud_dirt_fence", "gate", "gateupgrade", "upgradedwall"]],
        ["## Deployables", "Tent and storage", ["camping_tent", "storageboxbuilt"]],
    ],
    "survival": [["## Loot", "Loot", ["lootpile"]]],
    "vehicles": [
        ["## Vehicle features", "Survivor-made vehicles and paint", ["vehicle_customization_1", "tavilander_spray_painted"]],
        ["## Full vehicle table", "Vehicles", ["atv", "bathmobile", "bimmer_m3", "firetruck", "ford_transit_mg", "gatling_capri_69", "hmmwv_us", "lada_2105", "m1008_cucv", "offroad_mg", "pickup_pk", "polonez_78", "scrap_buggy", "scrap_apc", "scrap_bus", "tavilander", "ural_civil", "utility_truck", "v3s"]],
        ["## Full vehicle table", "Helicopters", ["flying_fortress", "hc3_merlin", "ka60c", "mh6j", "mi_171sh", "praga_helicopter", "uh_1h", "uni_copter"]],
        ["## Full vehicle table", "Boats", ["nautilus", "raft", "small_raft", "scrap_ferry"]],
        ["## Every vehicle and its Ashfall status", "More vehicles from the en/de/ru wikis", ["en:suv_special", "ru:suv_mg_original_abovem", "en:vehicle_bus", "ru:scrap_bus_original_above", "en:tractor", "en:pbx", "en:boats", "de:littlebird", "de:hc3_merlin", "de:hc3_merlin_2", "de:hc3_merlin_3", "de:uni_copter", "de:uni_copter2", "ru:gaika_original_abovem", "ru:kamaz_transport_original_above", "ru:maniac_truck_original_above", "ru:excavator_original_above", "ru:hilux1_civil_3_open_ep1_en", "en:pickup", "en:pick_up", "ru:m1008_cucv", "en:uaz_mg", "en:arma_uaz", "en:military_offroad", "en:off_road_tan", "en:lada_decorated", "en:car", "ru:car_white_original_abovem", "en:polonez_78_taxi", "en:motorcycle", "ru:motorcycle_left", "en:old_moto", "en:old_bike", "ru:taviander", "ru:bimmer_m3", "ru:ford_transit_mg_original_abovem", "ru:gatling_capri_69_original_abovem", "ru:hmmwv_us_original_abovem", "ru:ural_civil_original_above", "en:ural", "ru:nautilus", "ru:atv", "ru:bathmobile"]],
        ["## Russian wiki: more vehicles", "Planes and plane parts", ["ru:camel", "ru:equip_avionics_ca", "ru:equip_ori_motor_samolet_ca"]],
    ],
    "weapons": [["end", "Weapons", ["ak_74", "ak_107", "weapon_akm", "dmr", "makarov_pm", "m9", "g17", "m1911", "revolver", "pdw", "sa_61"]]],
    "world": [
        ["## Map", "Taviana", ["tavianamap", "tavianaterrainmap", "de:taviana_origins"]],
        ["## Spawn selection", "Spawn towns", ["mitrovice", "byelov", "kameni", "etanosvk", "seven"]],
        ["## Salvation City", "Salvation City and Sector B", ["sectorbmap", "dayz_origins_sector_b_patrol_map"]],
        ["## Doctor Ivan", "Dr. Ivan and his lab", ["dr_ivan", "ivanslab001", "ivanslab002", "ivanslab003", "ivanslab004"]],
        ["## Missions", "Mission", ["danger_from_the_mountain"]],
        ["## Other places", "Places", ["novi_dvor", "racetrack", "sabinabank"]],
        ["## The Tanker Exchange", "The Tanker Exchange", ["tankerguy", "tankermap", "howtotanker", "rig"]],
        ["## Lore of Sector B", "Mayor George", ["mayor_george_origins"]],
    ],
}


def video_refs():
    refs = json.loads((WIKI / "img" / "yt_credits.json").read_text(encoding="utf-8"))
    groups = {}
    for key, ref in refs.items():
        groups.setdefault(ref["vehicle"], []).append([key, ref["title"], f"[V:{ref['id']}]"])
    return [{"at": "## Every vehicle and its Ashfall status", "kind": "origs", "title": f"{vehicle}: video stills", "items": items, "note": "Thumbnails of Origins gameplay videos on YouTube; the tag opens the video."} for vehicle, items in groups.items()]


def orig_visuals(page_id):
    credits = json.loads((WIKI / "img" / "orig_credits.json").read_text(encoding="utf-8"))
    out = []
    for at, title, names in ORIG.get(page_id, []):
        items = []
        for n in names:
            if n.startswith("yt_"):
                items.append(n)
                continue
            lang, slug = n.split(":") if ":" in n else ("en", n)
            key = f"orig_{lang}_{slug}"
            c = credits[key]
            caption = c["file"].rsplit(".", 1)[0].replace("_", " ")
            items.append([key, caption, f"[F:{lang}/File:{c['file']}]"])
        out.append({"at": at, "kind": "origs", "title": title, "items": items, "note": "Original DayZ Origins pictures from the fandom wiki; click to enlarge."})
    return out


def visuals():
    road = roadmap_counts()
    return {
        "README": [
            {"at": "end", "kind": "videos", "title": "Watch Origins", "items": [WORLD_VIDEOS[2], HOUSE_VIDEOS[0], WORLD_VIDEOS[0], MISSION_VIDEOS[2]], "note": VIDEO_SRC},
        ],
        "humanity": [
            {"at": "## Japanese wiki: full kill table", "kind": "matrix", "title": "Humanity change for a kill", "rowlabel": "Killer", "collabel": "Victim", "cols": KILL_COLS, "rows": KILL_ROWS, "note": "[O:Humanity System] [J:294]"},
            {"at": "## Japanese wiki: full kill table", "kind": "bars", "title": "Zombie kills needed to level up as a hero without dying", "unit": "kills", "items": [["Hero 1 to 2", 240], ["Hero 2 to 3", 1065], ["Hero 3 to 4", 3345]], "note": "[J:294]"},
            {"at": "## Japanese wiki: full kill table", "kind": "bars", "title": "Humanity change when you die", "unit": "", "items": [["Hero 1", -200], ["Hero 2", -500], ["Hero 3", -800], ["Hero 4", -900], ["Bandit 1", 300], ["Bandit 2", 600], ["Bandit 3", 800], ["Bandit 4", 900]], "note": "[O:Humanity System]"},
        ],
        "building": [
            {"at": "top", "kind": "steps", "title": "From survivor to stronghold", "items": [
                ["Survivor", "Start at 2500 humanity. No house yet, but watchtowers and fences need no level."],
                ["Level 1", "Above 2900 (hero) or below 2000 (bandit): L1 house, then the small garage, which needs the L1 house."],
                ["Level 2", "6500 / -6500 and an L1 house: L2 house, which adds limestone and reinforced wood every restart."],
                ["Level 3", "15000 / -15000 and an L2 house: L3 house with garage extension, then the large garage. At L3 stage 4 a clan leader can start a stronghold."],
                ["Level 4", "25000 / -25000 and an L3 house: the mansion with a built-in garage, a spawn point since 1.8.3."],
            ], "note": "[O:Base Building] [F:en/Garages] [F:en/Stronghold] [S:steam-de]"},
            {"at": "## Houses", "kind": "grouped", "title": "Materials per house level", "series": ["L1", "L2", "L3", "L4"], "rows": [["Rocks", [40, 105, 210, 300]], ["Wood piles", [60, 160, 320, 0]], ["Short planks", [0, 0, 0, 365]], ["Cinder blocks", [0, 0, 105, 240]], ["Reinforcing", [6, 14, 32, 210]], ["Cement bags", [6, 14, 28, 160]]], "note": "1.8.3 totals. L4 uses planks instead of wood piles. [F:en/Houses]"},
            {"at": "## Houses", "kind": "grouped", "title": "House storage", "series": ["L1", "L2", "L3", "L4"], "rows": [["Weapons and tools", [15, 30, 55, 70]], ["Backpacks", [5, 10, 15, 16]]], "note": "Official wiki numbers; items 500 for L1-L3 and 580 for L4. Fandom gives 50 and 75 weapons, 20 backpacks for L3/L4. [O:Base Building] [F:en/House Capacities]"},
            {"at": "end", "kind": "videos", "title": "Build guides on video", "items": HOUSE_VIDEOS, "note": VIDEO_SRC},
        ],
        "houses": [
            {"at": "end", "kind": "videos", "title": "Reference videos", "items": [
                video("sXtg15SlN5c", "Level 1 house build guide"),
                video("BdOctNsG19o", "Bandit L1 build (front at 760 s)"),
                video("ahjYuDnEDv8", "House level comparison (1.7)"),
                video("Vg5ddf9gZXg", "Hero house level 1 to 3 (German)"),
                video("Cd56TePb2_w", "Bandit L1 (German)"),
            ], "note": "[V:sXtg15SlN5c]"},
        ],
        "survival": [
            {"at": "## Official wiki: wounds", "kind": "bars", "title": "How long morphine keeps a broken leg working", "unit": "min", "items": [["Regular", 15], ["Type 1 (medic 1)", 25], ["Type 2 (medic 2)", 35], ["Type 3 (medic 3)", 40]], "note": "[O:Healing Wounds & Broken Bones]"},
            {"at": "## Japanese wiki: diseases", "kind": "bars", "title": "Chance of food poisoning", "unit": "%", "items": [["Raw meat", 30], ["Unboiled water bottle", 25], ["Opened can", 20], ["Raw carp", 20], ["Salami sandwich", 10], ["Sandwich", 5], ["Closed sardine can", 2], ["Fried carp", 2], ["Chips", 1], ["Soda", 1], ["Boiled water, BBQ meat, survival pack", 0]], "note": "[J:400] [O:Eating & Drinking]"},
        ],
        "vehicles-data": [
            {"at": "## Full vehicle table", "kind": "bars", "title": "Item storage", "unit": "items", "items": [["DC3", 500], ["AN2", 350], ["Nautilus", 300], ["Ural (Civil)", 250], ["Utility truck", 250], ["Mi-17", 250], ["UH-1H", 250], ["RHIB", 250], ["V3S", 220], ["Flying Fortress", 400], ["Raft", 200], ["HMMWV", 150], ["Scrap Bus", 120], ["Scrap Buggy", 100], ["Praga Copter", 80], ["Scrap APC", 70], ["ATV", 20]], "note": "[F:en/Vehicles]"},
            {"at": "## Russian wiki: more vehicles", "kind": "bars", "title": "Top speed on road", "unit": "km/h", "items": [["Bimmer M3", 123], ["Ford Transit MG", 123], ["SUV MG", 123], ["Gatling Capri 69", 110], ["Car", 103], ["Buhanka", 103], ["Maniac Truck", 103], ["HMMWV", 96], ["Scrap Bus", 96], ["Beast", 96], ["Old moto", 88], ["Gaika", 88], ["Ural (Civil)", 81], ["TT650", 78], ["Scrap APC", 65]], "note": "Russian wiki infoboxes; Scrap APC from [F:en/Scrap APC]. [F:ru/Для выживания]"},
            {"at": "end", "kind": "videos", "title": "On video", "items": [video("OZUn11T89f4", "Building vehicles (Russian)")], "note": VIDEO_SRC},
        ],
        "weapons": [
            {"at": "top", "kind": "bars", "title": "Damage per hit, against 12000 blood", "unit": "blood", "max": 12000, "items": [["SVD (8000-8910)", 8910], ["M40A3", 8200], ["FN FAL", 8200], ["DMR / M14", 8000], ["M24", 8000], ["M240 / PKM", 8000], ["CZ 550", 7733], ["Lee-Enfield", 6722], ["Crossbow", 5333], ["Hatchet", 5000], ["AKM", 4500], ["Shotgun buckshot", 4500], ["M4A1 / M249", 3555], ["AK-74", 2720], ["Makarov", 1389], ["M1911", 1339], ["M9 / G17", 889]], "note": "From the weapon table below, each row has its own source."},
        ],
        "world": [
            {"at": "## Spawn selection", "kind": "bars", "title": "Spawn towns by PvP zone rating", "unit": "% PvP", "items": [["Mitrovice", 95], ["Byelov", 85], ["Kameni", 75], ["Etanosvk", 65], ["Seven", 25], ["Random coast", 1]], "note": "[F:en/Taviana Towns and Cities]"},
            {"at": "## Missions", "kind": "videos", "title": "Mission run-throughs", "items": MISSION_VIDEOS, "note": VIDEO_SRC},
            {"at": "## Doctor Ivan", "kind": "videos", "title": "Dr. Ivan on video", "items": WORLD_VIDEOS[:2], "note": VIDEO_SRC},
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
        "roadmap": [
            {"at": "top", "kind": "grouped", "title": "Roadmap size", "series": ["Items", "Done"], "rows": [[r[0], [r[1], r[2]]] for r in road], "note": "Counted from this page."},
        ],
    }


def main():
    out = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "work" / "wiki-site"
    (out / "img").mkdir(parents=True, exist_ok=True)
    images = sorted(p.stem for p in (WIKI / "img").glob("*.jpg"))
    for name in images:
        shutil.copy(WIKI / "img" / f"{name}.jpg", out / "img" / f"{name}.jpg")
    pages = []
    vmain, vdata, vpages = wiki_vehicles.build((WIKI / "vehicles.md").read_text(encoding="utf-8"), WIKI / "img")
    for page_id, title, path in PAGES:
        md = vmain if page_id == "vehicles" else (DOCS / path).read_text(encoding="utf-8")
        page = {"id": page_id, "title": title, "md": md}
        page.update(EXTRAS.get(page_id, {}))
        vis = orig_visuals(page_id) + visuals().get(page_id, [])
        if page_id == "vehicles":
            vis = [v for v in vis if v["at"] in ("## Vehicle features", "end")]
            vis = [v for v in vis if v["kind"] != "videos"] + [v for v in vis if v["kind"] == "videos"]
        page["visuals"] = vis
        pages.append(page)
        if page_id == "vehicles":
            data = {"id": "vehicles-data", "title": "All vehicle data", "parent": "vehicles", "md": vdata}
            data["visuals"] = visuals().get("vehicles-data", [])
            pages.append(data)
            for vp in vpages:
                vp.update(EXTRAS.get(vp["id"], {}))
                pages.append(vp)
    data = json.dumps(pages, ensure_ascii=False).replace("</", "<\\/")
    template = (ROOT / "tools" / "wiki_site_template.html").read_text(encoding="utf-8")
    (out / "index.html").write_text(template.replace("__DATA__", data), encoding="utf-8")
    print(out / "index.html")


if __name__ == "__main__":
    main()
