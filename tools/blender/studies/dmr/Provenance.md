# Ashfall / DMR

Arma 2 Sample Models and Arma Licensed Data Pack © 2013 Bohemia Interactive a.s. All rights reserved. Modified for Ashfall, a noncommercial Arma Reforger project. [Arma Public License](Arma_Public_License.txt) applies. Keep attribution and notices, Arma only, no commercial use. See both packaged readmes and the full license for the warranty disclaimer and conditions.

## Source and decision

[Official packages](https://www.bohemia.net/community/licenses/licensed-data-packages) · [APL](https://www.bohemia.net/en/licenses/arma-public-license)

- [A2SM_Data_DPL_APL.zip](https://tr4.bistudio.com/A2SM_Data_DPL_APL.zip) contains Weapons/CA/Weapons/DMR/config.cpp. CfgWeapons → DMR inherits Rifle but declares model directly as &#92;ca&#92;weapons&#92;DMR&#92;us_dmr. Used the adjacent editable us_dmr.p3d (MLOD, SHA256 e9bdded6c47f59a8f41d8464a1ad680d26716fe5b3db30c955fafd61a5027269). The optic is built into this mesh. The separate 2Dscope_MilDot_10 overlay is outside the static study.
- [ALDP_A2_PBOs_DPL_APL_part3.zip](https://tr4.bistudio.com/ALDP_A2_PBOs_DPL_APL_part3.zip) → ALDP_A2_PBOs_APL_part3/weapons.pbo, prefix ca/weapons. DMR/config.bin confirms the same path. DMR/us_dmr.p3d is compiled ODOL. Used the PBO for textures and data/equip/w_us_dmr_ca.paa for comparison. Both packages grant APL adaptation rights for this use.
- The Origins wiki image from docs/origins-wiki/img/orig_en_dmr.jpg matches the stock inventory view and projected MLOD in cap angles, scope position, cheek rest, grip and folded bipod. Its 200 × 100 resolution cannot establish identical geometry, finish or the exact Origins build.

## Adaptation

Baseline uses resolution 1 with CO color. Revision uses View Pilot (1100) with the same scale, original UV layout and finer optic. Omitted untextured proxy/helper triangles and removed one repeated bipod face per scene. Split visible geometry by material and kept source selections as vertex groups. No rig, live game files or playable behavior.

DMR/Data contains us_dmr, scope and bipod_harris RVMATs with matching _CO, _NOHQ, _AS and _SMDI maps (sample TGA references resolved to PBO PAA). Converted NOHQ alpha and inverted green to tangent normals, mixed 25% AS green into color, approximated roughness from SMDI blue and chose metallic values by material. Replaced fake_optics.rvmat with dark reflective glass. Studio lighting substitutes for ca/Data/env_land_co and env_land_optic_co. Omitted ca/weapons/Data/DetailMaps/Metal_rough_DT. Player framing is estimated. No in-game shader or camera validation.

## Checks

Blender 4.5.17 background, three threads. Reopened both packed scenes and imported a separate FBX copy with image search disabled. Four meshes, four assigned materials, nine packed image maps, 5,391 vertices and 5,545 polygons in the revision. All world vertices agree within 0.000001 m. Blender axes are −X forward and +Z up. Bounds span 1.120854 × 0.072322 × 0.294848 m. FBX uses standard −Z forward / Y up export conversion. Workbench and game remain untested.
