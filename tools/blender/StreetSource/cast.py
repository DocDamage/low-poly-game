"""Retopologize the reference sections and add cloth seams, eye detail and shoe trim."""
import bpy, bmesh, json, pathlib, math
root=pathlib.Path(__file__).parent
bpy.ops.wm.read_factory_settings(use_empty=True)
def detail(faces,x,z,y,w,h,d,col):
    # Low-poly domed studs, buttons and catchlights, local forward -Y
    pts=[(x+math.cos(t*math.pi/4)*w,y,z+math.sin(t*math.pi/4)*h) for t in range(8)]
    for i in range(8):
        faces.append([pts[i],pts[(i+1)%8],(x,y-d,z),col])
for number,(name,faces) in enumerate(json.loads((root/"cast.json").read_text()).items()):
    if name.startswith("Body"):
        for s in (-1,1):
            for i in range(5):
                detail(faces,s*(.068+i*.015),.105+i*.008,-.12+i*.007,.004,.002,.003,[.5,.96,0,0])
    if name.startswith("Head"):
        for s in (-1,1):
            detail(faces,s*.068+.006,.15,-.186,.003,.004,.002,[.94,.81,.64,1])
            detail(faces,s*.187,.115,-.021,.009,.009,.006,[.5,1,0,0])
    if name=="Boot":
        for i in range(4):detail(faces,(i-1.5)*.022,-.383,-.178,.004,.003,.009,[.5,.9,0,0])
    me=bpy.data.meshes.new(name)
    verts={}
    def index(p):return verts.setdefault((p[0],-p[1],p[2]),len(verts))
    tris=[[index(p) for p in f[:3]] for f in faces]
    me.from_pydata(list(verts),[],tris)
    colors=me.color_attributes.new(name="Palette",type="FLOAT_COLOR",domain="CORNER")
    me.color_attributes.active_color=colors
    colors.data.foreach_set("color",[c for f in faces for j in range(3) for c in f[3]])
    bm=bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bmesh.ops.join_triangles(bm,faces=list(bm.faces),cmp_vcols=True,angle_face_threshold=.025,angle_shape_threshold=.35)
    bm.to_mesh(me)
    bm.free()
    me.update()
    ob=bpy.data.objects.new(name,me)
    bpy.context.collection.objects.link(ob)
    ob.location=(number%9*.75,0,number//9*.85)
bpy.ops.wm.save_as_mainfile(filepath=str(root/"Residents.blend"))
for ob in bpy.context.scene.objects:ob.location=(0,0,0)
bpy.ops.export_scene.gltf(filepath=str(root/"Residents.glb"),export_format="GLB",export_yup=True,export_vertex_color='ACTIVE')