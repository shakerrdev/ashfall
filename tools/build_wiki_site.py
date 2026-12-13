import json
import pathlib
import shutil
import sys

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
}


def main():
    out = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "work" / "wiki-site"
    (out / "img").mkdir(parents=True, exist_ok=True)
    images = sorted(p.stem for p in (WIKI / "img").glob("*.jpg"))
    for name in images:
        shutil.copy(WIKI / "img" / f"{name}.jpg", out / "img" / f"{name}.jpg")
    pages = []
    for page_id, title, path in PAGES:
        page = {"id": page_id, "title": title, "md": (DOCS / path).read_text(encoding="utf-8")}
        page.update(EXTRAS.get(page_id, {}))
        pages.append(page)
    data = json.dumps(pages, ensure_ascii=False).replace("</", "<\\/")
    template = (ROOT / "tools" / "wiki_site_template.html").read_text(encoding="utf-8")
    (out / "index.html").write_text(template.replace("__DATA__", data), encoding="utf-8")
    print(out / "index.html")


if __name__ == "__main__":
    main()
