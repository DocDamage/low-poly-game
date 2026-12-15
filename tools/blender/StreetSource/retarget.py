import bpy as b,math,sys
from pathlib import Path
from mathutils import Quaternion,Matrix,Vector
root=Path(__file__).parent
out=root.parents[2]/'build/CritterImport'
def load(name):
 b.ops.wm.open_mainfile(filepath=str(root/('River'+name+'.blend')),load_ui=False,use_scripts=False)
 return next(o for o in b.context.scene.objects if o.type=='ARMATURE')
src=load('Labrador')
base=src.matrix_world.copy()
base.translation=Vector((0,.05,.95))
parent_base=src.parent.matrix_basis.copy()
def sample():
 return {p.name.rsplit('_',1)[0]:(src.matrix_world@p.matrix).copy() for p in src.pose.bones}
clips={}
rest={p.name.rsplit('_',1)[0]:(base@p.matrix_local).copy() for p in src.data.bones}
for track in src.animation_data.nla_tracks:
 src.parent.matrix_basis=parent_base
 for p in src.pose.bones:p.matrix_basis=Matrix.Identity(4)
 for ob in b.context.scene.objects:
  if ob.animation_data:
   ob.animation_data.use_nla=False
   for t in ob.animation_data.nla_tracks:
    if t.name==track.name:
     ob.animation_data.action=t.strips[0].action
     ob.animation_data.action_slot=t.strips[0].action_slot
     break
   else:ob.animation_data.action=None
 last=round(track.strips[0].frame_end)
 frames={}
 for f in range(1,last+1):
  b.context.scene.frame_set(f)
  frames[f]=sample()
  for m in frames[f].values():m.translation.y-=src.parent.matrix_world.translation.y
 clips[track.name]=frames
 print('CLIP',track.name,last,[[tuple(round(x,2) for x in frames[f][k].translation) for k in ['pelvis','head','frontpaw.L','hindpaw.L']] for f in [1,last]],flush=True)

def mapping(name,rig):
 if name=='Labrador':return {p.name:p.name.rsplit('_',1)[0] for p in rig.pose.bones}
 if name=='Shepherd':
  m={'DEF-spine.'+str(j).zfill(3):k for j,k in [(4,'pelvis'),(6,'spine01'),(7,'spine02'),(8,'spine03'),(9,'neck01'),(10,'neck02'),(11,'head'),(3,'tail01'),(2,'tail04'),(1,'tail06')]}
  m.update({'DEF-spine':'tail08','DEF-jaw':'jaw'})
  for side in 'LR':
   for a,k in zip(['shoulder','front_thigh','front_shin','front_foot','front_toe','thigh','shin','foot','toe'],['scapula','upperarm','forearm','hand','frontpaw','thigh','shin','foot','hindpaw']):m['DEF-'+a+'.'+side]=k+'.'+side
 elif name=='Malamute':
  m={'spine1':'pelvis','spine2':'spine02','spine3':'neck01','Bone.003':'neck02','Bone.002':'head','Bone.007':'tail01','Bone.008':'tail03','Bone.011':'tail05','Bone.009':'tail07','Bone.010':'tail08'}
  for side in 'lr':
   for a,k in zip(['leg1','leg2','leg3','hindleg1','hindleg2','hindleg3','foreleg_ik','hindleg_ik','ear'],['upperarm','forearm','hand','thigh','shin','foot','frontpaw','hindpaw','ear']):m[a+'_'+side]=k+'.'+side.upper()
 else:
  m={'Pelvis':'pelvis','Spine':'spine02','Head':'head','Neck':'neck01','Tail':'tail01','Tip':'tail05'}
  for side in 'LR':
   for a,k in zip(['Front','LowerFront','PawFront','Rear','LowerRear','PawRear'],['upperarm','forearm','frontpaw','thigh','shin','hindpaw']):m[a+side]=k+'.'+side
 return m

def bake(name):
 rig=load(name)
 for ob in b.context.scene.objects:
  if ob.animation_data:ob.animation_data_clear()
 for a in list(b.data.actions):b.data.actions.remove(a)
 if name=='Labrador':
  rig.matrix_world=base
  # Fab's first UV set is empty. Promote the coat and mouth coordinates.
  for ob in b.context.scene.objects:
   if ob.type=='MESH' and len(ob.data.uv_layers)==2:
    layers=ob.data.uv_layers
    layers.remove(layers[0])
    layers[0].active_render=True
 rig.animation_data_create()
 b.context.view_layer.objects.active=rig
 b.ops.object.mode_set(mode='EDIT')
 for bn in rig.data.edit_bones:bn.use_connect=False
 b.ops.object.mode_set(mode='OBJECT')
 for p in rig.pose.bones:
  p.matrix_basis=Matrix.Identity(4)
  for c in list(p.constraints):p.constraints.remove(c)
 b.context.view_layer.update()
 world=rig.matrix_world.copy()
 scale={'Labrador':1.,'Shepherd':.48,'Malamute':.593,'Bulldog':.3,'Pinscher':.22}[name]
 match=mapping(name,rig)
 worldbind={p.name:world@p.bone.matrix_local for p in rig.pose.bones}
 scene=b.context.scene
 scene.render.fps=24
 invworld=world.inverted()
 for label,frames in clips.items():
  action=b.data.actions.new(label)
  rig.animation_data.action=action
  last={}
  for f,values in frames.items():
   pose={}
   for p in rig.pose.bones:
    key=p.name
    parent=p.parent
    relative=parent.bone.matrix_local.inverted()@p.bone.matrix_local if parent else p.bone.matrix_local
    inherit=pose[parent.name]@relative if parent else relative
    if key not in match:
     pose[key]=inherit
     continue
    ref=match[key]
    srcpose=values[ref]
    bind=rest[ref]
    delta=srcpose.to_quaternion()@bind.to_quaternion().inverted()
    target=worldbind[key]
    motion=srcpose.translation-bind.translation
    location=target.translation+motion*scale
    if name!='Labrador':
     if ref.startswith('tail') or ref in ('jaw','ear.L','ear.R'):
      location=(world@inherit).translation
     elif ref.startswith(('hindpaw','frontpaw')):
      location.z=max(target.translation.z,location.z)
     elif ref=='head' and name in ['Bulldog','Pinscher']:
      location.z=max(.11,location.z)
    if name in ['Bulldog','Pinscher']:
     if key.startswith('Paw'):
      # Keep the wrist linked to the foreleg instead of stretching from the shorter rest limb.
      location=location.lerp((world@inherit).translation,.28)
      location.z=max(location.z,target.translation.z*.74)
     if key.startswith('Lower'):
      location=location.lerp((world@inherit).translation,.21)
     if key in ['Pelvis','Spine','Head','Neck']:location.z=max(target.translation.z*.38,location.z)
    desired=invworld@Matrix.LocRotScale(location,delta@target.to_quaternion(),target.to_scale())
    local=inherit.inverted()@desired
    pose[key]=desired
    q=local.to_quaternion()
    if key in last and q.dot(last[key])<0:q.negate()
    last[key]=q
    p.rotation_mode='QUATERNION'
    p.rotation_quaternion=q
    p.location=local.translation
    p.keyframe_insert('rotation_quaternion',frame=f)
    p.keyframe_insert('location',frame=f)
  tr=rig.animation_data.nla_tracks.new()
  tr.name=label
  tr.strips.new(label,1,action)
  tr.mute=True
  rig.animation_data.action=None
 for tr in rig.animation_data.nla_tracks:tr.mute=tr.name!='Idle'
 scene.frame_start=1;scene.frame_end=97;scene.frame_set(1)
 print('BAKED',name,len(clips),flush=True)
 b.ops.wm.save_as_mainfile(filepath=str(root/('Pack'+name+'.blend')))
 for tr in rig.animation_data.nla_tracks:tr.mute=False
 b.ops.export_scene.gltf(filepath=str(out/(name+'.glb')),export_format='GLB',export_animation_mode='NLA_TRACKS',export_force_sampling=True,export_yup=True,export_all_influences=True)
for breed in (sys.argv[sys.argv.index('--')+1:] or ['Shepherd','Labrador','Malamute','Bulldog','Pinscher']):bake(breed)

