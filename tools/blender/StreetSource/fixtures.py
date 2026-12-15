"""Editable visitor furnishings, in metres. Separate objects and non-destructive edge finishes."""
from pathlib import Path
exec(Path(__file__).with_name('landmarks.py').read_text(encoding='utf8').split('# Eiffel Tower,')[0])
exec((base/'atelier.py').read_text(encoding='utf8'))
def save(name,edge=.009):
    finish(name,name,'',[],0,0)
    ob=B.data.objects[name]
    ob.location=((len(manifest)-1)%4*4,(len(manifest)-1)//4*3,0)
    if edge:
        mod=ob.modifiers.new('Edge highlights','BEVEL')
        mod.width=edge
        mod.segments=2
        mod.limit_method='ANGLE'
        mod.angle_limit=.6
        mod.use_clamp_overlap=False
def panel(w,d,z,h,c,y=0):
    box(0,y,z,w,d,h,c)
def mould(w,h,y,z,width,depth,c):
    for s in [-1,1]:
        box(0,y,z+s*(h-width)/2-width/2,w,depth,width,c)
        box(s*(w-width)/2,y,z-h/2+width,width,depth,h-width*2,c)
panel(3.42,.085,-1.07,2.14,'wood')
panel(3.31,.018,-1.025,2.05,'cream',-.05)
for w,h,y,r,d,c in [(3.45,2.17,-.043,.06,.12,'bronze'),(3.36,2.08,-.062,.043,.116,'gold'),(3.27,1.99,-.061,.047,.053,'wood'),(3.19,1.91,-.065,.026,.061,'gold')]:
    mould(w,h,y,0,r,d,c)
save('Gilt',.005)
panel(3.69,.29,0,3.42,'ink')
panel(3.82,.39,0,.17,'bronze')
panel(3.82,.39,3.37,.09,'gold')
save('Divider')
for post in [False,True]:
    if post:
        lathe(0,0,[(0,.25),(.055,.25),(.13,.12),(.17,.046),(1.22,.046)],'bronze')
        roundel(0,0,1.1,.064,.07,'gold')
    panel(.75,.085,1.14,.6,'ink')
    mould(.76,.61,-.046,1.44,.034,.038,'gold')
    save('Placard' if post else 'Plaque',.005)
panel(1.65,.61,.08,.48,'brick')
panel(1.56,.6,.03,.085,'bronze')
panel(1.79,.72,.54,.103,'cream')
panel(1.66,.61,.635,.02,'iron')
for s in [-1,1]:
    for j in range(13):box((j-6)*.12,.31*s,.14,.092,.046,.37,'wood')
save('Trough')
for clinic in [False,True]:
    panel(1.88,.12,.035,1.4,'iron',.21)
    for s in [-1,1]:
        box(s*.9,0,.04,.085,.62,1.4,'wood')
        box(s*.9,-.32,.08,.032,.021,1.32,'gold')
    for j in range(4):panel(1.91,.65,.07+j*.446,.052,'wood')
    for j,row in enumerate(['tooledvolumes','leafandvellum','silkandpaper!']):
        for i,ch in enumerate(row):
            x=(i-6)*.129
            h=.287+(ord(ch)%5)*.019
            z=.124+j*.446
            box(x,-.09,z,.121,.35,h,['brick','teal','ink','blue','leaf','bronze'][ord(ch)%6])
            for v in [.035,h-.048]:box(x,-.268,z+v,.118,.01,.014,'gold')
            box(x,-.267,z+h*.48,.079,.012,.046,'cream')
    panel(1.98,.69,1.45,.066,'bronze')
    if clinic:
        panel(.73,.065,.39,.73,'marble',-.36)
        mould(.75,.75,-.39,.755,.027,.044,'gold')
        panel(.53,.04,.68,.15,'red',-.406)
        panel(.15,.044,.49,.53,'red',-.406)
    save('Clinic' if clinic else 'Archive',.003)
panel(1.87,.47,.075,1.34,'iron',.095)
panel(1.95,.59,1.408,.071,'wood',.095)
panel(1.89,.54,.765,.082,'wood',-.23)
mould(1.72,.41,-.153,1.182,.025,.028,'gold')
for s in [-1,1]:
    lathe(s*.896,-.38,[(.02,.076),(.11,.084),(.16,.058),(.65,.046),(.76,.082)],'wood')
    box(s*.9,-.306,.82,.07,.362,.149,'iron')
for j in range(28):
    box((j-13.5)*.061,-.313,.85,.058,.344,.054,'marble')
    if j%7 in [0,1,3,4,5]:box((j-13)*.061,-.239,.901,.035,.194,.043,'ink')
for i in [-1,0,1]:box(i*.118,-.245,.075,.066,.236,.042,'gold')
save('Upright',.004)
for j in range(3):
    a=TAU*j/3
    sweep([(r*cos(a),r*sin(a),z,d) for r,z,d in [(.59,0,.054),(.57,.08,.054),(.3,.64,.032),(.29,.65,.056),(.06,1.15,.056)]],'bronze')
lathe(0,0,[(1.09,.19),(1.16,.19),(1.2,.08),(1.27,.1)],'slate')
panel(.62,.34,1.24,.175,'iron')
for s in [-1,1]:
    for a,b,r,t,c in [(-.44,-.34,.082,.082,'ink'),(-.34,-.28,.092,.1,'gold'),(-.28,.22,.11,.158,'blue'),(.22,.36,.17,.17,'bronze'),(.36,.37,.137,.137,'pool'),(-.449,-.44,.063,.063,'glass')]:
        sweep([(s*.182,a,1.395,r),(s*.182,b,1.395,t)],c,24)
save('Binoculars',.003)
for poster in [False,True]:
    panel(1.81,.84,.02,.1,'slate')
    panel(1.65,.69,.12,.822,'ink')
    for i in range(15):box((i-7)*.104,-.354,.16,.064,.033,.72,'blue')
    panel(1.84,.842,.92,.064,'bronze')
    panel(1.87,.86,.98,.062,'slate')
    panel(1.68,.144,1.036,.737,'ink',.245)
    mould(1.66,.72,.169,1.4,.032,.039,'gold')
    if not poster:
        panel(1.51,.022,1.124,.537,'blue',.155)
        for j,sz in enumerate([.21,.37,.32,.25,.42,.17,.25,.41,.47,.34,.24,.32]):
            box((j-5.5)*.118,.132,1.146,.071,.022,sz,'ice' if j%3 else 'gold')
    for j in range(6):
        x=(j-2.5)*.238
        roundel(x,-.221,1.041,.083,.026,'iron')
        roundel(x,-.221,1.067,.062,.021,'ice' if j%2 else 'gold')
    save('Reader' if poster else 'Console',.004)
box(0,0,-.5,1,1,1,'ice')
save('Pane',0)
# Stair components share a unit bounding volume for the parametric stair layout.
panel(1,1,-.5,1,'slate')
save('Landing',.036)
panel(1,1,-.5,.91,'stone')
panel(.99,.98,.41,.09,'cream')
for u in [-.415,-.344]:box(u,0,.498,.032,.94,.009,'bronze')
save('Tread',.003)
lathe(0,0,[(-.5,.49),(-.43,.49),(-.38,.34),(.34,.34),(.4,.48),(.5,.48)],'slate',10)
save('Spindle',0)
sweep([(-.5,0,0,.5),(.5,0,0,.5)],'wood',12)
save('Handrail',0)
# Tabletop sporting pieces
lathe(0,0,[(-.175,.45),(-.135,.5),(.135,.5),(.175,.45)],'ink',36)
roundel(0,0,.175,.38,.01,'slate',36)
roundel(0,0,.185,.31,.011,'ink',36)
save('Puck',0)
lathe(0,0,[(-.1,.13),(-.06,.38),(-.035,.5),(.035,.5),(.06,.38),(.1,.13)],'bronze',36)
roundel(0,0,.098,.14,.016,'gold',32)
roundel(0,0,.113,.083,.012,'iron',24)
save('Discus',0)
# Truncate a Blender icosahedron for stitched black pentagons and white hexagons.
bm=bmesh.new()
bmesh.ops.create_icosphere(bm,subdivisions=1,radius=.56)
def split(a,b):return tuple(a.co.lerp(b.co,1/3))
for face in bm.faces:
    ring=[]
    for edge in face.loops:
        a=edge.vert;b=edge.link_loop_next.vert
        ring.extend([split(a,b),split(b,a)])
    solid(ring,[tuple(range(6))],'snow')
for v in bm.verts:
    axis=v.co.normalized();u=axis.orthogonal().normalized();w=axis.cross(u)
    ring=[split(v,e.other_vert(v)) for e in v.link_edges]
    ring.sort(key=lambda p:math.atan2(w.dot(Vector(p)),u.dot(Vector(p))))
    solid(ring,[tuple(range(5))],'ink')
bm.free()
save('Football',0)
sweep([(0,y,0,r) for y,r in [(-.5,.017),(-.29,.057),(.26,.066),(.4,.059),(.48,.031),(.5,.008)]],'marble')
for s in [-1,1]:
    for wing,h,c in [([(.03,.14),(.48,-.11),(.48,-.17),(.03,-.05)],.016,'ice'),([(.02,-.32),(.2,-.46),(.2,-.51),(.02,-.42)],.029,'red')]:
        loft([(s*x,y,h) for x,y in wing],[(s*x,y,h+.02) for x,y in wing],c)
    sweep([(s*.22,-.099,-.027,.034),(s*.22,.046,-.027,.043)],'blue')
box(0,.346,.054,.09,.061,.015,'glass')
save('Airliner',.003)
# Foreground reef silhouettes for the feeding activity
for u,v,t,h in [(-4.25,0,.6,.97),(-3.79,.22,2.7,.57),(-2.76,.35,1.3,.45),(-1.05,.32,2.5,.27),(1.85,0,1.8,.49),(3.78,.15,2.2,.58),(4.39,0,1.4,1.08)]:
    coral(u,v,t,h)
    lathe(u,v,[(0,.64*h),(.22,.44*h),(.31,.26*h)],'teal',9)
save('Reef',0)
B.ops.wm.save_as_mainfile(filepath=str(base/'Fixtures.blend'))
for ob in B.context.scene.objects:ob.location=(0,0,0)
B.ops.export_scene.gltf(filepath=str(base/'Fixtures.glb'),export_format='GLB',export_apply=True,export_yup=True)
