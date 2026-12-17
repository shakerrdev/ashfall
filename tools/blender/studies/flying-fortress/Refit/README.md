# Flying Fortress fabrication refit

[Compare.html](Compare.html) pairs the first study with five matched angles of the refit. It also shows a nacelle close-up and a render of the reimported textured FBX. The first blockout, study and source credits remain in the parent folder.

The refit keeps the original Ashfall study's rotor layout and clear lane. The chipped donor panels, screened deck, rebuilt vents, spindle bands and hinge hardware make the fabricated joins visible. The 4096 px base color atlas embeds in the FBX. The roughness sidecar can be linked as non-color data. Fine procedural bump stays in the editable Blender file.

Rebuild in Blender 4.5.17 from this directory. The parent of the output must contain the first study, gallery and original renders for the comparison and verification.

```powershell
blender -b -t 3 --python-exit-code 1 -P build.py -- <refit-output> detail
blender -b -t 3 --python-exit-code 1 -P atlas.py -- <refit-output>
blender -b -t 3 --python-exit-code 1 -P verify.py -- <refit-output> <scratch>/verification.json
python gallery.py <refit-output> <scratch>/verification.json
```
