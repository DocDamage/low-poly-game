"""Run after avenue_source.gd. Bake only the stock network, keeping the editor live."""
import bpy,numpy as np,json
from pathlib import Path
root=Path(__file__).resolve().parents[2]
survey=json.loads((root/'build/avenue_source.json').read_text())
assert survey["flat"] and survey["grid"] and not survey["tunnels"]
bpy.ops.wm.read_factory_settings(use_empty=True)
with (root/'build/avenue_source.bin').open('rb') as f:
    n=int.from_bytes(f.read(4),'little')
    raw=np.fromfile(f,'<f4',n*3).reshape((-1,3))
    colors=np.fromfile(f,'<f4').reshape((-1,4))[::3].copy()
points=raw[:,[0,2,1]].copy()
points[:,1]*=-1
# Share common kerb edges and split by paint, preserving centimetre-wide markings.
vertices,inv=np.unique(points.view('V12'),return_inverse=True)
vertices=vertices.view('f4').reshape((-1,3))
tri=inv.reshape((-1,3))[:,::-1].copy()
valid=(tri[:,0]!=tri[:,1])&(tri[:,1]!=tri[:,2])&(tri[:,2]!=tri[:,0])
tri=tri[valid].astype('i4')
palette,inks=np.unique(colors[valid],axis=0,return_inverse=True)
mesh=bpy.data.meshes.new("Avenues")
mesh.vertices.add(len(vertices))
mesh.vertices.foreach_set('co',vertices.ravel())
mesh.loops.add(tri.size)
mesh.loops.foreach_set('vertex_index',tri.ravel())
mesh.polygons.add(len(tri))
mesh.polygons.foreach_set('loop_start',np.arange(0,tri.size,3,dtype='i4'))
for col in palette:
    m=bpy.data.materials.new("Road "+''.join('%02x'%round(v*255) for v in col[:3]))
    m.diffuse_color=tuple(float(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4) for v in col)
    m.roughness=.92
    m.use_nodes=True
    bsdf=m.node_tree.nodes['Principled BSDF']
    bsdf.inputs['Base Color'].default_value=m.diffuse_color
    bsdf.inputs['Roughness'].default_value=.92
    mesh.materials.append(m)
mesh.polygons.foreach_set('material_index',inks.astype('i4').ravel())
mesh.update(calc_edges=True)
mesh.validate()
obj=bpy.data.objects.new("Avenues",mesh)
bpy.context.scene.collection.objects.link(obj)
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        area.spaces.active.shading.color_type='MATERIAL'
        area.spaces.active.region_3d.view_distance=4720
        area.spaces.active.clip_end=15000
        area.spaces.active.overlay.show_overlays=False
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(root/'tools/blender/Locations/Avenues.blend'),compress=True)
bpy.ops.export_scene.gltf(filepath=str(root/'data/locations/Avenues.glb'),export_format='GLB',export_texcoords=False,export_cameras=False)
(root/'scripts/world/avenue_signature.gd').write_text('extends RefCounted\nconst KEY="'+survey['key']+'"\nconst BRIDGES='+str(survey['bridges'])+'\n')
