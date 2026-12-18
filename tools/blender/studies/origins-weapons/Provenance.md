# Ashfall / Arma 2 weapon studies

## Workshop review · 18 December 2026

I checked 16 searches on the public Reforger Workshop and cross-checked indexed descriptions, including alternate names. Search counts reflect listings returned on the review date. They include patches and unrelated matches. Unlisted pack contents, private mods and alternate names can escape this check. No Workshop models were downloaded or used. The selection measures coverage of the Origins variants. It cannot establish the visual quality of every installed mod.

| Candidate | Finding | Decision |
|---|---|---|
| AK-107 Kobra | [AK107](https://reforger.armaplatform.com/workshop?search=AK107) and [AK-107](https://reforger.armaplatform.com/workshop?search=AK-107) each returned zero. The spaced query included unrelated M107 material. | High priority. The Kobra shape and solid stock match the local Origins AK-107 reference. |
| CZ 550 | [CZ550](https://reforger.armaplatform.com/workshop?search=CZ550) and [CZ-550](https://reforger.armaplatform.com/workshop?search=CZ-550) returned zero. [CZ 550](https://reforger.armaplatform.com/workshop?search=CZ%20550) returned an Arland scenario. Generic hunting rifle results included a different Remington. | High priority. Used the wood-stocked Arma 2 huntingrifle, also identified as CZ 550 in this [class index](https://steamcommunity.com/sharedfiles/filedetails/?id=1823634261). |
| Bizon SD | [Bizon](https://reforger.armaplatform.com/workshop?search=Bizon) returned [EXL-PRAM](https://reforger.armaplatform.com/workshop/6A5B50B463731482) and [Vityaz-SN](https://reforger.armaplatform.com/workshop/60CAA416C5720EE2). The [Wasteland changelog](https://reforger.armaplatform.com/workshop/62A0194987BBCB49/changelog) also records a work-in-progress Bizon. | Medium confidence. Could not confirm the specific SD configuration from those descriptions. |
| Sa-61, M40A3, M1014, Mk48, VSS, SVD | Examples include [VZ61](https://reforger.armaplatform.com/workshop/6910798D6DE6EA61), [Sniper Pack](https://reforger.armaplatform.com/workshop/66BADB4ADCEBEECD), [M1014](https://reforger.armaplatform.com/workshop/65D60EA05AF85BE6), [Mk-48](https://reforger.armaplatform.com/workshop/6470FD91F0646126), [VSS](https://reforger.armaplatform.com/workshop/65867B1951D6F0EE) and [SVD](https://reforger.armaplatform.com/workshop/5E39644AB07EA789). | Deferred. Named alternatives exist even where one spelling returned zero. |

## Sources and license

Arma 2 Sample Models and Arma Licensed Data Pack © 2013 Bohemia Interactive a.s. All rights reserved. Adapted for Ashfall, a noncommercial Arma Reforger mod. [Arma Public License](Arma_Public_License.txt) applies. Arma use only. No commercial use. Retain the attribution, full license, [sample notice](readme_A2SM_APL.txt) and [data notice](readme_ALDP_APL.txt), including warranty disclaimers. [Bohemia packages](https://www.bohemia.net/en/licenses/licensed-data-packages) and [APL](https://www.bohemia.net/en/licenses/arma-public-license).

The editable MLODs are under Weapons/ in [A2SM_Data_DPL_APL.zip](https://tr4.bistudio.com/A2SM_Data_DPL_APL.zip). Verified the class strings and model paths against the corresponding config.bin entries in ALDP_A2_PBOs_APL_part3/ in [ALDP_A2_PBOs_DPL_APL_part3.zip](https://tr4.bistudio.com/ALDP_A2_PBOs_DPL_APL_part3.zip).

| Class | Sample path below Weapons/ | PBO and material dependencies |
|---|---|---|
| AK_107_kobra | CA/Weapons/AK/AK107_kobra.p3d | weapons.pbo, AK/Data/ak107_kobra and ak107_kobra_plastic RVMATs, ak107 CO/NOHQ/SMDI, ak107_kobra AS, cobra CO/NOHQ/SMDI/AS. Tinted glass approximates cobra_lens. Omitted the point overlay. |
| bizon_silenced | CA/Weapons/bizon/bizon_silenced.p3d | weapons.pbo, bizon/data/bizon RVMAT and CO/NOHQ/SMDI/AS, AK/Data/aks74u_silencer RVMAT and CO/NOHQ/SMDI. |
| huntingrifle | CA/Weapons2/huntingrifle/huntingrifle.p3d | weapons2.pbo, huntingrifle/data/huntingrifle RVMAT and CO/NOHQ/SMDI/AS. Studio glass replaces the VSS environment, glass and fake_optics effects. |

Inventory PNGs came from each class's PAA icon. The AK reference comes from docs/origins-wiki/img/orig_en_ak_107.jpg. The Origins roster in docs/origins-wiki/weapons.md names all three. No equivalent local Origins still was available for the other two. Exact Origins mesh identity is unverified.

## Changes and limits

Baseline scenes use the first visual LOD and stock color. Revisions use the higher-detail View Pilot LOD, original scale, source UVs and separate editable trim. Untextured proxies and redundant faces were omitted. The Bizon View Pilot mesh had overlapping guardbackface geometry and four nonfinite UV corners. Removed the reverse layer and recovered coordinates from matching point and normal indices. Lighting, glass, fine ribs, fasteners, surface wear and first-person framing are interpretations.

The revised images double source map dimensions for generated grain and relief. They do not recover lost source detail. Used AS green to shade color, NOHQ alpha and inverted green for tangent normals and SMDI blue to approximate roughness. Studio lighting and grain replace original environment and detail stages. Extra solid-color trim uses overlapping projected UVs. Blender glass shading may differ in other FBX readers.

Close-up visual studies only. Runtime LODs, animation, collision, performance and game integration remain untested. Game and Workbench stayed closed.

## Validation

Blender 4.5.17 ran in background with three threads. Reopened all six scenes, compared each pair of five camera transforms, lenses and orthographic scales, and imported standalone FBX copies with image search off. The refits and imports agreed on evaluated geometry, each face's material, UV layer presence, packed map counts, orientation and bounds. Maximum world coordinate drift was less than 0.000001 m. In Blender, forward is −X and up is +Z.

| Refit | Meshes | Vertices | Triangles | Materials | Packed maps | XYZ extent in metres |
|---|---:|---:|---:|---:|---:|---|
| AK-107 | 21 | 15,789 | 28,128 | 9 | 6 | 0.94478 × 0.06734 × 0.29657 |
| Bizon SD | 20 | 19,227 | 32,533 | 8 | 6 | 0.93142 × 0.09342 × 0.21927 |
| CZ 550 | 23 | 27,086 | 48,639 | 10 | 3 | 1.13403 × 0.07162 × 0.25694 |

The refits retain game scale. Differences up to about 1.3 mm in extent relative to the exterior baselines reflect the alternate source LOD and added trim. Use Compare.html to inspect the paired renders.
