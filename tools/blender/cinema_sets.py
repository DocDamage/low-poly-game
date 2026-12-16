"""Rebuild the rigid shot assemblies from the archived world-space quad layouts.
Weld shared edges, preserve flat paint on face corners and separate animated pivots."""
from pathlib import Path
import sys
import struct,zipfile,bpy,bmesh
base=Path(__file__).resolve().parents[2]
bpy.ops.wm.read_factory_settings(use_empty=True)
cave="--survey" in sys.argv
project="Survey" if cave else "FilmSets"
paint=bpy.data.materials.new('Set paint')
paint.use_nodes=True
tree=paint.node_tree
colors=tree.nodes.new('ShaderNodeVertexColor')
colors.layer_name="Paint"
tree.links.new(colors.outputs[0],tree.nodes.get('Principled BSDF').inputs['Base Color'])
with zipfile.ZipFile(Path(__file__).with_name("survey.zip" if cave else "shot_layouts.zip")) as archive:
    for file in archive.namelist():
        key=Path(file).stem
        verts={};faces=[];inks=[]
        for row in struct.iter_unpack('<12fI',archive.read(file)):
            face=list(dict.fromkeys(verts.setdefault(row[i:i+3],len(verts)) for i in range(0,12,3)))
            if len(face)<3:continue
            faces.append(face)
            inks.append(tuple(((row[12]>>j)&255)/255 for j in [24,16,8,0]))
        mesh=bpy.data.meshes.new(key)
        mesh.from_pydata(list(verts),[],faces)
        attr=mesh.color_attributes.new(name='Paint',type='BYTE_COLOR',domain='CORNER')
        for poly,ink in zip(mesh.polygons,inks):
            for k in poly.loop_indices:attr.data[k].color=ink if cave else tuple((v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4) for v in ink)
        mesh.materials.append(paint)
        mesh.validate()
        mesh.update()
        obj=bpy.data.objects.new(key,mesh)
        bpy.context.scene.collection.objects.link(obj)
        if key in ['halltrim0','streetslats0','coupebody0','coupedoor0','coupedoor1','roadframe0','roadframe1']:
            bevel=obj.modifiers.new('Edge highlights','BEVEL')
            bevel.width=.004
            bevel.segments=1
            bevel.limit_method='ANGLE'
            bevel.use_clamp_overlap=True
bpy.ops.export_scene.gltf(filepath=str(base/'data/locations'/(project+'.glb')),export_format='GLB',export_apply=True)
for i,obj in enumerate(bpy.context.scene.objects):
    if cave:continue
    obj.location=((i%6)*16,(i//6)*16,0)
    if obj.name=='streetstone0':obj.location=(0,-115,0)
    if obj.name.startswith(('roadcity','roadwindows','roadroad')):obj.location=(-110,0,0)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(base/'tools/blender/Locations'/(project+'.blend')),compress=True)
