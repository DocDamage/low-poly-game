"""Native editable demonstration actions; runtime physics uses matching pivots."""
import bpy, math
from mathutils import Vector
def attach_preview_actions():
    for o in bpy.data.objects:
        n=o.name
        if o.get("owner")!="avalon_attractions_v1" or not n.startswith("MOVE_"): continue
        o.animation_data_clear()
        loc=o.location.copy();rot=o.rotation_euler.copy()
        values=[]
        if "TH_Lift" in n: values=[(1,0),(120,8),(240,0)]; axis=Vector((0,0,1)); path="location"
        elif "CT_Lift" in n: values=[(1,0),(240,168)];axis=Vector((0,0,1));path="location"
        elif "TH_Zip" in n: values=[(1,0),(120,1),(240,0)];axis=Vector((48,2.25,-51.8));path="location"
        else:
            path="rotation_euler"
            if "Gear" in n:
                idx=int(n.split("_")[-1]);axis=Vector((0,0,1))
                values=[(1,0),(240,math.tau*[1,-1.45,1,-1.48,1,-1.85][idx])]
            elif "Minute" in n: axis=Vector((0,1,0));values=[(1,0),(240,math.tau)]
            elif "Hour" in n: axis=Vector((0,1,0));values=[(1,0),(240,math.tau/12)]
            elif "Pendulum" in n or "Bell" in n:
                axis=Vector((0,1,0)) if "Pendulum" in n else Vector((1,0,0))
                amp=.23 if "Pendulum" in n else .12
                values=[(1,0),(60,amp),(120,0),(180,-amp),(240,0)]
            elif "Fan" in n: axis=Vector((0,0,1));values=[(1,0),(240,math.tau*8)]
            else: continue
        for frame,val in values:
            q=axis*val
            if path=="location": o.location=loc+q
            else: o.rotation_euler=tuple(rot[i]+q[i] for i in range(3))
            o.keyframe_insert(data_path=path,frame=frame)
        if o.animation_data and o.animation_data.action:
            o.animation_data.action.name=n+"_Preview"
            for fc in getattr(o.animation_data.action,"fcurves",[]):
                for key in fc.keyframe_points: key.interpolation="LINEAR"
        o.location=loc;o.rotation_euler=rot
    for scene in bpy.data.scenes:
        if scene.get("avd_scene"):
            scene.frame_start=1;scene.frame_end=240;scene.render.fps=24;scene.frame_set(1)
if __name__=="__main__":
    attach_preview_actions()
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath,compress=True)
    print("PASS native preview actions",sum(bool(o.animation_data and o.animation_data.action) for o in bpy.data.objects if o.name.startswith("MOVE_")))
