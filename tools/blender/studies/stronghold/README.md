# Ashfall Stronghold

The study models the original 1.7.5 Stronghold through stage 23. Four
roofed log towers surround a pointed timber palisade and a central lifting
gate. The raised deck covers the lower garage and carries a well,
storehouse, barracks and chapel with a bell spire.

The archive front image and guide footage informed the visible
silhouette. The approximately 25.7 × 25.6 m footprint, upper-deck plan,
interiors, joinery and finishes are Ashfall design estimates.
[Origins stage list](https://dayz-origins.fandom.com/wiki/Stronghold) ·
[Original Stronghold footage](https://www.youtube.com/watch?v=5ygiOT6V1Tk)

[Gallery.html](Gallery.html) has the completed exterior, raised deck and
open garage, a same-camera stage 10 and 23 comparison and the source stills.
The Blender file opens with all 23 named construction collections visible.
Hide collections 11 through 23 to inspect the base stage. Frame 1 shows the
gate closed. Frame 48 shows it open. The Blender materials carry the
procedural wood grain, stone, metal and cloth.

The FBX is a static stage 23 mesh in its closed pose. Match its material
slots to the intended engine surfaces during integration. The Blender
gate preview is available for inspection. Workbench import, game
collision, traversal, placement and construction systems remain untested.

## Rebuild

Run from the study directory in the Ashfall repository with Blender 4.5.
Use a scratch destination for regenerated files.

```powershell
$blender = 'D:/Tools/blender-4.5.17-windows-x64/blender.exe'
$scratch = Join-Path (Get-Location) 'scratch-output'
& $blender -b -t 3 --python-exit-code 1 --python build.py -- D:/ashfall $scratch --render
& $blender -b -t 3 --python-exit-code 1 --python verify.py -- $scratch
```
