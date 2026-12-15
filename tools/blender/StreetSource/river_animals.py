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

from math import pi,sin,cos,tau
# Measured front/rear limb pivots, height of shoulder and belly, neck, skull, tail and eyes in bounds space.
profiles={
'Horse':(2.18,.38,.83,.57,.41,.27,.18,.91,.10,.82),
'Cow':(1.48,.39,.85,.68,.41,.25,.18,.96,.105,.80),
'Pig':(.78,.36,.82,.55,.28,.24,.18,.94,.125,.65),
'Bear':(1.39,.41,.86,.62,.39,.32,.21,.96,.127,.76),
'Cat':(.43,.29,.625,.51,.33,.235,.16,.76,.084,.8),
'Goat':(.97,.33,.858,.52,.35,.245,.17,.931,.109,.79),
'Kangaroo':(1.65,.21,.395,.52,.39,.22,.14,.57,.078,.844),
'Rat':(.18,.185,.42,.39,.19,.235,.154,.518,.085,.66),
'Tabby':(.39,.29,.63,.589,.404,.243,.165,.695,.108,.793),
'Bulldog':(.46,.34,.867,.54,.32,.257,.208,.923,0,0),
'Pinscher':(.389,.33,.83,.485,.353,.245,.182,.884,0,0)}
def smooth(a,b,x):
 t=max(0.,min(1.,(x-a)/(b-a)))
 return t*t*(3-2*t)
def mat(name,h):
 m=b.data.materials.new(name)
 m.diffuse_color=tuple((k/255)**2.2 for k in bytes.fromhex(h))+(1.,)
 m.use_nodes=True
 m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=m.diffuse_color
 return m
def mesh(name):
 idx={'Tabby':1,'Pinscher':2,'Bulldog':3}.get(name,0)
 read(files[idx])
 obs=[o for o in b.context.scene.objects if o.type=='MESH' and (idx or '_'+name+'_' in o.name)]
 b.ops.object.select_all(action='DESELECT')
 for o in obs:o.select_set(True)
 b.context.view_layer.objects.active=max(obs,key=lambda o:len(o.data.vertices))
 if len(obs)>1:b.ops.object.join()
 o=b.context.object
 o.name=name
 o.data.transform(Matrix.Rotation({'Bulldog':-.72,'Pinscher':.77,'Tabby':pi/2}.get(name,0),4,'Z')@o.matrix_world)
 o.parent=None
 o.matrix_world=Matrix.Identity(4)
 H,F,R,S,B,N,G,T,E,Z=profiles[name]
 v=coords_local(o)
 x,y,h=np.ptp(v,axis=0)
 scale=H/h
 center=(v.min(0)+v.max(0))*.5
 center[2]=v.min(0)[2]
 o.data.transform(Matrix.Scale(scale,4)@Matrix.Translation(-Vector(center)))
 X,L=x*scale,y*scale
 if name in ('Bulldog','Pinscher'):
  mod=o.modifiers.new('Game resolution','DECIMATE')
  mod.ratio=min(1,18500/len(o.data.vertices))
  b.ops.object.modifier_apply(modifier=mod.name)
  textured(o,next(i for i in b.data.images if 'base' in i.name.lower()))
 elif name=='Tabby':
  textured(o,b.data.images['Untitled'])
 else:
  o.data.materials.clear()
  palette={'Horse':'a25b34','Cow':'faf1d8','Pig':'e99181','Rat':'867775','Goat':'d7ae86','Bear':'6f4934','Cat':'dc8533','Kangaroo':'b87850'}
  for color in [palette[name],'372b2c','fae8c8','362326','bd7775']:o.data.materials.append(mat(color,color))
  for f in o.data.polygons:
   x,y,z=f.center
   r=y/L+.5;u=z/H
   c=0
   if name=='Cow' and (sin(18*r+3*u)+cos(17*u+1.4*x/X)>.6 or (r<.18 and u>.81)):c=1
   if name=='Horse' and (r>.925 or (r<.43 and u>.81 and abs(x)<X*.12)):c=1
   if name=='Cat' and (r>.76 or (.31<r<.72 and (r*16)%2<.52 and u>.58)):c=1
   if name=='Goat' and (u>.9 or r<.19 and u>.64):c=1
   if name in ['Rat','Pig'] and (r<.08 or r>T):c=4
   if u<.084:c=1 if name not in ('Cat','Rat') else 2
   if r<.052 and name not in ('Cow','Pig','Horse'):c=3
   if name=='Cow' and r<.07 and u<.72:c=4
   f.material_index=c
  o.data.update()
  for sign in (-1,1):
   pos=Vector((X*sign,(E-.5)*L,Z*H))
   ok,hit,normal,_=o.ray_cast(pos,Vector((-sign,0,0)))
   if ok:
    b.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=min(X*.059,H*.036),location=hit)
    eye=b.context.object
    eye.data.materials.append(o.data.materials[3])
    o.select_set(True)
    b.context.view_layer.objects.active=o
    b.ops.object.join()
 return o,X,L,H
def coords_local(o):return np.array([v.co[:] for v in o.data.vertices])
def bind(name,o,X,L,H):
 _,F,R,S,B,N,G,T,E,Z=profiles[name]
 data=b.data.armatures.new(name+' skeleton')
 rig=b.data.objects.new(name+' rig',data)
 b.context.collection.objects.link(rig)
 b.context.view_layer.objects.active=rig
 rig.select_set(True)
 b.ops.object.mode_set(mode='EDIT')
 def joint(label,parent,r,h,r2,h2,x=0):
  p=data.edit_bones.new(label)
  p.head=(x*X,(r-.5)*L,h*H);p.tail=(x*X,(r2-.5)*L,h2*H)
  if parent:p.parent=data.edit_bones[parent]
 joint('Pelvis',None,R,S,(R+F)*.5,S+.042)
 joint('Spine','Pelvis',(R+F)*.5,S+.042,N,S+.085)
 joint('Neck','Spine',N,S+.085,G,.752)
 joint('Head','Neck',G,.752,.015,.67)
 joint('Tail','Pelvis',T,.61,(1+T)*.5,.52)
 joint('Tip','Tail',(1+T)*.5,.52,1.,.34)
 for pre,root,parent in [('Front',F,'Spine'),('Rear',R,'Pelvis')]:
  for side,s in [('L',1),('R',-1)]:
   r=root+(.018 if pre=='Front' else -.043)
   joint(pre+side,parent,root,S,r,B*.77,s*.298)
   joint('Lower'+pre+side,pre+side,r,B*.77,root,.101,s*.298)
   joint('Paw'+pre+side,'Lower'+pre+side,root,.101,root-.055,.036,s*.298)
 b.ops.object.mode_set(mode='OBJECT')
 groups={bn.name:o.vertex_groups.new(name=bn.name) for bn in data.bones}
 buckets={}
 for v in o.data.vertices:
  x,y,z=v.co
  r=y/L+.5;u=z/H
  # Partition tail, shoulder, hip and neck with cubic blends. Both sides share seam weights.
  side='L' if x>0 else 'R'
  front=r<(F+R)*.5
  pre=('Front' if front else 'Rear')+side
  tail=smooth(T-.035,T+.038,r)
  if name not in ('Kangaroo','Rat','Cat','Tabby','Horse','Cow'):tail*=smooth(.49,.65,u)
  if name=='Kangaroo':tail=smooth(.49,.624,r)
  if name=='Tabby':tail*=smooth(.29,.55,u) if r<.736 else 1
  w={'Tail':tail*(1-smooth(T,1,r))}
  w['Tip']=tail-w['Tail']
  leg=(1-tail)*(1-smooth(B*.82,S,u))*smooth(G*.75,F*.91,r)
  if name in ('Bulldog','Pinscher'):
   # Guard the belly, jaw and neighbouring leg against cross weighting.
   region=smooth(.185,.285,r)*(1-smooth(.402,.54,r)) if front else smooth(.64,.805,r)
   leg*=region*smooth(.02,.19,abs(x/X))
   if u<.184:leg=1.;tail=0.;w['Tail']=0.;w['Tip']=0.
  if name=='Kangaroo' and front:leg*=smooth(.07,.15,r)
  shin=leg*(1-smooth(B*.54,B*1.16,u))
  foot=shin*(1-smooth(.055,.156,u))
  w[pre]=leg-shin;w['Lower'+pre]=shin-foot;w['Paw'+pre]=foot
  core=1-tail-leg
  neck=core*(1-smooth(G,N+.065,r))
  head=neck*(1-smooth(G-.028,N,r))
  w['Head']=head;w['Neck']=neck-head
  w['Pelvis']=(core-neck)*smooth(F,R,r)
  w['Spine']=core-neck-w['Pelvis']
  entries=sorted([(k,s) for k,s in w.items() if s>0.002],key=lambda a:-a[1])[:4]
  total=sum(s for k,s in entries)
  for k,s in entries:buckets.setdefault((k,round(s/total,4)),[]).append(v.index)
 for (k,s),indices in buckets.items():groups[k].add(indices,s,'REPLACE')
 if name in ('Bulldog','Pinscher'):
  b.ops.object.select_all(action='DESELECT')
  b.context.view_layer.objects.active=o
  o.select_set(True)
  b.ops.object.mode_set(mode='EDIT')
  b.ops.mesh.select_all(action='SELECT')
  b.ops.object.vertex_group_smooth(group_select_mode='ALL',factor=.84,repeat=9)
  b.ops.object.vertex_group_limit_total(group_select_mode='ALL',limit=4)
  b.ops.object.vertex_group_normalize_all(lock_active=False)
  b.ops.object.mode_set(mode='OBJECT')
 mod=o.modifiers.new('Skin','ARMATURE');mod.object=rig
 o.parent=rig
 return rig

def dog(name):
 read(files[4])
 o=b.data.objects['dog_low.002']
 arm=o.find_armature()
 for mod in list(o.modifiers):
  if mod.type!='ARMATURE':o.modifiers.remove(mod)
 for ob in list(b.context.scene.objects):
  if ob not in [arm,o]:b.data.objects.remove(ob,do_unlink=True)
 o.name=name
 if name=='Malamute':
  textured(o,b.data.images['T_Dog3_BaseColor.jpg'])
 arm.scale*=.221
 return o,arm
def animate(name,rig):
 poses=rig.pose.bones
 scene=b.context.scene
 scene.render.fps=24
 rig.animation_data_create()
 doggy=name in ['Malamute']
 def pose(key,rx=0,rz=0,d=(0,0,0)):
  p=poses[key]
  basis=p.bone.matrix_local.to_quaternion()
  p.rotation_mode='QUATERNION'
  p.rotation_quaternion=basis.inverted()@Quaternion((0,0,1),rz)@Quaternion((1,0,0),rx)@basis
  p.location=basis.inverted()@Vector(d)
  p.keyframe_insert('rotation_quaternion',frame=frame)
  p.keyframe_insert('location',frame=frame)
 for label,length in [('Idle',72),('Walk',24),('Run',16),('Eating',72),('Look',72)]:
  action=b.data.actions.new(label)
  rig.animation_data.action=action
  for frame in range(0,length+1,2):
   t=frame*tau/length
   rush=label=='Run'
   move=rush or label=='Walk'
   eat=label=='Eating'
   look=label=='Look'
   hop=name=='Kangaroo'
   lift=(1-cos(t))*.5
   bend=.05*sin(2*t)+(.63*lift if eat else 0)
   turn=(.65 if look else .091)*sin(t)
   if doggy:
    pose('spine1',.024*sin(t),0,(0,0,.063*sin(2*t) if move else .028*sin(t)))
    pose('spine3',.68*bend)
    pose('Bone.003',.87*bend,turn)
    pose('Bone.002',.14*bend,-.23*turn)
    for i,key in enumerate(['Bone.007','Bone.008','Bone.011','Bone.009','Bone.010']):pose(key,.033*sin(t),(.23 if look else .115)*sin(3*t-.6*i))
    for s in ['l','r']:
     pose('ear_'+s,.09*sin(3*t+int(s=='l')))
     for j,leg in enumerate(['foreleg_ik_','hindleg_ik_']):
      a=t+pi*((s=='l')+j)+(.32*j if not rush else 0.)
      stride=(.67 if rush else .46) if move else 0.
      pose(leg+s,d=(0,stride*cos(a),stride*.68*max(0,sin(a))))
   else:
    H=profiles[name][0]
    pose('Pelvis',0,0,(0,0,H*(.18*lift if hop else .017*(1-cos(2*t))) if move else 0))
    pose('Spine',.02*sin(t) if not move else .022*sin(2*t))
    pose('Neck',bend*.74,turn*.47)
    pose('Head',bend*.42,turn*.53)
    pose('Tail',.084*sin(t),.17*sin(2*t))
    pose('Tip',.09*sin(2*t),.22*sin(2*t-.63))
    for i,s in enumerate('LR'):
     for j,leg in enumerate(('Front','Rear')):
      a=t+(0 if hop else i*pi)+j*(pi if rush or hop else pi+.47)
      stride=(.53 if rush else .325) if move else 0.
      swing=stride*cos(a)
      curl=max(0,sin(a))*stride*(1.42 if j else -1.26)
      if hop and not j:swing*=.42;curl*=.22
      pose(leg+s,swing-curl*.42)
      pose('Lower'+leg+s,curl)
      pose('Paw'+leg+s,-swing-.34*curl)
  tr=rig.animation_data.nla_tracks.new()
  tr.name=label
  tr.strips.new(label,0,action)
  tr.mute=True
  rig.animation_data.action=None
 for tr in rig.animation_data.nla_tracks:tr.mute=tr.name!='Idle'
 scene.frame_start=0;scene.frame_end=72;scene.frame_set(0)
for name in (sys.argv[sys.argv.index('--')+1:] or list(profiles)+['Malamute']):
 if name in profiles:
  args=mesh(name)
  o=args[0]
  rig=bind(name,*args)
 else:o,rig=dog(name)
 animate(name,rig)
 b.ops.object.select_all(action='DESELECT')
 for obj in (o,rig):obj.hide_set(False);obj.select_set(True)
 b.context.view_layer.objects.active=rig
 print('RIGGED',name,len(o.data.vertices),len(rig.data.bones),flush=True)
 b.ops.wm.save_as_mainfile(filepath=str(root/('River'+name+'.blend')))
 for tr in rig.animation_data.nla_tracks:tr.mute=False
 b.ops.export_scene.gltf(filepath=str(out/(name+'.glb')),use_selection=True,export_format='GLB',export_animation_mode='NLA_TRACKS',export_force_sampling=True,export_yup=True,export_all_influences=True)

