"""Paint the observing backdrop in Blender using emissive gas and star meshes."""
import bpy as b, random, math
from pathlib import Path
base=Path(__file__).parent
b.ops.wm.read_factory_settings(use_empty=True)
scene=b.context.scene
scene.render.engine='CYCLES'
scene.cycles.samples=2
scene.cycles.use_denoising=False
scene.render.resolution_x=3200
scene.render.resolution_y=1920
scene.render.resolution_percentage=100
scene.view_settings.view_transform='Standard'
b.ops.object.camera_add(location=(0,0,20))
scene.camera=b.context.object
scene.camera.data.type='ORTHO'
scene.camera.data.ortho_scale=32
def material(name,color):
    mat=b.data.materials.new(name)
    mat.use_nodes=True
    nodes=mat.node_tree.nodes
    nodes.clear()
    out=nodes.new('ShaderNodeOutputMaterial')
    out.location=(350,0)
    e=nodes.new('ShaderNodeEmission')
    e.location=(110,0)
    e.inputs[0].default_value=(*color,1.)
    mat.node_tree.links.new(e.outputs[0],out.inputs[0])
    return mat,e
b.ops.mesh.primitive_plane_add(size=34)
gas=b.context.object
gas.name='Indigo cloud bank'
m,e=material('Night',(0,0,0))
gas.data.materials.append(m)
nodes=m.node_tree.nodes
tex=nodes.new('ShaderNodeTexNoise')
tex.location=(-530,0)
tex.inputs['Scale'].default_value=6.2
tex.inputs['Detail'].default_value=8
tex.inputs['Roughness'].default_value=.69
r=nodes.new('ShaderNodeValToRGB')
r.location=(-240,0)
cr=r.color_ramp
cr.elements[0].position=.36
cr.elements[0].color=(.0006,.001,.004,1)
cr.elements[1].position=.76
cr.elements[1].color=(.014,.09,.14,1)
cr.elements.new(.54).color=(.002,.005,.017,1)
cr.elements.new(.63).color=(.018,.014,.055,1)
m.node_tree.links.new(tex.outputs[0],r.inputs[0])
m.node_tree.links.new(r.outputs[0],e.inputs[0])
rng=random.Random(218)
for k,(name,tint,n) in enumerate([('Dust',(.18,.32,.57),4900),('Ice',(.56,.85,1),1450),('Amber',(1,.77,.44),380)]):
    pts=[];faces=[]
    for j in range(n):
        x=rng.uniform(-16,16)
        y=rng.uniform(-9.6,9.6)
        size=rng.uniform(.005,.013) if k==0 else rng.uniform(.009,.021)
        count=8
        faces.append(tuple(range(len(pts),len(pts)+count)))
        for i in range(count):
            a=i*math.pi/4
            radius=size*(3.6 if j%41==0 and i%2==0 else 1)
            pts.append((x+radius*math.cos(a),y+radius*math.sin(a),.1+k*.1))
    mesh=b.data.meshes.new(name)
    mesh.from_pydata(pts,[],faces)
    mesh.materials.append(material(name,tint)[0])
    b.context.collection.objects.link(b.data.objects.new(name,mesh))
scene.render.filepath='//../../../scenes/collection/Observatory.png'
b.ops.wm.save_as_mainfile(filepath=str(base/'Observatory.blend'))
b.ops.render.render(write_still=True)
