import bpy
from pathlib import Path
p=Path('outputs/Buggy').resolve()
bpy.ops.wm.open_mainfile(filepath=str(p/'Classic-V.blend'))
o=bpy.context.active_object
print(o.name,o.dimensions[:])
assert all(n.image.packed_file for n in o.active_material.node_tree.nodes if n.type=='TEX_IMAGE')
count=len(o.data.loop_triangles)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=str(p/'Classic-V.fbx'))
o=bpy.context.selected_objects[0]
print(len(bpy.context.selected_objects),len(o.data.loop_triangles),count,o.dimensions[:])
assert len(bpy.context.selected_objects)==1 and len(o.data.loop_triangles)==count and o.data.uv_layers.active
