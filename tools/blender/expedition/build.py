"""Original New Avalon landmarks. Blender 4.3+, metres, front = Blender -Y / Godot +Z.

Run from project root:
    blender -b --factory-startup --python-exit-code 1 --python tools/blender/expedition/build.py
Append -- --studio DIRECTORY for an editable Blender lineup and a PNG contact sheet.
Only the meshes in assets/expedition are needed at runtime.
"""
import bpy
import bmesh
import random
import sys
from math import sin, cos, pi, tau
from mathutils import Vector, Euler, Matrix
from pathlib import Path

OUT = Path(__file__).resolve().parents[3] / "assets" / "expedition"
OUT.mkdir(exist_ok=True, parents=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
rng = random.Random(734128)
uniform = rng.uniform
choice = rng.choice

# The palette is authored in sRGB. glTF expects linear base color factors.
palette = dict(
    ivory="fff0ce", chalk="faf6ed", sand="dbb57d", brass="db933c", lemon="ffd879",
    dark="202c36", ink="0c1723", black="030713", sea="136164", mint="6ec6a9",
    copper="288d81", roof="226b68", pine="134647", sky="90d4d0", steel="526875",
    stone="8e6c64", redstone="aa5543", shade="6a4342", ochre="ce8351",
    shale="524452", violet="665561", rust="a54b30", brick="b94232", kiln="d75a39",
    red="dc3734", orange="ff6523", fire="ffb833", bark="4f302f", timber="7d4c38",
    oak="bb7548", crust="e8a047", leaf="4b7f45", moss="8aa857", olive="435e46",
    green="326958", rose="e56989", blush="fa92ae", blossom="ffbdd0", snow="ffe2e4",
    shell="ebc3a3", coral="df5840", clay="995340", blue="325872", fog="c1d5d3",
)
materials = {}
def mat(key):
    if key not in materials:
        m = bpy.data.materials.new(key.title())
        c = [int(palette[key][i:i+2],16)/255 for i in (0,2,4)]
        rgba = tuple(x/12.92 if x <= .04045 else ((x+.055)/1.055)**2.4 for x in c) + (1,)
        m.diffuse_color = rgba
        m.use_nodes = True
        p = m.node_tree.nodes.get('Principled BSDF').inputs
        p['Base Color'].default_value = rgba
        m.roughness = .42 if key in ('brass','steel','copper') else .86
        m.metallic = .48 if key in ('brass','steel','copper') else 0
        p['Roughness'].default_value = m.roughness
        p['Metallic'].default_value = m.metallic
        if key == 'fire':
            p['Emission Color'].default_value = rgba
            p['Emission Strength'].default_value = 1.5
        materials[key] = m
    return materials[key]

verts, faces, paints = [], [], []
props = {}

def solid(points, polygons, color):
    n = len(verts)
    verts.extend(points)
    faces.extend(tuple(n + k for k in p) for p in polygons)
    paints.extend([color]*len(polygons) if isinstance(color,str) else color)

def loft(lower, upper, color):
    n = len(lower)
    solid(lower + upper, [tuple(reversed(range(n))),tuple(range(n,n+n))] +
          [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],color)

def box(p, dims, color, turn=0):
    rot = Euler((0,0,turn) if isinstance(turn,(int,float)) else turn).to_matrix()
    x,y,z = (v/2 for v in dims)
    def ring(h):
        return [Vector(p)+rot@Vector((a*x,b*y,h)) for a,b in ((1,1),(-1,1),(-1,-1),(1,-1))]
    loft(ring(-z),ring(z),color)

def rod(a,b,r,color,n=8,r2=None,angle=0):
    axis = Vector(b)-Vector(a)
    rot = axis.to_track_quat('Z','Y').to_matrix() if axis.x or axis.y else Matrix.Identity(3)
    unit = [rot@Vector((cos(angle+i*tau/n),sin(angle+i*tau/n),0)) for i in range(n)]
    loft([Vector(a)+v*r for v in unit],[Vector(b)+v*(r if r2 is None else r2) for v in unit],color)

def cyl(x,y,z,h,r,color,n=12,top=None,angle=0):
    rod((x,y,z),(x,y,z+h),r,color,n,top,angle)

def orb(p,s,color,detail=1):
    # Icosahedra give the crown and talus irregular, flat-lit silhouettes.
    if detail not in ico:
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=detail, radius=1.)
        bm.verts.index_update()
        ico[detail] = ([v.co.copy() for v in bm.verts], [tuple(v.index for v in f.verts) for f in bm.faces])
        bm.free()
    points, polygons = ico[detail]
    rot = Euler((uniform(-.23,.23),uniform(-.2,.2),uniform(-pi,pi))).to_matrix()
    solid([Vector(p)+(rot@v)*Vector(s) for v in points],polygons,color)
ico = {}

def label(message, center, width, color, size=1):
    # Extruded outlines from Blender's built-in font, no fonts required in Godot.
    data = bpy.data.curves.new('Lettering','FONT')
    data.body, data.align_x, data.align_y = message,'CENTER','CENTER'
    data.resolution_u = 2
    data.extrude = .022
    ob = bpy.data.objects.new('Lettering',data)
    scene.collection.objects.link(ob)
    bpy.context.view_layer.update()
    scale = width / ob.dimensions.x
    m = ob.to_mesh()
    solid([(center[0]+v.co.x*scale,center[1]-v.co.z*scale,center[2]+v.co.y*scale*size) for v in m.vertices],
          [p.vertices[:] for p in m.polygons],color)
    ob.to_mesh_clear()
    bpy.data.objects.remove(ob,do_unlink=True)
    bpy.data.curves.remove(data)

def make(name):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts,[],faces)
    assert len(paints)==len(faces)
    keys = list(dict.fromkeys(paints))
    for k in keys:
        mesh.materials.append(mat(k))
    for p,k in zip(mesh.polygons,paints):
        p.material_index=keys.index(k)
    assert not mesh.validate(), name
    bm=bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(mesh)
    editable = mesh.copy()
    bmesh.ops.triangulate(bm,faces=bm.faces[:],quad_method='BEAUTY')
    assert all(f.calc_area()>1e-10 for f in bm.faces), name
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    obj=bpy.data.objects.new(name,mesh)
    scene.collection.objects.link(obj)
    props[name]=obj
    bpy.context.view_layer.objects.active=obj
    obj.select_set(True)
    bpy.context.view_layer.update()
    print('LANDMARK',name,tuple(round(x,2) for x in obj.dimensions),len(mesh.polygons),'tris')
    bpy.ops.export_scene.gltf(filepath=str(OUT / (name+'.glb')), export_format='GLB',
                              use_selection=True,export_yup=True,export_cameras=False,
                              export_lights=False,export_animations=False,export_normals=True)
    # Preserve the quads and planar end caps in the editable Blender scene.
    obj.data = editable
    bpy.data.meshes.remove(mesh)
    editable.name = name
    obj.select_set(False)
    verts.clear()
    faces.clear()
    paints.clear()

def cave():
    # Build the actual arch as a sequence of irregular stone ribs. The dark
    # throat is recessed, with the center aisle completely open to ground.
    stone = ['shade','shale','violet','stone','clay','redstone']
    def arch(r,h,y):
        return [(r,y,-.16)] + [(r*cos(i*pi/10),y,2.25+h*sin(i*pi/10)) for i in range(11)]+[(-r,y,-.16)]
    rings = [arch(3.85,4.4,-4.3),arch(3.55,4.1,-2.15),arch(3.29,3.7,.1),arch(3.14,3.55,2.2)]
    for i,(front,back) in enumerate(zip(rings,rings[1:])):
        for a,b,c,d in zip(front,front[1:],back,back[1:]):
            def expand(q):
                return (q[0]*1.87,q[1],q[2]*1.56)
            loft([a,b,expand(b),expand(a)],[c,d,expand(d),expand(c)],
                 [choice(stone),choice(stone),('dark','ink','black')[i],'shale','violet','shade'])
    box((0,2.8,3.7),(8,1.25,7.75),'black')
    box((0,-1,.01),(7.2,6.6,.07),'dark')
    # Curved traprock ledge above the arch, then staggered columnar outcrops.
    def basalt(x,y,z,h,r,turf=False):
        n=choice((5,6,7))
        angle=uniform(0,pi)
        twist=uniform(-.24,.24)
        shift=uniform(-.23,.23)*r
        col=choice(stone)
        def tier(t,rad):
            return [(x+r*rad*cos(angle+tau*j/n)+shift*t,y+r*rad*sin(angle+tau*j/n),
                     z+h*t+twist*r*cos(angle+tau*j/n)*t) for j in range(n)]
        loft(tier(0,1.12),tier(.84,1),col)
        loft(tier(.84,1),tier(1,.78),[col,choice(['moss','olive','leaf']) if turf else choice(['clay','stone'])]+[col]*n)
        if turf:
            loft(tier(.97,.846),tier(1.014,.82),choice(['moss','olive','leaf']))
    for i in range(11):
        a=pi*i/10
        x=5.45*cos(a)
        z=2.5+5.65*sin(a)
        orb((x,-4.18,z),(uniform(1.28,1.67),1.25,1.53),choice(stone),2)
    for i in range(-5,6):
        x=i*1.98
        basalt(x,4.76,-.35,12.31-abs(x)*.58+uniform(-1.8,1.4),2.33,i%3==0)
    for i in range(-3,4):
        x=i*1.97
        basalt(x,-.72,6.82,5.45-abs(x)*.36+uniform(-1.1,.8),2.22,i%2==0)
    for s in (-1,1):
        for x,y,r,h in [(6.18,-2.1,2.56,9.25),(8.38,-.19,2.75,10.3),(10.7,.7,2.27,6.11),
                        (5.48,-4.13,1.52,4.7),(7.68,-4.23,1.83,6.63),(9.96,-3.4,2.32,5.7),(11.93,-2.32,1.45,3.15)]:
            basalt(x*s,y,-.12,h+uniform(-1,1),r,True)
        for i in range(20):
            x=uniform(4.6,11.99)
            r=uniform(.39,1.45)
            y=uniform(-6.2,-4.57)
            orb((x*s,y,.22),(r*1.05,r,r*uniform(.54,1.74)),choice(stone),1)
            if i%3==0:
                orb((x*s,y,.89*r),(r,.79*r,.78*r),choice(['olive','leaf','moss']))
        # Amber path lamps give the opening a human scale.
        x=s*3.62
        cyl(x,-5.39,0,1.7,.078,'dark')
        cyl(x,-5.39,1.47,.42,.142,'fire',6)
        for z in [1.43,1.89]:
            cyl(x,-5.39,z,.1,.207,'brass',6,.138)
    verts[:] = [(x, y, z if z>=0 else z*.08) for x,y,z in verts]
    make('cave_mouth')

def pavilion():
    a0=pi/8
    for z,h,r,c in [(0,.15,5.1,'stone'),(.15,.17,5,'sand'),(.32,.1,4.94,'oak'),
                    (3.74,.16,4.97,'ivory'),(3.9,.12,5.17,'pine'),(4.02,.12,5.44,'brass'),(4.14,.15,5.63,'roof')]:
        cyl(0,0,z,h,r,c,8,None,a0)
    for s in (-1,1):
        for k in range(3):
            box((0,s*(5.45-.32*k),.07*(k+1)),(3.5,.41,.14*(k+1)),'sand')
            box((0,s*(5.45-.32*k),.14*(k+1)),(3.52,.42,.042),'ivory')
    def at(i,r,z):
        a=a0+i*pi/4
        return Vector((r*cos(a),r*sin(a),z))
    for i in range(8):
        x,y,_=at(i,4.58,0)
        for z,h,r,c,t in [(.42,.24,.32,'pine',.32),(.66,.62,.255,'ivory',.255),(1.28,.13,.29,'brass',.29),
                         (1.41,.12,.25,'ivory',.16),(1.53,1.81,.155,'chalk',.138),(3.34,.15,.16,'sand',.27),
                         (3.49,.26,.28,'ivory',.32)]:
            cyl(x,y,z,h,r,c,8,t,a0)
        def on_edge(t,z):
            return at(i,4.58,z).lerp(at(i+1,4.58,z),t)
        if i not in [1,5]:
            for z,r,c in [(.61,.065,'ivory'),(1.28,.072,'ivory'),(1.38,.065,'pine')]:
                rod(on_edge(.03,z),on_edge(.97,z),r,c,6)
            for j in range(1,15):
                rod(on_edge(j/15,.6),on_edge(j/15,1.27),.049,'ivory',5)
                if j%2:
                    orb(on_edge(j/15,.958),(.091,.091,.125),'sand')
        for end in (0,1):
            rod(on_edge(end,2.83),on_edge(.31 if not end else .69,3.77),.088,'ivory',6)
        rod(on_edge(.5,3.85),on_edge(.5,3.47),.036,'pine',6)
        orb(on_edge(.5,3.32),(.16,.16,.21),'fire')
    for lo,hi,r,t,color in [(4.28,4.63,5.65,4.61,'copper'),(4.63,6.39,4.61,1.17,'roof'),
                             (6.39,6.56,1.17,1.15,'brass'),(7.25,7.49,1.37,.61,'copper'),(7.49,8.07,.61,.08,'roof')]:
        cyl(0,0,lo,hi-lo,r,color,8,t,a0)
        for i in range(8):
            rod(at(i,r,lo),at(i,t,hi),.047,'mint' if r>1.3 else 'brass',6)
    for i in range(8):
        rod(at(i,.91,6.49),at(i,.91,7.27),.083,'ivory')
    cyl(0,0,7.17,.09,1.18,'ivory',8,None,a0)
    cyl(0,0,8.05,.92,.053,'brass')
    orb((0,0,8.23),(.18,.18,.18),'brass',2)
    box((.4,0,8.76),(.78,.057,.41),'brick')
    make('pavilion')

def apizza():
    # Coal-fired oven at the back, hearth visible through the open counter.
    def brickwork(x,y,z,width,depth,rows):
        box((x,y,z+rows*.092),(width-.035,depth-.034,rows*.184-.018),'shade')
        for row in range(rows):
            edges = [-width/2]
            for i in range(1,round(width/.42)+1):
                dx=(i-.5*(row%2))*.42
                if dx<width-.08:
                    edges.append(dx-width/2)
            edges.append(width/2)
            for lo,hi in zip(edges,edges[1:]):
                box((x+(hi+lo)/2,y,z+.092+row*.184),(hi-lo-.012,depth,.172),
                    choice(['clay','kiln','brick','rust']))
    box((0,0,.08),(4.9,3.35,.16),'sand')
    brickwork(0,1.36,.16,4.79,.31,15)
    for x in (-2.21,2.21):
        for y in (-1.2,1.15):
            box((x,y,1.59),(.17,.19,2.88),'pine')
            box((x,y,2.6),(.23,.24,.11),'brass')
        for i,c in enumerate(['sea','green','sea','green']):
            box((x,-.01,.27+.215*i),(.14,2.45,.21),c)
        box((x,-.01,1.09),(.28,2.54,.11),'sand')
    brickwork(0,-1.24,.16,4.51,.49,5)
    box((0,-1.23,1.136),(4.83,.84,.14),'oak')
    box((0,-1.24,1.218),(4.88,.88,.048),'ivory')
    # Roof and smoke flue. The arch alternates soldier bricks and mortar.
    box((0,.12,2.93),(4.98,3.14,.21),'roof')
    box((0,.12,3.06),(5.09,3.23,.083),'pine')
    brickwork(-.67,.84,3.07,.69,.67,6)
    box((-.67,.84,4.18),(.82,.77,.14),'sand')
    for x in (-.85,-.49):
        cyl(x,.84,4.25,.31,.135,'clay',10,.12)
    box((-.67,.69,.66),(2.1,1.39,1.05),'brick')
    for layer in range(4):
        for i in range(6):
            rod((i*.268-1.36,-.044+uniform(-.093,.017),.33+layer*.231),
                (i*.268-1.36,.79,.33+layer*.231),.138,choice(['timber','oak']),7)
    box((-.67,.65,1.21),(2.27,1.66,.16),'dark')
    orb((-.67,.74,1.31),(1.22,1.13,1.31),'kiln',2)
    rod((-.67,-.41,1.37),(-.67,.3,1.37),.63,'ink',24)
    def arch(a,r,y):
        return (-.67+r*cos(a),y,1.37+r*sin(a))
    for i in range(11):
        a,b=pi*i/11+.013,pi*(i+1)/11-.013
        def wedge(y):
            return [arch(a,.58,y),arch(a,.81,y),arch(b,.81,y),arch(b,.58,y)]
        loft(wedge(-.46),wedge(.15),'sand' if i%2 else 'ochre')
    for i in range(9):
        x=-1.08+i*.104
        rod((x,-.442,1.33),(x+.06,-.448,uniform(1.45,1.69)),.1,choice(['fire','orange']),5,.012)
    box((-.67,-.231,1.307),(1.85,.74,.078),'stone')
    # Concentric pizza layers and scattered char spots.
    for x in (-1.57,-.11):
        for z,r,h,c in [(1.245,.357,.031,'steel'),(1.277,.326,.052,'crust'),
                        (1.329,.29,.009,'brick'),(1.339,.262,.014,'lemon')]:
            cyl(x,-1.32,z,h,r,c,18)
        for i in range(9):
            a = tau*i/9
            cyl(x+.19*cos(a),-1.32+.19*sin(a),1.353,.011,.046,'brick',8)
            cyl(x+.31*cos(a),-1.32+.31*sin(a),1.329,.007,.018,'shade',5)
        for i in range(4):
            orb((x+uniform(-.11,.11),-1.32+uniform(-.11,.11),1.366),(.06,.022,.016),'leaf')
    for j in range(4):
        box((1.43,-1.27,1.291+.092*j),(.72,.63,.088),'ivory' if j%2 else 'sand')
        box((1.43,-1.59,1.291+.092*j),(.22,.011,.046),'red')
    for x in (-2.03,2.03):
        cyl(x,-1.27,1.247,.259,.108,'kiln',8,.164)
        for j in range(9):
            a=tau*j/9
            rod((x,-1.27,1.48),(x+.19*cos(a),-1.27+.16*sin(a),uniform(1.64,1.83)),
                .081,choice(['leaf','moss','olive']),5,.006)
    # Striped awning with half-round, individually cut canvas valances.
    for j in range(13):
        x=(j-6)*.395
        c='red' if not j%2 else 'ivory'
        box((x,-1.58,2.863),(.395,1.58,.084),c,(.288,0,0))
        box((x,-2.306,2.568),(.395,.068,.24),c)
        rod((x,-2.338,2.45),(x,-2.275,2.45),.195,c,12)
    box((0,-1.305,3.542),(4.44,.186,.97),'brass')
    box((0,-1.401,3.542),(4.33,.054,.862),'pine')
    label('A P I Z Z A',(0,-1.435,3.567),3.36,'ivory',1.08)
    for x in (-1.91,1.91):
        box((x,-1.44,3.54),(.19,.045,.19),'brass',(0,pi/4,0))
    box((0,-1.51,.663),(2.63,.084,.509),'pine')
    label('COAL  FIRED',(0,-1.563,.678),1.92,'ivory')
    for x in (-1.94,1.94):
        for z in (.36,.956):
            box((x,-1.506,z),(.098,.045,.098),'brass',(0,pi/4,0))
    make('apizza')

def wreck():
    # Fragments of a 1928 mail coach. Its underframe is racked slightly toward
    # the seabed, while kelp and fallen timbers stay upright on the sand.
    box((0,0,.747),(10.6,2.64,.345),'dark')
    for side in (-1,1):
        for x in (-4.09,-2.86,2.86,4.09):
            for r,y,w,c in [(.48,.82,.31,'dark'),(.438,1.07,.106,'rust'),(.31,1.114,.068,'shade'),(.127,1.154,.089,'steel')]:
                rod((x,side*y,.482),(x,side*(y+w),.482),r,c,12)
        for x in (-3.51,3.51):
            box((x,.958*side,.542),(2.21,.27,.164),'steel')
        for y in (-.82,.82):
            box((side*5.31,y,.767),(.31,.24,.234),'rust')
        for i in range(9):
            x=-4.72+1.18*i
            color=choice(['green','pine','sea'])
            box((x,side*1.233,1.338),(1.166,.175,.839),color)
            for z in (1.008,1.728):
                box((x,side*1.34,z),(1.16,.063,.049),'brass' if z>1.2 else 'rust')
            if i in (5,6) and side==-1:
                continue
            box((x-.56,side*1.247,2.255),(.137,.191,1.381),choice(['rust','pine','green']))
            box((x,side*1.241,2.98),(1.21,.191,.425),color)
            if i in (1,4,8):
                box((x,side*1.264,2.253),(1.17,.118,1.035),'green')
                for dx in (-.38,0,.38):
                    box((x+dx,side*1.343,2.27),(.031,.049,.991),'pine')
            else:
                for dx in (-.423,.479):
                    box((x+dx,side*1.253,2.206),(.051,.12,.933),'ochre')
                for z in (1.839,2.68):
                    box((x,side*1.253,z),(.931,.12,.052),'ochre')
                if i%3==0:
                    rod((x-.376,side*1.331,1.953),(x+.488,side*1.331,2.537),.051,'rust',5)
            for dx in (-.4,.4):
                orb((x+dx,side*1.361,1.129),(.036,.036,.036),'rust')
        for z in (1.62,2.36):
            box((5.19*side,0,z),(.17,2.43,.753),'pine')
        box((5.19*side,0,3.003),(.221,2.68,.53),'rust')
        for y in (-.58,.58):
            box((side*5.296,y,2.08),(.117,.085,2.31),'steel')
        for j in range(4):
            box((side*5.351,0,.65+.133*j),(.39,.91,.053),'rust')
        box((side*5.318,0,2.238),(.11,.866,.822),'ink')
        box((side*5.293,0,1.377),(.11,1.006,.926),'timber')
    # A missing roof section, ribs peeled up, and a snapped plank over the opening.
    for i in [0,1,2,3,4,7,8]:
        x=-4.72+1.18*i
        box((x,0,3.221),(1.171,2.87,.16),choice(['rust','steel','shade']))
        box((x,0,3.449),(1.16,1.451,.318),choice(['pine','shade']))
        for s in (-1,1):
            box((x,s*1.056,3.351),(1.169,.925,.115),'dark' if i%3 else 'clay',(-s*.277,0,0))
            for dx in (-.27,.27):
                box((x+dx,s*.741,3.494),(.391,.039,.108),'ink')
        box((x,0,3.653),(1.173,1.662,.157),choice(['steel','dark','rust']))
        box((x-.572,0,3.744),(.063,1.659,.082),'rust')
    for x in (.82,1.74,2.65):
        rod((x,1.273,3.116),(x,-.77,uniform(2.78,3.71)),.095,'rust',6)
    for i in range(5):
        box((1.806+i*.149,-1.079,1.645),(.115,.22,uniform(1.61,2.36)),choice(['oak','timber','rust']),
            (uniform(-.55,.55),uniform(-1.1,.63),uniform(-.35,.35)))
    box((-2.073,-1.363,1.387),(4.871,.069,.49),'pine')
    label('AVALON   •   RAIL MAIL',(-2.073,-1.409,1.39),4.395,'sand',1.15)
    box((4.44,-1.362,1.359),(1.461,.043,.46),'shade')
    label('1928',(4.44,-1.396,1.375),1.09,'lemon')
    # Oxidation starts below rivets, with longer streaks under the broken roof.
    patina = random.Random(592)
    for x,z in [(-5.09,1.71),(-4.65,3.17),(-2.86,1.71),(-1.74,3.18),
                (-.54,1.71),(.81,1.71),(1.64,1.71),(2.79,1.71),(3.25,3.17),(4.98,3.17)]:
        y=-1.33
        for i in range(4):
            dx=x+patina.uniform(-.15,.15)
            length=patina.uniform(.1,.33 if x<0 or x>3 else .61)
            rod((dx,y,z),(dx+.017,y,z-length),patina.uniform(.026,.06),
                patina.choice(['clay','rust','ochre']),5,.005)
    for x in [1.16,2.28]:
        for i in range(5):
            dx=x+patina.uniform(-.16,.16)
            rod((dx,-1.26,1.69),(dx-.07,-1.27,patina.uniform(1.88,2.33)),
                .076,patina.choice(['green','moss','copper']),5,.004)
    # Apply wreck list before growing sea life.
    rot=Euler((-.082,.033,0)).to_matrix()
    verts[:]=[rot@Vector(v)+Vector((0,0,.12)) for v in verts]
    for x,y in [(-4.58,-1.41),(-3.44,1.442),(-1.72,-1.51),(3.598,-1.47),(4.923,.911),(.941,-1.43)]:
        for j in range(6):
            a=uniform(-.4,.4)
            h=uniform(.44,1.67)
            q=(x+a,y+uniform(-.18,.18),h*.62)
            c=choice(['green','moss','copper'])
            rod((x,y,.018),q,.084,c,5,.099)
            rod(q,(x+a*1.4+.18,y,h),.097,c,5,.008)
        for j in range(11):
            orb((x+uniform(-.44,.44),y+uniform(-.24,.24),uniform(.03,.26)),
                (.201,.206,.181),choice(['stone','shale','coral','shell']))
    for x,z in [(-4.99,1.75),(-3.36,2.021),(.57,1.16),(4.55,3.405),(-1.23,3.48)]:
        for j in range(11):
            p=rot@Vector((x+uniform(-.16,.16),-1.355,z+uniform(-.18,.16)))+Vector((0,0,.12))
            rod(p,p+Vector((0,-.103,.035)),uniform(.045,.092),choice(['shell','sand','stone']),6,.035)
    make('wreck')

def buoy():
    # Origin is at the waterline. The lower float remains visible to divers.
    for z,h,r,r2,c in [(-.62,.43,.39,.84,'orange'),(-.19,.18,.84,.84,'ivory'),(-.01,.11,.92,.92,'dark'),
                       (.1,.24,.84,.73,'orange'),(.34,.12,.73,.65,'ivory'),(.46,.11,.66,.55,'orange'),
                       (.57,.064,.46,.46,'steel'),(.63,1.24,.125,.092,'ivory'),(1.87,.11,.34,.34,'orange'),
                       (1.98,.42,.19,.17,'fire'),(2.4,.08,.22,.14,'brass')]:
        cyl(0,0,z,h,r,c,12,r2)
    for i in range(4):
        a=(i+.5)*pi/2
        rod((.46*cos(a),.46*sin(a),.57),(.178*cos(a),.178*sin(a),1.9),.043,'orange',6)
        rod((.242*cos(a),.242*sin(a),1.94),(.14*cos(a),.14*sin(a),2.43),.021,'dark',5)
    for z,r in [(.97,.44),(1.48,.324)]:
        for j in range(8):
            a=(j+.5)*pi/4
            rod((r*cos(a),r*sin(a),z),(r*cos(a+pi/4),r*sin(a+pi/4),z),.036,'ivory',6)
    cyl(0,0,2.44,1.23,.036,'steel',8)
    orb((0,0,3.69),(.082,.082,.082),'brass')
    # Folded diver-down flag with diagonal white stripe on both faces.
    def point(t,z,d):
        return (1.16*t, .102*sin(t*7)+d,3.514+.059*sin(t*7)-z)
    for j in range(5):
        u,v=j/5,(j+1)/5
        def panel(d,band=False):
            def endpoints(t):
                return (max(0,.75*t-.097),min(.75,.75*t+.097)) if band else (0,.75)
            return [point(u,endpoints(u)[0],d),point(v,endpoints(v)[0],d),
                    point(v,endpoints(v)[1],d),point(u,endpoints(u)[1],d)]
        loft(panel(-.014),panel(.014),'red')
        loft(panel(-.02,True),panel(.02,True),'chalk')
    make('buoy')

def memorial():
    # Art Deco clock with a stepped red traprock plinth and four working-size dials.
    for z,h,w,c in [(0,.18,2.61,'shade'),(.18,.16,2.36,'redstone'),(.34,.11,2.16,'sand'),
                    (.45,.44,1.96,'clay'),(.89,.12,2.03,'redstone'),(1.01,.07,1.89,'brass'),
                    (1.08,1.88,1.649,'redstone'),(2.96,.19,1.914,'clay'),(3.15,.11,1.99,'brass'),
                    (3.26,.12,2.07,'pine'),(3.38,1.826,1.89,'roof'),(5.206,.106,2.09,'brass'),
                    (5.312,.143,2.21,'pine')]:
        box((0,0,z+h/2),(w,w,h),c)
    for side in (-1,1):
        for other in (-1,1):
            box((side*.757,other*.757,2.039),(.224,.224,1.88),'clay')
            box((side*.886,other*.886,4.292),(.188,.188,1.873),'pine')
            box((side*.912,other*.912,5.558),(.149,.149,.227),'brass')
            orb((side*.912,other*.912,5.707),(.115,.115,.115),'brass',2)
    for i in range(4):
        start=len(verts)
        for r,y,h,c in [(.853,-.94,.098,'pine'),(.805,-1.035,.082,'brass'),(.737,-1.11,.039,'ink'),(.708,-1.137,.038,'ivory')]:
            rod((0,y,4.293),(0,y-h,4.293),r,c,32)
        for j in range(12):
            a=tau*j/12
            box((.595*sin(a),-1.19,4.293+.595*cos(a)),(.066 if j%3 else .091,.04,.139 if j%3 else .185),'dark',(0,a,0))
        for a,r,w in [(-pi/3,.406,.088),(pi/3,.534,.053)]:
            box((.405*r*sin(a),-1.229,4.293+.405*r*cos(a)),(w,.044,1.15*r),'pine',(0,a,0))
        rod((0,-1.224,4.293),(0,-1.286,4.293),.085,'brass',12)
        box((0,-.846,1.999),(1.059,.09,1.281),'shade')
        box((0,-.903,1.999),(.908,.09,1.15),'brass')
        box((0,-.953,1.999),(.802,.024,1.022),'pine')
        for j in range(5):
            box(((j-2)*.115,-.983,1.828),(.065,.048,.448-.114*abs(j-2)),'brass')
        box((0,-.967,2.239),(.198,.048,.198),'brass',(0,pi/4,0))
        rot=Matrix.Rotation(i*pi/2,3,'Z')
        verts[start:]=[rot@Vector(p) for p in verts[start:]]
    cyl(0,0,5.446,.68,1.552,'copper',4,.527,pi/4)
    cyl(0,0,6.125,.135,.528,'brass',4,None,pi/4)
    cyl(0,0,6.254,.417,.422,'roof',4,.06,pi/4)
    orb((0,0,6.707),(.149,.149,.149),'brass',2)
    make('memorial')

def cherry():
    # Bent trunk, visible forked branches and separate overlapping masses of
    # deep-pink undersides, highlighted bunches, buds and fallen flowers.
    for i in range(7):
        a=tau*i/7
        rod((0,0,.34),(.9*cos(a),.85*sin(a),.014),.187,'bark',6,.061)
    path=[(0,0,-.06),(.16,.04,1.06),(-.176,.16,2.26),(-.04,.094,3.13),(.578,0,4.29),(.348,-.3,5.48),(.562,.16,6.193)]
    for i,(a,b) in enumerate(zip(path,path[1:])):
        r=.342-.043*i
        rod(a,b,r,'bark',8,r-.036)
        orb(b,(r-.024,)*3,'bark')
    for j in range(10):
        a=j*2.395+.781
        start=Vector(path[2+j//3])
        r=(3.41-j*.171)*uniform(.88,1.15)
        pos=Vector((r*cos(a),r*sin(a),3.951+.299*j+uniform(-.18,.23)))
        mid=start.lerp(pos,.55)+Vector((.18*sin(a),-.24*cos(a),-.49))
        rod(start,mid,.158,'bark',7,.117)
        rod(mid,pos,.132,'timber',6,.063)
        for k in (-1,0,1):
            end=pos+Vector((-.828*k*sin(a),.828*k*cos(a),uniform(-.29,.5)))
            rod(mid,end,.074,'bark',6,.022)
            width=uniform(1,1.37)
            orb(end,(width,width*.88,.74),choice(['blush','rose']),2 if k==0 else 1)
            for i in range(3):
                t=tau*i/3+uniform(-.25,.25)
                tip=end+Vector((.596*cos(t),.62*sin(t),uniform(.19,.74)))
                orb(tip,(.84,.84,.619),choice(['blush','blossom','blossom','snow']))
                twig=tip+Vector((cos(t)*.69,sin(t)*.736,-.31))
                orb(twig,(.281,.229,.27),choice(['snow','blossom','rose']))
    for j in range(41):
        a=uniform(0,tau)
        r=uniform(.56,3.18)
        orb((r*cos(a),r*sin(a),.038),(.116,.083,.039),choice(['blush','snow','blossom']))
    make('cherry')

def studio(directory):
    # Maintain an editable true-scale scene, and use linked copies in a
    # second scene. Each model can be exported separately from the first.
    directory.mkdir(exist_ok=True,parents=True)
    scene.name='Landmarks | 1 to 1'
    sheet=bpy.data.scenes.new('Studio | display scale')
    sheet.unit_settings.system='METRIC'
    bpy.context.window.scene=sheet
    notes=bpy.data.texts.new('Editing the landmarks')
    notes.write("""The studio is arranged for a catalog photograph and uses linked meshes.
Choose Landmarks | 1 to 1 for the actual game scale in meters. All models face -Y.
For a single replacement GLB, select its mesh in that scene, clear the location,
then export the selection as glTF Binary with +Y Up. Undo the location reset
to restore the lineup. The buoy origin sits at the waterline.
The generator is tools/blender/expedition/build.py in the Godot project.
""")
    layout={
        'cave_mouth':(-9.3,3.24,.48,-.16,0),
        'pavilion':(2.24,3.72,.783,.29,0),
        'cherry':(11.346,3.45,.826,-.42,0),
        'wreck':(-10.032,-17.64,1.018,-.228,0),
        'buoy':(-2.521,-17.93,1.59,-.26,.991),
        'memorial':(2.11,-17.518,.991,-.48,0),
        'apizza':(10.06,-17.34,1.632,.302,0)
    }
    x=0
    for key,(u,v,s,turn,z) in layout.items():
        mesh=props[key]
        ob=mesh.copy()
        ob.name='Display | '+key
        ob.location=(u,v,z)
        ob.rotation_euler.z=turn
        ob.scale=(s,s,s)
        sheet.collection.objects.link(ob)
        x+=mesh.dimensions.x/2+1.5
        mesh.location.x=x-41
        x+=mesh.dimensions.x/2+1.5
    bpy.ops.mesh.primitive_plane_add(size=400,location=(0,0,-.009))
    floor=bpy.context.object
    floor.name='Matte studio sweep'
    floor.data.materials.append(mat('fog'))
    sheet.world=bpy.data.worlds.new('Daylight')
    sheet.world.use_nodes=True
    bg=sheet.world.node_tree.nodes.get('Background')
    bg.inputs['Color'].default_value=(.76,.86,1,1)
    bg.inputs['Strength'].default_value=.889
    camera=bpy.data.cameras.new('Orthographic proof')
    obj=bpy.data.objects.new(camera.name,camera)
    sheet.collection.objects.link(obj)
    sheet.camera=obj
    obj.location=(0,-72,32)
    obj.rotation_euler=(-obj.location).to_track_quat('-Z','Y').to_euler()
    camera.type='ORTHO'
    camera.ortho_scale=34
    camera.clip_end=200
    light=bpy.data.lights.new('Sun','SUN')
    light.energy=3.5
    light.color=(1,.842,.68)
    light.angle=.22
    sun=bpy.data.objects.new(light.name,light)
    sun.location=(-13,-11,21)
    sun.rotation_euler=(-sun.location).to_track_quat('-Z','Y').to_euler()
    sheet.collection.objects.link(sun)
    sheet.render.engine='CYCLES'
    sheet.cycles.samples=40
    sheet.cycles.max_bounces=4
    sheet.cycles.use_denoising=False
    sheet.view_settings.view_transform='AgX'
    sheet.view_settings.look='AgX - Medium High Contrast'
    sheet.render.resolution_x=1560
    sheet.render.resolution_y=896
    sheet.render.resolution_percentage=100
    sheet.render.image_settings.file_format='PNG'
    sheet.render.filepath='//Expedition_Assets.png'
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            area.spaces.active.region_3d.view_perspective='CAMERA'
            area.spaces.active.region_3d.view_camera_zoom=12
            area.spaces.active.shading.color_type='MATERIAL'
            area.spaces.active.overlay.show_overlays=False
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(directory/'Avalon_Expedition_Art.blend'),compress=True)
    bpy.ops.render.render(write_still=True)

if __name__=='__main__':
    for builder in (cave,pavilion,apizza,wreck,buoy,memorial,cherry):
        builder()
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    if '--studio' in args:
        studio(Path(args[args.index('--studio')+1]).resolve())
