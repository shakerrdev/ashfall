import bpy
import sys
from array import array
from pathlib import Path

root = Path(sys.argv[sys.argv.index('--') + 1])
bpy.ops.wm.open_mainfile(filepath=str(root / 'Scrap-APC.blend'))
scene = bpy.context.scene
scene.cycles.samples = 4
bpy.ops.object.select_all(action='DESELECT')
deps = bpy.context.evaluated_depsgraph_get()
objects = []
vertices, faces, coordinates, material_ids = [], [], [], []
materials = []
originals = [o for o in scene.objects if o.type == 'MESH' and o.name != 'Studio ground']
for original in originals:
    evaluated = original.evaluated_get(deps)
    mesh = bpy.data.meshes.new_from_object(evaluated)
    obj = bpy.data.objects.new(original.name + ' export', mesh)
    scene.collection.objects.link(obj)
    obj.matrix_world = original.matrix_world.copy()
    offset = len(vertices)
    vertices.extend(obj.matrix_world @ v.co for v in mesh.vertices)
    coordinates.extend(c for v in mesh.vertices for c in v.co)
    slots = []
    for material in mesh.materials:
        if material not in materials:
            materials.append(material)
        slots.append(materials.index(material))
    for poly in mesh.polygons:
        faces.append(tuple(offset + i for i in poly.vertices))
        material_ids.append(slots[poly.material_index])
    objects.append((original, obj))

combined_mesh = bpy.data.meshes.new('Bake mesh')
combined_mesh.from_pydata(vertices, [], faces)
combined_mesh.update()
combined = bpy.data.objects.new('Bake mesh', combined_mesh)
scene.collection.objects.link(combined)
attribute = combined_mesh.attributes.new('SalvageCoordinates','FLOAT_VECTOR','POINT')
attribute.data.foreach_set('vector', coordinates)
for mat in materials:
    copy = mat.copy()
    combined_mesh.materials.append(copy)
    tree = copy.node_tree
    position = tree.nodes.new('ShaderNodeAttribute')
    position.attribute_name = attribute.name
    for link in list(tree.links):
        if link.from_node.type == 'TEX_COORD' and link.from_socket.name == 'Object':
            tree.links.new(position.outputs['Vector'],link.to_socket)
combined_mesh.polygons.foreach_set('material_index', material_ids)
combined.select_set(True)
bpy.context.view_layer.objects.active = combined
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=1.15, margin_method='FRACTION', island_margin=.002)
bpy.ops.object.mode_set(mode='OBJECT')

atlas = combined_mesh.uv_layers.active
uv = array('f',[0]) * (2 * len(combined_mesh.loops))
atlas.data.foreach_get('uv', uv)
assert min(uv) >= -.00001 and max(uv) <= 1.00001
assert max(uv)-min(uv) > .9
cursor = 0
for original,obj in objects:
    layer = obj.data.uv_layers.new(name='Salvage Atlas')
    count = 2 * len(obj.data.loops)
    layer.data.foreach_set('uv', uv[cursor:cursor + count])
    cursor += count
assert cursor == len(uv)

images = {}
for name, socket, color_space in [('BaseColor','Base Color','sRGB'),('Roughness','Roughness','Non-Color')]:
    image = bpy.data.images.new('APC-'+name,width=2048,height=2048,alpha=False)
    image.colorspace_settings.name = color_space
    for mat in combined_mesh.materials:
        tree = mat.node_tree
        shader = next(n for n in tree.nodes if n.type == 'BSDF_PRINCIPLED')
        out = next(n for n in tree.nodes if n.type == 'OUTPUT_MATERIAL')
        source = shader.inputs[socket]
        emission = tree.nodes.new('ShaderNodeEmission')
        if source.is_linked:
            tree.links.new(source.links[0].from_socket, emission.inputs['Color'])
        elif socket == 'Roughness':
            emission.inputs['Color'].default_value = (*[source.default_value]*3,1)
        else:
            emission.inputs['Color'].default_value = source.default_value
        tree.links.new(emission.outputs[0], out.inputs['Surface'])
        texture = tree.nodes.new('ShaderNodeTexImage')
        texture.image = image
        tree.nodes.active = texture
    bpy.ops.object.bake(type='EMIT', margin=3, margin_type='EXTEND')
    image.filepath_raw = str(root / ('APC-'+name+'.png'))
    image.file_format = 'PNG'
    image.save()
    images[name] = image

surface = bpy.data.materials.new('Ashfall Scrap APC atlas')
surface.use_nodes = True
nodes = surface.node_tree.nodes
shader = nodes.get('Principled BSDF')
for name,socket in [('BaseColor','Base Color'),('Roughness','Roughness')]:
    texture = nodes.new('ShaderNodeTexImage')
    texture.image = images[name]
    surface.node_tree.links.new(texture.outputs['Color'],shader.inputs[socket])

flat_materials = {}
bpy.ops.object.select_all(action='DESELECT')
for original,obj in objects:
    name = original.name
    original.name = name + ' procedural source'
    obj.name = name
    source = obj.data.materials[0]
    extents = sorted(max(v.co[i] for v in obj.data.vertices)-min(v.co[i] for v in obj.data.vertices)
                     for i in range(3))
    has_surface_noise = any(n.type == 'TEX_NOISE' for n in source.node_tree.nodes)
    if has_surface_noise and extents[1]*extents[2] >= .065:
        transported = surface
    else:
        if source.name not in flat_materials:
            flat = bpy.data.materials.new(source.name + ' export')
            flat.diffuse_color = source.diffuse_color
            flat.use_nodes = True
            flat_shader = flat.node_tree.nodes.get('Principled BSDF')
            source_shader = source.node_tree.nodes.get('Principled BSDF')
            for name in ('Base Color','Roughness','Metallic'):
                flat_shader.inputs[name].default_value = source_shader.inputs[name].default_value
            flat_materials[source.name] = flat
        transported = flat_materials[source.name]
    obj.data.materials.clear()
    obj.data.materials.append(transported)
    obj.select_set(True)
bpy.context.view_layer.objects.active = objects[0][1]
bpy.ops.export_scene.fbx(filepath=str(root/'Scrap-APC-Textured.fbx'),use_selection=True,
    mesh_smooth_type='FACE',object_types={'MESH'},bake_anim=False,axis_forward='-Z',axis_up='Y',
    path_mode='COPY',embed_textures=True)
