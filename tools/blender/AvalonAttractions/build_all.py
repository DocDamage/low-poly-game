"""Blender 4.3+; build all or a named destination. Never clears the global scene."""
import sys, pathlib, bpy
root=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(root/"generators"))
import core, timber, tower, clockwork, dome, exporter
args=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
targets={"timberhaven":[timber.build],"chronos":[tower.build,clockwork.build],"eden":[dome.build]}
if args and args[0] not in targets: raise ValueError("Choose "+", ".join(targets))
bpy.context.scene.unit_settings.system="METRIC"
bpy.context.scene.unit_settings.scale_length=1
core.clean()
for key,builders in targets.items():
    if not args or args[0]==key:
        for build in builders: build()
exporter.finish(root/"generated"/(args[0] if args else "all"))
