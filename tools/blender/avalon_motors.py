from pathlib import Path
collection_name="motors"
exec(Path(__file__).with_name("model_tools.py").read_text())
# Wheels are separate, with local X as the axle.
loft([[(x,r*cos(t*tau/28),r*sin(t*tau/28)) for t in range(28)] for x,r in [(-.128,.279),(-.104,.333),(-.085,.344),(.085,.344),(.104,.333),(.128,.279)]],tire)
rod((-.12,0,0),(.13,0,0),.236,rim,24)
rod((.127,0,0),(.134,0,0),.202,black,24)
for i in range(7):
    t=i*tau/7
    rod((.136,.048*cos(t),.048*sin(t)),(.136,.21*cos(t+.2),.21*sin(t+.2)),.028,rim,5)
    rod((.148,.043*cos(t),.043*sin(t)),(.158,.043*cos(t),.043*sin(t)),.008,seal)
rod((.13,0,0),(.15,0,0),.077,chrome,12)
rod((.15,0,0),(.16,0,0),.03,seal,12)
wheel=finish("Wheel")
models=[]
for style in ['Saloon','Touring','Sprint']:
    wagon=style=='Touring'
    coupe=style=='Sprint'
    deck=.885 if coupe else .97
    roof=1.56 if wagon else (1.295 if coupe else 1.455)
    top_back=-1.56 if wagon else (-.71 if coupe else -.97)
    top_front=.35 if coupe else .52
    rear=-1.89 if wagon else -1.59
    front=1.12
    loft([shell(.205,.808,2.04,0,.15),shell(.317,.87,2.115,0,.135),shell(.61,.913,2.137,0,.128),shell(deck-.086,.906,2.095,0,.112),shell(deck,.83,2.015,0,.152)],paint)
    box(0,0,.222,1.72,4.125,.122,black,.04)
    # Dark window shell and painted roof with inset pillars.
    loft([shell(deck,.828,(front-rear)/2,(front+rear)/2,.128),
          shell(roof-.045,.68,(top_front-top_back)/2,(top_back+top_front)/2,.096)],glass)
    box(0,(top_back+top_front)*.5,roof-.024,1.398,top_front-top_back+.044,.081,paint,.032)
    for s in (-1,1):
        for y,y2 in [(rear+.125,top_back+.098),(front-.125,top_front-.098),(-.306,-.333)]:
            rod((s*.828,y,deck),(s*.68,y2,roof-.03),.037,paint if y>0 else seal)
        for y,y2 in [(rear,top_back),(front,top_front)]:
            rod((s*.7,y,deck),(s*.586,y2,roof-.024),.033,paint)
        rod((s*.832,rear+.105,deck),(s*.832,front-.12,deck),.018,chrome)
        rod((s*.85,.833,deck+.019),(s*.954,.766,deck+.11),.025,seal)
        box(s*.961,.755,deck+.131,.206,.112,.103,paint,.034)
        box(s*.961,.696,deck+.131,.16,.017,.067,rim)
        # Doors, flared wheel arch surrounds, sills.
        box(s*.908,0,.31,.046,1.993,.093,seal)
        for j in ([-.52,.93] if coupe else [-.887,-.133,.935]):
            rod((s*.914,j,.315),(s*.914,j,deck-.094),.008,black,4)
        for j in ([-.365] if coupe else [-.716,.041]):
            box(s*.917,j,deck-.185,.036,.187,.036,chrome)
        for axle in [-1.32,1.32]:
            for i in range(14):
                a,b=pi*i/14,pi*(i+1)/14
                rod((s*.918,axle+.39*cos(a),.342+.39*sin(a)),(s*.918,axle+.39*cos(b),.342+.39*sin(b)),.026,black if wagon else paint)
        # Paired headlamps and side markers.
        box(s*.616,2.114,deck-.217,.44,.058,.148,seal,.02)
        box(s*.62,2.149,deck-.212,.357,.018,.079,white)
        box(s*.81,2.149,deck-.212,.038,.021,.085,amber)
        box(s*.616,-2.12,deck-.216,.493,.055,.163,seal)
        box(s*.615,-2.155,deck-.204,.426,.031,.099,red)
        box(s*.472,-2.175,deck-.225,.108,.011,.032,white)
        box(s*.812,-2.138,.36,.136,.038,.042,red)
        box(s*.551,1.509,deck+.012,.025,.806,.019,paint)
        rod((s*.625,-2.03,.216),(s*.625,-2.167,.216),.062,rim,12)
        rod((s*.625,-2.168,.216),(s*.625,-2.17,.216),.045,seal,12)
        if wagon:rod((s*.539,-1.39,roof+.046),(s*.539,.41,roof+.046),.034,black)
    box(0,2.131,.547,.831,.066,.202,seal)
    for i in range(3):box(0,2.169,.48+i*.063,.746,.018,.014,rim)
    box(0,2.178,.577,.116,.021,.069,chrome)
    box(0,2.103,.302,1.655,.083,.102,black,.02)
    box(0,-2.122,.333,1.647,.073,.107,black,.024)
    box(0,-2.146,.566,.472,.022,.144,chrome)
    for i in range(7):box((i-3)*.047,-2.161,.566,.023,.018,.068 if i%3 else .044,black,.004)
    box(0,-2.125,deck-.162,.128,.052,.033,chrome)
    if coupe or wagon:
        z=roof if wagon else deck+.102
        y=top_back if wagon else -1.937
        box(0,y,z,1.588,.195,.047,black,.014)
        if coupe:
            for s in [-1,1]:box(s*.554,y,z-.055,.047,.105,.108,seal)
    models.append(finish(style))
exec((source.parent/"fleet_studio.py").read_text(encoding="utf-8-sig"))
bpy.ops.export_scene.gltf(filepath=str(folder/'AvalonMotors.glb'),export_format='GLB',export_yup=True)
for i,obj in enumerate(models):
    obj.location=((i%6-2.5)*4.7,(i//6-4)*14,0)
    _,track,radius,axles,*_=specs[obj.name]
    if wheel_keys[obj.name]=='Spokes':
        pedals=crank.copy()
        scene.collection.objects.link(pedals)
        pedals.location=(obj.location.x,obj.location.y,.32)
    for s in ([-1,1] if track else [1]):
        for end in axles:
            w=wheels_by_type[wheel_keys[obj.name]].copy()
            scene.collection.objects.link(w)
            w.location=(obj.location.x+s*track,obj.location.y+end,radius)
            w.scale=(radius/.344,)*3
            if s<0:w.rotation_euler.z=pi
for part in [crank,*wheels_by_type.values()]:
    part.hide_set(True)
    part.hide_render=True
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        space=area.spaces.active
        space.shading.color_type='MATERIAL'
        space.overlay.show_overlays=False
        space.region_3d.view_distance=39.
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(source/'AvalonMotors.blend'),compress=True)
