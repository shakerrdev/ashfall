# Porting original Arma 2 models

DayZ Origins used Bohemia's own Arma 2 / Operation Arrowhead vehicles. The most accurate way to get them into Ashfall is to port those exact models rather than rebuild them.

## Source data and licence

Bohemia publishes the game data as Arma Licensed Data Packages (https://www.bohemia.net/community/licenses/licensed-data-packages).

| Pack | Contents |
|---|---|
| `ALDP_A2OADLC_PBOs_DPL_APL.zip` | OA DLCs (BAF, PMC, ACR), including `OA_PMC/wheeled_pmc.pbo` (Armored SUV) |
| `ALDP_A2OA_PBOs_DPL_APL_part1/2.zip` | Arma 2 OA base data, including `air_e` (the CH-47 minigun texture used by the SUV MG) |
| `ALDP_A2_PBOs_DPL_APL_part1-3.zip` | Arma 2 base data |

These packs are under the Arma Public License (APL), whose full text is in `docs/licenses/Arma_Public_License.txt`. Section 1.c covers "existing and future Arma games", so Arma Reforger is allowed. The conditions are:

- Credit Bohemia Interactive.
- No commercial use.
- Arma games only.

Anything Ashfall ships that is derived from this data must keep those terms.

## Pipeline

1. `python3 tools/a2port/convert.py <file.pbo> <out>`
   - Unpacks the PBO.
   - Builds a patched [odol2mlod](https://github.com/yegorovi/odol2mlod) (pinned commit plus `odol2mlod.patch`).
   - Converts every binarized `.p3d` to MLOD and writes a `_proxies.txt` with the proxy transforms and bounding centre.
   - Decodes every `.paa` to `.png`.
2. `tools/a2port/mlod.py` reads MLOD: LODs, points, faces with UVs, textures and materials, named selections and properties.
3. `python3 tools/a2port/preview_p3d.py <model_mlod.p3d> <out_prefix>` loads LOD 0 and its proxies (such as the minigun) into Blender with the decoded textures. It renders four views for comparison against reference screenshots.

### Things the patch and importer fix

- **Bone selections.** Upstream drops the per-vertex bone count when it reads vertex bone refs, so every bone-driven selection (wheels, turret, hatches) came out empty. The patch keeps the count.
- **Proxy dump.** Binarization removes proxy triangles. The patch dumps the stored proxy matrices. The bounding centre must be added to the positions, because the vertices get it back and the proxies don't.
- **Untextured triangles.** Untextured triangles in visual LODs are proxy leftovers and are skipped.
- **Corrupt push-bar vertices.** The Armored SUV has 8 underbody vertices with corrupt heights (the push-bar rails). `repair()` snaps a vertex back to its nearest face partner's height when every edge it has is longer than 1.2 m and it sits more than 1 m off its face partners' median height.

## Arma to Blender axes

Arma is x right, y up, z forward. The importer maps `(x, y, z) -> (x, z, y)`. The PMC SUV's nose points towards Arma -z, so it faces Blender -y.
