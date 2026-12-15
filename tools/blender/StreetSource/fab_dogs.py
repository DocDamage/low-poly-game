import bpy as b, sys, os, math
from pathlib import Path
import numpy as np
from mathutils import Vector
root=Path(__file__).parent
fab=Path(os.environ['LOCALAPPDATA'])/'com.epicgames.eglv2/FabLibrary'
def read(name):
 p=next(fab.rglob(name))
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

def save(name,arm):
 tracks=arm.animation_data.nla_tracks
 for t in tracks:t.mute=t.name!='Idle'
 b.context.scene.frame_set(0)
 b.ops.wm.save_as_mainfile(filepath=str(root/('River'+name+'.blend')))
 for t in tracks:t.mute=False
 b.ops.export_scene.gltf(filepath=str(out/(name+'.glb')),export_format='GLB',export_animation_mode='NLA_TRACKS',export_force_sampling=True,export_yup=True,export_all_influences=True)
read("SK_GermanShepherd_01.fbx")
arm=next(o for o in b.context.scene.objects if o.type=='ARMATURE')
o=next(o for o in b.context.scene.objects if o.type=='MESH')
textured(o,b.data.images.load(str(next(fab.rglob('T_GermanShepherd_B.png')))),True)
arm.animation_data_create()
for path in sorted(next(fab.glob('German Shepherd*')).rglob('1 type*_v01.fbx')):
 b.ops.object.select_all(action='DESELECT')
 b.ops.import_scene.fbx(filepath=str(path))
 src=next(o for o in b.context.selected_objects if o.type=='ARMATURE')
 print("BONES",path.stem,len(set(arm.data.bones.keys()) & set(src.data.bones.keys())),set(arm.data.bones.keys())-set(src.data.bones.keys()),flush=True)
 if len(set(arm.data.bones.keys()) & set(src.data.bones.keys()))<49:
  b.ops.object.delete()
  continue
 a=src.animation_data.action
 label=path.stem[7:-4].replace(' ','_')
 a.name={'Idle_Breathing':'Idle','Idle_Playing':'Look','Run_Loop':'Run','Walk_Loop':'Walk'}.get(label,label)
 tr=arm.animation_data.nla_tracks.new()
 tr.name=a.name
 tr.strips.new(a.name,0,a)
 tr.mute=True
 b.ops.object.delete()
save("Shepherd",arm)
read('labrador_glb.glb')
arm=next(o for o in b.context.scene.objects if o.type=='ARMATURE')
for o in list(b.context.scene.objects):
 if o.type=='MESH' and not o.find_armature():b.data.objects.remove(o,do_unlink=True)
for i in list(b.data.images):
 if i.size[0]<1:continue
 i.scale(1024,1024)
 i.filepath_raw=str(out/('Lab'+i.name+'.png'))
 i.file_format='PNG'
 i.save()
 i.pack()
for t in arm.animation_data.nla_tracks:
 if t.name=='Gallop':t.name="Run"
save('Labrador',arm)
