import bpy as b,math,sys
from pathlib import Path
from mathutils import Quaternion,Matrix,Vector
root=Path(__file__).parent
out=root.parents[2]/'build/CritterImport'
def load(name):
 b.ops.wm.open_mainfile(filepath=str(root/('River'+name+'.blend')),load_ui=False,use_scripts=False)
 return next(o for o in b.context.scene.objects if o.type=='ARMATURE')
src=load('Labrador')

for ob in b.context.scene.objects:
 if ob.animation_data:print('TRACK',ob.name,[(t.name,t.mute,t.strips[0].action.name) for t in ob.animation_data.nla_tracks])
for a in b.data.actions:
 if a.name.startswith("Sit"):print('PATHS',a.name,[f.data_path for f in a.layers[0].strips[0].channelbags[0].fcurves][:12])
