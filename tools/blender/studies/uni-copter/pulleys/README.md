# Uni Copter pulley study

The [daylight deck sequence in Dodo Rebel's Uni Copter clip](https://www.youtube.com/watch?v=JuZIi0wLVVQ&t=8s)
shows the two round boom parts. The publisher preview and two seek frames are
credited in [Compare.html](Compare.html). The clip supports a visual pulley
interpretation. The spokes, groove shape and continuous cable loop are artist
interpretations of the available reference. The first study is in the parent
folder.

Generate and verify in Blender background mode from this directory. The
destination should be a scratch directory.

```powershell
$destination = Join-Path (Get-Location) 'scratch-output'
& 'D:/Tools/blender-4.5.17-windows-x64/blender.exe' -b -t 3 --python-exit-code 1 --python pulleys.py -- ../Uni-Copter.blend $destination --render
& 'D:/Tools/blender-4.5.17-windows-x64/blender.exe' -b -t 3 --python-exit-code 1 --python ../verify_uni.py -- $destination
```

The pulley and cable meshes are static. Runtime behavior and Enfusion import
remain untested.
