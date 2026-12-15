"""World Builder - Blender batch conversion script.

Converts one .blend file into a GLB plus a JSON manifest that the World Builder
catalog uses to group objects into placeable assets.

Usage (run by the World Builder app, or by hand):
    blender.exe -b --factory-startup "<source.blend>" --python wb_convert.py -- \
        --out "<output.glb>" --manifest "<output.manifest.json>"

The source .blend is never saved or modified: changes made here (custom
properties, unhiding) only exist in this Blender session.

What is preserved:
  * materials and packed/external textures (glTF PBR, original image format)
  * object hierarchy (parents), object transforms, scale and orientation
  * modifiers (applied, including geometry nodes) so the exported mesh matches
    what the source file renders
Every object gets glTF "extras" (wb_name, wb_type, wb_colls, wb_hidden) so the
app can map Godot nodes back to Blender objects and collections reliably.
"""

import bpy
import json
import os
import sys
import time
import traceback

CONVERTER_VERSION = 3


def log(msg):
    print("WB_LOG " + msg, flush=True)


def progress(frac, msg):
    print("WB_PROGRESS %.3f %s" % (frac, msg), flush=True)


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    args = {"out": None, "manifest": None, "log": None}
    i = 0
    while i < len(argv):
        if argv[i] in ("--out", "--manifest", "--log") and i + 1 < len(argv):
            args[argv[i][2:]] = argv[i + 1]
            i += 2
        else:
            i += 1
    if not args["out"] or not args["manifest"]:
        raise SystemExit("usage: -- --out <file.glb> --manifest <file.json>")
    return args


def collection_paths(scene):
    """Map collection name -> list of collection names from scene root down to it."""
    paths = {}

    def walk(coll, path):
        for child in coll.children:
            p = path + [child.name]
            paths[child.name] = p
            walk(child, p)

    walk(scene.collection, [])
    return paths


def collection_tree(coll):
    return {
        "name": coll.name,
        "hide_render": bool(getattr(coll, "hide_render", False)),
        "objects": [o.name for o in coll.objects],
        "children": [collection_tree(c) for c in coll.children],
    }


def world_bbox(obj):
    try:
        from mathutils import Vector
        pts = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
        mn = [min(p[i] for p in pts) for i in range(3)]
        mx = [max(p[i] for p in pts) for i in range(3)]
        # Blender Z-up -> report in Blender space; the app only uses this for diagnostics.
        return [round(v, 4) for v in mn + mx]
    except Exception:
        return None


def main():
    t0 = time.time()
    args = parse_args()
    src = bpy.data.filepath
    scene = bpy.context.scene
    file_version = list(bpy.data.version)
    app_version = list(bpy.app.version)
    log("source %s" % src)
    log("file saved by Blender %d.%d.%d, converting with %d.%d.%d" % tuple(file_version + app_version))
    warnings = []
    if tuple(file_version[:2]) > tuple(app_version[:2]):
        warnings.append("File was saved by a newer Blender (%d.%d) than the converter (%d.%d); "
                        "some data may not convert." % (file_version[0], file_version[1], app_version[0], app_version[1]))

    progress(0.05, "inspecting")
    coll_paths = collection_paths(scene)
    view_layer = bpy.context.view_layer

    # Make excluded/hidden layer collections available so the exporter sees every
    # object; the manifest keeps the original visibility so the app can decide.
    excluded_collections = []

    def unexclude(lc):
        if lc.exclude:
            excluded_collections.append(lc.collection.name)
            lc.exclude = False
        lc.hide_viewport = False
        for c in lc.children:
            unexclude(c)

    unexclude(view_layer.layer_collection)

    objects = []
    for obj in scene.objects:
        colls = [c.name for c in obj.users_collection]
        hidden = bool(obj.hide_render) or any(c in excluded_collections for c in colls)
        try:
            hidden_vp = not obj.visible_get()
        except Exception:
            hidden_vp = bool(obj.hide_viewport)
        info = {
            "name": obj.name,
            "type": obj.type,
            "parent": obj.parent.name if obj.parent else None,
            "collections": colls,
            "collection_paths": [coll_paths.get(c, [c]) for c in colls],
            "hide_render": bool(obj.hide_render),
            "hidden": hidden,
            "hidden_viewport": hidden_vp,
            "data": obj.data.name if obj.data is not None else None,
            "vertex_count": len(obj.data.vertices) if obj.type == "MESH" else 0,
            "materials": [s.material.name for s in obj.material_slots if s.material] if hasattr(obj, "material_slots") else [],
            "modifiers": [m.type for m in obj.modifiers],
            "instance_collection": obj.instance_collection.name if obj.instance_collection else None,
            "bbox_blender": world_bbox(obj) if obj.type == "MESH" else None,
        }
        objects.append(info)
        # glTF extras -> Godot node metadata "extras"
        obj["wb_name"] = obj.name
        obj["wb_type"] = obj.type
        obj["wb_colls"] = "|".join(colls)
        obj["wb_hidden"] = 1 if hidden else 0
        obj.hide_viewport = False
        obj.hide_set(False)

    images = []
    for img in bpy.data.images:
        if img.source not in ("FILE", "SEQUENCE", "TILED"):
            continue
        packed = bool(img.packed_file)
        path = bpy.path.abspath(img.filepath) if img.filepath else ""
        exists = packed or (bool(path) and os.path.exists(path))
        images.append({"name": img.name, "packed": packed, "filepath": img.filepath,
                       "exists": exists, "size": list(img.size), "users": img.users})
        if not exists and img.users > 0:
            warnings.append("Missing texture '%s' (%s)" % (img.name, img.filepath))

    progress(0.15, "exporting %d objects" % len(objects))
    out = os.path.abspath(args["out"])
    os.makedirs(os.path.dirname(out), exist_ok=True)
    tmp_out = out + ".part.glb"
    export_kwargs = dict(
        filepath=tmp_out,
        export_format="GLB",
        use_selection=False,
        use_visible=False,
        use_renderable=False,
        use_active_collection=False,
        use_active_scene=True,
        export_extras=True,
        export_yup=True,
        export_apply=True,
        export_cameras=False,
        export_lights=False,
        export_animations=False,
        export_skins=True,
        export_morph=False,
        export_materials="EXPORT",
        export_image_format="AUTO",
        export_texcoords=True,
        export_normals=True,
        export_tangents=False,
        export_vertex_color="MATERIAL",
        export_attributes=False,
        export_hierarchy_full_collections=False,
    )
    # Drop options an older exporter does not know about.
    known = {p.identifier for p in bpy.ops.export_scene.gltf.get_rna_type().properties}
    export_kwargs = {k: v for k, v in export_kwargs.items() if k in known}
    bpy.ops.export_scene.gltf(**export_kwargs)
    if os.path.exists(out):
        os.remove(out)
    os.replace(tmp_out, out)
    progress(0.95, "writing manifest")

    manifest = {
        "converter_version": CONVERTER_VERSION,
        "source": src,
        "file_version": file_version,
        "blender_version": app_version,
        "unit_scale": scene.unit_settings.scale_length,
        "scene": scene.name,
        "collections": collection_tree(scene.collection),
        "excluded_collections": excluded_collections,
        "objects": objects,
        "images": images,
        "warnings": warnings,
        "glb": out,
        "glb_size": os.path.getsize(out),
        "seconds": round(time.time() - t0, 2),
    }
    with open(args["manifest"] + ".part", "w", encoding="utf-8") as f:
        json.dump(manifest, f)
    os.replace(args["manifest"] + ".part", args["manifest"])
    for w in warnings:
        print("WB_WARN " + w, flush=True)
    progress(1.0, "done in %.1fs" % (time.time() - t0))
    print("WB_DONE", flush=True)


def redirect_output():
    """With --log, send all Python output (ours and the exporter's) to a file the app polls."""
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if "--log" in argv:
        i = argv.index("--log")
        if i + 1 < len(argv):
            f = open(argv[i + 1], "w", encoding="utf-8", buffering=1)
            sys.stdout = f
            sys.stderr = f


redirect_output()
try:
    main()
except SystemExit:
    raise
except Exception as e:
    print("WB_ERROR %s" % e, flush=True)
    traceback.print_exc()
    sys.exit(1)
sys.exit(0)
