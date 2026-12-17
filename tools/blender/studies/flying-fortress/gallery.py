import argparse
from html import escape
import json
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument("output", type=Path)
parser.add_argument("verification", type=Path)
args = parser.parse_args()
q = json.loads(args.verification.read_text(encoding="utf-8"))
out = args.output
extents = [hi-lo for lo,hi in zip(*q["bounds"])]
gap = min(q["rotor_pairs"].values())

views = (
    ("front", "Front three-quarter", "The glazed cockpit sits above the nose with two forward service cabins flanking it."),
    ("side", "Side elevation", "Wheel contact, deck height and static mast spacing are easiest to compare in profile."),
    ("rear", "Rear three-quarter", "The hinged loading leaf, twin aft wheels and aft engine walkways are visible together."),
    ("overhead", "Overhead", "The aft hubs sit farther outboard. Four separate walkways leave the loading lane clear."),
    ("cargo", "Cargo deck", "Looking from the rear loading leaf along the tie-down rails to the step into the cockpit."),
)

def picture(stage, name, title):
    path = f"renders/{stage}-{name}.jpg"
    return (f'<figure><a href="{path}"><img src="{path}" loading="lazy" '
            f'alt="{escape(title)} in {stage}"></a><figcaption>{stage.title()}</figcaption></figure>')

pairs = "".join(
    f'<article class="view"><h3>{title}</h3><p>{description}</p>'
    f'<div class="pair">{picture("blockout",name,title)}{picture("detail",name,title)}</div></article>'
    for name,title,description in views
)
station_rows = "".join(
    f'<tr><th scope="row">{key[-2:]}</th>'
    + "".join(f"<td>{value:.2f} m</td>" for value in position)
    + "</tr>" for key,position in q["pivots"].items()
)
nearby = ", ".join(sorted({name.split(" | ")[-1] for station in q["near_envelope"].values()
                          for name in station}))
spindle_gap_mm = min(q["spindle_gaps_m"].values())*1000
html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Flying Fortress · Ashfall</title>
<style>
:root {{color-scheme:dark;--ink:#f4efe4;--muted:#bcbeb2;--line:#3a433c;--olive:#1b201d;--amber:#e8bc73}}
* {{box-sizing:border-box}}
body {{margin:0;background:#141916;color:var(--ink);font:16px/1.62 system-ui,sans-serif}}
a {{color:var(--amber);text-underline-offset:.2em}}
a:focus-visible {{outline:2px solid var(--amber);outline-offset:4px}}
header, main, footer {{width:min(1360px,calc(100% - 8vw));margin:auto}}
nav {{display:flex;justify-content:space-between;align-items:center;gap:1.75rem;padding:1.4rem 0;border-bottom:1px solid var(--line);flex-wrap:wrap}}
nav div {{display:flex;gap:1.4rem;flex-wrap:wrap}}
nav strong, .label, figcaption, th {{font:600 .76rem/1.35 ui-monospace,Consolas,monospace;text-transform:uppercase;letter-spacing:.13em}}
nav strong,.label {{color:var(--amber)}}
.hero {{display:grid;grid-template-columns: minmax(255px,.62fr) minmax(0,1.38fr);align-items:center;gap:3vw;padding:3.1rem 0}}
h1,h2,h3 {{line-height:1.04;margin:0;font-weight:600;letter-spacing:-.043em}}
h1 {{font-size:clamp(3.2rem,7vw,7.2rem);font-family:Georgia,serif;font-weight:400}}
h2 {{font-size:clamp(2rem,4vw,3.8rem)}}
h3 {{font-size:clamp(1.3rem,2.1vw,1.95rem)}}
p {{margin:.7rem 0 1.2rem;color:var(--muted);max-width:70ch}}
img {{width:100%;height:auto;display:block}}
figure {{min-width:0;margin:0}}
figure a {{display:block}}
figcaption {{padding:.65rem .8rem;color:var(--muted);background:var(--olive)}}
.stats {{display:grid;grid-template-columns:repeat(3,1fr);margin:0 0 4rem;border-block:1px solid var(--line)}}
.stats div {{padding:1.2rem clamp(.8rem,2vw,2rem);border-right:1px solid var(--line)}}
.stats div:last-child {{border:none}}
.stats dd {{margin:.1rem 0;font:clamp(1.4rem,3vw,2.5rem) Georgia,serif}}
.stats dt {{color:var(--muted);font-size:.88rem}}
section {{margin-bottom:4rem}}
.pair,.copy {{display:grid;grid-template-columns:1fr 1fr;gap:1rem}}
.view {{border-bottom:1px solid var(--line);padding:1.65rem 0}}
.copy {{gap:clamp(1.3rem,5vw,4.7rem);margin-top:1.5rem}}
.refs {{display:grid;grid-template-columns:repeat(3,1fr);gap:1rem;margin:1.4rem 0}}
.refs figcaption {{text-transform:none;letter-spacing:0;font:inherit;font-size:.88rem}}
.refs img {{aspect-ratio:16/9;object-fit:contain;background:#101411}}
table {{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums}}
th,td {{padding:.65rem .5rem;border-bottom:1px solid var(--line);text-align:left}}
td {{color:var(--muted)}}
footer {{border-top:1px solid var(--line);padding:1rem 0 2rem}}
@media(max-width:750px) {{.hero,.copy,.refs {{grid-template-columns:1fr}} .hero {{padding:2rem 0}}}}
@media(max-width:470px) {{.pair {{grid-template-columns:1fr}}}}
</style>
</head>
<body>
<header>
<nav><strong>Ashfall · Vehicle studies</strong><div><a href="#views">Comparison</a><a href="#layout">Dimensions and checks</a><a href="#sources">References</a></div></nav>
<div class="hero">
<div><p class="label">Standalone visual study</p><h1>Flying<br>Fortress</h1>
<p>A survivor-built cargo aircraft with four self-contained rotor cabins, a glazed forward cockpit and an open loading deck.</p>
<p><a href="Flying-Fortress.blend">Editable Blender scene</a><br><a href="Flying-Fortress.fbx">Static FBX</a><br><a href="Flying-Fortress-Blockout.blend">Scale blockout</a></p></div>
<figure><a href="renders/detail-front.jpg"><img src="renders/detail-front.jpg" alt="Flying Fortress on its landing gear, seen from above and forward"></a></figure></div>
<dl class="stats">
<div><dt>Swept span</dt><dd>{2*(6.79+q["radii"]["ASH_FF_Rotor_AL"]):.1f} m</dd></div>
<div><dt>Blade diameter</dt><dd>{2*q["radii"]["ASH_FF_Rotor_FL"]:.2f} m</dd></div>
<div><dt>Clear lane between rails</dt><dd>3.81 m</dd></div>
</dl>
</header>
<main>
<section id="views"><h2>Matched views</h2>{pairs}</section>
<section id="layout"><h2>Dimensions and checks</h2>
<div class="copy">
<div><h3>Layout</h3>
<p>Dimensions describe the Ashfall model. The static parked pose spans {extents[0]:.2f} m across the tips, {extents[1]:.2f} m nose to tail across the parked blades and {extents[2]:.2f} m vertically. The wood cargo platform is about 12.2 m long and 1.99 m above the studio datum. Approximate front and rear wheel tracks are 11.50 m and 12.84 m at the gear stations. The rear lane narrows at the 3.13 m loading leaf.</p>
<p>Four gangways lead from the cargo deck to inward-facing engine service doors. The cockpit has a central rear entry from the deck. The loading leaf has a separate pivot and is shown alongside the deck. Ground loading would require an additional ramp, hoist or dock.</p>
<table><thead><tr><th scope="col">Hub</th><th scope="col">X</th><th scope="col">Y</th><th scope="col">Z</th></tr></thead><tbody>{station_rows}</tbody></table>
<p>Coordinates are in metres, with +Y toward the nose and +Z up. L and R use the aircraft's forward orientation.</p></div>
<div><h3>Blender and FBX</h3>
<p>Blender 4.5.17 reopened both scenes. The parked plan dimensions match the blockout. The added hub caps raise the highest point by 78 mm. Reimport of the static FBX matched {q["meshes"]:,} named meshes, {q["triangles"]:,} evaluated triangles, all four local-Z rotor axes and their origins, four nacelle groups, the ramp hinge and material assignments. The maximum difference in per-mesh bounds was under 0.001 mm.</p>
<p>Evaluated mesh triangles cleared the full static blade sweeps and the hub volumes. The closest rotor discs have {gap:.2f} m of plan-view clearance. The nearby-geometry check flagged only the {escape(nearby)}. The spindle ends sit {spindle_gap_mm:.0f} mm below the turning hubs in this pose. The clearance check uses rigid blades in the landing pose with vertical axes.</p>
<p>The Blender file contains procedural wear and fine surface grain. FBX carries mesh material slots and base material values. Worn paint, material grain and bump effects require a later texture bake for a matching external look.</p>
<p>Pivots support later rigging. Blade flex, mast tilt, landing gear travel, ramp motion, flight behavior, cargo loading and game integration remain open.</p></div>
</div></section>
<section id="sources"><h2>Reference evidence</h2>
<p>The period stills establish the broad concept of a salvaged flying platform with outboard engines, deck access and crew circulation. The wider aft stance, angular machinery cabins, wheeled landing gear, open deck and centered loading leaf are Ashfall design choices. The sources give no reliable co-planar scale reference for this study.</p>
<div class="refs">
<figure><a href="References/orig_en_flying_fortress.jpg"><img src="References/orig_en_flying_fortress.jpg" alt="Origins Wiki still with salvaged engine cabins on either side of the open deck"></a>
<figcaption>Landed oblique. <a href="https://dayz-origins.fandom.com/wiki/Flying_Fortress">Origins Wiki, Flying Fortress</a>.</figcaption></figure>
<figure><a href="References/yt_hoxk_hj3kry.jpg"><img src="References/yt_hoxk_hj3kry.jpg" alt="Archived image over the open deck in flight"></a>
<figcaption>In-flight deck and crew space. <a href="https://www.youtube.com/watch?v=hOXk-Hj3KRY">1.7.7 Sector B flight</a> archive image.</figcaption></figure>
<figure><a href="References/yt_4q9ll4sw14c.jpg"><img src="References/yt_4q9ll4sw14c.jpg" alt="Repair video thumbnail showing all four rotor stations"></a>
<figcaption>Four-station arrangement. <a href="https://www.youtube.com/watch?v=4q9lL4Sw14c">Repair walkthrough</a> thumbnail.</figcaption></figure>
</div>
<p>The archive did not include timestamps for these images. The auto-landing archive image is too distant for geometry. The video links could not be scrubbed in the background session, so the exact landed versus flying gear stance, the original underside and the original cockpit-to-deck route remain unresolved. The <a href="https://www.youtube.com/watch?v=eOEu6M48Bhs">1.7.7 auto-landing clip</a> and the <a href="https://w.atwiki.jp/arma2dayz/pages/292.html">Japanese Flying Fortress guide</a> are retained as source pointers.</p></section>
</main>
<footer><p>Flying Fortress · Ashfall visual study</p></footer>
</body></html>
"""
(out/"Gallery.html").write_text(html, encoding="utf-8")
