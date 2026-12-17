"""Contact sheet of one category: blender -b out/blend/<category>.blend -P kit/preview.py -- [lod] [x0 x1 y0 y1]"""
import sys
from math import radians
from pathlib import Path
import bpy
from mathutils import Vector

a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
lod = a[0] if a else "L0"
lo, hi = Vector((1e9,) * 3), Vector((-1e9,) * 3)
for o in bpy.data.objects:
    keep = o.name.split(".")[0].endswith("__" + lod) and (len(a) < 5 or (float(a[1]) <= o.location.x <= float(a[2]) and float(a[3]) <= o.location.y <= float(a[4])))
    o.hide_render = not keep
    if keep:
        for c in o.bound_box:
            p = o.location + Vector(c)
            lo, hi = Vector(map(min, lo, p)), Vector(map(max, hi, p))
sc = bpy.context.scene
mid, size = (lo + hi) / 2, hi - lo
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
for o in (cam, sun):
    sc.collection.objects.link(o)
el = radians(38)
cam.data.type, cam.data.clip_end = "ORTHO", 5000
cam.rotation_euler = (radians(90) - el, 0, 0)
cam.location = mid + Vector((0, -800 * .788, 800 * .616))
h = size.y * .616 + size.z * .788
w, px = max(size.x, 1) * 1.04, 1700
cam.data.ortho_scale = max(w, h * 1.04)
sc.render.resolution_x, sc.render.resolution_y = px if w > h else max(300, int(px * w / h)), min(px, int(px * h * 1.04 / w)) if w > h else px
sun.rotation_euler, sun.data.energy = (radians(40), radians(15), radians(-30)), 3.2
sc.world = bpy.data.worlds.new("w")
sc.world.use_nodes = True
sc.world.node_tree.nodes["Background"].inputs[0].default_value = (.55, .66, .78, 1)
sc.view_settings.view_transform = "Standard"
sc.render.engine, sc.camera = "BLENDER_EEVEE", cam
sc.render.image_settings.file_format = "JPEG"
f = Path(bpy.data.filepath)
sc.render.filepath = str(f.parent.parent / "preview" / f"{f.stem}.jpg")
bpy.ops.render.render(write_still=True)
print("DONE", sc.render.filepath)
