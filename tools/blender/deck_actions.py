"""Editable deck choreography. Rig pivot is at the deck midline, above the trucks.
Run on the assembled board scene. The game adds rider movement and trajectory.
"""
import bpy, json, math
from pathlib import Path
scene=bpy.context.scene
output=Path(__file__).resolve().parents[2]/'data'/'locations'/'KickturnMoves.json'
rig=bpy.data.objects.get('Deck pivot')
if rig is None:
    rig=bpy.data.objects.new('Deck pivot',None)
    scene.collection.objects.link(rig)
    rig.empty_display_type='PLAIN_AXES'
    rig.empty_display_size=.13
    rig.location.z=.09
    for ob in scene.objects:
        if ob.type=='MESH':
            ob.parent=rig
            ob.location.z-=.09
rig.rotation_mode='ZXY'
rig.animation_data_clear()
scene.timeline_markers.clear()
scene.render.fps=60
clips={}
# Turns about the long axis, flat spin in half-turns, and end-over-end rotation.
flips={'Kickflip':(1,0,0),'Double kickflip':(2,0,0),'Heelflip':(-1,0,0),'Double heelflip':(-2,0,0),'Varial kickflip':(1,1,0),'Varial heelflip':(-1,-1,0),'Pop shove-it':(0,1,0),'360 shove-it':(0,2,0),'Hardflip':(1,-1,0),'Inward heelflip':(-1,1,0),'Impossible':(0,0,1),
       'Tre flip':(1,2,0),'Laser flip':(-1,-2,0),'360 hardflip':(1,-2,0),
       '360 inward heel':(-1,2,0),'Double impossible':(0,0,2)}
# Each marker begins a different take. Leave two frames between takes.
frame=1
spans=[]
for name,(tilt,yaw,pitch) in flips.items():
    scene.timeline_markers.new(name,frame=frame)
    last=32 if abs(tilt)==2 or abs(yaw)==2 and tilt else 26
    if pitch:
        keys=[(0,0,0,0),(4,.041,.06,.136),(10,.045,.36,.25),(17,-.043,.69,.28),(23,-.06,.97,.094),(26,0,1,0)]
    elif 'Hard' in name or 'Inward' in name:
        keys=[(0,0,0,0),(4,.55,.025,.09),(8,.85,.21,.13),(16,.49,.68,.16),(last-4,.022,.96,.061),(last,0,1,0)]
    elif yaw and not tilt:
        keys=[(0,0,0,0),(4,.18,.07,.089),(11,.064,.43,.156),(17,-.03,.76,.129),(22,-.014,.97,.068),(26,0,1,0)]
    else:
        keys=[(0,0,0,0),(3,.34,.015,.072),(7,.18,.17,.105),(last//2,.03,.54,.124),(last-5,-.043,.94,.061),(last,0,1,0)]
    for n,angle,t,dz in keys:
        rig.rotation_euler=(angle+math.tau*pitch*t,-math.tau*tilt*t,math.pi*yaw*t)
        rig.location.z=.09+dz
        rig.keyframe_insert(data_path='rotation_euler',frame=frame+n)
        rig.keyframe_insert(data_path='location',frame=frame+n)
    spans.append((name,frame,last))
    frame+=last+3
scene.frame_start=1
scene.frame_end=frame-3
for name,start,last in spans:
    frames=[]
    for n in range(last+1):
        scene.frame_set(start+n)
        x,y,z=rig.rotation_euler
        frames.append([round(a,6) for a in (x,-y,z,rig.location.z-.09)])
    clips[name]=frames
scene.frame_set(1)
output.write_text(json.dumps(clips,separators=(',',':')))
