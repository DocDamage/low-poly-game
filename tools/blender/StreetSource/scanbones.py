import bpy as b
from pathlib import Path
for kind in ['Labrador','Shepherd','Malamute','Bulldog','Pinscher']:
 b.ops.wm.open_mainfile(filepath=str(Path(__file__).parent/('River'+kind+'.blend')),load_ui=False,use_scripts=False)
 o=next(x for x in b.context.scene.objects if x.type=='ARMATURE')
 print("DOG",kind,o.matrix_world,[(t.name,t.strips[0].frame_start,t.strips[0].frame_end) for t in o.animation_data.nla_tracks])
 for p in o.data.bones:
  print("joint",p.name,p.parent.name if p.parent else '-',*[round(x,3) for x in o.matrix_world@p.head_local])

