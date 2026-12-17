# Scrap APC revision 2

The revised mesh retains the period-inspired silhouette and the first pass's
0.91 m tire casings, 3.17 m wheelbase and 2.10 m roof. The materials combine
coarser plate oxidation, finer pitting and muted patches of old paint.
The visual opening details include inset smoked glazing, separate surround
pieces, exterior grab bars, internal cargo framing and rear wheel tubs.
The narrowed roof locker sits outboard of the raised access lid.
The cab includes a small gauge shelf and floor shifter. These fittings are
Ashfall interpretations. The archived Origins previews leave access layout,
build state, and seating capacity provisional.

[Compare.html](Compare.html) shows four matched angles against the first
detailed pass and one close-up of the hatch. The parent study retains the
original proportion blockout, first detailed mesh and credited source
previews. [Checks.txt](Checks.txt) records the static Blender and FBX checks.
The procedural materials live in Blender. The FBX carries mesh and basic
material slots. The raised lid, rear leaf and glazing are static visuals.

## Rebuild

Run from the revision directory in the Ashfall checkout with Blender 4.5.

```powershell
blender -b -t 3 --python-exit-code 1 --python build.py -- "$PWD" --detail-only
blender -b -t 3 --python-exit-code 1 --python verify.py -- "$PWD"
```
