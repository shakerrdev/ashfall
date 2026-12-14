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

GENERAL = ["Vehicle list from the 1.7.1 server database", "Every vehicle and its Ashfall status", "Vehicle features", "Official wiki: locking and painting"]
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
    later = status_row(md, "Bimmer M3")
    pages = []
    for slug, title, prefix, pats, imgs, vids in V:
        row = status_row(md, prefix)
        out = [f"# {title}", ""]
        if row:
            out += [f"**Ashfall:** {row[3]}. **Arma 2 classes:** {row[1]}. **Spawns in 1.7.1:** {row[2] or 'none, added later'}.", ""]
        elif later:
            out += [f"**Ashfall:** {later[3]}. Added after 1.7.1, so it's not in the server database.", ""]
        if slug == "suv-mg" and suv:
            out += [suv.replace("## Ashfall: Armored SUV (SUV MG)", "## Ashfall port"), ""]
        for t, header, rows, bullets in gather(secs, pats):
            out.append("## " + t)
            out.append("")
            if rows:
                out += header + ["|" + "---|" * (header[0].count("|") - 1)] + rows + [""]
            out += [f"- {b}" for b in bullets]
            out.append("")
        out.append("[Back to all vehicles](vehicles.md)")
        visuals = []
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
        pages.append({"id": "v-" + slug, "title": title, "parent": "vehicles", "md": "\n".join(out), "visuals": visuals})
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
    groups = [
        ("Cars and pickups", ["suv-mg", "suv", "car", "hatchback", "lada", "volga", "golf", "hilux", "datsun", "pickup-pk", "cucv", "landrover", "uaz", "hmmwv", "offroad", "bimmer", "taviander", "capri", "polonez", "beast", "gaika", "atv"]),
        ("Survivor-made", ["scrap-buggy", "scrap-bus", "scrap-apc", "bathmobile", "amphicar", "praga", "raft", "scrap-ferry", "flying-fortress", "uni-copter"]),
        ("Buses, vans and trucks", ["bus", "s1203", "buhanka", "transit", "v3s", "ural", "fire-engine", "trucks", "lublin", "maniac", "excavator", "tractor"]),
        ("Bikes", ["moto", "bike"]),
        ("Helicopters and planes", ["uh1h", "mi17", "littlebird", "merlin", "ka60", "an2", "dc3", "planes"]),
        ("Boats", ["fishing-boat", "pbx", "nautilus"]),
    ]
    names = {slug: title for slug, title, *_ in V}
    toc = "## All vehicle pages\n\n" + "\n".join(f"- **{g}:** " + " · ".join(f"[{names[x]}](v-{x}.md)" for x in xs) for g, xs in groups) + "\n- **Raw data:** [All vehicle data](vehicles-data.md)\n\n"
    assert sorted(x for _, xs in groups for x in xs) == sorted(names)
    intro = head.rstrip() + "\n\n" + toc
    main = intro + "\n".join(keep)
    data_md = "# All vehicle data\n\nThe stat tables and notes from the en, de and ru wikis, as collected. Each vehicle's page shows its own lines from here.\n\n" + "\n".join(data) + "\n[Back to all vehicles](vehicles.md)\n"
    return main, data_md, pages
