# Regenerating the architectural studies

Start in a fresh scratch directory. The scripts use the current directory for Tiles and Rebuilt. Use absolute paths to the scripts. The example assumes a copy of Source alongside the scratch directory. The existing packaged models are ready to use without regeneration.

1. Run the surface generator with Python 3.11, Pillow and NumPy.
2. Run the model generator with Blender 4.5.17 and a list of study IDs. Include draft to render only a quick front preview into Tiles.
3. Run the round-trip check against Rebuilt. It creates a temporary FBX and per-model JSON reports in Tiles.

    mkdir Tiles
    python ../Source/surfaces.py
    blender -b -t 3 --factory-startup --python-exit-code 1 -P ../Source/run.py -- SmallGarage LargeGarage Watchtower WT1 WT2 WT3 WT4 Mansion ElectroNest
    blender -b -t 3 --factory-startup --python-exit-code 1 -P ../Source/verify.py -- SmallGarage LargeGarage Watchtower WT1 WT2 WT3 WT4 Mansion ElectroNest

The first pair of packaged garage renders used 1080 × 960 at four samples. The generator now defaults to 900 × 800 at three samples for the whole set. This affects the saved studio render settings and preview images.
