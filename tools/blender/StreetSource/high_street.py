"""Run in Blender background mode. Metres, frontage faces -Y."""
import bpy as B, math, pathlib
root=pathlib.Path(__file__).parent
B.ops.wm.read_factory_settings(use_empty=True)
def paint(name,hexcode):
    m=B.data.materials.new(name)
    m.diffuse_color=tuple((n/255)**2.2 for n in bytes.fromhex(hexcode))+(1,)
    m.roughness=.7
    return m
oak=paint("Chestnut","994E36")
gold=paint("Honey brass","EBA952")
cream=paint("Linen","FFEAC2")
ink=paint("Slate","192F38")
red=paint("Vermilion","C74336")
leaf=paint("Basil","42855E")
lime=paint("Mint","92B552")
def piece(x,y,z,w,h,d,m,r=.012,shape="box",tilt=0):
    if shape=="disc": B.ops.mesh.primitive_cylinder_add(vertices=16,radius=.5,depth=1)
    elif shape=="bud": B.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=.5)
    else: B.ops.mesh.primitive_cube_add(size=1)
    o=B.context.object
    o.dimensions=w,d,h
    B.ops.object.transform_apply(location=False,rotation=False,scale=True)
    o.location=x,-z,y
    o.rotation_euler.x=tilt
    o.data.materials.append(m)
    if r and shape!="bud":
        mod=o.modifiers.new("Soft edges","BEVEL")
        mod.width=r
        mod.segments=2
        B.ops.object.modifier_apply(modifier=mod.name)
    parts.append(o)
parts=[]
def finish(name):
    B.ops.object.select_all(action="DESELECT")
    for o in parts:o.select_set(True)
    B.context.view_layer.objects.active=parts[0]
    B.ops.object.join()
    B.ops.object.origin_set(type="ORIGIN_CURSOR")
    B.context.object.name=name
    parts.clear()
for name,color in [("Bistro",paint("Oxblood","702D31")),("Shop",paint("Bottle green","10544F")),("House",ink)]:
    piece(0,0,0,6,1.24,.24,oak,.065)
    piece(0,0,.10,5.93,1.15,.12,gold,.05)
    piece(0,0,.15,5.84,1.07,.10,color,.045)
    for s in (-1,1):
        piece(0,s*.598,.07,6.08,.062,.32,cream)
        for t in (-1,1):
            piece(s*2.79,t*.39,.21,.085,.085,.035,gold,.005,"disc",math.pi/2)
        piece(s*1.94,-.275,.205,1.26,.016,.012,gold,.003)
        piece(s*2.63,-.275,.21,.06,.06,.024,gold,0,"bud")
        for y in (-.35,.35):piece(s*2.35,y,-.42,.13,.13,.72,ink)
    finish(name)
piece(0,.84,0,1.38,1.34,.09,ink,.03)
for s in (-1,1):
    piece(s*.69,.79,0,.09,1.58,.135,oak)
    piece(s*.63,.84,.046,.015,1.24,.012,gold,.002)
    piece(0,.84+s*.67,0,1.48,.09,.155,oak)
    piece(s*.63,.76,-.21,.07,1.56,.08,oak,.01,"box",-.25)
    piece(s*.69,1.49,.08,.046,.046,.02,gold,0,"disc",math.pi/2)
piece(0,.99,.05,1.1,.015,.01,gold,.002)
piece(0,.19,.09,1.49,.05,.17,oak)
finish("Pavement")
for i in range(12):
    x=(i-5.5)*.54
    m=red if i%2 else cream
    piece(x,0,.79,.54,.07,1.92,m,.01,"box",-.19)
    piece(x,-.27,1.73,.54,.2,.07,m)
    piece(x,-.36,1.73,.54,.22,.07,m,.01,"disc",math.pi/2)
for s in (-1,1):piece(3.12*s,-.36,.78,.05,.05,1.98,ink,.01,"box",.18)
finish("Canopy")
for i in range(4):piece(0,.089+i*.115,0,.72,.108,1.6,oak)
for s in (-1,1):
    piece(0,.51,s*.78,.8,.08,.09,gold)
    piece(s*.36,.51,0,.08,.08,1.54,gold)
for i in range(11):
    x=.135*(-1)**i
    z=.127*(i-5)
    y=.61+.05*math.sin(i)
    piece(x,y,z,.52,.47,.54,[leaf,lime][i%2],0,"bud",i)
    piece(x,y+.23,z,.16,.14,.16,[cream,red,gold][i%3],0,"bud")
finish("Planter")
for i in range(5):piece((i-2)*.12,.48,0,.115,.075,.57,oak)
for s in (-1,1):
    for t in (-1,1):piece(.24*s,.23,.223*t,.05,.46,.05,ink)
    piece(.24*s,.74,.24,.045,.54,.045,ink)
    piece(0,.86+.08*s,.24,.58,.13,.06,oak)
finish("Chair")
for y,w,h,m in [(.05,.58,.08,ink),(.48,.115,.9,ink),(.85,.23,.085,gold),(.925,1.07,.08,cream)]:
    piece(0,y,0,w,h,w,m,.012,"disc")
piece(0,1.03,0,.115,.14,.115,gold,.01,"disc")
for i in range(3):piece(.05*(i-1),1.145,0,.105,.1,.1,red,0,"bud")
finish("CafeTable")
piece(0,0,0,1.8,.18,2,paint("Limestone","C3BAA9"))
piece(0,0,.96,1.8,.225,.16,cream)
for x in [-.82,.82]:piece(x,.095,0,.012,.01,1.85,ink,.002)
finish("Footpath")
for s in [-1,1]:
    piece(s*.12,.195,0,.026,.14,.11,oak,.01,"disc")
piece(0,.0,0,.3,.34,.19,gold)
piece(0,.0,.098,.15,.155,.012,cream,.004,"disc",math.pi/2)
finish("Bag")
# Joinery modules and street equipment
piece(0,0,0,1,1,1,cream,.018)
finish("Panel")
piece(0,0,0,1,1,1,cream,0,"bud")
finish("Facet")
piece(0,0,0,1,1,1,cream,.02,"disc",math.pi/2)
finish("Lens")
piece(0,0,0,.28,.27,.68,cream,0,"bud")
piece(0,.14,-.27,.23,.23,.23,cream,0,"bud")
piece(0,.12,-.42,.1,.069,.17,gold,0,"bud")
for s in [-1,1]:piece(s*.098,.16,-.31,.04,.04,.04,ink,0,"bud")
piece(0,.035,.34,.32,.06,.23,ink,0,"bud")
finish("Gull")
for i in range(5):piece(.42+i*.069,.05-i*.016,i*.063,.79,.08,.164,cream if i<3 else ink,0,"bud",i*.12)
finish("Wing")
piece(0,1.6,0,.14,3.2,.14,ink,.01,"disc")
piece(0,.17,0,.35,.34,.35,ink,.02,"disc")
piece(0,.36,0,.29,.06,.29,gold,.01,"disc")
piece(0,3.48,0,.71,1.66,.36,ink,.09)
for y in [3.97,3.48,2.99]:
    for s in [-1,1]:
        piece(0,y,s*.18,.41,.41,.035,oak,.005,"disc",math.pi/2)
        piece(0,y+.214,s*.25,.43,.045,.25,ink)
finish("Signal")
piece(0,0,0,.69,.73,.69,oak)
for side in [-1,1]:
    for y in [-.29,0,.29]:
        piece(0,y,.35*side,.73,.045,.035,gold)
        piece(.35*side,y,0,.035,.045,.73,gold)
piece(0,0,.37,.27,.18,.018,cream)
finish("Parcel")
piece(0,0,0,.19,.038,.098,gold,0,"bud")
piece(-.045,.007,0,.17,.014,.016,oak,.002)
finish("Leaf")
piece(.56,1.12,0,1.12,2.24,.082,oak)
for y,h in [(.45,.59),(1.52,1.06)]:
    piece(.56,y,.052,.93,h,.046,gold)
    piece(.56,y,.077,.88,h-.05,.027,ink if y<1 else paint("Window blue","538597"))
piece(.56,1.51,.1,.037,1.05,.035,oak)
piece(.56,1.63,.1,.89,.038,.035,oak)
piece(.967,.962,.145,.05,.34,.07,gold)
finish("Door")
piece(0,1.12,-.08,1.3,2.36,.17,ink)
for s in [-1,1]:
    piece(.616*s,1.16,.02,.092,2.32,.23,oak)
    for i in range(3):piece(.62*s,1.29+.31*i,.064,.055,.106,.14,gold)
piece(0,2.32,0,1.44,.12,.34,oak)
piece(0,.047,.1,1.45,.094,.54,cream)
finish("Portal")
for x in [-1.2,1.2]:piece(x,.062,0,.09,.123,3.5,cream)
for i in range(7):piece(0,.042,(i-3)*.5,2.36,.084,.484,paint("Cobbles"+str(i),"AAA49F" if i%2 else "B6B1A8"))
finish("Driveway")
# Unit-space lot modules preserve the footprints of older world files.
def module(name):
    finish(name)
    o=B.context.object
    B.ops.object.transform_apply(location=False,rotation=True,scale=True)
    for axis in range(3):
        values=[v.co[axis] for v in o.data.vertices]
        mid=(max(values)+min(values))*.5
        span=max(values)-min(values)
        for v in o.data.vertices:v.co[axis]=(v.co[axis]-mid)/span
for name,count,tint,edge in [("Sidewalk",8,"C4BEB2",cream),("Dock",16,"985130",oak),("Drive",5,"A29D96",ink),("Field",12,"879A4A",leaf),("Roof",8,"314551",ink)]:
    m=paint(name+" surface",tint)
    piece(0,.08,0,8,.16,2,edge)
    for i in range(count):piece((i-(count-1)/2)*8/count,.158,0,8/count-.016,.06,2,m,.012)
    if name=="Sidewalk":piece(0,.15,.96,8,.13,.13,cream)
    module("Lot"+name)
for axis in [0,1]:
    for i in range(18):
        p=(i-8.5)*.28
        piece(0 if axis else p,.47,p if axis else 0,.08 if axis else .234,.94,.234 if axis else .08,cream,.028)
    for y in [.27,.69]:piece(0,y,0,.11 if axis else 5,.12,5 if axis else .11,oak)
    module("LotFence"+str(axis))
piece(0,.1,0,.38,.24,.6,red,.04)
piece(0,.22,0,.38,.24,.6,red,.012,"disc",math.pi/2)
for s in [-1,1]:piece(0,.19,.296*s,.27,.04,.025,ink)
piece(.19,.27,0,.035,.26,.035,ink)
piece(.19,.37,.047,.043,.077,.114,gold)
module("LotLetterbox")
for i in range(18):
    x=(i-9)*.36
    piece(x,.31,0,.27,.66,.32,gold if i%2 else lime,0,"bud",.24*math.sin(i))
    piece(x,.19,.12,.23,.48,.28,leaf,0,"bud",-.5)
module("LotCrops")
for name,col in [("Plant",leaf),("Petals",red)]:
    for i in range(7):piece(.33*math.sin(i),.15*math.sin(i*2),.33*math.cos(i),.6,.72,.63,col if i%3 else (lime if name=="Plant" else cream),0,"bud")
    module("Lot"+name)
piece(0,0,0,1,.3,1,cream)
piece(0,.16,0,.86,.05,.86,paint("Pool water","38BDCF"))
module("LotPool")
piece(0,0,0,1,.4,1,oak)
piece(0,.02,.47,.32,.33,.08,ink)
for s in [-1,1]:piece(s*.34,.05,.47,.18,.18,.09,cream)
module("LotShed")
piece(0,0,0,1,1,1,ink)
for s in [-1,1]:
    piece(.5*s,0,0,.11,1.18,1.14,gold)
    for i in range(3):piece(.53*s,.3*(i-1),0,.1,.16,.65,cream)
module("LotDisplay")
for i,o in enumerate(B.context.scene.objects):o.location.x=i*8
B.ops.wm.save_as_mainfile(filepath=str(root/"HighStreet.blend"))
for o in B.context.scene.objects:o.location.x=0
B.ops.export_scene.gltf(filepath=str(root/"HighStreet.glb"),export_format="GLB",export_yup=True)