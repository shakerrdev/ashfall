# Ashfall / Origins building studies

Open [Compare.html](Compare.html) to review nine original models. Select a building, switch front or rear, and drag to compare the blockout and finished model. Detail views are additional crops. Each folder includes both editable Blender scenes and a textured static FBX of the finished model.

## Roster

At the start of this study the live Ashfall house folder contained hero and bandit levels 1–3. Stronghold already had a separate Blender study. This batch covers the remaining standalone buildable building types identified in docs/origins-wiki/building.md, houses.md, bases.md and fortifications.md. Fences, individual barricades, map landmarks and incremental construction stages are outside this batch.

All mesh shapes and weathered tile materials were modeled for Ashfall. References are existing wiki stills copied for comparison from docs/origins-wiki/img/orig_en_*.jpg. They are separate from the model textures. The gallery pairs each one with its corresponding study. Exact dimensions, hidden sides, colors and interior layout are estimates. The blockouts are earlier visual passes, not playable construction stages.

| Study | Overall XYZ bounds (m) | Triangles | Meshes | Packed maps |
|---|---|---:|---:|---:|
| L4 Mansion | 14.79 × 11.47 × 13.58 | 109,552 | 22 | 13 |
| Electro Nest | 20.01 × 20.01 × 24.51 | 127,310 | 20 | 12 |
| Small garage | 6.44 × 9.25 × 5.14 | 24,724 | 13 | 10 |
| Large garage | 8.34 × 13.28 × 7.54 | 21,464 | 13 | 9 |
| Watchtower | 2.70 × 2.88 × 7.36 | 10,080 | 10 | 9 |
| WT1 | 3.69 × 8.79 × 7.03 | 10,928 | 7 | 8 |
| WT2 | 4.92 × 4.92 × 8.17 | 12,072 | 10 | 8 |
| WT3 | 5.00 × 5.00 × 8.67 | 17,444 | 11 | 8 |
| WT4 | 4.60 × 5.60 × 8.97 | 12,444 | 11 | 9 |

**L4 Mansion** — Shared hero and bandit design. Blue garage doors, stilt deck, striped lookout shaft and covered upper terrace. The rear elevation and room layout are inferred.

**Electro Nest** — Three linked levels on a lattice pylon. The octagonal hangar is posed open, with eight separate leaves and an access hatch. Panel travel and aircraft clearance are untested.

**Small garage** — Low bay with red corner piers, two rows of pressed panels and a single roof obstacle. The rear shelving and trusses are inferred.

**Large garage** — Deep, high bay with dark piers, three rows of pressed panels and three roof obstacles. Separate left and right gate meshes use outer hinge origins.

**Watchtower** — Rough timber legs, mismatched salvage boards and a crossed tyre shield. The ladder and rear bracing are inferred.

**WT1** — Exposed stairs lead to a single open platform with paired tilted shields. The reference shows only a dark underside view.

**WT2** — Patchwork green screening, timber platform and an internal ladder. Only the inside is visible in the reference, so the support frame is an interpretation.

**WT3** — Rust-red ladder screen, splayed steel legs and projecting window shields under a broad roof. The upper enclosure is inferred from below.

**WT4** — Two levels, an open parapet, mixed steel and timber deck, and a raised shield. The lower enclosure and supports are inferred.

## Checks and limitations

Blender 4.5.17 ran in background at three threads. Reopened the nine blockouts and nine final scenes. Confirmed matched camera transforms and orthographic scales, then imported separate copies of the nine FBXs with image search off. Mesh names, mesh counts, evaluated triangle counts, per-face materials, packed texture counts, UV presence, world vertex positions and origins passed. Maximum coordinate difference was below 0.000004 m. The studio floor, lights and cameras are excluded from FBX. Blender uses Z up with fronts facing −Y. Bounds include ramps, roof obstacles and shields.

The tile maps use repeating projected UVs. Blender derives bump from color and FBX viewers may display flatter surfaces. Gates and hangar leaves have individual static pivots. Frame intersections, enclosed spaces and floor openings require a gameplay pass. No tested circulation, gate sweep, locking, moving parts, build stages, storage, collision, navmesh, runtime LODs, prefab edits or Workbench/game tests. The Electro Nest is one assembled concept with an included pylon. Its three habitation levels are not separate faction variants.
