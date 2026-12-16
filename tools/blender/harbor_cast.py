"""New Avalon cast. Run with Blender -b --factory-startup -P tools/blender/harbor_cast.py.
Local forward is positive Y. All coordinates are metres relative to the animation pivots.
No photographs or existing game meshes are embedded in the generated library.
"""
from pathlib import Path
from math import sin, cos, sqrt, pi, tau
import bpy, bmesh
from mathutils import Vector

base = Path(__file__).resolve().parents[2]
out = base / 'data' / 'cast'
out.mkdir(parents=True, exist_ok=True)
source = base / 'tools' / 'blender' / 'HarborCast'
source.mkdir(exist_ok=True)
(source / '.gdignore').touch()
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
# Codes are shared with wardrobe.gdshader.
skin,hair,coat,pants,trim,iris,knit,whiskers,blush = range(1,10)
palette=['','ebb093','664739','272735','334257','e3b665','739794','be5032','aaa39a','d88269']
ink='241d2b'
vertices,faces,colors=[],[],[]
pieces={}

def shade(code,value):
    return (code,value)

def surface(rows,col,closed=True,caps=True):
    n=len(rows[0])
    offset=len(vertices)
    for row in rows: vertices.extend(row)
    for k in range(len(rows)-1):
        for j in range(n if closed else n-1):
            i=offset+n*k
            a=i+j
            b=i+(j+1)%n
            faces.append((a,b,b+n,a+n))
            colors.append(col)
    if caps:
        faces.extend([tuple(offset+i for i in reversed(range(n))), tuple(offset+len(rows)*n-n+i for i in range(n))])
        colors.extend([col,col])

def lathe(spec,col,n=20):
    surface([[(rx*cos(t*tau/n),y+ry*sin(t*tau/n),z) for t in range(n)] for z,rx,ry,y in spec],col)

def oval(x,y,z,rx,ry,rz,c,tilt=0,n=10,m=6):
    rows=[]
    for j in range(m+1):
        phi=(j/m-.5)*3.03
        row=[]
        for i in range(n):
            a=rx*cos(phi)*cos(i*tau/n)
            b=rz*sin(phi)
            row.append((x+a*cos(tilt)-b*sin(tilt),y+ry*cos(phi)*sin(i*tau/n),z+b*cos(tilt)+a*sin(tilt)))
        rows.append(row)
    surface(rows,c)

def strand(path,col,n=7):
    rows=[]
    for i,(x,y,z,r) in enumerate(path):
        tangent=Vector(path[min(i+1,len(path)-1)][:3])-Vector(path[max(i-1,0)][:3])
        tangent.normalize()
        u=tangent.cross(Vector((0,1,0)))
        if u.length<.01:u=tangent.cross(Vector((1,0,0)))
        u.normalize()
        v=tangent.cross(u)
        rows.append([Vector((x,y,z))+r*(u*cos(tau*j/n)+v*sin(tau*j/n)) for j in range(n)])
    surface(rows,col)

def rgba(c):
    key,t=c if isinstance(c,tuple) else (c,1.)
    if isinstance(key,int):return (key/10,t,0.,0.)
    return (*[int(key[k:k+2],16)/255 for k in (0,2,4)],1.)

def finish(name):
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(vertices,[],faces)
    data=mesh.color_attributes.new(name="Wardrobe",type="FLOAT_COLOR",domain="CORNER")
    mesh.color_attributes.active_color=data
    data.data.foreach_set("color",[v for f,c in zip(faces,colors) for _ in f for v in rgba(c)])
    b=bmesh.new()
    b.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(b,faces=list(b.faces))
    b.to_mesh(mesh)
    b.free()
    mesh.update()
    obj=bpy.data.objects.new(name,mesh)
    scene.collection.objects.link(obj)
    pieces[name]=obj
    vertices.clear(); faces.clear(); colors.clear()

# Rounded cheeks, a narrow chin and broad upper skull.
lathe([(0,.063,.066,.035),(.026,.143,.131,.033),(.088,.219,.18,.023),
       (.15,.258,.212,.012),(.238,.266,.223,.003),(.337,.254,.215,0),
       (.433,.212,.182,0),(.483,.143,.124,0),(.506,.081,.076,0)],skin,24)
for side in (-1,1):
    oval(side*.256,0,.16,.048,.035,.066,skin)
    oval(side*.267,.029,.16,.022,.009,.036,blush)
    oval(side*.156,.182,.129,.041,.009,.018,blush,.12*side)
    x=.105*side
    oval(x,.206,.201,.047,.024,.071,ink,n=14,m=8)
    oval(x,.226,.19,.033,.008,.05,iris,n=12)
    oval(x,.234,.203,.022,.005,.04,ink)
    oval(x-.012,.241,.232,.013,.003,.014,'fffaf2')
    oval(x+.015,.236,.173,.006,.003,.006,'e6f6ff',n=6,m=4)
    strand([(side*.05,.213,.278,.006),(side*.093,.207,.295,.015),(side*.141,.186,.293,.012),(side*.17,.166,.28,.003)],shade(hair,.72))
oval(0,.219,.145,.032,.03,.024,skin)
strand([(-.041,.205,.092,.003),(-.017,.21,.085,.005),(.017,.21,.085,.005),(.041,.205,.094,.003)],'884637')
finish('Face')
for side in [-1,1]:
    path=[]
    for i in range(19):
        a=tau*i/18
        x=side*.107+.077*cos(a)
        path.append((x,.26-.024*abs(x)/.19,.2+.08*sin(a),.008))
    strand(path,ink,5)
    strand([(side*.183,.239,.225,.007),(side*.25,.12,.214,.007),(side*.272,.0,.201,.005)],ink,5)
strand([(-.033,.26,.22,.007),(0,.264,.231,.007),(.033,.26,.22,.007)],ink)
finish('Frames')

for style in range(10):
    if style==8:
        oval(0,-.118,.257,.26,.128,.214,shade(hair,.78),n=20,m=10)
        for side in [-1,1]:
            oval(side*.226,-.026,.256,.051,.102,.114,shade(hair,.9),-.17*side)
            oval(side*.251,.052,.249,.023,.051,.081,whiskers)
        # Ribbed fisherman's watch cap with a folded brim and tapered crown.
        lathe([(.318,.279,.24,0),(.38,.298,.26,0),(.468,.289,.247,-.01),(.564,.247,.202,-.04),(.625,.19,.154,-.098),(.666,.121,.102,-.115),(.68,.041,.065,-.12)],knit,32)
        lathe([(.312,.28,.245,0),(.323,.303,.264,0),(.406,.308,.27,0),(.419,.298,.258,0)],shade(knit,.94),36)
        for i in range(64):
            a=tau*i/64
            x,y=cos(a),sin(a)
            strand([(.301*x,.263*y,.324,.005),(.306*x,.268*y,.401,.006)],knit,5)
            if i%2==0:
                strand([(.296*x,.255*y,.418,.005),(.286*x,.244*y-.01,.466,.006),(.246*x,.20*y-.04,.56,.005),(.191*x,.154*y-.098,.62,.003)],shade(knit,.88),5)
        oval(.168,.219,.365,.039,.023,.037,'653c32')
        strand([(.146,.24,.353,.004),(.163,.247,.381,.005),(.18,.237,.353,.004)],'f5d09b')
    elif style==9:
        lathe([(.31,.28,.24,0),(.45,.29,.232,0),(.5,.252,.22,0)],'fff5de')
        for i in range(7):oval(.21*cos(tau*i/7),.16*sin(tau*i/7),.53,.13,.13,.13,'fff5de')
        oval(0,0,.57,.17,.17,.14,'fff5de')
    else:
        oval(0,-.072,.274,.278,.198,.255,shade(hair,.84),n=16,m=9)
        lathe([(.325,.276,.236,0),(.403,.268,.23,0),(.478,.222,.189,0),(.53,.124,.102,0)],hair,20)
        for side in (-1,1):
            oval(.243*side,.066,.304,.044,.069,.119,hair,.14*side)
        if style==5:
            lathe([(.322,.283,.245,0),(.401,.288,.25,0),(.493,.236,.206,0),(.555,.099,.085,0)],coat)
            oval(0,.222,.335,.237,.147,.019,shade(coat,.82),n=16)
            oval(0,0,.552,.032,.03,.02,trim)
        elif style==1:
            for i in range(14):
                a=tau*i/14
                oval(.22*cos(a),.182*sin(a),.396+.018*sin(i*7),.097,.086,.093,shade(hair,.94+.055*cos(i*9)))
            oval(0,0,.476,.211,.198,.097,hair)
        elif style==3:
            for i in range(8):
                x=(i-3.5)*.052
                oval(x,.178-.92*x*x,.387,.051,.054,.081,hair,.28)
        else:
            if style==6:
                oval(0,-.129,.207,.29,.17,.267,hair,n=18)
                for side in (-1,1):oval(.249*side,.043,.21,.07,.111,.215,hair,.12*side)
            if style in (2,4):
                oval(0,-.18,.485,.112,.108,.105,trim)
                oval(0,-.215,.563 if style==2 else .26,.144,.153,.141 if style==2 else .258,hair)
            for i in range(7):
                x=(i-3)*.065
                y=.237-1.45*x*x
                tilt=.59 if style in (0,7) else -.16*i+.45
                oval(x,y-.025,.409+.015*sin(i),.067,.055,.112 if style!=7 else .15,hair,tilt)
                strand([(x-.023,y+.03,.44,.004),(x+.005,y+.035,.409,.006),(x+.019,y+.031,.399,.002)],shade(hair,1.0))
            if style==7:oval(.066,.088,.504,.151,.108,.094,hair,.25)
    finish('Cut'+str(style))

for long in [False,True]:
    # Overlapping tapered locks around both cheeks, graded from roots to tips.
    if long:
        lathe([(-.141,.089,.072,.145),(-.078,.16,.099,.123),(.016,.212,.123,.097),(.067,.213,.114,.092)],shade(whiskers,.84),20)
    for i in range(-11,12):
        a=i*pi/23
        x,y=sin(a),cos(a)
        h=(.032+.159*y*y+.014*cos(9*i)) if long else (.017+.012*y)
        z=.079+.115*abs(x)**4
        curl=.012*sin(8.1*i)
        strand([(.249*x,.183*y,z,.025),(.235*x,.197*y,.039+.052*abs(x),.047),
                (.197*x+curl,.196*y,-h*.42,.042),(.148*x+curl,.19*y,-h,.014)],shade(whiskers,.82+.14*abs(sin(i*3.7))),9)
        if long and i%2==0:
            strand([(.23*x,.239*y,.045+.041*abs(x),.003),(.209*x+curl,.231*y,-h*.34,.005),(.158*x+curl,.208*y,-h*.83,.001)],shade(whiskers,.99))
    for s in (-1,1):
        strand([(0,.229,.113,.013),(.047*s,.24,.112,.023),(.086*s,.229,.094,.02),(.128*s,.201,.082,.002)],whiskers)
    strand([(-.034,.257,.076,.004),(0,.259,.071,.006),(.034,.257,.079,.004)],'502f2b')
    finish('Mariner' if long else 'Scruff')

lathe([(-.04,.193,.14,0),(.01,.201,.143,0),(.209,.2,.15,0),(.409,.233,.154,0),(.472,.207,.129,0),(.509,.09,.087,0)],coat,16)
lathe([(.483,.132,.105,0),(.519,.092,.087,0)],shade(coat,.72))
lathe([(.49,.08,.08,0),(.594,.071,.076,0)],skin)
for s in [-1,1]:
    strap=[(.14*s,-.124,.02,.023),(.13*s,-.126,.34,.024),(.14*s,-.088,.471,.025),(.151*s,0,.508,.023),(.144*s,.095,.456,.024),(.126*s,.137,.302,.024),(.165*s,.092,.043,.024)]
    strand(strap,'663e30',8)
    for h in (.3,.337):strand([(.101*s,.154,h,.006),(.15*s,.154,h,.006)],'e1b26a')
    for x in (.102,.15):strand([(x*s,.154,.30,.005),(x*s,.154,.337,.005)],'e1b26a')
    oval(.132*s,.15,.246,.009,.006,.009,'d9a66a')
strand([(-.08,.155,.207,.01),(0,.16,.319,.011),(.081,.155,.207,.01)],knit)
strand([(-.046,.158,.217,.006),(0,.164,.194,.009),(.046,.158,.217,.006)],trim)
finish('Dockside')

exec(Path(__file__).with_name("cast_studio.py").read_text(encoding="utf-8-sig"))
exec(Path(__file__).with_name("avalon_tailor.py").read_text(encoding="utf-8-sig"))
# One exported mesh per interchangeable part, no textures or external dependencies.
bpy.ops.export_scene.gltf(filepath=str(out/'HarborCast.glb'),export_format='GLB',export_yup=True,export_vertex_color='ACTIVE',export_apply=True)
# Assign readable preview materials to the editable source after exporting the palette codes.
mats={}
for name,obj in pieces.items():
    me=obj.data
    for poly in me.polygons:
        r,g,b,a=me.color_attributes.active_color.data[poly.loop_start].color
        rgb=tuple((int(palette[round(r*10)][i:i+2],16)/255*g)**2.2 for i in (0,2,4)) if a<.5 else (r**2.2,g**2.2,b**2.2)
        if rgb not in mats:
            mat=bpy.data.materials.new('Pigment')
            mat.diffuse_color=(*rgb,1.)
            mats[rgb]=mat
        mat=mats[rgb]
        if me.materials.find(mat.name)<0:me.materials.append(mat)
        poly.material_index=me.materials.find(mat.name)
    if name=='Dockside':obj.location.z=-.566
    elif name not in ('Face','Mariner','Cut8'):obj.location=((list(pieces).index(name)%5-2)*.85,1.2+list(pieces).index(name)//5,0)
for a in bpy.context.screen.areas:
    if a.type=='VIEW_3D':
        v=a.spaces.active
        v.region_3d.view_distance=1.7
        v.shading.color_type='MATERIAL'
        v.overlay.show_overlays=False
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(source/'HarborCast.blend'),compress=True)
