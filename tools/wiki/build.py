import html
import json
import math
import pathlib
import re
import shutil
import sys
import urllib.parse

from markdown_it import MarkdownIt
from PIL import Image

import content
import vehicles

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
DOCS = ROOT / "docs"
WIKI = DOCS / "origins-wiki"
REPO = "https://github.com/shakerrdev/ashfall"
SITE = "https://shakerrdev.github.io/ashfall/"
THUMB_WIDTH = 640

NAV = [
    ("The mod", [("overview", "What Origins is"), ("releases", "Release history")]),
    ("Your character", [("humanity", "Humanity"), ("characters", "Skills, clothing, friends")]),
    ("Staying alive", [("health", "Health and medicine"), ("food", "Food, water, fire, fuel"), ("gear", "Tools, gear, loot"), ("weapons", "Weapons"), ("enemies", "Zombies and enemies")]),
    ("Building", [("building", "Building basics"), ("houses", "Houses and garages"), ("materials", "Materials"), ("bases", "Electro nests, strongholds"), ("fortifications", "Fences, gates, towers"), ("storage", "Tents, storage, sleeping")]),
    ("Vehicles", [("vehicles", "All vehicles"), ("vehicles-data", "Vehicle data tables")]),
    ("Taviana", [("map", "Map"), ("places", "Places"), ("traders", "Traders and gunsmiths"), ("missions", "Missions"), ("lore", "Story and characters")]),
    ("Ashfall mod", [("ashfall", "About Ashfall"), ("legacy", "Legacy Mode"), ("legacy-status", "Legacy server settings"), ("roadmap", "Roadmap"), ("server", "Running a server"), ("house-references", "House references")]),
    ("About", [("japanese", "Japanese Origins notes"), ("sources", "Sources")]),
]
FILES = {
    "ashfall": "README.md",
    "legacy": "docs/legacy.md",
    "legacy-status": "docs/legacy-status.md",
    "roadmap": "docs/roadmap.md",
    "server": "docs/server.md",
    "house-references": "docs/references/houses.md",
    "vehicles-data": "docs/origins-wiki/vehicles.md",
}

e = html.escape
md = MarkdownIt("commonmark", {"html": False, "linkify": True}).enable(["table", "linkify"])
md.linkify.set({"fuzzy_link": False, "fuzzy_email": False})

TAG = r"\[[FOJGWSNV]:[^\]\n]+\]"
TAG_RUN = re.compile(rf"((?:\s*{TAG})+)([.,:;]?)")
TAG_ONE = re.compile(r"\[([FOJGWSNV]):([^\]\n]+)\]")
INLINE_BEFORE = re.compile(r"(?:^|\b(?:in|on|as|from|with|see|and|than|Sources?:))\s*$")

FIXED = {
    "resistance-ops": ("Bohemia Interactive, Resistance Ops", "https://reforger.armaplatform.com/news/update-march-13-2024"),
    "reforger-release": ("Bohemia Interactive, Reforger 1.0", "https://reforger.armaplatform.com/news/update-november-16-2023"),
    "reforger-modding": ("Bohemia Interactive, Changes and Improvements in 1.9", "https://reforger.armaplatform.com/news/modding-update-sept-24-2026"),
    "wikigg": ("DayZ wiki, Origins release notes", "https://dayz.wiki.gg/wiki/Mod:DayZ_Origins"),
    "steam-de": ("German Steam guide", "https://steamcommunity.com/sharedfiles/filedetails/?id=1235535258"),
    "survival-sandbox": ("survival-sandbox.de build guide", "https://www.survival-sandbox.de/dayz-origins-bau-anleitungen/"),
    "salvation-faq": ("Salvation server FAQ", "https://dayzorigins.wordpress.com/"),
    "pcgamer-1.0": ("PC Gamer on 1.0", "https://www.pcgamer.com/dayz-origins-a-new-arma-2-zombie-survival-mod-inspired-by-dayz"),
    "pcgamer-1.5": ("PC Gamer on 1.5", "https://www.pcgamer.com/dayz-origins-mod-1-5-update-customisable-vehicles-player-built-camps-and-more"),
    "pcgamer-1.7.7": ("PC Gamer on 1.7.7", "https://www.pcgamer.com/dayz-origins-mod-update-1-7-7-adds-new-i-am-legend-inspired-area-and-er-ghosts"),
    "mp1st": ("MP1st on 1.0", "https://mp1st.com/news/dayz-origins-a-new-arm-ii-mod-based-on-dayz"),
    "gamestar": ("GameStar", "https://www.gamestar.de/artikel/dayz-origins-das-bessere-dayz,3010056.html"),
    "atwiki": ("Japanese atwiki", "https://w.atwiki.jp/arma2dayz/pages/233.html"),
    "joenilan": ("Origins 1.7.1 server code", "https://github.com/joenilan/DayZOrigins"),
    "joenilan-o": ("Origins server code, older copy", "https://github.com/joenilan/Origins"),
    "majorpain": ("Origins 1.7.1 server code, second copy", "https://github.com/MajorPainage/Origins"),
}
LANGS = {"en": "English", "de": "German", "ru": "Russian"}


def source(kind, ref):
    ref = html.unescape(ref).strip()
    generic = "<" in ref
    if kind == "F":
        lang, _, page = ref.partition("/")
        prefix = "" if lang == "en" else lang + "/"
        url = f"https://dayz-origins.fandom.com/{prefix}wiki/"
        if generic:
            return f"{LANGS[lang]} fandom wiki, page of each item", url
        return f"{LANGS[lang]} fandom wiki: {page.replace('_', ' ')}", url + urllib.parse.quote(page.replace(" ", "_"), safe="/:")
    if kind == "O":
        page = urllib.parse.unquote(ref).replace("_", " ")
        return f"Official Origins wiki: {page}", "https://wiki.originsmod.info/index.php?title=" + urllib.parse.quote(page.replace(" ", "_"), safe="")
    if kind == "J" and ref.isdigit():
        return f"Japanese atwiki, page {ref}", f"https://w.atwiki.jp/arma2dayz/pages/{ref}.html"
    if kind == "V":
        m = re.match(r"([\w-]{11})(?:@([\d.]+))?", ref)
        if not m:
            return "YouTube", "https://www.youtube.com/"
        at = int(float(m[2])) if m[2] else 0
        return "YouTube video" + (f" at {at} s" if at else ""), f"https://www.youtube.com/watch?v={m[1]}" + (f"&t={at}s" if at else "")
    if kind == "W":
        workshop = re.fullmatch(r"workshop ([0-9A-F]{16}) (.+)", ref)
        if workshop:
            mod_id, label = workshop.groups()
            return label, f"https://reforger.armaplatform.com/workshop/{mod_id}"
    key, _, rest = ref.partition(" ")
    label, url = FIXED.get(key, (ref, ""))
    return label + (f" ({rest.strip()})" if rest.strip() else ""), url


class Refs:
    def __init__(self):
        self.items = {}

    def number(self, kind, ref):
        key = source(kind, ref)
        return self.items.setdefault(key, len(self.items) + 1)

    def sup(self, run):
        links = []
        for kind, ref in TAG_ONE.findall(run):
            label, _ = source(kind, ref)
            n = self.number(kind, ref)
            links.append(f'<a href="#ref-{n}" data-ref="{e(label)}">{n}</a>')
        return f'<sup class="cite">{"".join(dict.fromkeys(links))}</sup>'

    def inline(self, run):
        out = []
        for kind, ref in TAG_ONE.findall(run):
            label, url = source(kind, ref)
            out.append(f'<a href="{e(url)}">{e(label)}</a>' if url else e(label))
        return ", ".join(out)

    def apply(self, text):
        out, element, skip = [], "", 0
        for part in re.split(r"(<[^>]+>)", text):
            if part.startswith("<"):
                name = re.match(r"</?(\w+)", part)[1]
                if name in ("code", "pre"):
                    skip += -1 if part.startswith("</") else 1
                elif name in ("p", "li", "td", "th", "figcaption") and not part.startswith("</"):
                    element = name
                    out.append(part)
                    continue
                out.append(part)
                element = "" if element not in ("td", "th") else element
                continue
            if not skip:
                part = self.text(part, element)
            out.append(part)
            if part.strip():
                element = ""
        return "".join(out)

    def text(self, part, element):
        def swap(m):
            before = part[: m.start()]
            lead = m[0][: len(m[0]) - len(m[0].lstrip())]
            at_start = not before.strip()
            if at_start and element in ("td", "th", "figcaption"):
                return m[2] + self.sup(m[1])
            if (at_start and element in ("p", "li")) or (before.strip() and INLINE_BEFORE.search(before)):
                return lead + self.inline(m[1]) + m[2]
            return m[2] + self.sup(m[1])

        return TAG_RUN.sub(swap, part)

    def section(self):
        if not self.items:
            return ""
        rows = []
        for (label, url), n in self.items.items():
            body = f'<a href="{e(url)}">{e(label)}</a>' if url else e(label)
            rows.append(f'<li id="ref-{n}">{body}</li>')
        return f'<section class="refs"><h2 id="references">References</h2><ol>{"".join(rows)}</ol></section>'


def slugify(text):
    text = re.sub(r"['’]", "", text.lower())
    return re.sub(r"[^\w]+", "-", text).strip("-") or "section"


def strip_tags(text):
    return html.unescape(re.sub(r"<[^>]+>", "", text))


class Site:
    def __init__(self, out):
        self.out = out
        self.pages = {}
        self.search = []
        self.sizes = {}
        self.credits = json.loads((WIKI / "img" / "orig_credits.json").read_text(encoding="utf-8"))

    def url(self, page_id):
        if page_id == "home":
            return ""
        if page_id.startswith("v-"):
            return f"vehicles/{page_id[2:]}/"
        if page_id == "vehicles-data":
            return "vehicles/data/"
        return page_id + "/"

    def copy_images(self):
        target = self.out / "img"
        thumbs = target / "thumb"
        thumbs.mkdir(parents=True, exist_ok=True)
        for path in sorted((WIKI / "img").glob("*.jpg")):
            shutil.copy(path, target / path.name)
            with Image.open(path) as image:
                self.sizes[path.stem] = image.size
                thumb = thumbs / f"{path.stem}.webp"
                if not thumb.exists():
                    small = image.convert("RGB")
                    small.thumbnail((THUMB_WIDTH, THUMB_WIDTH * 2))
                    small.save(thumb, quality=80, method=4)

    def image(self, name, caption, root, credit=""):
        width, height = self.sizes[name]
        return (
            f'<a class="shot" href="{root}img/{name}.jpg" data-caption="{e(caption)}" data-credit="{e(credit)}">'
            f'<img src="{root}img/thumb/{name}.webp" width="{width}" height="{height}" alt="{e(caption)}" loading="lazy" decoding="async"></a>'
        )

    def gallery(self, items, root, refs):
        figures = []
        for name, caption, tag in items:
            width, height = self.sizes[name]
            ratio = round(max(0.6, min(width / height, 4.2)), 3)
            label = source(*TAG_ONE.match(tag).groups())[0] if tag else content.RENDER
            cite = refs.sup(tag) if tag else ""
            figures.append(f'<figure style="--r:{ratio}">{self.image(name, caption, root, label)}<figcaption>{e(caption)}{cite}</figcaption></figure>')
        return f'<div class="gallery">{"".join(figures)}</div>'

    def original(self, name):
        lang, slug = name.split(":") if ":" in name else ("en", name)
        key = f"orig_{lang}_{slug}"
        file = self.credits[key]["file"]
        caption = content.CAPTIONS.get(slug) or file.rsplit(".", 1)[0].replace("_", " ").capitalize()
        return [key, caption, f"[F:{lang}/File:{file}]"]

    def visuals(self, page):
        pid = page["id"]
        out = []
        for at, title, names in content.ORIG.get(pid, []):
            out.append({"at": at, "kind": "origs", "title": title, "items": [self.original(n) for n in names]})
        for at, title, names in content.RENDERS.get(pid, []):
            items = [[n, content.CAPTIONS.get(n) or n.replace("_wiki", "").replace("_", " ").replace("suv port", "SUV").replace("suv", "SUV").replace(" l", " level ").replace("SUV ", "").capitalize(), ""] for n in names]
            out.append({"at": at, "kind": "origs", "title": title, "items": items, "note": content.RENDER + "s."})
        return page.get("visuals", []) + out + content.VISUALS.get(pid, [])

    def link(self, href, page, root):
        if re.match(r"[a-z]+:|#", href):
            return href
        target, _, anchor = href.partition("#")
        anchor = "#" + anchor if anchor else ""
        stem = pathlib.PurePosixPath(target).stem
        if target.endswith("references/houses.md"):
            stem = "house-references"
        elif target == "README.md" and page["path"].startswith("docs/origins-wiki"):
            stem = "overview"
        if target == "../tools/wiki/static/legacy.html":
            return root + "static/legacy.html" + anchor
        if stem in self.pages:
            return root + self.url(stem) + anchor
        base = pathlib.PurePosixPath(page["path"]).parent
        resolved = pathlib.Path(ROOT / base / target).resolve().relative_to(ROOT).as_posix()
        if not (ROOT / resolved).exists():
            raise SystemExit(f"{page['path']}: broken link {href}")
        return f"{REPO}/blob/main/{resolved}{anchor}"

    def body(self, page, root):
        refs = Refs()
        raw = md.render(page["md"])
        raw = re.sub(r"^\s*<h1>(.*?)</h1>", "", raw, count=1, flags=re.S)
        raw = re.sub(r'href="([^"]+)"', lambda m: f'href="{e(self.link(html.unescape(m[1]), page, root))}"', raw)
        chunks = re.split(r"(?=<h[23]>)", raw)
        sections, toc, ids = [], [], set()
        for chunk in chunks:
            m = re.match(r"<h([23])>(.*?)</h\1>", chunk, re.S)
            if not m:
                sections.append({"level": 0, "title": "", "html": refs.apply(chunk)})
                continue
            tags = "".join(re.findall(TAG, m[2]))
            title = re.sub(r"\s+", " ", re.sub(TAG, "", m[2])).strip()
            sid = base = slugify(strip_tags(title))
            i = 2
            while sid in ids:
                sid = f"{base}-{i}"
                i += 1
            ids.add(sid)
            cite = refs.sup(tags) if tags else ""
            heading = f'<h{m[1]} id="{sid}">{title}{cite}<a class="anchor" href="#{sid}" aria-label="Link to this section">#</a></h{m[1]}>'
            sections.append({"level": int(m[1]), "title": strip_tags(title), "id": sid, "html": heading + refs.apply(chunk[m.end():])})
            toc.append((int(m[1]), sid, title))
        for s in sections:
            text = re.sub(r"<(h[23]).*?</\1>|<sup.*?</sup>", " ", s["html"], flags=re.S)
            text = re.sub(r"\s+", " ", strip_tags(re.sub(r"</(?:td|th|li|p|tr)>", " ", text))).strip()
            if text or s["title"]:
                self.search.append([page["title"], self.url(page["id"]), s.get("id", ""), s["title"], text])
        tail = []
        for v in self.visuals(page):
            block = self.visual(v, root, refs)
            if v["at"] == "top":
                sections[0]["html"] += block
                continue
            if v["at"] == "end":
                tail.append(block)
                continue
            i = next((i for i, s in enumerate(sections) if s["title"].startswith(v["at"])), None)
            if i is None:
                raise SystemExit(f"{page['id']}: no section '{v['at']}' for '{v['title']}'")
            sections[i]["html"] += block
        page["toc"] = toc
        joined = "".join(s["html"] for s in sections) + "".join(tail)
        joined = re.sub(r"<table>.*?</table>", lambda m: f'<div class="table">{m[0]}</div>', joined, flags=re.S)
        return joined + refs.section()

    def visual(self, v, root, refs):
        kind = v["kind"]
        note = v.get("note", "")
        if kind == "origs":
            inner = self.gallery(v["items"], root, refs)
        elif kind == "legacy-demo":
            inner = (
                f'<a href="{root}static/legacy.html"><img src="{root}static/legacy-gear.png" '
                'alt="Open the browser demo with sample loot and inventory slots" width="942" loading="lazy"></a>'
            )
        elif kind == "arland":
            inner = arland_gallery(v["items"], root)
        elif kind == "videos":
            inner = videos(v["items"])
            note = ""
        else:
            inner = CHARTS[kind](v)
        if note:
            run = TAG_RUN.sub(lambda m: m[2] + refs.sup(m[1]), e(note, quote=False).replace("&lt;", "<").replace("&gt;", ">"))
            inner += f'<p class="note">{run if re.sub("<.*?>", "", run).strip(" 0123456789") else "Source" + run}</p>'
        return f'<section class="block"><h4>{e(v["title"])}</h4>{inner}</section>'

    def write(self, page, main, root, aside="", wide=False):
        path = self.out / self.url(page["id"])
        path.mkdir(parents=True, exist_ok=True)
        (path / "index.html").write_text(self.shell(page, main, root, aside, wide), encoding="utf-8")

    def nav(self, current, root):
        groups = []
        for title, entries in NAV:
            links = "".join(
                f'<li><a href="{root}{self.url(pid)}"{" aria-current=page" if pid == current or (pid == "vehicles" and current.startswith("v-")) else ""}>{e(label)}</a></li>'
                for pid, label in entries
            )
            groups.append(f"<section><h2>{e(title)}</h2><ul>{links}</ul></section>")
        return "".join(groups)

    def shell(self, page, main, root, aside="", wide=False):
        title = "Origins wiki" if page["id"] == "home" else f"{page['title']} | Origins wiki"
        description = page.get("description") or "Everything we could find about DayZ Origins, the Arma 2 mod, with a source on every fact."
        values = {
            "title": e(title),
            "description": e(description),
            "root": root,
            "site": SITE,
            "social_image": "static/arland/gear.jpg" if page["id"] in ("legacy", "legacy-status") else "img/orig_en_stronghold.jpg",
            "repo": REPO,
            "url": self.url(page["id"]),
            "id": page["id"],
            "wide": " wide" if wide else "",
            "nav": self.nav(page["id"], root),
            "main": main,
            "aside": aside,
        }
        template = (HERE / "page.html").read_text(encoding="utf-8")
        return re.sub(r"\{\{(\w+)\}\}", lambda m: values[m[1]], template)


def arland_gallery(items, root):
    figures = []
    for name, caption, animated in items:
        path = f"{root}static/arland/{name}"
        credit = "Ashfall · Arland · Reforger 1.9.0.42"
        still = (
            f'<a class="shot" href="{path}.jpg" data-caption="{e(caption)}" data-credit="{credit}">'
            f'<img src="{path}.jpg" width="1280" height="720" alt="{e(caption)}" loading="lazy"></a>'
        )
        play = ""
        if animated:
            play = (
                f' <a class="shot" style="display:inline;background:none" href="{path}.gif" '
                f'data-caption="{e(caption)}" data-credit="{credit} · Selected frames" '
                f'aria-label="Play GIF — {e(caption)}">Play GIF</a>'
            )
        figures.append(f'<figure style="--r:1.778;margin:0">{still}<figcaption>{e(caption)}{play}</figcaption></figure>')
    if len(figures) == 1:
        return figures[0]
    return f'<div class="gallery">{"".join(figures)}</div>'


def videos(items):
    cards = []
    for vid, title in items:
        cards.append(
            f'<li><button class="video" data-video="{e(vid)}"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5v14l11-7z"/></svg><span>{e(title)}</span></button></li>'
        )
    return f'<ul class="videos">{"".join(cards)}</ul>'


def signed(value, unit=""):
    text = f"{value:+,}" if unit == "±" else f"{value:,}"
    return text.replace("-", "−")


def bars(v):
    values = [x for _, x in v["items"]]
    negative = min(values) < 0
    top = v.get("max") or max(abs(x) for x in values)
    unit = v.get("unit", "")
    rows = []
    for label, x in v["items"]:
        side = "neg" if x < 0 else "pos"
        text = signed(x, "±" if negative else "") + (f" {unit}" if unit and unit not in ("blood", "items") else "")
        rows.append(f'<div class="bar {side}"><span class="label">{e(label)}</span><span class="track"><i style="--w:{abs(x) / top:.4f}"></i><b>{e(text)}</b></span></div>')
    return f'<div class="bars{" diverging" if negative else ""}">{"".join(rows)}</div>'


def grouped(v):
    top = max(x for _, xs in v["rows"] for x in xs)
    legend = "".join(f'<li class="s{i + 1}">{e(n)}</li>' for i, n in enumerate(v["series"]))
    rows = []
    for label, xs in v["rows"]:
        inner = "".join(f'<span class="track s{i + 1}"><i style="--w:{x / top:.4f}"></i><b>{x:,}</b></span>' for i, x in enumerate(xs) if x)
        rows.append(f'<div class="bar group"><span class="label">{e(label)}</span><span>{inner}</span></div>')
    return f'<ul class="legend">{legend}</ul><div class="bars">{"".join(rows)}</div>'


def matrix(v):
    top = max(abs(x) for _, xs in v["rows"] for x in xs)
    head = "".join(f'<th scope="col">{e(c)}</th>' for c in v["cols"])
    rows = []
    for label, xs in v["rows"]:
        cells = "".join(
            f'<td class="{"neg" if x < 0 else "pos" if x else "zero"}" style="--t:{abs(x) / top:.3f}">{signed(x, "±") if x else "0"}</td>' for x in xs
        )
        rows.append(f'<tr><th scope="row">{e(label)}</th>{cells}</tr>')
    data = e(json.dumps({"names": v["cols"], "rows": [r[1] for r in v["rows"]]}))
    return (
        f'<div class="duel" data-duel="{data}"></div><div class="scroll"><table class="matrix"><thead><tr><th>Killer, then victim</th>{head}</tr></thead>'
        f'<tbody>{"".join(rows)}</tbody></table></div>'
    )


def steps(v):
    return '<ol class="steps">' + "".join(f"<li><b>{e(a)}</b><span>{e(b)}</span></li>" for a, b in v["items"]) + "</ol>"


def timeline(v):
    return '<ol class="timeline">' + "".join(f"<li><b>{e(a)}</b><div>{f'<time>{e(d)}</time>' if d else ''}{e(b)}</div></li>" for a, d, b in v["items"]) + "</ol>"


CHARTS = {"bars": bars, "grouped": grouped, "matrix": matrix, "steps": steps, "timeline": timeline}
STATUS = {"in": "In Ashfall", "testing": "Being tested", "missing": "Not in Ashfall yet"}


def add_hits(text):
    lines = []
    for line in text.split("\n"):
        if line.startswith("| Weapon |"):
            line = line.replace("| Damage |", "| Damage | Hits to kill |")
        elif line.startswith("|---") and lines and "Hits to kill" in lines[-1]:
            line += "---|"
        elif line.startswith("| ") and lines and any("Hits to kill" in x for x in lines[-60:]):
            cells = line.split("|")
            m = re.search(r"\d{3,5}", cells[2])
            cells.insert(3, f" {math.ceil(12000 / int(m[0]))} " if m else " ")
            line = "|".join(cells)
        lines.append(line)
    return "\n".join(lines)


def roadmap_table(text):
    def row(m):
        cells = m[0].split("|")
        state = cells[3].strip()
        word = re.fullmatch(r"(done|partial|missing)(?: [(](.+)[)])?", state)
        if not word or (state == "done") != cells[2].startswith(" ✅ "):
            raise SystemExit(f"Invalid roadmap status or completion marker on item {cells[1].strip()}: {state}")
        cells[2] = cells[2].removeprefix(" ✅ ")
        if word[2]:
            cells[3] = f" {word[1]}: {word[2]} "
        return "|".join(cells)

    text = re.sub(r"(?m)^\| \d+ \|.*$", row, text)
    return text


def stat_rows(page):
    s = page["stats"]
    rows = []
    if s["seats"]:
        rows.append(("Seats", s["seats"]))
    if s["items"] is not None:
        rows.append(("Storage", f"{s['items']} items, {s['weapons']} weapons, {s['backpacks']} backpacks" if s["items"] else "None"))
    if s["speed"]:
        rows.append(("Top speed", f"{s['speed']} km/h"))
    if s["armed"]:
        rows.append(("Armed", "Yes"))
    if s["upgrades"]:
        rows.append(("Reinforceable", "Yes"))
    if page["spawns"]:
        rows.append(("Spawn points in 1.7.1", page["spawns"]))
    return rows


def vehicle_card(site, page, group, root):
    s = page["stats"]
    facts = []
    if s["seats"]:
        facts.append(f"{s['seats']} seat" + ("s" if s["seats"] > 1 else ""))
    if s["items"]:
        facts.append(f"{s['items']} items")
    if s["speed"]:
        facts.append(f"{s['speed']} km/h")
    if s["armed"]:
        facts.append("armed")
    picture = f'<img src="{root}img/thumb/{page["thumb"]}.webp" alt="" loading="lazy" decoding="async">' if page["thumb"] else '<span class="nopic">No picture found</span>'
    return (
        f'<li data-group="{group}" data-status="{page["status"]}" data-armed="{s["armed"] or 0}" data-name="{e(page["title"].lower())}" data-seats="{s["seats"] or 0}" data-items="{s["items"] or 0}" data-speed="{s["speed"] or 0}">'
        f'<a href="{root}{site.url(page["id"])}">{picture}<strong>{e(page["title"])}</strong><span class="facts">{e(", ".join(facts) or "No stats known")}</span>'
        f'<span class="status {page["status"]}">{STATUS[page["status"]]}</span></a></li>'
    )


def vehicle_browser(site, vpages, root):
    by_slug = {p["slug"]: p for p in vpages}
    cards = "".join(vehicle_card(site, by_slug[slug], key, root) for key, _, slugs in vehicles.GROUPS for slug in slugs)
    kinds = "".join(f'<label><input type="checkbox" name="group" value="{k}">{e(n)}</label>' for k, n, _ in vehicles.GROUPS)
    states = "".join(f'<label><input type="checkbox" name="status" value="{k}">{e(n)}</label>' for k, n in STATUS.items())
    return f'''<form class="filters" id="vehicle-filters">
<input type="search" name="q" placeholder="Filter by name" aria-label="Filter by name">
<label class="select">Sort by <select name="sort"><option value="">type</option><option value="name">name</option><option value="items">storage</option><option value="speed">top speed</option><option value="seats">seats</option></select></label>
<fieldset><legend>Type</legend>{kinds}</fieldset>
<fieldset><legend>Ashfall</legend>{states}<label><input type="checkbox" name="armed" value="1">Armed only</label></fieldset>
<output id="vehicle-count">{len(vpages)} vehicles</output></form><ul class="cards" id="vehicle-cards">{cards}</ul>'''


def infobox(site, page, root):
    picture = ""
    if page["lead"]:
        image, caption, tag = page["lead"]
        credit = source(*TAG_ONE.match(tag).groups())[0] if tag else content.RENDER
        picture = site.image(image, caption, root, credit)
    rows = "".join(f"<dt>{e(k)}</dt><dd>{e(str(v))}</dd>" for k, v in stat_rows(page))
    rows += f'<dt>Ashfall</dt><dd><span class="status {page["status"]}">{STATUS[page["status"]]}</span><br>{e(page["detail"])}</dd>'
    return f'<aside class="infobox">{picture}<dl>{rows}</dl><p>Stats mostly from the English fandom vehicle table, speeds from the Russian one. Other values are below.</p></aside>'


def map_page(site, root):
    layers = "".join(f'<label class="{k}"><input type="checkbox" value="{k}" checked><i></i>{e(n)}</label>' for k, n in content.MAP_LAYERS)
    markers, entries = [], {k: [] for k, _ in content.MAP_LAYERS}
    for pid, name, kind, x, y, text, target in content.MAP_PLACES:
        page, _, anchor = target.partition("#")
        href = root + page + "/" + ("#" + anchor if anchor else "")
        markers.append(f'<button class="marker {kind}" id="m-{pid}" data-id="{pid}" data-kind="{kind}" data-text="{e(text)}" data-href="{e(href)}" style="left:{x / 11:.2f}%;top:{y / 11:.2f}%"><i></i><span>{e(name)}</span></button>')
        entries[kind].append(f'<li data-kind="{kind}"><a href="#{pid}">{e(name)}</a></li>')
        site.search.append(["Map", "map/", pid, name, text])
    listing = "".join(f'<section data-kind="{k}"><h2>{e(n)}</h2><ul>{"".join(entries[k])}</ul></section>' for k, n in content.MAP_LAYERS)
    return f'''<h1>Map of Taviana</h1>
<p class="lead">Where Origins put its towns, traders and trouble. Drag to move, scroll or pinch to zoom, pick a marker to read about it.</p>
<div class="map" id="map"><div class="stage"><img src="{root}img/orig_de_taviana_origins.jpg" width="1100" height="1100" alt="Topographic map of the Taviana islands" draggable="false">{"".join(markers)}</div>
<div class="zoom"><button data-zoom="1" aria-label="Zoom in">+</button><button data-zoom="-1" aria-label="Zoom out">−</button><button data-zoom="0">Reset</button></div>
<div class="place" id="place" hidden></div></div>
<form class="layers" id="layers">{layers}</form><div class="places">{listing}</div>
<p class="note">Map picture from the <a href="https://dayz-origins.fandom.com/de/wiki/Datei:Taviana_Origins.jpg">German fandom wiki</a>. Markers are placed from the town names on it and the descriptions on the <a href="{root}places/">Places</a> page. Trader Island isn't drawn on this version of the map.</p>'''


def planner():
    boxes = "".join(f'<label><input type="checkbox" value="{e(k)}">{e(k)}</label>' for k in content.PLANNER)
    return f'''<section class="block planner" id="planner" data-plan="{e(json.dumps(content.PLANNER))}"><h4>What do you need to gather?</h4>
<fieldset><legend>Pick what you want to build and tick off what you have. Your list is kept in this browser.</legend>{boxes}</fieldset><div class="need"></div></section>'''


def roadmap_progress(text):
    total = len(re.findall(r"(?m)^\| \d+ \|", text))
    done = len(re.findall(r"(?m)^\| \d+ \| ✅", text))
    return done, total


def page_nav(site, page, root):
    order = [(pid, label) for _, entries in NAV for pid, label in entries]
    ids = [p for p, _ in order]
    if page["id"] not in ids:
        return ""
    i = ids.index(page["id"])
    out = ""
    if i:
        out += f'<a rel="prev" href="{root}{site.url(ids[i - 1])}"><small>Previous</small>{e(order[i - 1][1])}</a>'
    if i + 1 < len(ids):
        out += f'<a rel="next" href="{root}{site.url(ids[i + 1])}"><small>Next</small>{e(order[i + 1][1])}</a>'
    return f'<nav class="pager" aria-label="Previous and next page">{out}</nav>'


def toc(page):
    entries = [t for t in page["toc"]]
    if len(entries) < 3:
        return ""
    links = "".join(f'<li class="l{level}"><a href="#{sid}">{strip_tags(title) and e(strip_tags(title))}</a></li>' for level, sid, title in entries)
    return f'<nav class="toc" aria-label="On this page"><h2>On this page</h2><ol>{links}</ol></nav>'


def check_links(out):
    missing = []
    files = {}
    for path in out.rglob("index.html"):
        text = path.read_text(encoding="utf-8")
        files[path.resolve()] = (text, set(re.findall(r'\sid="([^"]+)"', text)) | set(re.findall(r'data-id="([^"]+)"', text)))
    for path, (text, _) in files.items():
        for ref in re.findall(r'\s(?:href|src)="([^"]+)"', text):
            ref = html.unescape(ref)
            if re.match(r"[a-z]+:", ref):
                continue
            target, _, anchor = ref.partition("#")
            file = (path.parent / target.split("?")[0]).resolve() if target else path
            if file.is_dir():
                file = file / "index.html"
            if not file.exists() or (anchor and file in files and anchor not in files[file][1]):
                missing.append(f"{path.relative_to(out.resolve())}: {ref}")
    if missing:
        raise SystemExit("Broken links:\n" + "\n".join(sorted(set(missing))))


def home(site, vpages, root):
    done, total = roadmap_progress((DOCS / "roadmap.md").read_text(encoding="utf-8"))
    playable = sum(p["status"] != "missing" for p in vpages)
    values = {
        "root": root,
        "done": str(done),
        "total": str(total),
        "playable": str(playable),
        "vehicles": str(len(vpages)),
        "videos": videos([content.WORLD_VIDEOS[2], content.HOUSE_VIDEOS[0], content.WORLD_VIDEOS[0], content.MISSION_VIDEOS[2]]),
    }
    return re.sub(r"\{\{(\w+)\}\}", lambda m: values[m[1]], (HERE / "home.html").read_text(encoding="utf-8"))


def main():
    out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ROOT / "work" / "wiki").resolve()
    out.mkdir(parents=True, exist_ok=True)
    site = Site(out)
    site.copy_images()
    shutil.copytree(HERE / "static", out / "static", dirs_exist_ok=True)
    shutil.copytree(HERE / "fonts", out / "static" / "fonts", dirs_exist_ok=True)

    vmain, vdata, vpages = vehicles.build((WIKI / "vehicles.md").read_text(encoding="utf-8"), WIKI / "img")
    override = {"vehicles": vmain, "vehicles-data": vdata}
    for _, entries in NAV:
        for pid, label in entries:
            if pid == "map":
                site.pages[pid] = {"id": pid, "title": "Map of Taviana", "description": "Interactive map of Taviana with spawn towns, traders, guarded places and loot."}
                continue
            path = FILES.get(pid, f"docs/origins-wiki/{pid}.md")
            text = override.get(pid) or (ROOT / path).read_text(encoding="utf-8")
            if pid == "weapons":
                text = add_hits(text)
            if pid == "roadmap":
                text = roadmap_table(text)
            heading = re.search(r"(?m)^# (.+)$", text)[1]
            site.pages[pid] = {"id": pid, "title": heading, "md": text, "path": path}
    for page in vpages:
        site.pages[page["id"]] = {**page, "path": "docs/origins-wiki/vehicles.md"}

    groups = {slug: (name, slugs) for _, name, slugs in vehicles.GROUPS for slug in slugs}
    for pid, page in site.pages.items():
        depth = site.url(pid).count("/")
        root = "../" * depth
        if pid == "map":
            site.write(page, map_page(site, root), root, wide=True)
            continue
        body = site.body(page, root)
        before = f"<h1>{e(page['title'])}</h1>"
        after = ""
        if pid == "vehicles":
            before += vehicle_browser(site, vpages, root)
        if pid == "legacy":
            page["description"] = "See Ashfall’s Gear window and inventory limits on Arland, watch transfers and try the Legacy browser demo."
        if pid == "legacy-status":
            page["description"] = "Enable Legacy in Ashfall, configure the wheel and slot limits, and check local test results and outstanding multiplayer tests."
        if pid == "houses":
            before += planner()
        if pid == "roadmap":
            done, total = roadmap_progress((DOCS / "roadmap.md").read_text(encoding="utf-8"))
            before += f'<div class="progress"><b>{done} of {total}</b> items done<progress value="{done}" max="{total}">{done} of {total}</progress></div>'
        if pid.startswith("v-"):
            name, slugs = groups[page["slug"]]
            before = f'<p class="crumb"><a href="{root}vehicles/">Vehicles</a></p>' + before + infobox(site, page, root)
            others = "".join(f'<li><a href="{root}vehicles/{s}/"{" aria-current=page" if s == page["slug"] else ""}>{e(site.pages["v-" + s]["title"])}</a></li>' for s in slugs)
            after = f'<section class="more"><h2>{e(name)}</h2><ul>{others}</ul></section>'
        edit = f'<p class="edit"><a href="{REPO}/edit/main/{page["path"]}">Edit this page on GitHub</a></p>'
        aside = "" if pid in ("vehicles", "vehicles-data", "roadmap") else toc(page)
        site.write(page, f"{before}{body}{after}{edit}{page_nav(site, page, root)}", root, aside, wide=not aside)

    site.write({"id": "home", "title": "Origins wiki"}, home(site, vpages, ""), "")
    missing = site.shell({"id": "404", "title": "Page not found"}, '<h1>Page not found</h1><p class="lead">This page doesn\'t exist. Search for what you need, or start from the <a href="/ashfall/">front page</a>.</p>', "/ashfall/")
    (out / "404.html").write_text(missing, encoding="utf-8")
    (out / "search.json").write_text(json.dumps(site.search, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    (out / ".nojekyll").touch()
    urls = "".join(f"<url><loc>{SITE}{site.url(pid)}</loc></url>" for pid in ["home", *site.pages])
    (out / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>', encoding="utf-8")
    check_links(out)
    print(f"{len(site.pages) + 1} pages, {len(site.search)} search entries in {out}")


if __name__ == "__main__":
    main()
