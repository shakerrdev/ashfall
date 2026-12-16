# Scrap Buggy Origins | Ashfall studio study

The rig and staged FBXs cover the body, wheel, engine plates and both plows. The existing pointed V-plow is the featured version with the refit finish. The rounded dozer is an alternate. Studio copies place four wheels at the axle centers. The chassis and wheel have three visual levels each. The single new surface uses packed 2048 BCR and NMO textures. Existing animated controls retain their original game material assignments. The studio renders use neutral control materials.

The open nose, red buckets and roof load follow the [archive view](https://img.atwiki.jp/arma2dayz/attach/369/1295/Scrap_Buggy.jpg) and docs/origins-wiki/img/orig_en_scrap_buggy.jpg. Wear, colors, spring details and cargo restraints are artistic estimates.

## Rebuild

Run from a separate working directory with outputs/Buggy created. Set Source to this script folder. Blender 4.5.17 with NumPy and Enfusion Blender Tools was used. Paths assume D:/ashfall with the baseline work/ASH_ScrapBuggyOrigins.blend and tools/blender helpers, plus Reforger Tools under D:/SteamLibrary. Change those paths if needed. Use a disposable copy of Source for generated maps and staging.

    python Source/surfaces.py
    blender -b D:/ashfall/work/ASH_ScrapBuggyOrigins.blend -t 3 -P Source/build.py -- origins old final
    blender -b D:/ashfall/work/ASH_ScrapBuggyOrigins.blend -t 3 -P Source/build.py -- origins final
    blender -b --factory-startup -t 3 -P Source/export.py
    python Source/package.py

The ZIP overlays existing resource IDs. Use only in an isolated project copy. Import the PNG maps and material in Workbench before compiling the five models. Check wheel steering and travel, spring clearance, driver fit, seat entry, light positions and LOD transitions in game. Springs are fixed visual geometry. No live prefab changes or compiled resources are included.
