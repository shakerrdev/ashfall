# Flying Fortress

Standalone Ashfall aircraft study. Open [Gallery.html](Gallery.html) to review the matched blockout and detailed renders, reference credits, dimensions and verification results. The separate blockout records the layout carried into the detail pass. The detailed Blender scene keeps the four nacelle assemblies, four rotor pivots and rear ramp hinge independently editable. The static export uses the FBX exporter's -Y forward and Z up settings and reimports into the Blender stage convention of +Y nose and +Z up.

The images in References come from the Ashfall Origins wiki archive. They document the inspiration and are separate from the model. The aircraft uses original Ashfall geometry and procedural materials. The two Blender scenes and the FBX are review assets. Consult the gallery for the scope of the clearance checks and the remaining integration work.

Run these from this directory with Blender 4.5.17 and a writable scratch directory.

```powershell
blender -b -t 3 --python-exit-code 1 -P build.py -- <scratch> blockout
blender -b -t 3 --python-exit-code 1 -P build.py -- <scratch> detail
blender -b -t 3 --python-exit-code 1 -P verify.py -- <scratch> <scratch>/verification.json
python gallery.py <scratch> <scratch>/verification.json
```

Copy References into the generated gallery directory when rebuilding the entire review package.
