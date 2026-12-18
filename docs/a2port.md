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

## Armored SUV (SUV MG) into Reforger

1. **Convert in the cloud or on Linux.** `python3 tools/a2port/convert.py wheeled_pmc.pbo work/a2port`
2. **Build textures.** `python3 tools/a2port/suv_textures.py work/a2port/ca/wheeled_pmc/ArmoredSUV/ArmoredSUV_PMC_mlod.p3d` writes `Assets/Vehicles/Wheeled/ASH_ArmoredSUV/Data/*_BCR.png` and `*_NMO.png`:
   - BCR: albedo, with roughness in A derived from `_smdi`.
   - NMO: the swizzled `_nohq` (X is in alpha) with green flipped from OpenGL to DirectX, chrome UV islands as metalness, and AO set to 1.
3. **Export on the PC.** Workbench must be open. Put `tools/blender/port_suv.py` in `work\blender-request` and wait for the dev loop. The script:
   - Registers the textures with Workbench and writes the `.emat` files with the real texture GUIDs.
   - Swaps the sample car body for the ported mesh, with the minigun merged in from its proxy.
   - Moves the wheel chains, seats, lights and exhaust to the SUV's own positions.
   - Builds 32 physics hulls from the Geometry LOD and fire geometry from the 6e15 LOD.
   - Exports `ASH_ArmoredSUV.fbx` and `ASH_ArmoredSUV_Wheel.fbx`.
4. **Write the prefabs.** `python3 tools/a2port/gen_suv_prefab.py` writes the xob and emat metas, the wheel part, the new `ASH_ArmoredSUV.et`, and a compatibility prefab at `ASH_ArmoredSUV_Procedural.et`. The procedural mesh was retired. Its old prefab GUID now inherits the current SUV with its wheel, suspension and material setup. The new prefab keeps the GUID and switches off the sample car's emissive lens meshes. It also sets mass (2.7 t), engine, suspension and wheel radius.

`suv_build.py` holds all of the geometry logic and needs only `bpy`, so it can be checked in the cloud by rendering it.

### Minigun turret

This copies the vanilla M1025 Humvee roof gun: a `Turret` entity for the ring and the gunner, plus a weapon entity for the gun. The prefabs are written by `gen_suv_prefab.py`.

- **`ASH_ArmoredSUV_Turret.xob`** (prefab `Parts/ASH_ArmoredSUV_Turret.et`, based on `M1025_gun_mount.et`):
  - Holds the original rotating turret parts: `otocvez`, both gull-wing shields (`poklop1`/`poklop2`) and `gunholder`.
  - Bone `v_turret_01` sits on the A2 turret axis (`osaveze`) and turns a full 360 degrees through the vanilla `TurretHUMVEE.pap`.
  - `gunner_idle` turns with it. It uses the A2 gunner proxy position, with the feet 1.3 m below the grips (`GRIP_ABOVE_FEET` in `suv_build.py`).
  - `v_gun_possition` is on the A2 gun axis (`osahlavne`).
  - Each part has a 5 mm armour fire-geometry hull.
  - The SUV prefab mounts it in a `Turret` slot at the ring position. The gunner gets in through the rear doors, as in the Humvee.
- **`ASH_M134_SUV.xob`** (prefab `Prefabs/Weapons/HeavyWeapons/ASH_M134_SUV.et`, based on `HMG_M2HB_pintle_M1025.et`):
  - Holds the original minigun and gatling barrels.
  - Bones: `w_root` and `w_turret_vertical` for the pintle, and `barrel_muzzle` and `barrel_chamber` from the A2 memory points.
  - `v_hand_l_target` and `v_hand_r_target` sit on the spade grips, which were found in the minigun mesh.
  - `w_sight` sits above the receiver.
  - The pintle swivels ±25 degrees and elevates from -15 to 40 degrees.
  - It fires 3000 rounds a minute, using the M60D 7.62x51 magazine well and sound.
  - It takes `ASH_M134Belt` (2000 rounds, like the A2 `2000Rnd_762x51_M134`), which is also rare military and crash loot.
- **Not done yet:** the barrels don't spin, the minigun texture is the plain Gun material, and the M60D shot sound plays once per round.

### Lowering the gun and closing the hatch

The original Arma 2 PMC SUV could already do this. The ODOL keeps the model.cfg animations, and the patched converter now dumps them as `ANIM`, `ANIMAXIS` and `BONE` lines in `_proxies.txt`:

| Animation | Bone | What it does |
|---|---|---|
| `HideGun_01` | `gunholder` | swings the gun arm 153 degrees into the car |
| `HideGun_02`–`04` | `otochlavensuv` | counter-rotates the gun in three steps that add up to −153 degrees, so it ends level |
| `CloseCover1`/`2` | `poklop1`/`poklop2` | folds each shield 90 degrees into a flat hatch cover |
| `MachineGun` | `gatling_1` | spins the barrels |

The turret xob has matching bones:

- `v_gunholder` and `v_gun_possition` (the weapon hangs on it), placed on the A2 hinges.
- `v_hatch_1` and `v_hatch_2`.
- `w_gatling` on the weapon.

`ASH_SuvTurretComponent`, on the turret prefab, plays the sequence with `Animation.SetBoneMatrix`. It uses Rodrigues rotations about the A2 axes converted to Enfusion coordinates, with the angle sign kept because the axis swap flips handedness. The gun takes the first 65% of the 4 seconds and the shields the rest. The stowed state is a replicated `RplProp`.

The `gunner` context gets two actions, available only to people inside the SUV: "Lower minigun and close hatch" (only when the gunner seat is empty) and "Open hatch and raise minigun". While the hatch is closed or moving, modded `SCR_GetInUserAction` and `SCR_SwitchSeatAction` refuse the turret seat. The barrels spin up while the belt's ammo count drops.

If an axis turns the wrong way in game, flip the attribute on the turret prefab (`m_vHolderAxis`, `m_vHatch1Axis`, ...). No code change is needed.

### Roof hole

The original model never cut a hole: the roof and headliner run straight under the turret ring, and the A2 gunner clipped through them. `Port.cut_hatch()` does an exact boolean of a 0.535 m cylinder through the body at the ring axis (`HATCH_RADIUS`, `HATCH_CUT`). The ring's own inner wall at r = 0.54 m, which runs from just below the headliner to just above the roof, lines the opening. Polygons left by the cut that have more than four corners are triangulated.
