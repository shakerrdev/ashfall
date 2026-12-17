import json
from pathlib import Path
import sys
from urllib.parse import urlparse
from html.parser import HTMLParser

root, report = map(Path, sys.argv[1:])
q = json.loads(report.read_text(encoding="utf-8"))
views = [
    ("front", "Front three-quarter", "Tapered nacelle shells, pressed louver grilles and a repaired cockpit surround."),
    ("side", "Side elevation", "Corrugated sheets, lower panel splices and the new observation slots."),
    ("rear", "Rear three-quarter", "The ramp hinge is visibly tied into the deck and its moving leaf."),
    ("overhead", "Overhead", "Rotor spacing and the clear lane remain as before. The tool cover sits off the lane."),
    ("cargo", "Cargo deck", "Canvas, corrugated scrap and new grab rails make the route to the cockpit easier to read."),
]
def figure(path,label):
    return f'<figure><a href="{path}"><img src="{path}" alt="{label}" loading="lazy"></a><figcaption>{label}</figcaption></figure>'

pairs = ""
for key, title, caption in views:
    before = figure(f"../renders/detail-{key}.jpg",f"First study · {title}")
    after = figure(f"renders/detail-{key}.jpg",f"Fabrication refit · {title}")
    pairs += f'<article><h3>{title}</h3><p>{caption}</p><div class="pair">{before}{after}</div></article>'

page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Flying Fortress · Fabrication refit</title>
<style>
:root {{color-scheme:dark;--ink:#f4efe4;--muted:#c0beb1;--line:#3a433c;--olive:#1b201d;--amber:#e8bc73}}
* {{box-sizing:border-box}}
body {{margin:0;background:#141916;color:var(--ink);font:16px/1.6 system-ui,sans-serif}}
a {{color:var(--amber);text-underline-offset:.2em}}
a:focus-visible {{outline:2px solid var(--amber);outline-offset:4px}}
header, main, footer {{width:min(1360px,calc(100% - 8vw));margin:auto}}
nav {{display:flex;justify-content:space-between;align-items:center;gap:1.75rem;padding:1.4rem 0;border-bottom:1px solid var(--line);flex-wrap:wrap}}
nav div {{display:flex;gap:1.4rem;flex-wrap:wrap}}
nav strong, figcaption {{font:600 .76rem/1.35 ui-monospace,Consolas,monospace;text-transform:uppercase;letter-spacing:.13em}}
nav strong {{color:var(--amber)}}
.hero {{display:grid;grid-template-columns:minmax(255px,.62fr) minmax(0,1.38fr);align-items:center;gap:3vw;padding:3.1rem 0}}
h1,h2,h3 {{line-height:1.04;margin:0;font-weight:600;letter-spacing:-.043em}}
h1 {{font:400 clamp(3rem,6.6vw,6.5rem)/1 Georgia,serif}}
h2 {{font-size:clamp(2rem,4vw,3.8rem)}}
h3 {{font-size:clamp(1.3rem,2.1vw,1.95rem)}}
p {{margin:.7rem 0 1.2rem;color:var(--muted);max-width:70ch}}
img {{width:100%;height:auto;display:block}}
figure {{min-width:0;margin:0}}
figure a {{display:block}}
figcaption {{padding:.65rem .8rem;color:var(--muted);background:var(--olive)}}
section {{margin-bottom:3.7rem}}
.pair {{display:grid;grid-template-columns:1fr 1fr;gap:1rem}}
article {{border-bottom:1px solid var(--line);padding:1.65rem 0}}
footer {{border-top:1px solid var(--line);padding:1rem 0 2rem}}
@media(max-width:750px) {{.hero {{grid-template-columns:1fr;padding:2rem 0}}}}
@media(max-width:500px) {{.pair {{grid-template-columns:1fr}}}}
</style>
</head>
<body>
<header>
<nav><strong>Ashfall · Vehicle studies</strong><div><a href="../Gallery.html">First study and reference stills</a><a href="#views">Comparison</a><a href="#export">Export and checks</a></div></nav>
<div class="hero">
<div><h1>Flying Fortress</h1><p>Fabrication refit. A more heavily patched cargo platform with salvaged sheet metal, waxed canvas and rebuilt engine cowlings.</p>
<p><a href="Flying-Fortress.blend">Editable Blender study</a><br><a href="Flying-Fortress-Textured.fbx">Textured static FBX</a></p></div>
{figure("renders/detail-front.jpg","Refit · Front three-quarter")}</div>
</header>
<main>
<section id="views"><h2>Matched views</h2>{pairs}</section>
<section id="export"><h2>Fabrication and export</h2>
<p>The refit keeps the four hub locations, parked envelope and 3.81 m clear loading lane. The cockpit surround, screened deck and heavier seams take cues from the archived Origins stills. The geometry, panel arrangement and finishes are original to Ashfall.</p>
<p>Blender 4.5.17 reopened the editable study and reimported the textured FBX. The check matched {q["meshes"]:,} named meshes, {q["triangles"]:,} evaluated triangles, per-mesh bounds within 0.2 mm, the four rotor and nacelle origins, and the ramp hinge. All mesh UVs were in range. The static blade and hub sweeps cleared nearby geometry. The minimum rotor disc gap remains {min(q["rotor_pairs"].values()):.2f} m.</p>
<p>The FBX embeds the 4096 px base color atlas. Link the roughness atlas as non-color data if your importer leaves it disconnected. The preview below uses the imported FBX with the roughness sidecar connected. Fine procedural bump remains in Blender.</p>
<p><a href="Fortress-BaseColor.png">Base color atlas</a> · <a href="Fortress-Roughness.png">Roughness atlas</a></p>
<div class="pair">{figure("renders/detail-fabrication.jpg","Editable Blender · Nacelle and outrigger close-up")}{figure("renders/textured-front.jpg","Textured FBX · Reimport preview")}</div>
<p>This is a static study. Rotor flex, moving clearances, flight, cargo loading and game integration remain open.</p></section>
</main>
<footer><p>Flying Fortress · Ashfall fabrication refit</p></footer>
</body>
</html>
"""
(root/"Compare.html").write_text(page, encoding="utf-8")

class CheckLinks(HTMLParser):
    def handle_starttag(self,tag,attrs):
        values = dict(attrs)
        if tag == "img":
            assert values.get("alt"), values
        for key in ("href","src"):
            if key in values:
                url = urlparse(values[key])
                if not url.scheme and url.path:
                    target = root/url.path
                    assert target.is_file() and target.stat().st_size>500, target
                    if target.suffix == ".jpg":
                        with target.open("rb") as stream:
                            assert stream.read(2)==b"\xff\xd8", target
                            stream.seek(-2,2)
                            assert stream.read(2)==b"\xff\xd9", target
CheckLinks().feed(page)
print("Refit comparison links, alt text and JPEG structure verified.")
