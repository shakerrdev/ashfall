# DMR / Detail refit

Arma 2 Sample Models and Arma Licensed Data Pack © 2013 Bohemia Interactive a.s. All rights reserved. Modified for Ashfall under the [Arma Public License](../Arma_Public_License.txt). Noncommercial Arma use only. Retain the license, credits and original notices [A2SM](../readme_A2SM_APL.txt) and [ALDP](../readme_ALDP_APL.txt). See the [original source record](../Provenance.md) and [Bohemia packages](https://www.bohemia.net/en/licenses/licensed-data-packages).

## Review

Open Compare.html with the parent study folder intact. The four original camera views compare against the earlier DMR revision. Optic and Stock use two additional matching camera pairs. All six use the same studio lighting. First-person framing remains an estimate.

The original View Pilot geometry and UVs remain underneath a separate collection of detail meshes. Added curved glass, lens seats, fluted dials, index marks, raised trim, fasteners, seams, tread and pressed edges. These close-up details are artistic interpretations. The silhouette retains the original length and width. Lower trim adds about 1.5 mm to the bounding height.

Reworked the original base color, roughness and normal maps with extra grain, scuffing and relief. Sizes are 4096 for the body, 2048 for the optic and 1024 for the bipod. The added resolution carries generated surface detail and cannot recover missing source information. Separated material response for the pad, metal and composite. Detail geometry uses solid materials with overlapping projected UVs. Blender's angle-dependent lens color is approximated by a constant material in FBX.

## Validation

Blender 4.5.17 background with three threads. Reopened the packed scene and imported a separate FBX with image search disabled. Matched 33 meshes, 53,709 evaluated vertices, 96,204 triangles, 15 materials and nine embedded maps. Per-face material names matched. Maximum world coordinate difference was below 0.000001 m. Blender bounds span 1.120854 × 0.072322 × 0.296346 m, forward −X and up +Z.

This is a close-up static study. The extra geometry and material slots have not been optimized for runtime. No game LODs, animation, collisions, Workbench import or in-game testing.
