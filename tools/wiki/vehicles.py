import json
import re

V = [
    ("suv-mg", "SUV MG (Armored SUV)", "SUV MG", [r"\bSUV MG\b", r"Armored SUV"], ["ru:suv_mg_original_abovem"], ["SUV MG"]),
    ("suv", "SUV (black)", "SUV (black)", [r"SUV_Special", r"\bSUV \(black\)"], ["en:suv_special"], []),
    ("bus", "Ikarus bus", "Ikarus bus", [r"\bBus\b(?! with)", r"Ikarus"], ["en:vehicle_bus"], []),
    ("scrap-bus", "Scrap Bus", "Scrap Bus", [r"Scrap Bus", r"scrapbus"], ["scrap_bus", "ru:scrap_bus_original_above"], ["Scrap Bus"]),
    ("scrap-apc", "Scrap APC", "Scrap APC", [r"Scrap APC", r"ScrapApc"], ["scrap_apc"], ["Scrap APC"]),
    ("scrap-buggy", "Scrap Buggy", "Scrap Buggy", [r"Scrap Buggy", r"ScrapBuggy"], ["scrap_buggy"], []),
    ("bathmobile", "Bathmobile", "Bathmobile", [r"Bathmobile", r"bathmobile"], ["bathmobile", "ru:bathmobile"], []),
    ("amphicar", "Amphicar", "Amphicar", [r"Amphicar", r"amphicar"], [], ["Amphicar"]),
    ("praga", "Praga Copter", "Praga Copter", [r"Praga"], ["praga_helicopter"], ["Praga Copter"]),
    ("raft", "Raft and small raft", "Raft / small raft", [r"\b[Rr]afts?\b", r"Small Raft"], ["raft", "small_raft"], ["Raft"]),
    ("car", "Car (Skoda 105)", "Car (Skoda", [r"\bCar\b(?! sedan)", r"Skoda", r"Car colours"], ["en:car", "ru:car_white_original_abovem"], []),
    ("hatchback", "Old hatchback and sedan", "Old hatchback", [r"[Hh]atchback", r"car sedan"], [], []),
    ("lada", "Lada", "Lada", [r"\bLada\b", r"VAZ"], ["lada_2105", "en:lada_decorated"], []),
    ("volga", "GAZ Volga", "GAZ Volga", [r"\bGAZ\b", r"Volha", r"Volga"], [], []),
    ("golf", "VW Golf", "VW Golf", [r"Golf"], [], []),
    ("hilux", "Hilux pickup", "Hilux pickup", [r"Hilux", r"hilux"], ["ru:hilux1_civil_3_open_ep1_en", "en:pickup"], []),
    ("datsun", "Datsun pickup", "Datsun pickup", [r"Datsun", r"datsun"], ["en:pick_up"], []),
    ("pickup-pk", "Pickup PK", "Pickup PK", [r"Pickup PK", r"gunner pickup"], ["pickup_pk"], ["Pickup PK"]),
    ("cucv", "CUCV pickup (M1008)", "CUCV pickup", [r"CUCV", r"cucv", r"M1008"], ["m1008_cucv", "ru:m1008_cucv"], []),
    ("landrover", "Land Rover", "Land Rover", [r"Land ?Rover"], [], []),
    ("uaz", "UAZ", "UAZ", [r"\bUAZ"], ["en:uaz_mg", "en:arma_uaz"], []),
    ("s1203", "S1203 van", "S1203 van", [r"S1203"], [], []),
    ("v3s", "V3S", "V3S", [r"\bV3S"], ["v3s"], []),
    ("ural", "Ural", "Ural civil", [r"\bUrals?\b", r"Ural-4320"], ["ural_civil", "ru:ural_civil_original_above", "en:ural"], []),
    ("fire-engine", "Fire engine (Volvo FL290)", "Volvo FL290", [r"[Ff]ire [Ee]ngine", r"Volvo"], ["firetruck"], ["Fire truck"]),
    ("trucks", "Civilian trucks (Kamaz)", "Civilian trucks", [r"Kamaz", r"vil_truck"], ["ru:kamaz_transport_original_above", "utility_truck"], []),
    ("lublin", "Lublin truck", "Lublin truck", [r"Lublin"], [], []),
    ("tractor", "Tractor and towing tractor", "Tractor", [r"[Tt]ractor"], ["en:tractor"], []),
    ("atv", "ATV", "ATV", [r"\bATV"], ["atv", "ru:atv"], []),
    ("moto", "TT650 and old moto", "TT650", [r"TT650", r"[Mm]otorcycle", r"old moto", r"M1030"], ["en:motorcycle", "ru:motorcycle_left", "en:old_moto"], []),
    ("bike", "Bicycles", "Mountain bike", [r"[Bb]ike\b", r"[Bb]icycle"], ["en:old_bike"], []),
    ("uh1h", "UH-1H", "UH-1H", [r"UH-1H", r"UH1H"], ["uh_1h"], []),
    ("mi17", "Mi-17", "Mi-17", [r"Mi-?17", r"Mi_171"], ["mi_171sh"], []),
    ("littlebird", "AH6X Little Bird", "AH6X", [r"Little Bird", r"AH6X", r"MH6J"], ["mh6j", "de:littlebird"], []),
    ("an2", "AN-2", "AN-2", [r"AN-?2\b"], [], ["AN-2 / RHIB"]),
    ("dc3", "DC-3", "DC-3", [r"DC-?3"], [], []),
    ("fishing-boat", "Fishing boat", "Fishing boat", [r"[Ff]ishing boat"], ["en:boats"], []),
    ("pbx", "PBX, Zodiac, RHIB and small boats", "PBX", [r"PBX", r"Zodiac", r"RHIB"], ["en:pbx"], []),
    ("bimmer", "Bimmer M3", None, [r"Bimmer"], ["bimmer_m3", "ru:bimmer_m3"], ["Bimmer M3"]),
    ("taviander", "Taviander (Tavilander)", None, [r"Tavi?l?ander"], ["tavilander", "ru:taviander", "tavilander_spray_painted"], ["Taviander"]),
    ("transit", "Ford Transit MG", None, [r"Ford Tra"], ["ford_transit_mg", "ru:ford_transit_mg_original_abovem"], []),
    ("capri", "Gatling Capri 69", None, [r"Capri"], ["gatling_capri_69", "ru:gatling_capri_69_original_abovem"], []),
    ("polonez", "Polonez 78", None, [r"Polonez"], ["polonez_78", "en:polonez_78_taxi"], ["Polonez 78"]),
    ("beast", "Beast", None, [r"\bBeast\b"], [], []),
    ("gaika", "Gaika", None, [r"Gaika"], ["ru:gaika_original_abovem"], ["Gaika"]),
    ("maniac", "Maniac Truck", None, [r"Maniac"], ["ru:maniac_truck_original_above"], ["Maniac Truck"]),
    ("excavator", "Excavator", None, [r"Excavator"], ["ru:excavator_original_above"], ["Excavator"]),
    ("hmmwv", "HMMWV", None, [r"HMMWV"], ["hmmwv_us", "ru:hmmwv_us_original_abovem"], []),
    ("offroad", "Offroads (MG, military, tan)", None, [r"[Oo]ff-?[Rr]oad"], ["offroad_mg", "en:military_offroad", "en:off_road_tan"], []),
    ("buhanka", "Buhanka", None, [r"Buhanka"], [], []),
    ("nautilus", "Nautilus", None, [r"Nautilus"], ["nautilus", "ru:nautilus"], ["Nautilus"]),
    ("scrap-ferry", "Scrap Ferry", None, [r"Scrap Ferry"], ["scrap_ferry"], ["Scrap Ferry"]),
    ("flying-fortress", "Flying Fortress", None, [r"Flying Fortress"], ["flying_fortress"], ["Flying Fortress"]),
    ("uni-copter", "Uni Copter", None, [r"Uni Copter"], ["uni_copter", "de:uni_copter", "de:uni_copter2"], ["Uni Copter"]),
    ("merlin", "HC3 Merlin", None, [r"Merlin"], ["hc3_merlin", "de:hc3_merlin", "de:hc3_merlin_2", "de:hc3_merlin_3"], []),
    ("ka60", "Ka-60", None, [r"Ka-?60"], ["ka60c"], []),
    ("planes", "Planes (MiG-15, L-39, Sopwith Camel, Yak-42)", None, [r"MiG-15", r"L-39", r"Sopwith", r"Yak-42", r"[Pp]lanes?\b"], ["ru:camel", "ru:equip_avionics_ca", "ru:equip_ori_motor_samolet_ca"], []),
]


# Each caption identifies studies separately from models used in Ashfall.
ASHFALL_IMAGES = {
    "suv-mg": [("suv_port_front_left", "Ashfall port of Bohemia’s Armored SUV")],
    "suv": [("ashfall_suv_study", "Ashfall Special body and finish study")],
    "scrap-buggy": [
        ("ashfall_buggy_origins", "Ashfall Scrap Buggy, Origins variant"),
        ("ashfall_buggy_dune", "Ashfall Scrap Buggy, Dune variant, with preview wheels"),
        ("ashfall_buggy_plow_study", "Close V plow study"),
    ],
    "bathmobile": [
        ("ashfall_bathmobile", "Ashfall Bathmobile model"),
        ("ashfall_bathmobile_study", "Bathmobile proportions study with revised rear drum"),
    ],
    "capri": [("ashfall_capri", "Ashfall Gatling Capri 69 body preview")],
    "praga": [
        ("ashfall_praga_study", "Praga Copter refit study"),
        ("ashfall_praga_rear", "Praga Copter refit study, rear bay"),
    ],
    "scrap-apc": [("ashfall_scrap_apc_study", "Textured Scrap APC studio study")],
    "uni-copter": [("ashfall_uni_copter_study", "Uni Copter pulley revision study")],
    "flying-fortress": [("ashfall_flying_fortress_study", "Textured Flying Fortress refit study")],
}


REFORGER_IMAGES = {
    'offroad': ('reforger_m151', 'Reforger M151A2 shown in the Additional FIA Vehicles mod', '[W:workshop 6A22F33063C50060 Additional FIA Vehicles]'),
    'car': ('reforger_s105', 'Šárka S105 sedan', '[W:resistance-ops]'),
    's1203': ('reforger_s1203', 'Šárka S1203 passenger van', '[W:resistance-ops]'),
    'hatchback': ('reforger_t601', 'Sputnik T601 and Dana V2101 in Reforger 1.9', '[V:QmrLWDnJr58]'),
    'lada': ('reforger_t601', 'Dana V2101 and Sputnik T601 in Reforger 1.9', '[V:QmrLWDnJr58]'),
    'buhanka': ('reforger_buhanka', 'UAZ-452 body shown in the UAZ-452 Offroad workshop variant', '[W:workshop 62332D2F8F3AB376 UAZ-452 Offroad by TheUnknownTeam]'),
    'uh1h': ('reforger_uh1h', 'Reforger UH-1H', '[W:reforger-release]'),
    'mi17': ('reforger_mi8', 'Reforger Mi-8MT used for the Mi-17', '[W:reforger-release]'),
    'v3s': ('reforger_ural', 'Reforger Ural-4320 transport used in Ashfall for the V3S', '[W:reforger-release]'),
    'ural': ('reforger_ural', 'Reforger Ural-4320 transport family', '[W:reforger-release]'),
    'hmmwv': ('reforger_hmmwv', 'Reforger M1025 in Workbench', '[W:reforger-modding]'),
}

WORKSHOP_IMAGES = {
    'suv': ('workshop_suv', 'SUV pack', '[W:workshop 5EE8436695761AEB SUV pack by The Gator]'),
    'bus': ('workshop_bus', 'Zagoria 89 Zagorus Bus', '[W:workshop 6AD91AF2678D5971 Zagoria 89 Zagorus Bus by TandemHEAT]'),
    'volga': ('workshop_volga', 'Zagoria 89 GAZ Volga', '[W:workshop 6ACAF5CE63F8775C Zagoria 89 GAZ Volga by TandemHEAT]'),
    'golf': ('workshop_golf', 'Golf II', '[W:workshop 6B0C2F4E9A71D358 Golf II by justLuKy]'),
    'hilux': ('workshop_hilux', 'Toyota 1983 REVAMPED', '[W:workshop 5EE162A9B07BAAA7 Toyota 1983 REVAMPED by Saport]'),
    'landrover': ('workshop_landrover', 'Phoenix Studios Defender', '[W:workshop 65EAEC3425A6A613 Phoenix Studios Defender by Whiskey2shots]'),
    'trucks': ('workshop_trucks', 'KamAZ 5350', '[W:workshop 633343E891C1CD38 KamAZ 5350 by TraceSnowOwl]'),
    'tractor': ('workshop_tractor', 'Belarus MTZ 80', '[W:workshop 6AAC73AE3938724D Belarus MTZ 80 by PandaMods]'),
    'atv': ('workshop_atv', 'ReforgedZ ATV', '[W:workshop 6A5B72A46AD89133 ReforgedZ ATV by Modest23]'),
    'moto': ('workshop_moto', 'Sport Bike - Africa Twin', '[W:workshop 6A4A9628C2E66AE3 Sport Bike - Africa Twin by 9aniin]'),
    'bike': ('workshop_bike', 'WW2_Bicycle', '[W:workshop 62B4A8E40D31F94B WW2_Bicycle by Modest23]'),
    'littlebird': ('workshop_littlebird', 'MH-6J', '[W:workshop 69372D5C78C6F51D MH-6J by Tonic]'),
    'dc3': ('workshop_dc3', 'AeroplaneHavens C47 Dakota', '[W:workshop 66A2A0B8531C9D2A AeroplaneHavens C47 Dakota by AeroLabs]'),
    'pbx': ('workshop_pbx', 'RHIB', '[W:workshop 5994614FB5AD35C2 RHIB by Worst Case Scenario]'),
    'excavator': ('workshop_excavator', 'Lav Excavator', '[W:workshop 6972AD4192AAC293 Lav Excavator by Fat Abu Cheese]'),
    'scrap-bus': ('workshop_bus', 'Zagorus Bus donor model for a future Scrap Bus', '[W:workshop 6AD91AF2678D5971 Zagoria 89 Zagorus Bus by TandemHEAT]'),
    'datsun': ('workshop_hilux', 'Toyota Hilux shown as a proposed stand-in for the Datsun', '[W:workshop 5EE162A9B07BAAA7 Toyota 1983 REVAMPED by Saport]'),
    'pickup-pk': ('workshop_hilux', 'Toyota Hilux donor model for a future Pickup PK', '[W:workshop 5EE162A9B07BAAA7 Toyota 1983 REVAMPED by Saport]'),
    'beast': ('workshop_trucks', 'KamAZ 5350 comparison for the Origins Beast transporter', '[W:workshop 633343E891C1CD38 KamAZ 5350 by TraceSnowOwl]'),
}

GENERAL = ["Japanese vehicle records", "Vehicle features", "Official wiki: locking and painting", "Folded bikes and boats"]

GROUPS = [
    ("cars", "Cars and pickups", ["suv-mg", "suv", "car", "hatchback", "lada", "volga", "golf", "hilux", "datsun", "pickup-pk", "cucv", "landrover", "uaz", "hmmwv", "offroad", "bimmer", "taviander", "capri", "polonez", "beast", "gaika", "atv"]),
    ("scrap", "Survivor-made", ["scrap-buggy", "scrap-bus", "scrap-apc", "bathmobile", "amphicar", "praga", "raft", "scrap-ferry", "flying-fortress", "uni-copter"]),
    ("trucks", "Buses, vans and trucks", ["bus", "s1203", "buhanka", "transit", "v3s", "ural", "fire-engine", "trucks", "lublin", "maniac", "excavator", "tractor"]),
    ("bikes", "Bikes", ["moto", "bike"]),
    ("air", "Helicopters and planes", ["uh1h", "mi17", "littlebird", "merlin", "ka60", "an2", "dc3", "planes"]),
    ("boats", "Boats", ["fishing-boat", "pbx", "nautilus"]),
]

FIELDS = ("seats", "items", "weapons", "backpacks", "speed", "armed", "upgrades")
STATS = {
    "suv-mg": (5, 90, 15, 4, 123, 1, 0), "suv": (6, 100, 10, 5, None, 0, 0), "bus": (24, None, None, None, None, 0, 0),
    "scrap-bus": (None, 120, 20, 10, 96, 1, 1), "scrap-apc": (2, 70, 15, 6, 65, 1, 1), "scrap-buggy": (None, 100, 10, 10, 135, 0, 1),
    "bathmobile": (2, 100, 10, 10, None, 0, 1), "praga": (4, 80, 15, 5, 240, 0, 0), "raft": (6, 200, 50, 10, None, 0, 0),
    "car": (4, 50, 10, 2, 103, 0, 0), "hatchback": (4, 50, 10, 2, None, 0, 0), "lada": (4, 100, 10, 10, None, 0, 1),
    "volga": (4, 50, 10, 2, None, 0, 0), "hilux": (2, 50, 10, 2, None, 0, 0), "datsun": (2, 50, 10, 2, None, 0, 0),
    "pickup-pk": (3, 150, 20, 2, None, 1, 0), "cucv": (2, 100, 10, 10, None, 0, 1), "landrover": (None, 80, 10, 4, None, 1, 0),
    "uaz": (5, 50, 10, 7, None, 0, 0), "s1203": (6, None, None, None, None, 0, 0), "v3s": (14, 220, 50, 15, None, 0, 1),
    "ural": (12, 250, 50, 15, 81, 0, 0), "fire-engine": (4, 150, 15, 10, None, 0, 1), "trucks": (2, 100, 15, 5, None, 0, 1),
    "lublin": (2, 100, 10, 10, None, 0, 1), "tractor": (2, None, None, None, None, 0, 0), "atv": (2, 20, 10, 2, None, 0, 0),
    "moto": (2, 5, 0, 0, 78, 0, 0), "bike": (2, 0, 0, 0, None, 0, 0), "uh1h": (8, 250, 30, 6, 250, 1, 0),
    "mi17": (19, 250, 100, 10, 300, 1, 0), "littlebird": (2, 70, 20, 2, 150, 0, 0), "an2": (16, 350, 70, 5, 230, 0, 0),
    "dc3": (None, 500, 150, 150, 327, 0, 0), "pbx": (None, 50, 10, 1, None, 0, 0), "bimmer": (2, 65, 10, 3, 123, 0, 1),
    "taviander": (2, 75, 5, 5, 117, 0, 1), "transit": (2, 120, 15, 10, 123, 1, 1), "capri": (3, 100, 10, 10, 110, 1, 1),
    "polonez": (4, 100, 10, 10, None, 0, 1), "beast": (None, None, None, None, 96, 0, 0), "gaika": (7, None, None, None, 88, 0, 0),
    "maniac": (None, 150, 15, 10, 103, 0, 0), "excavator": (2, 120, 15, 10, None, 0, 0), "hmmwv": (4, 150, 20, 5, 96, 0, 0),
    "offroad": (3, 90, 16, 4, None, 1, 0), "buhanka": (8, 100, 10, 10, 103, 0, 1), "nautilus": (8, 300, 50, 7, None, 0, 0),
    "scrap-ferry": (3, 120, 15, 5, None, 0, 0), "flying-fortress": (5, 400, 160, 10, None, 1, 0), "uni-copter": (1, 100, 10, 3, 130, 0, 0),
    "merlin": (None, 150, 15, 5, None, 0, 0), "ka60": (None, 250, 20, 5, None, 1, 0), "planes": (None, None, None, None, 490, 1, 0),
}
STATUS = {
    "suv-mg": ("testing", "Bohemia's original model, drivable; the gun and hatch are still being tested"),
    "bathmobile": ("testing", "Own model, not seen in game yet"),
    "capri": ("testing", "Own model, not seen in game yet"),
    "hmmwv": ("in", "Reforger's M998 and M1025"),
    "offroad": ("in", "Reforger's M151A2, with and without machine gun"),
    "buhanka": ("in", "Reforger's UAZ-452"),
}


def status_of(slug, row):
    if slug in STATUS:
        return STATUS[slug]
    text = row[3] if row else ""
    if text.startswith("done"):
        return "in", text[4:].strip(" ()") or "Same vehicle in Reforger"
    detail = text.partition(":")[2].strip()
    return "missing", detail[:1].upper() + detail[1:] if detail else "No model or mod chosen yet"
TAG = re.compile(r"\[[FOJGWSNV]:[^\]]+\]")


def sections(md):
    head, *rest = re.split(r"(?m)^## ", md)
    return head, [("## " + s).rstrip() + "\n" for s in rest]


def title_of(sec):
    return sec.splitlines()[0][3:]


def clauses(line, pats):
    tags = " ".join(TAG.findall(line))
    out = []
    for part in re.split(r";\s+|(?<=\.)\s+(?=[A-Z])", line.lstrip("- ").strip()):
        if any(re.search(p, part) for p in pats):
            out.append(part.rstrip(".") + ("" if TAG.search(part) else " " + tags).rstrip())
    return out


def gather(secs, pats):
    found = []
    for sec in secs:
        t = title_of(sec)
        if t.startswith(("Every vehicle", "Ashfall:", "Vehicle list from")):
            continue
        lines = sec.splitlines()[1:]
        header = [l for l in lines if l.startswith("| Vehicle")]
        rows, bullets = [], []
        for l in lines:
            if l.startswith("|") and not l.startswith("|---") and not l.startswith("| Vehicle"):
                if any(re.search(p, l.split("|")[1]) for p in pats):
                    rows.append(l)
            elif l.strip() and not l.startswith("|"):
                bullets += clauses(l, pats)
        if rows or bullets:
            found.append((t, header, rows, bullets))
    return found


def status_row(md, prefix):
    for l in md.splitlines():
        if prefix and l.startswith("| " + prefix):
            return [c.strip() for c in l.split("|")[1:-1]]
    return None


def build(md, wiki_img):
    head, secs = sections(md)
    by_title = {title_of(s): s for s in secs}
    suv = next((s for s in secs if title_of(s).startswith("Ashfall: Armored SUV")), "")
    yt = json.loads((wiki_img / "yt_credits.json").read_text(encoding="utf-8"))
    credits = json.loads((wiki_img / "orig_credits.json").read_text(encoding="utf-8"))
    pages = []
    for slug, title, prefix, pats, imgs, vids in V:
        row = status_row(md, prefix)
        out = [f"# {title}", ""]
        status, detail = status_of(slug, row)
        if row and not row[1].startswith("later"):
            out += [f"Arma 2 classes: {row[1]}.", ""]
        else:
            out += ["Added after 1.7.1, so it isn't in the server database.", ""]
        if slug == "suv-mg" and suv:
            out += [suv.replace("## Ashfall: Armored SUV (SUV MG)", "## Ashfall port"), ""]
        for t, header, rows, bullets in gather(secs, pats):
            out.append("## " + t)
            out.append("")
            if rows:
                out += header + ["|" + "---|" * (header[0].count("|") - 1)] + rows + [""]
            out += [f"- {b}" for b in bullets]
            out.append("")
        ashfall_items = [[name, caption, ""] for name, caption in ASHFALL_IMAGES.get(slug, [])]
        visuals = []
        if ashfall_items and slug != "suv-mg":
            visuals.append({
                "at": "top",
                "kind": "origs",
                "title": "Ashfall model previews",
                "items": ashfall_items,
            })
        reforger_image = REFORGER_IMAGES.get(slug)
        workshop_image = WORKSHOP_IMAGES.get(slug)
        for picture, heading in (
            (reforger_image, "Reforger model used in Ashfall"),
            (workshop_image, "Workshop comparison" if slug == "beast" else "Proposed Workshop vehicle"),
        ):
            if not picture:
                continue
            if slug in ("buhanka", "offroad"):
                heading = "Reforger model reference"
            visuals.append({"at": "top", "kind": "origs", "title": heading, "items": [picture]})
        items = []
        for n in imgs:
            lang, s = n.split(":") if ":" in n else ("en", n)
            key = f"orig_{lang}_{s}"
            c = credits.get(key)
            if c:
                items.append([key, c["file"].rsplit(".", 1)[0].replace("_", " "), f"[F:{lang}/File:{c['file']}]"])
        if items:
            visuals.append({"at": "end", "kind": "origs", "title": "Original Origins pictures", "items": items, "note": "From the fandom wikis; click to enlarge."})
        vitems = [[k, r["title"], f"[V:{r['id']}]"] for k, r in yt.items() if r["vehicle"] in vids]
        if vitems:
            visuals.append({"at": "end", "kind": "origs", "title": "Video stills", "items": vitems, "note": "Thumbnails of Origins gameplay videos on YouTube; the tag opens the video."})
        stats = dict(zip(FIELDS, STATS.get(slug, (None,) * 7)))
        spawns = int(row[2]) if row and row[2].isdigit() else None
        lead = next(iter(ashfall_items), None) or reforger_image or workshop_image
        if not lead:
            lead = next(iter(items or vitems), None)
        thumb = lead[0] if lead else None
        pages.append({"id": "v-" + slug, "slug": slug, "title": title, "md": "\n".join(out), "visuals": visuals, "stats": stats, "spawns": spawns, "status": status, "detail": detail, "thumb": thumb, "lead": lead})
    links = {}
    for slug, title, prefix, pats, imgs, vids in V:
        if prefix:
            links.setdefault(prefix, slug)
    main_lines = []
    for l in md.splitlines():
        if l.startswith("| ") and not l.startswith("| Vehicle"):
            cell = l.split("|")[1].strip()
            for prefix, slug in links.items():
                if cell.startswith(prefix):
                    l = l.replace("| " + cell, f"| [{cell}](v-{slug}.md)", 1)
                    break
            else:
                if cell.startswith("Bimmer"):
                    names = []
                    for slug, title, prefix, pats, imgs, vids in V:
                        if prefix is None:
                            names.append(f"[{title}](v-{slug}.md)")
                    l = l.replace("| " + cell, "| " + ", ".join(names), 1)
        main_lines.append(l)
    _, msecs = sections("\n".join(main_lines))
    keep = [s for s in msecs if any(title_of(s).startswith(g) for g in GENERAL)]
    data = [s for s in msecs if not any(title_of(s).startswith(g) for g in GENERAL) and not title_of(s).startswith("Ashfall:")]
    names = [slug for slug, *_ in V]
    assert sorted(x for _, _, xs in GROUPS for x in xs) == sorted(names)
    main = "# Vehicles\n\n" + "\n".join(keep)
    data_md = "# All vehicle data\n\nThe stat tables and notes from the en, de and ru wikis, as collected. Each vehicle's page shows its own lines from here.\n\n" + "\n".join(data) + ""
    return main, data_md, pages
