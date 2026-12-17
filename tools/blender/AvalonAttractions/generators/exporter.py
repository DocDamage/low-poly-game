"""Chunk-wise GLB exports and validation. LODs drop only decorative components."""
import bpy, json
from pathlib import Path
def triangles(o):
    o.data.calc_loop_triangles()
    return len(o.data.loop_triangles)
def export_collection(c,out,level):
    bpy.ops.object.select_all(action="DESELECT")
    selected=[]
    for o in c.objects:
        if level and (o.get("collision") or o.get("detail",0)>=(3-level)):
            continue
        o.hide_set(False); o.select_set(True); selected.append(o)
    name=c.name.removeprefix("AVA_")+(f"_LOD{level}" if level else "")
    path=out/(name+".glb")
    # Blender 4.3 and newer have slightly different color export options
    props=bpy.ops.export_scene.gltf.get_rna_type().properties
    kw=dict(filepath=str(path),export_format="GLB",use_selection=True,
            export_extras=True,export_texcoords=True,export_normals=True,
            export_cameras=False,export_lights=False,export_animations=False)
    if "export_vertex_color" in props: kw["export_vertex_color"]="NONE"
    elif "export_colors" in props: kw["export_colors"]=False
    bpy.ops.export_scene.gltf(**kw)
    if not path.exists(): raise RuntimeError("GLB not created: "+str(path))
    meshes=[o for o in selected if o.type=="MESH"]
    return dict(file=path.name,objects=len(selected),triangles=sum(triangles(o) for o in meshes))
def finish(out):
    out=Path(out); out.mkdir(parents=True,exist_ok=True)
    result=[]
    for c in sorted(bpy.data.collections,key=lambda c:c.name):
        if c.get("owner")!="avalon_attractions_v1": continue
        for o in c.objects:
            if o.type=="MESH":
                if not o.data.polygons or not o.data.uv_layers or not o.data.materials:
                    raise ValueError("Invalid mesh "+o.name)
                if o.get("collision") and not o.name.endswith("-colonly"): raise ValueError(o.name)
        record={"chunk":c.name.removeprefix("AVA_"),
                "mechanisms":[o.name for o in c.objects if o.name.startswith("MOVE_")],
                "markers":[dict(name=o.name,blender_xyz=list(o.location)) for o in c.objects if o.name.startswith("MARK_")],
                "colliders":sum(bool(o.get("collision")) for o in c.objects),
                "lods":[export_collection(c,out,i) for i in range(3)]}
        result.append(record)
        print("AVA_SUMMARY",record["chunk"],record["lods"][0],flush=True)
    (out/"manifest.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
    bpy.ops.object.select_all(action="DESELECT")
    organize_scenes()
    from animation import attach_preview_actions
    attach_preview_actions()
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(out/"Attractions.blend"),compress=True)

def organize_scenes():
    """Link generated collections into separate editable scenes, no overlapping worlds."""
    names={"TH":"Timberhaven","CT":"Chronos Tower","EN":"Eden Nexus"}
    owned=[c for c in bpy.data.collections if c.get("owner")=="avalon_attractions_v1"]
    current=bpy.context.scene
    for prefix,name in names.items():
        parts=[c for c in owned if c.name.startswith("AVA_"+prefix)]
        if not parts: continue
        scene=next((s for s in bpy.data.scenes if s.get("avd_scene")==prefix),None)
        if scene is None:
            scene=bpy.data.scenes.new(name); scene["avd_scene"]=prefix
        scene.unit_settings.system="METRIC"
        for c in parts:
            if c.name not in scene.collection.children: scene.collection.children.link(c)
    # Unlink only our generated collections from the scratch assembly scene.
    for scene in bpy.data.scenes:
        for c in owned:
            if c.name in scene.collection.children and not c.name.startswith("AVA_"+str(scene.get("avd_scene","NONE"))):
                scene.collection.children.unlink(c)
    choices=[s for s in bpy.data.scenes if s.get("avd_scene") and len(s.collection.children)]
    if choices and bpy.context.window: bpy.context.window.scene=choices[0]
