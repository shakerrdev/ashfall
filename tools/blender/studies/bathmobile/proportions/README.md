# Bathmobile proportion study

The original model reads as a slim bathtub balanced between small front
tires and larger rear tires. The reference pass shortens the wheelbase from
2.83 m to 2.65 m and narrows the outside of the tub from about 1.50 m to
1.19 m. The revised tub is 2.24 m long including its rolled lip. The rear
tire diameter is 1.42 times the front tire diameter on the revised mesh.
These are Ashfall model measurements. The Origins footage is perspective
reference and does not provide factory dimensions.

The side view in [LouVizz's daylight chase](https://www.youtube.com/watch?v=XmsWnMU9CEs)
shows both near-side tires fitted while driving. [Fodey BPD's race lineup](https://www.youtube.com/watch?v=GIRrOs1at8U)
corroborates the larger rear tires. The views establish that the rear wheels
are mounted. They do not establish maximum repair status.

The Japanese archive's front quarter and the chase's rear view show the
red drum in the center of the tub's rear end. The mesh models a local
opening through the rear wall, with the drum projecting inside behind the
seat and a lid accessible from the rear. Treat the storage function, cut
edge and lid hardware as visual interpretations of those views. The
raised steering wheel, side headers and horizontally slatted radiator also
follow the archive silhouette.

[Compare.html](Compare.html) has four same-camera comparisons with the
previous refit, plus the reference stills and source links. The Blender
file retains both previous visual collections. This study has individual
meshes for the wheels, body sections and drum. The standalone FBX carries
the visual meshes. The packed Blender materials carry the full finish.
The changed wheel sizes, axle positions and relocated controls need a
corresponding rig, collision and vehicle setup before in-game use.

## Rebuild

Run from this directory in a checkout with the first Bathmobile study in
the parent directory.

```powershell
$blender = 'D:/Tools/blender-4.5.17-windows-x64/blender.exe'
$scratch = Join-Path (Get-Location) 'scratch-output'
& $blender -b -t 3 --python-exit-code 1 --python proportions.py -- D:/ashfall ../Bathmobile-Studio.blend ../Bathmobile-Rig.blend $scratch --render
& $blender -b -t 3 --python-exit-code 1 --python verify.py -- $scratch
```
