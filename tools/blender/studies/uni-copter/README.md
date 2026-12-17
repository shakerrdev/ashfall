# Uni Copter

Ashfall's first visual study of a single-seat scrap helicopter. The three
archived Origins images informed the open frame, long shallow boom, red seat
and widely splayed landing gear. The proportions, finishes, cockpit hardware
and rear power bay are artist estimates. Source images are in
`docs/origins-wiki/img/orig_en_uni_copter.jpg`, `orig_de_uni_copter.jpg` and
`orig_de_uni_copter2.jpg`.

Open [Compare.html](Compare.html) for the blockout and finished model under
matching cameras and lights. `Uni-Copter.blend` contains both versions and the
studio. The finished version opens by default. Its groups keep the frame,
cockpit, power bay, tail, main rotor and tail rotor editable independently.
The visual FBX has two rotor pivots and basic materials. Procedural wear lives
in the Blender materials.

Generate and verify using Blender 4.5 in background mode. Run from this folder
and use a scratch destination for regeneration.

```powershell
$destination = Join-Path (Get-Location) 'scratch-output'
& 'D:/Tools/blender-4.5.17-windows-x64/blender.exe' -b -t 3 --python-exit-code 1 --python uni_copter.py -- $destination --render
& 'D:/Tools/blender-4.5.17-windows-x64/blender.exe' -b -t 3 --python-exit-code 1 --python verify_uni.py -- $destination
```

The study is a standalone visual asset. It has no compiled resources, LODs,
collision, animated controls or seating setup. Workbench and in-game import
are untested.
