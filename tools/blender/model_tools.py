"""Original modular vehicles for New Avalon. Blender uses X right, Y forward, Z up."""
from pathlib import Path
import bpy,bmesh,math
from mathutils import Vector
from math import sin,cos,pi,tau
base=Path(__file__).resolve().parents[2]
folder=base/'data'/collection_name
folder.mkdir(exist_ok=True)
source=base/'tools'/'blender'/collection_name.capitalize()
source.mkdir(exist_ok=True)
(source/'.gdignore').touch()
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
mats={}
def material(label,color,metal=0.,rough=.4):
    m=bpy.data.materials.new(label)
    m.diffuse_color=(*[pow(int(color[i:i+2],16)/255,2.2) for i in (0,2,4)],1)
    m.metallic=metal
    m.roughness=rough
    m.use_nodes=True
    inputs=m.node_tree.nodes.get("Principled BSDF").inputs
    inputs["Base Color"].default_value=m.diffuse_color
    inputs["Roughness"].default_value=rough
    inputs["Metallic"].default_value=metal
    mats[label]=m
    return label
paint=material('Enamel','168793',.29,.24)
seal=material('Gasket','141b24',.1)
black=material('Cladding','292f38')
glass=material('Smoke','32556a',.48,.15)
tire=material('Rubber','191d25',0,.84)
rim=material('Alloy','c5cdd1',.58,.28)
chrome=material('Satin','f1e9d9',.33)
red=material('Stop','e22330')
white=material('Lamp','fff5c9')
amber=material('Signal','ff9228')
v,f,idx=[],[],[]
def put(points,faces,mat):
    start=len(v)
    v.extend(points)
    for face in faces:
        f.append(tuple(i+start for i in face))
        idx.append(mat)
def panel(points,mat):
    put(points,[tuple(range(len(points)))],mat)
def loft(rows,mat):
    n=len(rows[0])
    faces=[list(reversed(range(n))),list(range((len(rows)-1)*n,len(rows)*n))]
    for j in range(len(rows)-1):
        for i in range(n):
            a=j*n+i
            b=j*n+(i+1)%n
            faces.append((a,b,b+n,a+n))
    put([p for row in rows for p in row],faces,mat)
def box(x,y,z,w,d,h,mat,b=.01):
    b=min(w/3,d/3,h/3,b)
    rows=[]
    for dz,t in [(-h/2,b*.7),(-h/2+b,0),(h/2-b,0),(h/2,b*.7)]:
        a=w/2-t
        c=d/2-t
        r=b*.8
        rows.append([(x+u,y+k,z+dz) for u,k in [(-a+r,-c),(a-r,-c),(a,-c+r),(a,c-r),(a-r,c),(-a+r,c),(-a,c-r),(-a,-c+r)]])
    loft(rows,mat)
def rod(a,b,r,mat,n=6):
    t=(Vector(b)-Vector(a)).normalized()
    u=t.orthogonal().normalized()
    w=t.cross(u)
    loft([[Vector(p)+r*(u*cos(i*tau/n)+w*sin(i*tau/n)) for i in range(n)] for p in (a,b)],mat)
def finish(name):
    me=bpy.data.meshes.new(name)
    me.from_pydata(v,[],f)
    keys=list(dict.fromkeys(idx))
    for key in keys:me.materials.append(mats[key])
    for poly,key in zip(me.polygons,idx):poly.material_index=keys.index(key)
    bm=bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.to_mesh(me)
    bm.free()
    me.update()
    obj=bpy.data.objects.new(name,me)
    scene.collection.objects.link(obj)
    v.clear();f.clear();idx.clear()
    return obj
def shell(z,w,d,y,bevel):
    return [(a,b+y,z) for a,b in [(-w+bevel,-d),(w-bevel,-d),(w,-d+bevel),(w,d-bevel),(w-bevel,d),(-w+bevel,d),(-w,d-bevel),(-w,-d+bevel)]]
