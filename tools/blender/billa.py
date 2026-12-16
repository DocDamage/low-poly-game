from pathlib import Path
exec(Path(__file__).with_name('billa_fittings.py').read_text(encoding='utf-8-sig'))
# Service areas and oceanfront pavilions.
for kind in ['Lobby','Cafe','Spa','Chapel','BeachHouse']:
    plank(0,0,1.3,14,11)
    for x in [-6.35,6.35]:
        for y in [-4.8,0,4.8]:post(x,y,1.28,4.2)
        for y in [-4.8,4.8]:slab(0,y,5.25,13,.32,.32,wood)
    roof(7.6,6,5.45,4.1)
    if kind in ['Lobby','Cafe']:
        counter(6)
        for i in range(-2,3):
            disk(i*1.1,0,4.74,.31,.6,reed)
            disk(i*1.1,0,4.65,.22,.12,white)
        for x in [-4.72,4.72]:
            for y in [-3,2.5]:
                disk(x,y,1.3,.14,.83,wood)
                disk(x,y,2.13,.94,.1,pale)
                for j in [-1,1]:disk(x+1.24*j,y,1.3,.37,.53,aqua)
                for j in [-1,1]:disk(x+.5*j,y,2.24,.21,.03,linen)
    if kind in ['Spa','BeachHouse']:
        for x in [-5,-3,3,5]:lounger(x,1,1.3,aqua)
        for x in [-6.2,6.2]:
            for j in range(-20,21):slab(x,j*.22,3,.11,.14,3.4,deck)
        for y in [-4.8,4.8]:
            for x in [-4,4]:slab(x,y,3,4,.13,3.4,linen)
    if kind=='Chapel':
        slab(0,0,1.315,2,10,.028,melon)
        for x in [-3,3]:
            for y in [-3,-1,1,3]:
                box(x,y,1.6,3,.75,.6,wood)
                box(x,y,1.96,3,.76,.13,linen)
    template(kind)
for x in [-1,1]:lounger(x,0,0,melon)
disk(0,0,0,.058,2.6,wood)
for i in range(12):
    a=i*tau/12
    b=(i+1)*tau/12
    panel([(0,0,2.96),(2*cos(a),2*sin(a),2.29),(2*cos(b),2*sin(b),2.29)],linen if i%2 else aqua)
template('Cabana')
plank(0,0,1.3,3.35,4.1)
for x in [-1.59,1.59]:
    post(x,0,-.65,2.7)
    disk(x,0,2.06,.113,.23,white)
    disk(x,0,2.29,.145,.07,dark)
template('Pier')
# Export plan in the same coordinates as the Blender scene.
plan={'floor':[],'solid':[],'poi':[],'suites':[],'crew':[]}
def rect(k,x,y,w,d,a=0):plan[k].append([x,y,w*.5,d*.5,a])
def solid(x,y,w,d,a=0):rect('solid',x,y,w,d,a)
def floor(x,y,w,d,a=0):rect('floor',x,y,w,d,a)
def poi(label,x,y,job):plan['poi'].append([label,x,y,job])
for name,key,x,y,job in [
 ('Check-Inn','Lobby',0,-16,'desk'),('The Non-Inclusive','Cafe',-38,-16,'dinner'),
 ('Spa La Debt','Spa',-109,-16,'spa'),('Baggage Claim Bar','Cafe',39,-16,'juice'),
 ('Till Debt Do Us Part','Chapel',109,-16,'chapel'),('Pearl Lab','Lobby',-146,-16,'reef'),
 ('Paddle & Pay','Lobby',146,-16,'kayak'),('Sunset Club','Cafe',0,-56,'dance')]:
    place(key,x,y)
    floor(x,y,14,11)
    poi(name,x,y-2,job)
    if key in ['Cafe','Lobby']:
        solid(x,y,6.2,1)
        plan['crew'].append([x,y+1.1])
        for i in [-1,1]:
            for j in [-3,2.5]:solid(x+4.72*i,y+j,3.4,1.86)
    elif key=='Spa':
        for i in [-5,-3,3,5]:solid(x+i,y+1,.88,2)
    else:
        for i in [-3,3]:
            for j in [-3,-1,1,3]:solid(x+i,y+j,3,.78)
for side in [-1,1]:
    for i in range(5):
        x=side*(52+22*i)
        place('BeachHouse',x,-52)
        floor(x,-52,14,11)
        plan['suites'].append([x,-52,0])
        for k in [-5,-3,3,5]:solid(x+k,-51,.88,2)
    for i in range(18):
        x=side*(6+i*8.9)
        if abs(abs(x)-91)<5:continue
        place('Cabana',x,-4,.95)
        solid(x,-4,3,2)
    for i in range(5):
        place('Cabana',side*15,-41+i*6,.95)
        solid(side*15,-41+i*6,3,2)
for i in [-1,1]:
    slab(12*i,-32,1,.4,21,.3,linen)
    slab(0,-32+i*10.5,1,24,.4,.3,linen)
slab(0,-32,1.01,23.7,20.7,.15,sky)
for x in range(-9,10,3):slab(x,-32,1.09,.05,20,.02,aqua)
poi('Infinite Fees Pool',0,-26,'pool')
finish('Infinity')
def pier(x,y,a):
    place('Pier',x,y,0,a)
    floor(x,y,3.4,4.2,a)
def house(x,y,a,side):
    angle=a-side*pi/2
    cx=x+side*11*cos(a)
    cy=y+side*11*sin(a)
    place('Lagoon' if len(plan['suites'])%3 else 'Hibiscus',cx,cy,0,angle)
    plan['suites'].append([cx,cy,angle])
    def local(u,t):return cx+u*cos(angle)-t*sin(angle),cy+u*sin(angle)+t*cos(angle)
    floor(*local(0,1),9,13,angle)
    floor(*local(0,-7.6),2,4.6,angle)
    for j in [-1,1]:
        solid(*local(j*3.76,0),.24,7.6,angle)
        for t in [-3.75,3.75]:solid(*local(j*2.77,t),2,.22,angle)
    for u,t,w,d in [(-2.4,0,2.3,2.65),(2.94,0,1.14,3.1),(-2.15,5.65,2.2,2),(2.3,5.7,2.8,1.4)]:
        solid(*local(u,t),w,d,angle)
for sign in [-1,1]:
    x,y=91*sign,-9
    for j in range(17):
        a=sign*.19*sin(j*.2)
        pier(x,y,a)
        if j in [5,9]:house(x,y,a,sign)
        x-=3.92*sin(a);y+=3.92*cos(a)
    for branch in [-1,1]:
        u,t=x,y
        for j in range(34):
            a=branch*(1.12-.024*j)+sign*.12
            if branch==sign:a=branch*(.89-.025*j)
            pier(u,t,a)
            if j in [6,10,14,18,22,26,30]:
                for side in [-1,1]:house(u,t,a,side)
            u-=3.92*sin(a);t+=3.92*cos(a)
# Lagoon, island and reef shelf.
# Sloping coral berm, with inlets separating the terminal palms.
slab(0,-39,.14,366,82,1.6,sand)
for end in [-1,1]:
    for j in range(15):
        oval(end*(181+4*cos(j*.47)),-78+j*5.5,-.74,9+6*sin(j*.24),12,1.66,sand)
        oval(end*(181+4*cos(j*.47)),-78+j*5.5,-.2,6,6,2.42,forest)
for i in range(80):
    x=-180+i*4.55
    if abs(x-146)<7 or abs(abs(x)-91)<5:continue
    oval(x,1,-1.88,9,5.5+2.6*cos(i*.41),2.76,sand)
    oval(x,-79,-1.05,10,8+3*cos(i*.39),1.85,sand)

for side in [-1,1]:
    for i in range(42):
        oval(side*(i*4.3),-1,-.96,7,4+2*cos(i*.42),1.84,sand)
    for j in range(6):
        if side<0:continue
        oval(side*(57+j*20),-37,.79,8,4.2,.34,sky)
finish('Motu')
for j in range(250):
    x=R(-179,179)
    y=random.choice([R(-79,-65),R(-77,-64),R(-44,-31),R(-12,-10)])
    if abs(x)<23 or abs(abs(x)-91)<4 or (x< -50 and -38<y< -26):continue
    place('Palm'+str(j%3),x,y,.91,R(0,tau),R(.65,1.36))
    solid(x,y,.48,.48)
for i in range(310):
    x=R(-194,194)
    y=R(-87,-71)
    oval(x,y,1,R(2,7),R(3,7),R(2,6),random.choice([forest,leaf,lime]))
for i in range(130):
    x=R(-177,177)
    y=random.choice([-26,-45,-61])
    if abs(x)<23 or abs(abs(x)-91)<6:continue
    for j in range(4):
        oval(x+j*.46,y+sin(j+i)*.38,1.08,.95,.74,R(.43,1.28),random.choice([leaf,lime,forest]))
    if i%4==0:place('Palm'+str(i%3),x,y,.92,i,.84)
    if i%3==0:
        for j in range(8):oval(x+R(-.4,1.6),y+R(-.52,.52),R(1.34,1.87),.15,.15,.17,melon)
finish('Windbreak')
for i in [-1,1]:
    for j in range(14):
        oval(i*R(200,325),R(-40,400),-3,R(18,54),R(14,39),R(6,20),forest)
finish('Islets')

# Stacked volcanic crags with deeply cut vertical ravines.
rock=m('Basalt','435667')
haze=m('Crag','395c64')
for i,(x,y,h,w) in enumerate([(-470,590,102,211),(-315,640,183,203),(-159,605,219,167),(-55,625,352,179),(41,640,260,197),(147,610,165,174),(298,624,130,188),(452,610,95,145)]):
    ribs=[R(.8,1.1) for _ in range(53)]
    rings=[]
    for t,r in [(-.04,1.55),(.08,1.27),(.29,.83),(.42,.63),(.66,.42),(.9,.302),(.985,.22),(1,.13)]:
        rings.append([(x+h*.11*t+w*r*ribs[j]*cos(j*tau/53),y+w*r*ribs[j]*sin(j*tau/53),h*(t+R(-.035,.035))) for j in range(53)])
    for level in range(7):
        for j in range(53):
            k=(j+1)%53
            panel([rings[level][j],rings[level][k],rings[level+1][k],rings[level+1][j]],random.choice([forest,forest,leaf] if level<3 else [haze,rock,forest] if level<6 else [forest,leaf]))
    panel(rings[-1],forest)
finish('MountOverdraft')
# Bake lagoon colours directly into the mesh, including dark coral heads.
sea=material('Lagoon depth','ffffff',.09,.26)
mat=mats[sea]
attr=mat.node_tree.nodes.new('ShaderNodeVertexColor')
attr.layer_name='Depth'
mat.node_tree.links.new(attr.outputs[0],mat.node_tree.nodes.get('Principled BSDF').inputs[0])
values=[]
n=241
for i in range(n):
    y=-148+i*2
    y+=max(0,y-260)**2*.16-max(0,-95-y)**2*.31
    for j in range(n):
        x=-240+j*2
        x+=math.copysign(max(0,abs(x)-195)**2*.53,x)
        v.append((x,y,0))
        t=min(1,max(0,(y+7)/207+.09*noise.noise(Vector((x*.041,y*.041,0)))))
        reef=noise.noise(Vector((x*.147,y*.147,2)))
        tint=Vector((.115,.78,.68)).lerp(Vector((.001,.25,.36)),min(1,t**.57))
        tint=tint.lerp(Vector((.005,.126,.24)),min(1,max(0,(abs(x)-170)/147,(y-160)/195,(-y-60)/95)))
        tint*=1+.15*reef-.51*max(0,(reef-.35)*2)
        values.append((*tint,1))
        if i*j:
            a=i*n+j
            f.append((a-n-1,a-n,a,a-1));idx.append(sea)
lagoon=finish('LagoonShelf')
layer=lagoon.data.color_attributes.new(name='Depth',type='FLOAT_COLOR',domain='POINT')
for p,val in zip(layer.data,values):p.color=val
slab(0,0,-4,2400,2400,.18,m('Pacific','146184'))
finish('Pacific')
for i in range(4700):
    x,y=R(-210,210),R(3,273)
    a=R(.09,.86)
    panel([(x-a,y,.023),(x,y-.053,.023),(x+a*.4,y+.043,.023)],random.choice([linen,sky,sky]))
finish('Glints')
# Touring kayak and the three marked reef buoys.
loft([[(1.98*cos(i*tau/24)*w,.41*sin(i*tau/24)*w,h) for i in range(24)] for w,h in [(.65,-.18),(1,.13),(.95,.21)]],melon)
oval(0,0,.21,.64,.32,.025,dark)
rod((-.45,-1,.24),(.45,1,.24),.028,chrome)
for side in [-1,1]:oval(.45*side,side,.24,.12,.28,.054,amber)
template('Canoe')
place('Canoe',146,7,.08)
poi('Lagoon kayak',146,7,'launch')
for i,(x,y) in enumerate([(0,39),(-153,72),(145,160)]):
    oval(x,y,.34,.62,.62,.77,melon)
    disk(x,y,.4,.63,.18,linen)
    disk(x,y,.4,.055,2,wood)
    panel([(x,y,2.4),(x,y,1.68),(x+1.2,y,2.22)],gold)
    poi(['Butterfly reef','Eagle ray reef','Manta reef'][i],x,y,'buoy')
finish('ReefMarkers')
for i in range(5):
    x=137+2*i
    place('Canoe',x,-6,1.15,1.34)
exec(Path(__file__).with_name('wellness.py').read_text(encoding='utf8'))
bpy.ops.export_scene.gltf(filepath=str(folder/'Billa.glb'),export_format='GLB',export_yup=True)
(folder/'Billa.json').write_text(json.dumps(plan,separators=(',',':')))
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(source/'Billa.blend'),compress=True)
# Small street props have a separate library, so walking downtown never loads the resort.
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()
disk(0,0,-.01,.177,.021,linen,24)
for z,r,h,c in [(.011,.119,.036,reed),(.047,.13,.013,leaf),(.06,.112,.031,dark),(.091,.12,.01,melon)]:
    disk(0,0,z,r,h,c,16)
oval(0,0,.105,.12,.12,.057,straw)
for j in range(14):oval(R(-.07,.07),R(-.062,.062),.153,.006,.003,.004,linen)
finish('Lunch')
box(0,0,0,.62,.63,.74,forest,.06)
box(0,0,.375,.68,.7,.094,leaf)
for x in [-.265,.265]:rod((x-.047,.225,-.34),(x+.047,.225,-.34),.102,black,12)
for j in range(5):slab((j-2)*.105,-.32,-.032,.025,.03,.54,forest)
slab(0,-.34,.195,.28,.018,.11,linen)
finish('Wheelie')
slab(0,0,0,9,8,.066,leaf)
for j in range(10):
    for i in [-1,1]:box(i*.405,(j-4.5)*.8,.06,.78,.76,.08,sand if j%3 else pale,.036)
for i in [-1,1]:
    for j in range(12):box(i*.91,(j-5.5)*.66,.077,.17,.635,.17,wood)
finish('GardenWalk')
disk(0,0,0,.19,.29,dark)
disk(0,0,.29,.09,3.02,black)
disk(0,0,3.3,.27,.12,dark)
disk(0,0,3.39,.205,.42,white,8)
disk(0,0,3.82,.3,.08,dark)
for i in range(4):
    a=i*pi*.5
    disk(.204*cos(a),.204*sin(a),3.36,.028,.48,wood)
oval(0,0,3.89,.31,.31,.15,black)
finish('YardLight')
rod((0,0,-.37),(0,0,.32),.014,black)
for i in range(7):
    a=pi*i/7
    b=pi*(i+1)/7
    rod((.071-.071*cos(a),0,.32+.071*sin(a)),(.071-.071*cos(b),0,.32+.071*sin(b)),.016,wood)
finish('Handle')
bpy.ops.export_scene.gltf(filepath=str(folder/'CityDetails.glb'),export_format='GLB')
for i,o in enumerate(scene.objects):o.location.x=i*12
bpy.ops.wm.save_as_mainfile(filepath=str(source/'CityDetails.blend'),compress=True)
