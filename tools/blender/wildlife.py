"""New Avalon Wildlife • Blender 4.5. Metres, north +Y. Run from project root."""
from pathlib import Path
exec(Path(__file__).with_name('billa_fittings.py').read_text(encoding='utf8'))
import json
random.seed(133)
ink,ivory,russet,honey,umber,slate,blue,rose,stone,moss,olive,pool,clay,fern=[m(k,c) for k,c in zip(
 'Onyx Ivory Rust Honey Umber Slate Azure Rose Granite Moss Olive Lagoon Clay Fern'.split(),
 '191b22 ffeccc b74621 e49b39 593327 68707c 2162be e6476b 858e91 245d37 798644 209499 b56847 45984f'.split())]
book=dict(animals={},clips={},lots={},walls=[],zoo=[],herds={})
def egg(x,y,z,w,d,h,c):
    loft([[(x+w*k*cos(i*pi/4),y+d*k*sin(i*pi/4),z+h*a) for i in range(8)] for a,k in [(-.96,.23),(-.38,.95),(.35,1),(.93,.43)]],c)
def spike(a,b,r,t,c,n=7):
    axis=(Vector(b)-Vector(a)).normalized()
    u=axis.orthogonal().normalized()
    w=axis.cross(u)
    loft([[Vector(p)+k*(u*cos(i*tau/n)+w*sin(i*tau/n)) for i in range(n)] for p,k in [(a,r),(b,t)]],c)
def link(points,width,c):
    for a,b,ra,rb in zip(points,points[1:],width,width[1:]):spike(a,b,ra,rb,c)
def joint(name,at=(0,0,0),parent=None):
    obj=finish(code+name)
    obj.parent=parent
    obj.location=at
    return obj
def patch(x,y,z,w,d,h,c):
    egg(x,y,z,w,d,h,c)
# shoulder height, torso length, half-width and depth, muzzle, ear and neck proportions
specs=[
 ('Tiger',honey,1.04,1.55,.32,.38,.32,.12,.22),('Jaguar',gold,.84,1.32,.29,.34,.29,.11,.2),
 ('Lion',straw,1.13,1.71,.35,.44,.36,.13,.22),('SnowLeopard',stone,.72,1.11,.22,.27,.24,.09,.16),
 ('Zebra',ivory,1.46,1.64,.34,.47,.45,.21,.65),('Giraffe',straw,2.75,1.93,.46,.6,.55,.22,1.91),
 ('Elephant',slate,2.67,3.43,.93,1.15,.51,.63,.12),('Rhino',stone,1.58,2.62,.68,.73,.54,.18,.14),
 ('Hippo',m('Plumhide','765453'),1.38,2.66,.8,.74,.61,.09,.08),('Tapir',umber,1.01,1.48,.38,.44,.37,.13,.22),
 ('Capybara',shade,.58,.89,.23,.25,.21,.07,.08),('Boar',dark,.79,1.23,.31,.34,.31,.13,.07),
 ('RedPanda',russet,.37,.57,.16,.17,.15,.085,.05),('Panda',ivory,.83,1.22,.37,.4,.24,.13,.09),
 ('Anteater',stone,.72,1.13,.27,.29,.59,.071,.12),('Bison',umber,1.65,2.37,.59,.68,.44,.14,.1),
 ('Gazelle',reed,.96,.97,.19,.24,.24,.16,.41),('Okapi',dark,1.54,1.63,.31,.44,.39,.21,.61),
 ('Camel',reed,1.8,1.95,.38,.5,.39,.15,.82),('Llama',linen,1.14,1.21,.29,.37,.24,.23,.61),
 ('Wolf',slate,.78,1.07,.22,.28,.29,.19,.22),('Fox',russet,.44,.67,.13,.16,.17,.12,.1),
 ('Lemur',stone,.31,.47,.11,.13,.13,.06,.08),('Howler',dark,.44,.57,.16,.18,.12,.062,.1),
 ('Tortoise',olive,.35,.92,.37,.23,.14,.028,.01),('Caiman',moss,.32,1.84,.34,.19,.64,.033,.02),
 ('Deer',shade,1.08,1.27,.24,.32,.28,.19,.39),('Bear',umber,1.19,1.72,.49,.54,.34,.13,.19)]
cats=['Lion','Jaguar','Tiger','SnowLeopard']
grazers=['Giraffe','Camel','Llama','Gazelle','Okapi','Deer','Zebra']
for code,c,H,L,W,D,M,E,N in specs:
    hip=H-D*.67
    rept=code in ('Tortoise','Caiman')
    S=W*.81
    neck=L*.36
    egg(0,0,0,W,L*.59,D,c)
    if code=='Bison':egg(0,L*.25,D*.5,W*1.09,L*.39,D,dark)
    if code=='Camel':egg(0,-.24,.45,.32,.54,.49,c)
    if code=='Panda':egg(0,.33,0,.389,.26,.41,ink)
    if code=='Tapir':egg(0,-.25,0,.39,.46,.455,ivory)
    if code=='Tortoise':
        egg(0,0,.1,.394,.558,.285,dark)
        for i in range(9):egg(.27*cos(i*tau/9),.36*sin(i*tau/9),.225,.123,.17,.106,olive)
        egg(0,0,.33,.18,.27,.078,reed)
    for side in [-1,1]:
        if code in ['Tiger','Zebra']:
            for j in range(12):
                t=j/12-.47
                x=side*W*math.sqrt(1-(t/.59)**2)
                spike((x*.68,L*t,D*.81),(x*.98,L*t+.078,-D*.48),.067,.013,ink)
                spike((0,L*t-.05,D*.94),(x*.8,L*t,D*.62),.068,.04,ink)
        if code in ['Giraffe','Jaguar','SnowLeopard','Deer']:
            for j in range(7):
                t=(j-3)/8
                for k in [-1,0,1]:
                    r=.115 if code=='Giraffe' else .037
                    egg(side*W*(.99-1.4*t*t-.12*abs(k)),L*t+.04*k,D*k*.5,r*.55,r,r,umber if code=='Giraffe' else ivory if code=='Deer' else ink)
        if code=='Anteater':spike((side*.25,.3,.12),(side*.23,-.3,-.17),.13,.025,ink)
    if code=='Caiman':
        for j in range(12):
            for side in [-1,1]:spike((side*.1,j*.134-.77,.14),(side*.1,j*.134-.82,.235),.071,.005,olive)
    basebody=joint('Body',(0,0,hip))
    rise=N+D*.37
    length=L*.26
    spike((0,0,0),(0,length,rise),W*.83,W*.47,c)
    if code=='Giraffe':
        for j in range(9):
            for side in [-1,1]:egg(side*(.33-.014*j),j*.063,j*.242,.06,.138,.1,umber)
    if code in ['Zebra','Giraffe']:spike((0,-.19,.11),(0,length-.12,rise),.145,.09,ink)
    if code=='Lion':egg(0,.22,.16,.49,.47,.59,umber)
    necknode=joint('Neck',(0,neck,0),basebody)
    width=W*(.75 if code!='Caiman' else .69)
    height=width*(.54 if rept else 1.04)
    egg(0,0,0,width,width*1.11,height,c)
    nose=ink if code in cats+['Wolf','Fox','Lemur','Panda','Bear','RedPanda'] else c
    muzzle=width*(1.08 if code in ['Hippo','Caiman'] else .67)
    spike((0,0,0),(0,M,-height*.26),height*.74,height*.24 if code=='Anteater' else height*.52,c)
    if code!='Anteater':egg(0,M*.81,-height*.24,muzzle,M*.43,height*.56,ivory if nose==ink else c)
    if nose==ink:egg(0,M*1.21,-height*.07,width*.34,M*.14,height*.19,ink)
    for side in [-1,1]:
        if code=='Elephant':egg(side*.71,-.21,0,.55,.13,.73,stone)
        elif not rept:
            spike((width*.57*side,0,height*.53),(side*width*.93,-E*.33,height*.74+E),E*.62,E*.07,c if code not in ['Panda','Lemur'] else ink)
            if code in cats+['Bear','Panda']:egg(side*width*.72,0,height*.92,E*.78,E*.57,E*.81,ink)
        if code in ['RedPanda','Lemur','Panda']:
            egg(side*width*.58,width*.72,height*.23,width*.47,width*.32,height*.39,ink if code!='RedPanda' else ivory)
        egg(side*.65*width,.78*width,.31*height,width*.17,width*.17,width*.17,ink)
        egg(side*.68*width,.92*width,.39*height,width*.047,width*.048,width*.047,linen)
        if code in ['Giraffe','Gazelle','Deer','Okapi']:
            h={'Giraffe':.35,'Gazelle':.46,'Deer':.55,'Okapi':.15}[code]
            spike((side*width*.42,0,height*.77),(side*width*.88,-h*.42,height+h),width*.2,.018,umber)
            if code=='Deer':
                for j in range(3):spike((side*width*(.52+j*.13),-.07*j,height+j*.13),(side*.23,.09,height+.26+j*.12),.028,.004,ivory)
        if code in ['Boar','Bison','Elephant']:
            x=side*width*.78
            link([(x,.22*M,-height*.32),(x*1.18,.97*M,-height*.72),(x*1.36,M*1.64,-height*.1)],[width*.22,width*.16,.006],ivory)
    if code=='Rhino':spike((0,.51,.06),(0,.76,.6),.17,.014,ivory)
    if code=='Tapir':spike((0,.36,.01),(0,.58,-.2),.11,.05,dark)
    head=joint('Head',(0,length,rise),necknode)
    if code=='Elephant':
        link([(0,0,0),(0,.2,-.55),(0,.29,-1.21),(0,.58,-1.52),(0,.91,-1.45)],[.22,.16,.13,.105,.09],slate)
        joint('Trunk',(0,.54,-.1),head)
    for front in [-1,1]:
        for side in [-1,1]:
            key=('F' if front>0 else 'B')+('L' if side<0 else 'R')
            r=min(hip*.24,W*(.47 if code in ['Elephant','Rhino','Hippo'] else .31))
            bend=front*hip*.13
            coat=ink if code in ['Panda','RedPanda'] else c
            spike((0,0,.04),(side*r*.2,bend,-hip*.49),r*1.47,r*.77,coat)
            egg(0,0,-hip*.12,r*1.43,r*1.6,hip*.34,coat)
            upper=joint(key,(side*S*.79,L*.35*front,0),basebody)
            spike((0,0,0),(0,-bend,-hip*.435),r*.81,r*.63,coat)
            egg(0,-bend+r*.34,-hip*.445,r*.98,r*1.37,hip*.069,ink if code in grazers else coat)
            if code in ['Okapi','Zebra']:
                for j in range(4):disk(0,-bend*j*.22,-hip*j*.1,r*.83,.06,ivory if j%2 else ink)
            joint(key+'Foot',(side*r*.2,bend,-hip*.49),upper)
    tail=L*(1.2 if code in ['Lemur','Howler','Caiman'] else .79 if code in cats+['Fox','Wolf','Anteater'] else .38)
    r=W*(.68 if code in ['Fox','Wolf','Anteater','Caiman'] else .129)
    for j in range(10):
        def pt(t):return (0,-tail*t,-min(hip*.81,tail*.51)*sin(t*2.12))
        col=ivory if (code=='Lemur' and j%2 or code=='Fox' and j>7) else ink if code=='Lemur' else c
        spike(pt(j*.1),pt((j+1)*.1),r*(1-j*.069),r*(.93-j*.069),col)
    if code in ['Giraffe','Lion','Zebra']:egg(*pt(1),.071,.12,.12,dark)
    joint('Tail',(0,-.49*L,.05),basebody)
    book['animals'][code]=[hip,L,code in grazers,rept]

# Bill, primary feathers, wing bars, fan tails, bibs and feet.
birds=[('Cardinal',red,ink,.26),('BlueJay',blue,ivory,.32),('Finch',gold,ink,.18),('Robin',slate,russet,.27),('Sparrow',shade,straw,.19),('Starling',ink,aqua,.24),('Dove',stone,ivory,.32),('Crow',ink,black,.51),('Gull',linen,slate,.61),('Tern',ivory,ink,.39),('Pelican',linen,umber,1.31),('Cormorant',ink,amber,.87),('Puffin',black,ivory,.36),('Macaw',red,blue,.87),('Toucan',ink,gold,.59),('Ibis',rose,red,.73)]
for code,c,trim,L in birds:
    water=code in ['Gull','Tern','Pelican','Cormorant','Ibis']
    wing=L*(1.28 if water else .89)
    hip=L*(.33 if code=='Ibis' else .203)
    egg(0,0,0,.168*L,.342*L,.16*L,c)
    egg(0,.113*L,-.046*L,.151*L,.271*L,.128*L,ivory if code in ['Toucan','Pelican','Puffin'] else trim)
    for s in [-1,1]:
        spike((0,-.17*L,0),(s*.085*L,-L*(.86 if code=='Macaw' else .58),.035*L),.057*L,.039*L,c)
    body=joint('Body',(0,0,hip))
    egg(0,0,0,.143*L,.143*L,.15*L,c)
    b=.53 if code in ['Pelican','Toucan'] else .32 if water else .248
    bill=ink if code in ['Crow','Ibis','Cormorant'] else amber
    spike((0,.083*L,0),(0,b*L,-.03*L),L*(.103 if code in ['Toucan','Puffin'] else .047),.008*L,bill)
    if code=='Pelican':egg(0,.31*L,-.057*L,L*.065,L*.21,L*.086,straw)
    if code in ['BlueJay','Cardinal']:spike((0,0,.11*L),(0,-.13*L,.23*L),.091*L,.002,c)
    for s in [-1,1]:
        egg(s*.115*L,.066*L,.041*L,.033*L,.028*L,.031*L,ivory)
        egg(s*.129*L,.076*L,.041*L,.025*L,.026*L,.024*L,seal)
    joint('Head',(0,.25*L,.157*L),body)
    for s,side in [(-1,'L'),(1,'R')]:
        link([(0,0,0),(0,-.05*L,-hip*.54),(0,.04*L,-hip*.95),(0,.14*L,-hip*.97)],[L*.019,L*.018,L*.014,L*.01],amber)
        joint('Foot'+side,(s*.064*L,0,0),body)
        egg(s*wing*.22,0,0,.28*wing,.175*L,.051*L,trim if water else c)
        jointwing=joint('Wing'+side,(s*.104*L,0,.065*L),body)
        for j in range(7):
            spike((0,L*(.114-.039*j),0),(s*wing*(.53-j*.043),L*(-.05-.048*j),-.021*L),L*.049,L*.017,ink if j<2 and code!='Macaw' else trim)
        joint('Tip'+side,(s*wing*.419,0,0),jointwing)
    book['animals'][code]=[hip,L,False,False,'bird']
# Bake reusable joint rotation channels from Blender's evaluated F-curves.
rig=bpy.data.objects.new("MotionStudy",None)
scene.collection.objects.link(rig)
channels=['stride','knee','bob','head','turn','tail','wing','wrist','tuck','fold','reach']
profiles={
 'walk':[.54,.58,.042,.08,.07,.35,0,0,0,1,0],
 'run':[.93,1.02,.095,.13,.04,.51,0,0,0,1,0],
 'rest':[0,0,.008,.06,.17,.09,0,0,0,1,.31],
 'look':[0,0,.013,.077,.63,.35,0,0,0,1,-.09],
 'graze':[0,0,.016,.13,.14,.25,0,0,0,1,1.16],
 'peck':[0,0,.045,.42,.04,.18,0,0,0,1,.86],
 'fly':[0,0,.025,.032,.04,0,1.06,.62,1,0,0],
 'glide':[0,0,.012,.051,.14,0,.12,.088,1,0,0],
 'land':[0,0,.026,.05,.13,0,1.26,.67,.18,0,.14],
 'deliver':[0,0,.041,.33,.1,0,0,0,0,1,.61],
 'beg':[0,0,.083,.37,.08,0,.28,.2,0,.68,-.78]}
for k,(action,values) in enumerate(profiles.items()):
    start=k*36+1
    scene.timeline_markers.new(action,frame=start)
    for frame in range(0,33,4):
        t=frame*tau/32
        waves=[sin(t),max(0,-cos(t)),abs(cos(t)),cos(t*2),sin(t),sin(t+.6),sin(t),sin(t-.97),1,1,1]
        for key,a,b in zip(channels,values,waves):
            rig[key]=float(a*b)
            rig.keyframe_insert(data_path='["'+key+'"]',frame=start+frame)
    frames=[]
    for frame in range(32):
        scene.frame_set(start+frame)
        frames.append([round(rig[key],5) for key in channels])
    book['clips'][action]=frames
scene.frame_start=1
scene.frame_end=start+32
scene.frame_set(1)
exec(Path(__file__).with_name('wild_habitats.py').read_text(encoding='utf-8-sig'))
bpy.ops.export_scene.gltf(filepath=str(folder/'Wildlife.glb'),export_format='GLB',export_animations=False)
(folder/'Wildlife.json').write_text(json.dumps(book,separators=(',',':')))
for i,key in enumerate(book['animals']):
    ob=scene.objects[key+'Body']
    ob.location.x=6*(i%7)
    ob.location.y=6*(i//7)
# Editable linked scenery in separate collections. Export happens before layout
# to keep GLB to one copy per mesh and use the same precision as the game.
assets={o.name:o for o in scene.objects}
for area,rows in book['lots'].items():
    group=bpy.data.collections.new(area.title()+' • layout')
    scene.collection.children.link(group)
    x0,y0={'zoo':(0,-400),'jungle':(-650,460),'reserve':(500,460)}[area]
    ground=assets[area.title()+'Ground']
    ground.location=(x0,y0,0)
    for key,x,z,size,y,angle in rows:
        ob=bpy.data.objects.new(key+' instance',assets[key].data)
        ob.location=(x+x0,y0-z,y)
        ob.scale=(size,)*3
        ob.rotation_euler.z=angle
        group.objects.link(ob)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(source/'Wildlife.blend'),compress=True)
