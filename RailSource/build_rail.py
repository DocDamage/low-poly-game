"""Run in Blender 5.3 with -b --factory-startup -P RailSource/build_rail.py.
All dimensions in metres. X is east, Y is north. The running surface is at 0.32 m.
"""
import bpy, math, pathlib
from math import sin, cos, pi, atan2, hypot
base = pathlib.Path(__file__).resolve().parent
dest = base.parent / "scenes" / "rail"
dest.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system='METRIC'
bpy.context.preferences.filepaths.save_version=0
navy='193449'; steel='8094a0'; rail='bccbd0'; white='f7edd6'; amber='ffba35'
red='ce4336'; teal='168489'; blue='254968'; glass='244957'; black='17202b'
slate='566876'; wood='9a6042'; beige='d3b799'; stone='aca79e'; brown='684239'
materials={}
parts={}
def mat(color):
    if color not in materials:
        m=bpy.data.materials.new(color)
        m.diffuse_color=tuple((int(color[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1,)
        m.roughness=.52
        m.use_nodes=True
        shader=m.node_tree.nodes.get("Principled BSDF")
        shader.inputs["Base Color"].default_value=m.diffuse_color
        shader.inputs["Roughness"].default_value=.54
        materials[color]=m
    return materials[color]
def start():
    global verts,faces,cols
    verts=[];faces=[];cols=[]
def poly(points,indices,color):
    off=len(verts);verts.extend(points)
    for tri in indices:
        faces.append(tuple(i+off for i in tri));cols.append(color)
def box(x,y,z,w,d,h,c,a=0):
    points=[(x+i*w*cos(a)/2-j*d*sin(a)/2,y+i*w*sin(a)/2+j*d*cos(a)/2,z+k*h/2)
        for k in (-1,1) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
    poly(points,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],c)
def beam(a,b,z,w,h,c):
    x,y=a;u,v=b
    box((x+u)/2,(y+v)/2,z,hypot(u-x,v-y),w,h,c,atan2(v-y,u-x))
def cyl(x,y,z,r,h,c,axis=2,n=12):
    points=[]
    for k in [-1,1]:
        for i in range(n):
            a=i*2*pi/n
            p=[r*cos(a),r*sin(a),h*k/2]
            p=p[-axis:]+p[:-axis] if axis else p
            if axis==0:p=[h*k/2,r*cos(a),r*sin(a)]
            elif axis==1:p=[r*sin(a),h*k/2,r*cos(a)]
            else:p=[r*cos(a),r*sin(a),h*k/2]
            points.append((x+p[0],y+p[1],z+p[2]))
    poly(points,[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],c)
def save(name,x,y):
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(verts,[],faces)
    colors=list(dict.fromkeys(cols))
    for c in colors:mesh.materials.append(mat(c))
    for f,c in zip(mesh.polygons,cols):f.material_index=colors.index(c)
    obj=bpy.data.objects.new(name,mesh)
    scene.collection.objects.link(obj)
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True);bpy.context.view_layer.objects.active=obj
    bpy.ops.export_scene.gltf(filepath=str(dest/(name+".glb")),export_format='GLB',use_selection=True,export_yup=True,export_cameras=False,export_lights=False)
    obj.location=(x,y,0)
    parts[name]=obj
    print(name,len(faces))
start()
box(0,0,.045,8,3.6,.12,slate)
for i in range(12):
    x=(i+.5)*8/12-4
    box(x,0,.145,.27,2.65,.12,brown if i%4 else wood)
    for s in [-1,1]:box(x,s*.78,.209,.21,.36,.05,black)
for s in [-1,1]:
    box(0,s*.78,.251,8,.09,.12,steel)
    box(0,s*.78,.31,8,.14,.04,rail)
save("Track",0,0)
start()
for s in [-1,1]:
    for i in range(16):
        def pt(i):return (i-8,5*(i/16)**2*(3-2*i/16)+s*.78)
        beam(pt(i),pt(i+1),.26,.135,.148,rail)
        if s==1:box(i-7.5,pt(i)[1]-.78,.14,.28,2.75,.12,brown,.4*sin(i*pi/16))
box(-6,1.9,.3,.9,.5,.48,navy)
box(-6,1.9,.58,.86,.44,.09,amber)
save("Turnout",-19,-7)
start()
for s in [-1,1]:
    box(0,s*.78,.75,.32,.28,1.26,red)
    cyl(.26,s*.78,1.2,.21,.45,black,0)
box(0,0,1.17,.29,2.5,.3,white)
for i in [-1,1]:box(.16,i*.49,1.17,.06,.36,.31,red)
save("Buffer",-4,0)
start()
for s in [-1,1]:
    box(0,s*2.65,3.7,.16,.17,7.4,steel)
    box(0,s*2.65,.37,.53,.53,.74,stone)
box(0,0,7.27,.21,5.55,.19,steel)
for i in range(5):cyl(0,0,7-i*.08,.18,.05,navy)
box(0,0,6.32,.08,.08,.71,black)
box(0,0,6,16,.042,.044,brown)
save("Gantry",10,0)
start()
box(0,0,.32,.84,.84,.64,stone)
cyl(0,0,2,.1,3.4,steel)
box(0,0,3.94,.66,.53,1.68,black)
for i in range(3):
    cyl(0,-.29,3.43+.5*i,.175,.11,slate,1)
    box(0,-.42,3.66+.5*i,.48,.43,.052,black)
save("Signal",6,-2.6)
start()
box(0,0,.48,1,.74,.96,navy)
box(0,0,1.2,.42,.4,1.1,amber)
box(0,0,2.51,.13,.13,2.64,white)
for s in [-1,1]:
    box(0,0,3.53,1.3,.14,.16,red)
    cyl(.36*s,0,2.62,.32,.25,black,1)
    cyl(.36*s,-.16,2.62,.22,.1,red,1)
box(0,0,3.82,1.6,.2,.24,white)
save("CrossingPost",17,-4)
start()
for i in range(12):box(i*.53+.265,0,0,.53,.14,.21,red if i%2 else white)
for i in [1,6,11]:box(i*.53,0,.15,.16,.16,.15,amber)
save("GateArm",19,-4)
start()
box(0,5.8,.62,48,6.8,1.24,stone)
box(0,5.8,1.26,48.2,6.95,.14,white)
box(0,2.77,1.35,48,.48,.045,amber)
for i in range(-23,24):
    box(i,2.8,1.38,.06,.37,.02,brown)
    box(i,8.95,1.77,.07,.07,.86,navy)
box(0,8.95,2.21,47,.08,.09,navy)
for x in range(-20,21,5):
    box(x,6.4,3.54,.23,.27,4.54,teal)
    box(x,6,5.63,.2,6.8,.29,navy)
    box(x,3.25,5.33,2.55,.25,.11,white)
    if x%10:
        for i in range(4):box(x,5.13+i*.14,1.87,2.85,.12,.11,wood)
        for i in range(3):box(x,5.73,2.06+i*.16,2.85,.08,.12,wood)
        for s in [-1,1]:box(x+s,5.4,1.62,.14,.42,.57,navy)
    else:
        box(x,4.46,4.69,3.5,.27,1.0,navy)
        box(x,4.46,4.21,3.52,.3,.1,amber)
box(0,6,5.95,44,7.22,.29,teal)
for i in range(-21,22):box(i,6,6.14,.072,7.22,.12,white)
for s in [-1,1]:
    box(s*22,6.2,2.39,1.25,.89,2.13,teal)
    box(s*22,5.72,2.74,.96,.13,.72,navy)
    box(s*22,5.61,2.17,.65,.26,.15,amber)
    for i in range(9):box(s*(24+i*.44),5.5,.073*(9-i),.45,4,.146*(9-i),stone)
save("Platform",0,0)
start()
box(0,0,2.86,17,6,5.72,beige)
box(0,0,5.88,18.4,7.33,.47,navy)
box(0,0,6.17,17.7,6.6,.2,teal)
for i in range(-4,5):
    box(i*1.8,-3.04,2.34,1.62,.12,4.19,glass)
    box(i*1.8,-3.15,3.27,1.7,.17,.15,white)
    box(i*1.8,-3.15,.34,1.7,.17,.41,navy)
box(0,-3.18,2.95,4.28,1.3,.28,teal)
box(0,-3.16,4.98,12,.24,1,navy)
cyl(0,-3.29,6.94,1.51,.38,navy,1,24)
cyl(0,-3.51,6.94,1.34,.11,white,1,24)
for i in range(12):
    a=i*pi/6
    box(1.14*sin(a),-3.58,6.94+1.14*cos(a),.12,.08,.13,navy)
box(0,-3.66,7.39,.075,.04,.99,red)
box(.38,-3.65,6.94,.84,.04,.08,navy)
save("TicketHall",0,13)
start()
for y in [-2.4,2.4]:
    box(0,y,3.35,18,.26,6.7,slate)
    for i in range(-8,9,4):
        box(i,y,3.39,.28,.65,6.78,amber)
        box(i+1.5,y,4.74,2.69,.3,1.12,glass)
box(0,0,6.85,19,6,.32,blue)
for i in range(-9,10):box(i,0,7.06,.12,6,.1,steel)
for x in [-8.9,8.9]:
    box(x,0,6,1.09,5.2,.63,amber)
    for y in [-2,2]:box(x,y,2.92,.24,.26,5.82,amber)
save("Depot",0,-14)
start()
box(0,0,6.2,16,7,.34,navy)
for s in [-1,1]:
    box(0,s*3.36,3,16,.52,6,slate)
    for x in range(-7,8,3):box(x,s*3.05,3,.32,.22,6,stone)
    box(0,s*2.8,4.8,16,.13,.13,amber)
save("Tunnel",38,0)

def chassis():
    box(0,0,.81,11.7,2.68,.29,navy)
    box(0,0,.76,12.24,.22,.21,black)
    for s in [-1,1]:
        box(s*3.96,0,.54,2.85,2.05,.39,black)
        for x in [-.9,.9]:
            for y in [-.78,.78]:
                cyl(s*3.96+x,y,.41,.41,.23,black,1,16)
                cyl(s*3.96+x,y*1.23,.41,.28,.29,steel,1,16)
        for i in [-1,1]:
            box(s*3.96,i*1.17,.51,2.8,.11,.14,slate)
            box(s*3.96,i*1.21,.61,.7,.11,.33,navy)
for i,name in enumerate(["Motor","Coach","Diesel","Wagon"]):
    start();chassis()
    color=red if i==2 else teal
    if i==3:
        for s in [-1,1]:
            box(0,s*1.31,1.43,11.8,.16,1.08,brown)
            box(s*5.83,0,1.43,.18,2.69,1.08,brown)
            for k in range(-5,6):box(k,s*1.41,1.45,.06,.06,1.13,wood)
    else:
        box(0,0,1.53,11.78,2.93,1.19,color)
        box(0,0,2.66,11.72,2.79,1.3,glass)
        box(0,0,3.49,11.76,2.9,.38,white)
        box(0,0,3.77,11.35,2.59,.23,slate)
        box(-.59,0,3.97,4.33,1.6,.31,steel)
        for j in range(11):box(-2.5+j*.38,0,4.14,.13,1.46,.06,slate)
        for s in [-1,1]:
            box(0,s*1.48,1.89,11.74,.062,.19,amber)
            for j in range(-5,6):box(j,s*1.41,2.67,.1,.12,1.31,white)
            if i==2:
                box(-1,s*1.47,2.48,7.45,.16,1.69,red)
                for j in range(15):box(-3+j*.28,s*1.59,2.58,.13,.15,1,navy)
            else:
                for k in [-3.43,3.43]:
                    box(k,s*1.5,2.09,1.51,.12,2.22,white)
                    box(k,s*1.57,2.58,1.31,.05,.9,glass)
                    box(k,s*1.61,2.09,.065,.036,2.22,steel)
                    box(k,s*1.58,1.01,1.55,.19,.09,amber)
            box(s*5.92,0,1.43,.15,2.89,.88,navy)
            for y in [-.98,.98]:
                cyl(s*6.028,y,1.56,.18,.12,white if s==1 else red,0)
                box(s*5.83,y*1.29,2.66,.22,.23,1.26,color)
            box(s*5.94,0,2.69,.13,.1,1.34,navy)
            box(s*5.96,0,3.44,.15,1.65,.27,black)
    save(name,-20+13*i,-26)
start()
for s in [-1,1]:
    box(0,s*1.5,1.72,5,.18,3.45,blue)
    box(0,s*1.4,2.24,5,.12,1.05,glass)
    for j in range(6):box(j*.85-2,s*1.28,2.2,.08,.14,1.33,white)
box(0,0,.12,5,3,.24,slate)
box(0,0,3.34,5,3,.23,white)
box(1.84,0,.78,1.15,2.88,1.34,navy)
for i in [-1,0,1]:
    box(1.32,i*.87,1.42,.24,.72,.38,black)
    box(1.18,i*.87,1.45,.06,.63,.25,teal)
    for j in range(3):cyl(1.08,i*.87-.17+j*.18,1.32,.068,.11,[red,amber,white][j])
save("Cab",-26,14)
# Arrange a working example in the source file without re-exporting the linked instances.
for i in range(-3,4):
    if i:
        o=parts["Track"].copy();scene.collection.objects.link(o);o.location.x=8*i
    o=parts["Track"].copy();scene.collection.objects.link(o);o.location=(8*i,-7,0)
for i,k in enumerate(["Coach","Motor"]):
    o=parts[k].copy();scene.collection.objects.link(o);o.location=(i*12.3-6,0,.33)
bpy.ops.object.select_all(action='DESELECT')
bpy.ops.wm.save_as_mainfile(filepath=str(base/"Pier_Railway.blend"))


