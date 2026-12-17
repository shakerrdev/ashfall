import bpy


def linear(rgb):
    return tuple(value/12.92 if value<=.04045 else ((value+.055)/1.055)**2.4
                 for value in (int(rgb[i:i+2],16)/255 for i in (0,2,4)))


def material(name, colors, scale_xyz, roughness=.73, metal=0, height=.10):
    mat=bpy.data.materials.new(name)
    colors=[linear(color) for color in colors]
    mat.diffuse_color=(*colors[1],1)
    mat.use_nodes=True
    tree=mat.node_tree
    nodes=tree.nodes
    links=tree.links
    shader=nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value=mat.diffuse_color
    shader.inputs["Roughness"].default_value=roughness
    shader.inputs["Metallic"].default_value=metal
    coords=nodes.new("ShaderNodeTexCoord")
    coords.location=(-820,200)
    stretch=nodes.new("ShaderNodeVectorMath")
    stretch.operation="MULTIPLY"
    stretch.inputs[1].default_value=scale_xyz
    stretch.location=(-610,200)
    links.new(coords.outputs["Object"],stretch.inputs[0])
    grain=nodes.new("ShaderNodeTexNoise")
    grain.location=(-410,200)
    grain.inputs["Scale"].default_value=2.1
    grain.inputs["Detail"].default_value=4.2
    grain.inputs["Roughness"].default_value=.69
    links.new(stretch.outputs[0],grain.inputs["Vector"])
    ramp=nodes.new("ShaderNodeValToRGB")
    ramp.location=(-185,230)
    for pos,color in zip((.20,.46,.74),colors):
        stops=ramp.color_ramp.elements
        stop=stops[0] if pos==.20 else stops[-1] if pos==.74 else stops.new(pos)
        stop.position=pos
        stop.color=(*color,1)
    links.new(grain.outputs["Fac"],ramp.inputs[0])
    links.new(ramp.outputs[0],shader.inputs["Base Color"])
    bump=nodes.new("ShaderNodeBump")
    bump.location=(-125,-100)
    bump.inputs["Strength"].default_value=.37
    bump.inputs["Distance"].default_value=height
    links.new(grain.outputs["Fac"],bump.inputs["Height"])
    links.new(bump.outputs["Normal"],shader.inputs["Normal"])
    return mat


def paving():
    mat=material("Broken stone paving",("282a27","55534b","868074"),(5.5,5.5,5.5),height=.12)
    tree=mat.node_tree
    shader=tree.nodes.get("Principled BSDF")
    vec=next(node for node in tree.nodes if node.type=="TEX_COORD")
    grain=next(node for node in tree.nodes if node.type=="TEX_NOISE")
    voronoi=tree.nodes.new("ShaderNodeTexVoronoi")
    voronoi.feature="DISTANCE_TO_EDGE"
    voronoi.inputs["Scale"].default_value=4.5
    voronoi.location=(-600,-170)
    tree.links.new(vec.outputs["Object"],voronoi.inputs["Vector"])
    edges=tree.nodes.new("ShaderNodeMapRange")
    edges.location=(-370,-210)
    edges.inputs["From Max"].default_value=.065
    edges.inputs["To Min"].default_value=.30
    tree.links.new(voronoi.outputs["Distance"],edges.inputs["Value"])
    shade=tree.nodes.new("ShaderNodeMixRGB")
    shade.blend_type="MULTIPLY"
    shade.inputs[0].default_value=1
    shade.location=(40,150)
    ramp=next(node for node in tree.nodes if node.type=="VALTORGB")
    tree.links.new(ramp.outputs[0],shade.inputs[1])
    tree.links.new(edges.outputs[0],shade.inputs[2])
    tree.links.new(shade.outputs[0],shader.inputs["Base Color"])
    bump=next(node for node in tree.nodes if node.type=="BUMP")
    tree.links.new(voronoi.outputs["Distance"],bump.inputs["Height"])
    return mat


def palette():
    mats={}
    ax=((.23,11,11),(11,.23,11),(11,11,.23))
    for code, colors in [
        ("wood",("302921","655c4d","97917b")),
        ("fresh",("523c26","896b47","bca078")),
        ("dark",("211c18","42382e","706151")),
        ("deck",("413a32","7b705e","ada18a")),
        ("green",("222820","424c3f","6d7661")),
    ]:
        for axis,stretch in zip("xyz",ax):
            mats[code+axis]=material(f"{code.title()} timber · {axis.upper()} grain",colors,stretch,
                                     roughness=.76,height=.079)
    mats["steel"]=material("Weathered iron",("202527","484741","757066"),(5,5,5),.52,.62,.034)
    mats["rust"]=material("Oxidized roof sheet",("2e2722","604e3f","826c52"),(3,5,5),.67,.42,.045)
    mats["roof"]=material("Asphalt brown roof",("211f1b","423b30","746a54"),(2,7,9),.80,0,.048)
    mats["block"]=material("Limewashed block",("56554a","938b76","cac0a3"),(3,5,5),.86,0,.07)
    mats["mortar"]=material("Dark mortar",("3b3832","676052","857b65"),(4,4,4),.84,0,.049)
    mats["stone"]=paving()
    mats["dirt"]=material("Packed yard earth",("342c22","67513a","887657"),(2,2,6),.91,0,.12)
    mats["cloth"]=material("Faded olive canvas",("30342c","5c6450","858b70"),(22,22,22),.87,0,.019)
    mats["blue"]=material("Worn blue enamel",("293639","3d5259","5d7378"),(5,4,4),.61,.28,.035)
    mats["amber"]=material("Clouded amber lamp glass",("7e582f","bc9761","dfbb7a"),(9,9,9),.40,0,.011)
    mats["ash"]=material("Neutral blockout",("756e63","968c7e","afa496"),(1,1,1),.87,0,.005)
    return mats
