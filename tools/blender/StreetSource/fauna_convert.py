import bpy as b,sys
from pathlib import Path
src=Path(__file__).resolve().parents[3]/'build'/'WildImport'/'Out'
def read(p):
 b.ops.object.select_all(action='DESELECT')
 b.ops.import_scene.fbx(filepath=str(p),ignore_leaf_bones=False,use_prepost_rot=True)
 return next(o for o in b.context.selected_objects if o.type=='ARMATURE')
for species,skin in [('Deer','Deer_C_SpottedBrown'),('Wolf','Wolf_C'),('Squirrel','Squirrel_C')]:
 b.ops.wm.read_factory_settings(use_empty=True)
 arm=read(src/('SKM_'+species.replace('Squirrel','Squirell')+'.fbx'))
 print('RIG',species,arm.scale[:],arm.rotation_euler[:],len(arm.data.bones))
 mat=b.data.materials.new('Coat')
 mat.use_nodes=True
 tex=mat.node_tree.nodes.new('ShaderNodeTexImage')
 tex.image=b.data.images.load(str(src/('T_'+skin+'.tga')))
 tex.image.scale(1024,1024)
 tex.image.filepath_raw=str(src/(species+'.png'))
 tex.image.file_format='PNG'
 tex.image.save()
 tex.image=b.data.images.load(str(src/(species+'.png')),check_existing=False)
 mat.node_tree.links.new(tex.outputs[0],mat.node_tree.nodes.get('Principled BSDF').inputs[0])
 for ob in b.context.scene.objects:
  if ob.type=='MESH':
   print('MESH',ob.name,ob.dimensions[:],len(ob.data.vertices))
   ob.data.materials.clear();ob.data.materials.append(mat)
 for p in sorted(src.glob(species+'_*.fbx')):
  other=read(p)
  action=other.animation_data.action
  print('ACTION',action.name,len(other.data.bones),len(set(other.data.bones.keys()) & set(arm.data.bones.keys())),other.scale[:])
  action.name=p.stem[len(species)+1:]
  action.use_fake_user=True
  arm.animation_data_create()
  arm.animation_data.action=action
  tr=arm.animation_data.nla_tracks.new()
  tr.name=action.name
  strip=tr.strips.new(action.name,0,action)
  tr.mute=True
  arm.animation_data.action=None
  b.ops.object.delete()
 for tr in arm.animation_data.nla_tracks:tr.mute=tr.name!='Idle'
 tex.image.pack()
 b.ops.wm.save_as_mainfile(filepath=str(Path(__file__).parent/('Trail'+species+'.blend')))
 for tr in arm.animation_data.nla_tracks:tr.mute=False
 if '--blend-only' in sys.argv:continue
 b.ops.export_scene.gltf(filepath=str(src/(species+'.glb')),export_format='GLB',export_animation_mode='NLA_TRACKS',export_force_sampling=True,export_yup=True,export_image_format='AUTO',export_all_influences=True,export_jpeg_quality=92)
