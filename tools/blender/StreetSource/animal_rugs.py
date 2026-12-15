import bpy as b, sys, os, math
from pathlib import Path
import numpy as np
from mathutils import Vector
root=Path(__file__).parent
fab=Path(os.environ['LOCALAPPDATA'])/'com.epicgames.eglv2/FabLibrary'
def read(name):
 p=next(fab.glob('*/'+name))
 b.ops.wm.read_factory_settings(use_empty=True)
 if p.suffix=='.blend':b.ops.wm.open_mainfile(filepath=str(p),load_ui=False,use_scripts=False)
 elif p.suffix=='.glb':b.ops.import_scene.gltf(filepath=str(p))
 else:b.ops.import_scene.fbx(filepath=str(p))
def coords(o):
 return np.array([tuple(o.matrix_world@v.co) for v in o.data.vertices])
files=['free_pack_lowpoly_animal.glb','cat_blend_2.glb','miniature_pinscher.glb','british_bulldog.fbx','malamute_02.blend']
from mathutils import Matrix,Quaternion
out=root.parents[2]/'build'/'CritterImport'
out.mkdir(exist_ok=True)
def textured(o,img,cut=False):
 m=b.data.materials.new(o.name+' coat')
 m.use_nodes=True
 sh=m.node_tree.nodes.get("Principled BSDF")
 sh.inputs['Roughness'].default_value=.88
 tex=m.node_tree.nodes.new("ShaderNodeTexImage")
 img.scale(1024,1024)
 img.filepath_raw=str(out/(o.name+'.png'))
 img.file_format='PNG'
 img.save()
 tex.image=b.data.images.load(img.filepath_raw,check_existing=False)
 tex.image.pack()
 m.node_tree.links.new(tex.outputs[0],sh.inputs['Base Color'])
 if cut:
  m.node_tree.links.new(tex.outputs[1],sh.inputs['Alpha'])
 o.data.materials.clear()
 o.data.materials.append(m)
b.ops.wm.read_factory_settings(use_empty=True)
src=next(fab.glob('Animal Rug Pack*'))
for i,n in enumerate(['BearRug','CowRug','FoxRug','DeerRug3']):
 b.ops.import_scene.fbx(filepath=str(next(src.rglob('SM_'+n+'.fbx'))))
 ob=next(o for o in b.context.selected_objects if o.type=='MESH')
 ob.name=n
 ob.data.transform(ob.matrix_world)
 ob.matrix_world=Matrix.Identity(4)
 v=coords(ob)
 if np.ptp(v,axis=0)[1]<np.ptp(v,axis=0)[2]:ob.data.transform(Matrix.Rotation(math.pi/2,4,'X'))
 v=coords(ob)
 print("RUG",n,len(v),np.ptp(v,axis=0),len(ob.data.uv_layers),flush=True)
 ob.data.transform(Matrix.Scale(2/max(np.ptp(v,axis=0)),4)@Matrix.Translation(Vector((v.max(0)+v.min(0))*(-.5))))
 ob.location.x=i*2.3
 textured(ob,b.data.images.load(str(next(src.rglob('T_'+n+'_Color.png')))),True)
b.ops.wm.save_as_mainfile(filepath=str(root/'AnimalRugs.blend'))
b.ops.export_scene.gltf(filepath=str(out/'Rugs.glb'),export_format='GLB',export_yup=True)
