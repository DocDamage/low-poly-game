"""Fixed New Avalon location meshes. Coordinates in metres, +Y north."""
from pathlib import Path
collection_name="locations"
exec(Path(__file__).with_name("model_tools.py").read_text())
coal=material('Tarmac','393f49',0,.89)
paper=material('Chalk','f7f1dc')
brick=material('Vermilion','bd3f2d')
navy=material('Indigo','1a3958')
fern=material('Olive','71813a')
leaf=material('Orchard','426634')
grain=material('Amber','daa445')
clay=material('Earth','81513c')
steel=material('Steel','576875',.21)
cream=material('Canvas','e6d5ad')
teak=material('Timber','b37a43')
objects=[]
def save(name,loc):
    objects.append((finish(name),loc))
# Keep each building independently selectable in Blender and in the game.
def detach(key,loc,start):
    a,b=start
    verts,faces,materials=v[:a],f[:b],idx[:b]
    v[:]=v[a:]
    f[:]=[tuple(j-a for j in face) for face in f[b:]]
    idx[:]=idx[b:]
    save(key,loc)
    v[:],f[:],idx[:]=verts,faces,materials

def prism(x,y,z,w,d,h,mat):
    loft([[(x+s*w/2,y+t*d/2,k) for s,t in [(-1,-1),(1,-1),(1,1),(-1,1)]] for k in [z-h/2,z+h/2]],mat)
def roof(x,y,z,w,d,h,mat):
    loft([[(x-w/2,j,z),(x,j,z+h),(x+w/2,j,z),(x+w/2,j,z-.31),(x,j,z+h-.31),(x-w/2,j,z-.31)] for j in [y-d/2,y+d/2]],mat)
    for j in [y-d/2,y+d/2]:
        for s in [-1,1]:rod((x+s*w/2,j,z),(x,j,z+h),.21,paper)
def entry(color):
    prism(0,-186,.027,10,182,.065,coal)
    for j in range(17):prism(0,-108-10*j,.067,.14,5,.01,grain)
    for s in [-1,1]:
        prism(s*4.7,-185,.067,.18,174,.01,paper)
        for y in [-126,-127]:
            rod((s*7,y,0),(s*7,y,6.4),.153,steel)
        for j in range(5):rod((s*7,-126-j%2,j),(s*7,-127+j%2,j+1),.075,rim)
    box(0,-126,5.6,15,.35,1.65,navy)
    box(0,-126,6.51,15.4,.46,.22,color)
def circuit(i):
    color=[brick,paint,amber][i]
    entry(color)
    # Spectator groves on the back straight and two lines of pit tents.
    for x,y,h in [(-74,5,10),(-69,12,13),(-61,10,9),(-54,17,13),(-43,14,8),(-38,22,12),(-28,16,11),(-16,26,13),(-11,18,7),(18,15,10),(29,19,12),(36,14,11),(45,11,14),(52,16,8),(68,9,12),(76,12,10)]:
        rod((x,y,0),(x,y,h*.58),.53,clay)
        for j in range(3):
            loft([[(x+w*cos(a*pi/4),y+w*sin(a*pi/4),z) for a in range(8)] for w,z in [(h*(.28-.044*j),h*(.18+j*.226)),(.07,h*(.55+j*.226))]],leaf if j<2 else fern)
    for x in [-61,-49,-37,-25,25,37,49,61]:
        y=-9 if i!=2 else 1
        for side in [-1,1]:
            for t in [-1,1]:rod((x+4*side,y+t*3,0),(x+side*4,y+t*3,3.1),.087,steel)
        roof(x,y,3.1,9,7,2.71,paper if x%3 else color)
        box(x,y,1,6,.82,2,color)
    points=[]
    for k in range(64):
        a=tau*k/64
        z=94*cos(a)
        if i==1:z+=30*sin(3*a)*sin(a)
        if i==2:z*=1-.45*sin(2*a)**2
        points.append(Vector((168*sin(a),-z)))
    def at(j,t):
        u=(points[(j+1)%64]-points[(j-1)%64]).normalized()
        return (*list(points[j%64]+Vector((-u.y,u.x))*t),.082)
    for k in range(64):
        for l,r,m in [(-8,-7,color if k%2 else paper),(-7,-6.8,paper),(-6.8,6.8,coal),(6.8,7,paper),(7,8,color if k%2 else paper)]:
            panel([at(k,l),at(k+1,l),at(k+1,r),at(k,r)],m)
        if k in [0,1,62,63]:continue
        a,b=at(k,-11),at(k+1,-11)
        for z in [.38,.86]:rod((*a[:2],z),(*b[:2],z),.19,rim)
        rod(a,(*a[:2],1.27),.16,steel)
    for j in range(14):
        for k in range(2):prism(k-.5,-87.5-j,.097,1,1,.02,paper if (j+k)%2 else seal)
    for s in [-1,1]:
        box(0,-94+s*9,3,.6,.6,6,steel)
        for j in range(6):box(s*.47,-94+s*(5+j*.58),6.4,.37,.48,1.42,color if j%2 else paper)
    box(0,-94,6.5,.65,19,1.5,navy)
    offset=25 if i==2 else 0
    box(0,-45+offset,.034,157,25,.055,steel)
    for x in range(-77,79,8):prism(x,-53+offset,.076,.17,7,.014,paper)
    for side in ([-1,1] if i==0 else []):
        for j in range(5):
            x=side*(13+j*13)
            y=-93+side*2+j*j*.39 if i==0 else -92+side*2+j*j*.46
            prism(x,y,.102,.13,3.2,.016,paper)
            for t in [-1,1]:prism(x+1.23,y+t*1.58,.102,2.46,.13,.016,paper)
    cut=len(v),len(f)
    for j in range(5):
        prism(-48,-49+j*2+offset,.6+j*.55,58,2,1.2+j*1.1,steel)
        for k in range(32):
            if k%8==0:continue
            prism(-76+1.77*k,-49+j*2+offset,1.47+j*1.1,1.32,.9,.59,paper if (k//4+j)%2 else color)
    for x in [-75,-48,-21]:
        rod((x,-41+offset,0),(x,-41+offset,10),.29,steel)
        rod((x,-41+offset,6),(x,-51+offset,10),.18,steel)
    box(-48,-46+offset,10,60,14,.51,color)
    detach(f"Circuit{i}Building0",((i-1)*420,0,0),cut)
    for k0,x in enumerate([20,36,52,68]):
        cut=len(v),len(f)
        box(x,-42+offset,3,15,14,6,steel)
        box(x,-42+offset,6,16,16,.6,paper)
        for k in range(11):prism(x,-49.12+offset,.32+k*.4,11,.19,.378,navy)
        for t in [-1,1]:box(x+t*6,-49+offset,2.7,.81,1.13,5.4,color)
        box(x,-42+offset,7.71,14,11,2.82,glass)
        box(x,-42+offset,9.18,15,12,.26,color)
        detach(f"Circuit{i}Building{k0+1}",((i-1)*420,0,0),cut)
        for t in range(-3,4):prism(x+t*2.27,-47.55+offset,7.68,.14,.15,2.8,rim)
    save('Circuit'+str(i),((i-1)*420,0,0))
def farm(i):
    entry(fern)
    for s in [-1,1]:
        prism(92*s,0,.016,150,200,.04,clay)
        for y in [-102,102]:
            for j in range(16):prism((17+j*10)*s,y,.88,.33,.33,1.76,teak)
            for z in [.65,1.36]:prism(92*s,y,z,150,.22,.22,cream)
        for j in range(12):
            x=(25+j*12)*s
            for y in [-71,-24,24,71]:
                box(x,y,.38,9,44,.94,fern if i else grain,.46)
                if i:
                    for off in [-16,-6,6,16]:
                        rod((x,y+off,0),(x,y+off,4),.42,teak)
                        loft([shell(z,w,w,y+off,w*.57) for z,w in [(2,.93),(3.65,3.47),(6,2.76),(7.8,.36)]],leaf if j%2 else fern)
                        for n in range(len(v)-32,len(v)):v[n]=(v[n][0]+x,*v[n][1:])
                else:
                    for k in range(-3,4):prism(x+k*1.22,y,.96,.68,43,.4,cream if k%2 else grain)
    cut=len(v),len(f)
    box(0,-23,4,23,32,8,brick if not i else paint)
    roof(0,-23,8.35,26,35,5,steel)
    for y in [-39.04,-6.96]:
        panel([(-11.5,y,7.98),(11.5,y,7.98),(0,y,12.91)],brick)
        for x in [-4,4]:
            box(x,y,3,7.7,.42,6,clay)
            for s in [-1,1]:rod((x+s*3.8,y-.23,.18),(x-s*3.8,y-.23,5.91),.17,cream)
        box(0,y,7.87,23,.44,.32,cream)
        box(0,y,9.61,3,.41,2.55,cream)
        box(0,y,9.61,2.45,.43,2,glass)
    for s in [-1,1]:
        for j in range(8):box(11.52*s,-37+4*j,4,.21,.23,8,cream)
    detach(f"Farm{i}Building0",((i-1)*420,440,0),cut)
    for s in [-1,1]:
        cut=len(v),len(f)
        x=9*s
        rod((x,11,0),(x,11,16),4,rim,16)
        for j in range(9):rod((x,11,2*j),(x,11,2*j+.16),4.13,steel,16)
        loft([[(x+r*cos(k*pi/8),11+r*sin(k*pi/8),z) for k in range(16)] for r,z in [(4.44,16),(.61,19)]],navy)
        detach(f"Farm{i}Building{1 if s<0 else 2}",((i-1)*420,440,0),cut)
        for j in range(4):rod((s*14,-27+j*3,1.32),(s*16,-27+j*3,1.32),1.32,grain,12)
    save('Farm'+str(i),((i-1)*420,440,0))
def airport():
    entry(amber)
    prism(0,0,.025,363,210,.06,steel)
    prism(0,60,.065,345,36,.04,coal)
    for x in range(-160,161,16):prism(x,60,.095,8,.45,.02,paper)
    for s in [-1,1]:
        prism(0,60+s*16,.096,343,.36,.02,paper)
        for j in range(11):prism(s*154,45+j*3,.095,19,1.5,.02,paper)
        for j in range(22):prism(-168+j*16,60+s*17,.21,.61,.42,.28,amber)
    for k0,x in enumerate([-125,-65,65,125]):
        cut=len(v),len(f)
        box(x,-6,7,46,44,14,fern)
        roof(x,-6,14.37,49,46,4,steel)
        panel([(x-23,-28.01,14),(x+23,-28.01,14),(x,-28.01,18)],fern)
        box(x,-28.1,6,40,.3,12,navy)
        for j in range(10):
            box(x-18+j*4,-28.36,6,.24,.19,12,rim)
            box(x-18+j*4,-28.32,10.53,3.75,.14,1.45,glass)
        prism(x,-28.34,1.21,40,.21,.49,amber)
        detach(f"AirfieldBuilding{k0*2}",(420,440,0),cut)
        cut=len(v),len(f)
        box(x,-80,5,38,18,10,cream)
        box(x,-80,10,39,19,.43,fern)
        for j in range(8):box(x-14+j*4,-89.14,6,2.5,.35,3,glass)
        detach(f"AirfieldBuilding{k0*2+1}",(420,440,0),cut)
        for s in [-1,1]:prism(x+s*19,-47,.084,.26,36,.03,grain)
    cut=len(v),len(f)
    box(0,8,12,10,10,24,cream)
    loft([shell(22,6,6,8,2),shell(27,8,8,8,2)],glass)
    for s in [-1,1]:
        for k in [-4,0,4]:rod((k,8+s*6,22),(k,8+s*8,27),.22,rim)
    for z in [22,27]:box(0,8,z,18,18,.72,steel)
    rod((0,8,27),(0,8,38),.21,paper)
    for z in [29,32,35]:rod((-3,8,z),(3,8,z),.13,brick)
    detach("AirfieldBuilding8",(420,440,0),cut)
    save('Airfield',(420,440,0))
for i in range(3):circuit(i)
for i in range(2):farm(i)
airport()
def vessel(name,stations):
    def row(y,w,k,z):
        return [(x*w,y,k+(z-k)*h) for x,h in [(-1,1),(-.78,.34),(-.21,0),(.21,0),(.78,.34),(1,1)]]
    loft([row(*p) for p in stations],paper if name=='Launch' else navy)
    loft([row(y,w*1.018,z-.14,z+.062) for y,w,k,z in stations],paint if name=='Launch' else amber)
    for s in [-1,1]:
        for a,b in zip(stations,stations[1:]):
            rod((s*a[1],a[0],a[3]),(s*b[1],b[0],b[3]),.036,black)
    if name=='Launch':
        for j in range(-9,10):prism(j*.104,-.65,.63,.099,3.78,.082,teak)
        for s in [-1,1]:
            box(s*.45,-2.85,.3,.51,.55,1.11,navy,.15)
            box(s*.45,-2.85,.81,.52,.57,.25,brick,.086)
            box(s*.92,-1,.86,.227,3.02,.46,paper,.11)
            box(s*.86,-1,1.05,.245,3.03,.122,paint,.053)
            for j in range(3):rod((s*(.91-j*.28),1.33+j*.66,.68),(s*(.91-j*.28),1.33+j*.66,1.04),.027,rim)
            rod((s*.91,1.33,1.04),(s*.35,2.65,1.04),.033,rim)
            rod((s*.35,2.65,1.04),(0,3.14,1.04),.033,rim)
            rod((s*.96,.68,.62),(s*.87,.4,1.41),.045,rim)
        loft([shell(.68,.96,.103,.68,.05),shell(1.41,.87,.046,.4,.03)],glass)
        box(0,-.54,.82,.66,.67,.43,navy,.09)
        box(0,-.88,1.12,.67,.17,.61,paper,.062)
        box(0,-1.94,.84,1.63,.63,.38,paper,.11)
        box(0,-2.29,1,1.63,.19,.58,paint,.071)
    else:
        loft([shell(.27,.44,.61,.97,.14),shell(.54,.34,.49,.86,.15),shell(.84,.29,.18,.61,.09)],paper)
        loft([shell(.21,.31,.72,-.46,.13),shell(.71,.22,.69,-.48,.12),shell(.79,.195,.29,-.82,.09)],black)
        rod((0,.63,.69),(0,.43,.98),.071,black)
        rod((-.41,.43,.98),(.41,.43,.98),.039,amber)
        rod((0,-1.38,.06),(0,-1.55,.06),.113,seal,12)
        for s in [-1,1]:
            box(s*.41,-.43,.32,.192,1.31,.065,tire)
            rod((s*.24,.43,.98),(s*.42,.43,.98),.051,black)
            rod((s*.3,-.98,.56),(s*.36,-.11,.32),.046,amber)
    save(name,(0,-345 if name=='Launch' else -353,0))
vessel('Launch',[(-2.68,1.04,-.44,.51),(-.2,1.22,-.62,.55),(1.2,1.1,-.39,.59),(1.9,.93,-.22,.65),(2.75,.46,.12,.74),(3.32,.05,.51,.79)])
vessel('Jet',[(-1.49,.48,-.14,.21),(-.6,.60,-.23,.24),(.66,.6,-.19,.29),(1.23,.41,.02,.37),(1.60,.09,.24,.42)])
def ellipse(y,w,h,z):
    return [(w*cos(t*pi/8),y,z+h*sin(t*pi/8)) for t in range(16)]
rows=[(-3.78,.04,.05,.25),(-2.89,.26,.32,.21),(-1.31,.54,.56,.08),(-1.12,.58,.59,.07),(-.88,.61,.63,.04),(.52,.72,.76,.03),(2.05,.67,.7,0),(2.21,.65,.68,0),(2.76,.61,.65,0),(2.97,.42,.43,0)]
for a,b,m in zip(rows,rows[1:],[amber,brick,navy,paper,brick,brick,paper,navy,amber]):loft([ellipse(*a),ellipse(*b)],m)
loft([ellipse(*v0) for v0 in [(-1.32,.02,.02,.46),(-.38,.51,.58,.61),(.46,.55,.59,.69),(.97,.5,.49,.67),(1.66,.01,.01,.57)]],glass)
for y,w,h,z in [(-.38,.51,.58,.61),(.46,.55,.59,.69)]:
    arc=ellipse(y,w,h,z)
    for a,b in zip(arc[:8],arc[1:9]):rod(a,b,.034,chrome)
for s in [-1,1]:
    def foil(x,y,w,z,h):
        return [(s*x,y+w*cos(k*pi/6),z+h*sin(k*pi/6)) for k in range(12)]
    wing=[(0,.4,1.09,-.17,.18),(3.25,.31,.89,.06,.14),(3.86,.25,.8,.12,.13),(4.07,.22,.78,.14,.12),(4.36,.18,.75,.17,.11),(5,.12,.59,.25,.09),(5.18,.1,.02,.28,.01)]
    for a,b,m in zip(wing,wing[1:],[brick,amber,navy,paper,brick,navy]):loft([foil(*a),foil(*b)],m)
    loft([foil(0,-2.96,.65,.28,.12),foil(1.72,-3.18,.37,.32,.082),foil(2,-3.18,.01,.34,.01)],brick)
    rod((s*.38,1,-.31),(s*.92,.97,-1.16),.063,steel)
    for rad,depth,m in [(.29,.11,tire),(.15,.12,rim)]:rod((s*(.94-depth),.97,-1.17),(s*(.94+depth),.97,-1.17),rad,m,16)
    for j,m in enumerate([paper,navy,amber]):rod((s*2.44,.33,.12),(s*2.44,.33,.19+j*.015),.48-j*.144,m,20)
loft([shell(.2,.15,.91,-3,.08),shell(1.34,.08,.49,-3.37,.05),shell(1.64,.037,.22,-3.48,.03)],brick)
save('Plane',(0,-363,2))
for j in range(3):
    t=tau*j/3
    for a,b,m in [(0,1.15,black),(1.15,1.35,amber)]:rod((a*cos(t),0,a*sin(t)),(b*cos(t),0,b*sin(t)),.086,m)
loft([ellipse(0,.28,.28,0),ellipse(.23,.21,.21,0),ellipse(.48,.031,.031,0)],brick)
save('Propeller',(0,-360,2))
exec(Path(__file__).with_name("flight_marina.py").read_text(encoding="utf-8-sig"))
exec(Path(__file__).with_name("heron_station.py").read_text(encoding="utf-8-sig"))
exec(Path(__file__).with_name("heritage.py").read_text(encoding="utf-8-sig"))
exec(Path(__file__).with_name("leisure_sets.py").read_text(encoding="utf-8-sig"))
exec(Path(__file__).with_name("interior_sets.py").read_text(encoding="utf-8-sig"))
exec(Path(__file__).with_name("collapse_parts.py").read_text(encoding="utf-8-sig"))
bpy.ops.export_scene.gltf(filepath=str(folder/'AvalonLocations.glb'),export_format='GLB')
for obj,loc in objects:obj.location=loc
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        area.spaces.active.shading.color_type='MATERIAL'
        area.spaces.active.region_3d.view_distance=1120
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(source/'AvalonLocations.blend'),compress=True)
