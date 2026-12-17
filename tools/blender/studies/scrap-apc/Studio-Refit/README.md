# Scrap APC studio refit

The Bathmobile, Scrap Buggy and Uni Copter studies informed the treatment of
donor parts, mounts and finish. The APC retains the wedge profile, axle
spacing, panels and openings from Revision 2. A salvaged louvered hood
cover carries its own edge, gasket, pull and hinges. Painted wheel skirts
have bolt-on angle straps. The rear leaf has hinge barrels, pins, straps and
a crossmember with bolt-on shoes. The asymmetrical paint and hardware are
Ashfall interpretations. The archived Origins stills leave access and
interior capacity provisional.

[Compare.html](Compare.html) pairs the four main views with Revision 2 and
adds rear fabrication, roof access and textured-FBX previews. The parent
study keeps the original blockout and references.

The editable Blender study carries procedural materials. The textured FBX
has a shared atlas UV layer and embedded base color. Small hardware and lamps retain their separate flat materials. Both 2048 px atlas
images are included as sidecars. Link Roughness as non-color data when
the importer does not connect it. The textured export is a simplified
material representation. Procedural micro-bump and individual metal
response are represented in the source Blender materials. The study is
static and has no engine integration, LODs or animation.

## Rebuild

Run from the study directory with Blender 4.5 in the Ashfall checkout.

```powershell
blender -b -t 3 --python-exit-code 1 --python build.py -- "$PWD" --detail-only
blender -b -t 3 --python-exit-code 1 --python atlas.py -- "$PWD"
blender -b -t 3 --python-exit-code 1 --python verify.py -- "$PWD"
blender -b -t 3 --python-exit-code 1 --python verify_atlas.py -- "$PWD"
```
