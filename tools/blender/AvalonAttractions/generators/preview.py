"""Render orthographic inspection images from the generated native file."""
import bpy, math
from pathlib import Path
from mathutils import Vector
out=Path(bpy.data.filepath).parent/"previews"
out.mkdir(exist_ok=True)
views={"Timberhaven":((190,-240,185),(0,0,23),215),
       "Chronos Tower":((150,-210,140),(0,0,90),290),
       "Eden Nexus":((145,-190,168),(0,0,2),254)}
for name,(pos,target,scale) in views.items():
    scene=bpy.data.scenes.get(name)
    if not scene: continue
    bpy.context.window.scene=scene
    for o in scene.objects:
        if o.get("collision"): o.hide_render=True
    cam=bpy.data.cameras.new("Inspect"); camera=bpy.data.objects.new("Inspect",cam)
    scene.collection.objects.link(camera); camera.location=pos
    camera.rotation_euler=(Vector(target)-camera.location).to_track_quat("-Z","Y").to_euler()
    cam.type="ORTHO";cam.ortho_scale=scale;cam.clip_end=1000;scene.camera=camera
    scene.render.engine="BLENDER_WORKBENCH";scene.display.shading.light="STUDIO"
    scene.display.shading.color_type="MATERIAL";scene.display.shading.show_shadows=True
    scene.display.shading.show_cavity=True;scene.display.shading.cavity_type="BOTH"
    scene.display.shading.background_type="WORLD"
    scene.render.resolution_x=1100;scene.render.resolution_y=800
    scene.render.resolution_percentage=100
    scene.render.filepath=str(out/(name.replace(" ","_")+".png"))
    bpy.ops.render.render(write_still=True)
    if name=="Eden Nexus":
        for o in scene.objects:
            if "_Glazing" in o.name: o.hide_render=True
        scene.render.filepath=str(out/"Eden_Cutaway.png")
        bpy.ops.render.render(write_still=True)
    if name=="Timberhaven":
        camera.location=(90,-29,25)
        camera.rotation_euler=(Vector((65,0,10))-camera.location).to_track_quat("-Z","Y").to_euler()
        cam.ortho_scale=35
        scene.render.filepath=str(out/"Timberhaven_Homes.png")
        bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(camera,do_unlink=True)
