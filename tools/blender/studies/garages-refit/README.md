# Ashfall / Origins garages · second study

Open Compare.html locally. Select either size and keep the same viewing angle when switching. Click the main view for the full image. Before / after uses the first meshes from aea3e83d under the new orthographic camera, ground and lighting. Interior exposures are raised for inspection.

## Evidence and interpretation

These are original Ashfall meshes and generated surface maps. No game mesh or texture was extracted. References contains the existing Origins wiki stills small_garage.jpg and garage_large.jpg for comparison only. Credit for those screenshots remains with their original creators. See the gallery for links to the Steam guide and timecoded videos.

I screened timeline preview images from 16 public videos. These are low-resolution samples across several releases. The closed exterior shots guided the door relief, rusted headers, framing colors and yard layout. The small garage walkthrough at 3m30s and 3m55s helped place the stepped wall openings and inside beams. The large parking tour at 16s, 34s and 68s helped locate the locker, ceiling and slots. The later small garage sequence in that tour was treated separately. Parked vehicles are scale cues. The first study's shelves and ramp were omitted because the clearer views show an open bay.

The inferred small shell is 6.14 × 7.88 m with a 4.07 m upper band and 4.38 m nominal entrance width. The large shell is 8.85 × 13.40 m with a 6.42 m band and 6.48 m entrance. Block counts, exact vent spacing, locker hardware, under-roof structure, floor wear, leaf proportions and fence distances are estimates. The studio ground is for rendering only.

## Inspection

Blender uses metres, +Z up and the entrance faces −Y. Frame 1 is closed. Frame 49 opens both leaves outward by 94 degrees. The removable front span disappears at frame 2 as a viewing aid. Hide collection 04 • Perimeter to isolate the structure. Locker doors are fixed. The closed static FBX includes the perimeter and separate gate pivots. It excludes cameras, studio ground and keyframes. Blender bump nodes may need rebuilding in other renderers.

Both scenes reopened and both embedded FBXs reimported with image search disabled. Checks.json records the full yard bounds in metres, geometry counts and maximum absolute coordinate difference in metres. The verifier compared world vertices, origins, face material names and counts, and checked for UV layers and packed maps. Both have 20 mesh objects, 19 materials and 19 images. Small has 70,068 triangles and large has 150,468. Each integer frame from 1 to 49 passed mesh intersection checks between leaves and against fixed geometry, excluding the hidden panel after frame 1. This does not test continuous motion, vehicle fit, collisions or gameplay. No LODs, interaction scripts, Workbench import or live assets are included.

## Rebuild

From an empty scratch directory run Source/materials.py with Python, NumPy and Pillow to generate Tiles. Keep that working directory and substitute absolute script paths and a fresh output directory below.

    blender -b -t 3 --factory-startup --python-exit-code 1 -P Source/build.py -- OUTPUT SmallGarage LargeGarage export all
    blender -b -t 3 --factory-startup --python-exit-code 1 -P Source/verify.py -- OUTPUT

The verifier writes test.fbx and two JSON reports in scratch. Previous.jpg is a historical comparison excluded from the generator.
