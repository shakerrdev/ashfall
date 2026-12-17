# Bathmobile refit

The Bathmobile keeps its open enamel tub, single offset seat, exposed engine
and long bare frame. The refit adds a rolled tub rim, mounts, tap and drain
hardware, cast engine details, brackets and hoses, a revised
radiator, period gauges, a strapped rear fuel can and detailed steel wheels.
The red БАНЯ marking and finish are Ashfall interpretations, based on the
archived vehicle's painted tub and improvised construction. The archive view
is in `docs/origins-wiki/img/orig_en_bathmobile.jpg`.

[Compare.html](Compare.html) shows the original Ashfall model and refit with
matching cameras and lights. `Bathmobile-Studio.blend` contains both
assembled versions. `Bathmobile-Rig.blend` has the revised body and wheel
LODs and retains the existing controls, sockets and collision objects.
Both scenes carry packed 2048 BCR and NMO maps.

`Bathmobile-Refit.zip` contains staged Enfusion source FBXs, the two PNG
maps, their import metadata and the material. The staged resource metadata
keeps the existing model IDs. Use an isolated project copy for a Workbench
import and compile the body and wheel after importing the textures. The
optional engine plates and both plows continue to use their existing assets.
The study's static checks cover the four unsteered tires against the tub
and selected bodywork. Wheel travel, steering lock, pedal movement, seating,
attachments, illumination and runtime LOD transitions need in-engine review.

## Rebuild

From the Bathmobile study directory, run Blender 4.5 in background mode.
The baseline rig is the project's existing `work/ASH_Bathmobile.blend`.
The source reuses the Scrap Buggy wheel and atlas builders from the repo.
The Enfusion Blender exporter is needed for the staged FBXs.

```powershell
$blender = 'D:/Tools/blender-4.5.17-windows-x64/blender.exe'
$python = 'D:/Tools/blender-4.5.17-windows-x64/4.5/python/bin/python.exe'
$repo = 'D:/ashfall'
$output = Join-Path (Get-Location) 'scratch-output'
$stage = Join-Path (Get-Location) 'scratch-stage'
$tools = 'D:/SteamLibrary/steamapps/common/Arma Reforger Tools/Blender/scripts'
& $blender -b -t 3 --python-exit-code 1 --python build.py -- $repo "$repo/work/ASH_Bathmobile.blend" $output --render
& $blender -b -t 3 --python-exit-code 1 --python export.py -- $repo $output $stage $tools
Copy-Item README.md $output
& $python package.py $repo $output $stage
```
