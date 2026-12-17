"""Standalone animal/NPC generator, with reusable visual actor LODs."""
import bpy,sys,pathlib,json
root=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(root/"generators"))
import core,fauna,exporter,quest_props
core.clean();fauna.build();quest_props.build()
out=root/"generated"/"fauna";out.mkdir(parents=True,exist_ok=True)
records=[]
for c in sorted(bpy.data.collections,key=lambda c:c.name):
    if c.get("owner")!=core.OWNER:continue
    records.append({"name":c.name,"lods":[exporter.export_collection(c,out,i) for i in range(3)]})
(out/"manifest.json").write_text(json.dumps(records,indent=2))
# Separate editable asset scenes and two inspection catalogs, never overlap at origin.
source=bpy.context.scene
for group in ("WI_","QP_"):
    catalog=bpy.data.scenes.new("Wildlife Catalog" if group=="WI_" else "Quest Prop Catalog")
    parts=sorted([c for c in bpy.data.collections if c.name.startswith("AVA_"+group)],key=lambda c:c.name)
    for i,c in enumerate(parts):
        asset_scene=bpy.data.scenes.new(c.name.removeprefix("AVA_"))
        asset_scene.unit_settings.system="METRIC";asset_scene.collection.children.link(c)
        obj=bpy.data.objects.new(c.name+"_Instance",None);obj.instance_type="COLLECTION";obj.instance_collection=c
        catalog.collection.objects.link(obj)
        step=3.6 if group=="WI_" else .85
        obj.location=((i%4)*step,(i//4)*step,0)
        if c.name in source.collection.children:source.collection.children.unlink(c)
    if group=="WI_":bpy.context.window.scene=catalog
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/"Wildlife.blend"),compress=True)
print("FAUNA_PASS",len(records),"wildlife, ranger and quest props",len(records)*3,"exports")
