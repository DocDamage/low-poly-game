"""Run with blender -b --factory-startup --python-exit-code 1 --python generators/test_regeneration.py."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import core,bpy
existing=set(bpy.data.objects.keys())
c=core.chunk("QA")
core.box("AVA_QA_Generated",(0,0,1),(1,1,1),"wood",True)
other=bpy.data.objects.new("QA_UserObject",None)
c.objects.link(other)
core.clean()
assert existing <= set(bpy.data.objects.keys())
assert "QA_UserObject" in bpy.data.objects
assert "AVA_QA_Generated" not in bpy.data.objects
assert not any(c.get("owner")==core.OWNER for c in bpy.data.collections)
print("PASS: owned generated objects removed; unrelated objects and scene objects preserved")
