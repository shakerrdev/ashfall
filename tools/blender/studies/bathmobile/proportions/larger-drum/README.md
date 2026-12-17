# Bathmobile storage drum

The storage drum's outside collar diameter increased by 28%, from 0.426 m
to 0.545 m. The drum body is about 13% longer. The recess now opens through
the center of the rear lip, with the drum extending into the tub. These
are Ashfall model dimensions estimated from the rear and side references.
[LouVizz's Origins footage](https://www.youtube.com/watch?v=XmsWnMU9CEs)
shows the red drum between the fitted rear wheels.

[Compare.html](Compare.html) shows the previous and enlarged drums under
matching cameras and lighting. The updated Blender scene and standalone
visual FBX use the same axle placement as the proportion study. In-game
rigging, collision and vehicle setup remain pending.

Run from the parent Bathmobile proportions study directory. Its two inputs
are the Studio and Rig files from the original refit.

```powershell
$blender = 'D:/Tools/blender-4.5.17-windows-x64/blender.exe'
$scratch = Join-Path (Get-Location) 'scratch-larger-drum'
& $blender -b -t 3 --python-exit-code 1 --python proportions.py -- D:/ashfall ../Bathmobile-Studio.blend ../Bathmobile-Rig.blend $scratch --drum-scale 1.28 --rear-only
& $blender -b -t 3 --python-exit-code 1 --python verify.py -- $scratch
```
