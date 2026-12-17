# Scrap APC visual study

The original Ashfall mesh takes its cues from the Origins wedge, low central
roof, overhanging wheel skirts, paired round lamps and raised roof hardware.
The surface finish uses procedural oxide, surviving paint and rough steel in
Blender. The separate visual parts include tires, rims, skirts, rear access
leaf, roof lid and the rooftop locker. The deck hardware is static.

## Working dimensions

| Feature | Ashfall model |
| --- | ---: |
| Axles | 2 |
| Tire casing diameter | 0.91 m |
| Wheelbase | 3.17 m |
| Tire center track | 1.82 m |
| Front apron to front axle | 1.24 m |
| Rear axle to rear transom | 1.08 m |
| Outer skirt width | 2.37 m |
| Upper body width | 1.79 m |
| Roof without raised hardware | 2.10 m |
| Nose to cab/rear side seam | 2.46 m |
| Side seam to rear transom | 2.68 m |

These are inferred modeling dimensions in meters. The wiki image establishes
the wedge, lamp arrangement, wheel skirts, step and roof projections. The
archived episode preview corroborates the sloped rear and high-mounted
locker. Its APC appears to be driving with the near-side skirts attached.
The still cannot verify all four wheels or the vehicle's repair state.
The repair preview shows low exposed tread and a side step. Inventory access
in that preview does not establish a physical door. The APC Acquisition
preview shows the front wedge partly behind a doorway.

The original reference credit in the repo identifies the video images as
preview images. The linked videos could not be opened for playback, so all
three timestamps and the stock, damaged or reinforced states remain
unverified. A clean daylight side profile and demonstrated cab or rear
entry would be the most useful evidence for a revision.

The cab/rear seam, rear leaf, hood sight recesses, open roof aperture and
interior floor layout are Ashfall interpretations. The roof hardware follows
the visible silhouette as a raised lid and locker. The limited cab furniture
shows the control area and leaves capacity provisional. The repo records two
different seating figures.

## Review and rebuild

Open [Compare.html](Compare.html) for four matched cameras and credited
reference previews. [Checks.txt](Checks.txt) records the Blender round trip
and sampled static clearance checks. The FBX is a static mesh export with
basic material slots. The full procedural materials are in the editable
Blender file. Steering, suspension, opening motion, integration and gameplay
are deferred.

Run these from tools/blender/studies/scrap-apc in the Ashfall checkout with Blender 4.5 in the background.

```powershell
blender -b -t 3 --python-exit-code 1 --python build.py -- "$PWD"
blender -b -t 3 --python-exit-code 1 --python verify.py -- "$PWD"
```

The build preserves an existing first blockout .blend and regenerates the
review renders with common camera framing.
