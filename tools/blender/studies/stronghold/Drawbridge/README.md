# Ashfall Stronghold

The shot links, reference frames and matched comparisons are in [Gallery.html](Gallery.html). The [earlier study](../Gallery.html) keeps its original scene and renders.

- Use frames 1–48 of `Stronghold.blend` to preview the outward drawbridge swing. Both cable meshes follow the gate lugs. The sheaves and cross shaft are visual details.
- `Stronghold.fbx` contains the closed-pose visual mesh. The 23 build stages are organized into collections in Blender.
- The catwalk sits 0.60 m above the upper courtyard. Tower stairs reach the catwalk, and a shallow transition at the front connects the catwalk to the courtyard. The garage vehicle route remains below.
- The guide shows access inside a corner tower, a raised perimeter, and staged room placement. Daylight helicopter views confirm the west barracks, rear storehouse and broad chapel frontage. The exact height difference, stair dimensions, pulley routing and garage bay partitions are Ashfall modeling decisions. The guide footage establishes vehicle parking and storage but gives only partial lower-floor coverage. [Build guide](https://www.youtube.com/watch?v=5ygiOT6V1Tk) · [Aerial reference](https://www.youtube.com/watch?v=SqJYJiR75zI)

## Verification

`verify.py` checks all 23 stages, sampled clearance through the four upper tower doorways and garage lane, courtyard and catwalk elevations, and gate clearance and cable attachment on all 48 frames. Reimport of the closed FBX matched 30 meshes, 108,688 triangles, bounds and parenting. Gameplay collision, traversal and multiplayer behavior remain untested. This is a standalone visual study.
