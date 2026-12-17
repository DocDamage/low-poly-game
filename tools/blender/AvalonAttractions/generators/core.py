"""Shared metre-scale modelling primitives; no edits outside our tagged collections."""
import bpy, bmesh, math
from mathutils import Vector
from contextlib import contextmanager
from collections import Counter
OWNER = "avalon_attractions_v1"
COL = None
MATS = {}
PARENT = None
PALETTE = {
 "rock":("534a50",.0),"rock2":("78636a",0),"basalt":("292c38",0),
 "concrete":("a7a59c",0),"steel":("697d89",.65),"dark":("202a34",.25),
 "white":("e8e6dd",0),"gold":("ca9947",.6),"wood":("a36843",0),
 "red":("a63148",0),"blue":("245e83",0),"teal":("287d75",0),
 "glass":("77bacc",.3),"water":("167a9d",.3),"green":("598a44",0),
 "light":("ffdb9b",0),"cyan":("49c8ef",0),"lunar":("969395",0),
 "black":("151a23",0),"orange":("ed8c37",0),"fabric":("42536e",0)}
def linear(v):
    return v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4
def mat(key):
    if key in MATS: return MATS[key]
    h,metal=PALETTE[key]
    rgb=tuple(linear(int(h[i:i+2],16)/255) for i in (0,2,4))
    m=bpy.data.materials.new("AVA_"+key); m.use_nodes=True
    p=m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value=(*rgb,1)
    p.inputs["Metallic"].default_value=metal
    p.inputs["Roughness"].default_value=.83
    if key in ("light","cyan"):
        p.inputs["Emission Color"].default_value=(*rgb,1)
        p.inputs["Emission Strength"].default_value=3.5
    if key=="glass":
        p.inputs["Alpha"].default_value=.20
        p.inputs["Roughness"].default_value=.22
        m.surface_render_method="DITHERED"
    from textures import apply
    apply(m,key,h)
    m.diffuse_color=(*rgb,1); MATS[key]=m
    return m
def clean():
    for c in list(bpy.data.collections):
        if c.get("owner")==OWNER:
            for o in list(c.objects):
                if o.get("owner")==OWNER and len(o.users_collection)==1:
                    bpy.data.objects.remove(o,do_unlink=True)
                else:
                    if len(o.users_collection)==1: bpy.context.scene.collection.objects.link(o)
                    c.objects.unlink(o)
            bpy.data.collections.remove(c)
def chunk(name):
    global COL
    COL=bpy.data.collections.new("AVA_"+name); COL["owner"]=OWNER
    bpy.context.scene.collection.children.link(COL)
    return COL
def attach(o,n,detail=0):
    o.name=n; o["owner"]=OWNER; o["detail"]=detail
    for c in list(o.users_collection): c.objects.unlink(o)
    COL.objects.link(o)
    if PARENT:
        from mathutils import Matrix
        o.parent=PARENT
        o.matrix_parent_inverse=Matrix.Identity(4)
    return o
def meshfinish(o,n,m,detail):
    attach(o,n,detail)
    o.data.materials.append(mat(m))
    if not o.data.uv_layers: o.data.uv_layers.new(name="UVMap")
    if o.data.uv_layers and max(o.dimensions)>3:
        for uv in o.data.uv_layers.active.data: uv.uv *= max(1,max(o.dimensions)/3)
    a=o.data.color_attributes.new(name="Wardrobe",type="FLOAT_COLOR",domain="CORNER")
    rgba=mat(m).diffuse_color
    for value in a.data: value.color=rgba
    for p in o.data.polygons: p.use_smooth=False
    return o
TEMPLATES={}
def primitive(kind,loc,scale,vertices=12):
    key=(kind,vertices)
    if key not in TEMPLATES:
        if kind=="cube": bpy.ops.mesh.primitive_cube_add(size=1)
        elif kind=="cylinder": bpy.ops.mesh.primitive_cylinder_add(vertices=vertices,radius=1,depth=1)
        else: bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1)
        o=bpy.context.object; TEMPLATES[key]=o.data.copy()
        bpy.data.objects.remove(o,do_unlink=True)
    from mathutils import Matrix
    data=TEMPLATES[key].copy(); data.transform(Matrix.Diagonal((*scale,1)))
    o=bpy.data.objects.new(kind,data); COL.objects.link(o); o.location=loc
    return o
def box(n,loc,size,m="concrete",solid=False,detail=0,rot=0):
    o=primitive("cube",loc,size); o.rotation_euler.z=rot
    meshfinish(o,n,m,detail)
    if solid: collider(n,loc,size,rot)
    return o
def next_unique(n):
    i=0
    while f"{n}_C{i:04d}-colonly" in bpy.data.objects: i+=1
    return f"{n}_C{i:04d}"
def collider(n,loc,size,rot=0):
    o=box(n+"_proxy",loc,size,"dark",False,rot=rot); o.name=next_unique(n)+"-colonly"
    o["collision"]=True
    o.display_type="WIRE"; o.hide_render=True
    return o
def cylinder(n,loc,r,depth,m="steel",vertices=12,axis="Z",detail=0):
    o=primitive("cylinder",loc,(r,r,depth),vertices)
    if axis=="X": o.rotation_euler.y=math.pi/2
    if axis=="Y": o.rotation_euler.x=math.pi/2
    return meshfinish(o,n,m,detail)
def sphere(n,loc,size,m="rock",detail=0):
    return meshfinish(primitive("ico",loc,size),n,m,detail)
def beam(n,a,b,w,m="steel",detail=0):
    a,b=Vector(a),Vector(b); v=b-a
    o=box(n,(a+b)/2,(w,w,v.length),m,detail=detail)
    o.rotation_mode="QUATERNION"; o.rotation_quaternion=v.to_track_quat("Z","Y")
    return o
def custom(n,verts,faces,m="rock",solid=False):
    me=bpy.data.meshes.new(n); me.from_pydata(verts,[],faces); me.update()
    bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    bm.to_mesh(me); bm.free()
    uv=me.uv_layers.new(name="UVMap")
    for p in me.polygons:
        axis=max(range(3),key=lambda i:abs(p.normal[i]))
        a,b=[i for i in range(3) if i!=axis]
        for i in p.loop_indices:
            v=me.vertices[me.loops[i].vertex_index].co
            uv.data[i].uv=(v[a]*.25,v[b]*.25)
    o=bpy.data.objects.new(n,me); COL.objects.link(o)
    meshfinish(o,n,m,0)
    if solid:
        c=o.copy(); c.data=me.copy(); COL.objects.link(c)
        c.name=next_unique(n)+"-colonly"; c["collision"]=True; c.display_type="WIRE"; c.hide_render=True
    return o
@contextmanager
def pivot(n,loc):
    global PARENT
    old=PARENT; o=bpy.data.objects.new(n,None); COL.objects.link(o)
    attach(o,n); o.location=loc; o.empty_display_size=.6; PARENT=o
    try: yield o
    finally: PARENT=old
def marker(n,loc):
    o=bpy.data.objects.new("MARK_"+n,None); COL.objects.link(o)
    attach(o,"MARK_"+n); o.location=loc; return o
def sign(n,txt,loc,size=.6,rot=(math.pi/2,0,0)):
    cu=bpy.data.curves.new(n,"FONT"); cu.body=txt; cu.align_x="CENTER"; cu.size=size
    cu.extrude=.008
    o=bpy.data.objects.new(n,cu); COL.objects.link(o); o.location=loc; o.rotation_euler=rot
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active=o
    bpy.ops.object.convert(target="MESH")
    return meshfinish(bpy.context.object,n,"light",1)
