"""Render the arranged native catalogs without modifying saved scenes."""
import bpy
from pathlib import Path
from mathutils import Vector
out=Path(bpy.data.filepath).parent/"previews";out.mkdir(exist_ok=True)
for name,target,pos,span in [
    ("Wildlife Catalog",(5.4,3.6,.6),(11,21,13),16.2),
    ("Quest Prop Catalog",(1.3,.45,.2),(2.8,3.8,4),4.4)]:
    scene=bpy.data.scenes.get(name);bpy.context.window.scene=scene
    cam=bpy.data.cameras.new("Review");obj=bpy.data.objects.new("Review",cam)
    scene.collection.objects.link(obj);obj.location=pos
    obj.rotation_euler=(Vector(target)-obj.location).to_track_quat("-Z","Y").to_euler()
    cam.type="ORTHO";cam.ortho_scale=span;scene.camera=obj
    scene.render.engine="BLENDER_WORKBENCH";scene.display.shading.color_type="MATERIAL"
    scene.display.shading.light="STUDIO";scene.display.shading.show_cavity=True
    scene.render.resolution_x=1200;scene.render.resolution_y=850;scene.render.resolution_percentage=100
    scene.render.filepath=str(out/(name.replace(" ","_")+".png"))
    bpy.ops.render.render(write_still=True)
