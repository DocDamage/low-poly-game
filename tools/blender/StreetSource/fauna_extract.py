import unreal as u,os
from pathlib import Path
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
for p in (root/'Content/Creatures').rglob('*.uasset'):
 n=p.stem
 tex=n in ['T_Deer_C_SpottedBrown','T_Wolf_C','T_Squirrel_C','T_Deer_C_Brown','T_Wolf_White']
 if not tex and not n.startswith(('SKM_','Wolf_','Squirrel_','Deer_')):continue
 a=u.load_asset('/Game/'+p.relative_to(root/'Content').with_suffix('').as_posix())
 if not a:continue
 t=u.AssetExportTask()
 t.object=a;t.automated=True;t.prompt=False;t.replace_identical=True
 t.filename=str(root/'Out'/(n+('.tga' if tex else '.fbx')))
 if not tex:
  t.options=u.FbxExportOption()
  t.options.set_editor_property('level_of_detail',False)
  t.options.set_editor_property('collision',False)
 u.log_warning('EXPORT '+n+' '+str(u.Exporter.run_asset_export_task(t)))
