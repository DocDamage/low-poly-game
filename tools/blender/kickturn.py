"""Kickturn Concrete • metres. The Godot collision samples are the vertices of the Blender surface."""
from pathlib import Path
import json
collection_name='locations'
exec(Path(__file__).with_name("model_tools.py").read_text())
def mat(k,h):return material(k,h,0,.74)
cement=mat('Concrete','b1b3b4')
granite=mat('Graphite','4a5366')
ink=mat('Night','162239')
ice=mat('Glacier','8ad4dc')
pool=mat('EnamelPool','51a6bf')
stripe=mat('Tile','225387')
bone=mat('Ivory','ffefc7')
neon=mat('Acid','dcf041')
sunset=mat('Tangerine','ff6a37')
berm=mat('Red clay','c25048')
timber=mat('Maple','d09454')
birch=mat('Birch','e3b678')
pine=mat('Foliage','296754')
leaf=mat('Summer','5f9949')
grass=mat('Grass','6ba773')
deck=mat('DeckPaint','f64453')
grip=mat('GripTape','232632')
truck=material('TruckPaint','91a2ad',.6)
wheel=mat('WheelPaint','f4ecdd')
graphic=mat('PrintInk','fdde44')
def rect(x,y,z,w,d,h,c):
    loft([[(x+a*w/2,y+b*d/2,z+t*h/2) for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]] for t in [-1,1]],c)
def pin(x,y,z,h,r,c,n=10):rod((x,y,z),(x,y,z+h),r,c,n)
def orb(x,y,z,w,d,h,c):
    loft([[(x+w*cos(i*tau/10)*cos(q),y+d*sin(i*tau/10)*cos(q),z+h*sin(q)) for i in range(10)] for q in [-1.5,-.6,0,.62,1.5]],c)
def sat(a):return min(1,max(0,a))
def curve(t):return 1-math.sqrt(max(0,1-sat(t)**2*.994))
def bowl(x,y):
    # Deep left end, pinched waist, shallow hooked return.
    a=max(-1.16,min(1.16,math.atan2(x+41,59-y)))
    r=13.1+2.55*cos(2.65*a+2.75)-1.6*a
    d=math.hypot(x+41-29*sin(a),y-59+29*cos(a))
    return d-r,6.45-1.65*a
def height(x,y):
    if y>5 and x<9:
        edge,deep=bowl(x,y)
        if edge<0:return deep*(curve(1+edge/8)-.923)
    if x>10 and y>8:
        d=abs(y-42)
        return 6.5*curve((d-6)/7)*sat((29-d)/8)*sat((29-abs(x-44))/6)
    if y<0:
        for u,h in [(24,3.4),(47,5.35),(70,4.4)]:
            if abs(x-u)<10:return h*curve((y+39)/6)*sat((-21-y)/8)*sat((10-abs(x-u))/2)
        if -82<x< -19:
            # Raised launch plaza and stair bank.
            t=sat((y+68)/8)*sat((-37-y)/14)*sat((31-abs(x+51))/4)
            if -39<x< -28 and -51<y<-37:t=math.floor(t*10)/10
            return t*2.9
        for u,v0,w,d,h,l in [(-5,-36,11,16,2.9,7),(-5,-69,10,8,1.55,5),(46,-67,24,9,2,6)]:
            if abs(x-u)<w and abs(y-v0)<d:return h*sat(min(w-abs(x-u),d-abs(y-v0))/l)
        for u in [-72,-55,-39]:
            if abs(y+18)<8 and abs(x-u)<4:return 1.12*sat((4-abs(x-u))*2)*sat((8-abs(y+18))/3)
    return 0.
def surface(x,y,z):
    if x<9 and y>5:
        r,_=bowl(x,y)
        if r< -2:return ice if z< -4.2 else pool
        if r<0:return stripe
    if x>10 and y>8 and abs(x-44)<29 and abs(y-42)<29:
        if abs(y-42)>13:return granite if z>5.8 else ink
        if abs(y-42)>12:return sunset
        if abs(x-44)>22:return ink
        if int(y*2)%6==0:return timber
        return birch
    if z>0:
        if x>14 and y>-45:return timber if z<2.7 else berm
        if -39<x< -28 and -51<y< -37:return granite if int(z*3.45)%2 else cement
        return granite if z>.93 else berm
    if abs(y)<4 or abs(x-9)<3:return ink if abs(y)<3.5 or abs(x-9)<2.5 else neon
    return cement
N=361
samples=[]
for i in range(N):
    y=i*.5-90
    for j in range(N):
        x=j*.5-90
        z=round(height(x,y),4)
        v.append((x,y,z))
        samples.append(z)
        if i*j:
            a=i*N+j
            c=surface(x-.25,y-.25,z)
            f.extend([(a-N-1,a-N,a),(a-N-1,a,a-1)])
            idx.extend([c,c])
finish('Concrete')
rails=[]
def line(name,xy,offset,support=True):
    points=[(x,y,height(x,y)+offset) for x,y in xy]
    rails.append([name,points])
    for a,b in zip(points,points[1:]):rod(a,b,.065,chrome,10)
    if support:
        for x,y,z in points[::3]:
            pin(x,y,z-offset,offset,.059,ink)
            rect(x,y,z-offset+.04,.31,.22,.08,sunset)
    finish(name)
for i,x in enumerate([-72,-57,-40,-33,-24]):
    line('Rail'+str(i),[(x,-56+j) for j in range(25)],.78 if i%2 else .57)
for j,x in enumerate([-72,-55,-39]):
    for side in [-1,1]:line('Ledge'+str(j)+str(side+1),[(x+side*3.45,-23+i) for i in range(11)],.07,False)
line('Pyramid',[(-5,-49+i) for i in range(27)],.59)
line('Rainbow',[(25+i,-67+2.8*sin(i*.17)) for i in range(43)],.68)
for sign in [-1,1]:
    line('Vert'+str(sign+1),[(x,42+sign*13) for x in range(21,68)],.076,False)
    for x in [21,67]:
        for y in [42+sign*14,42+sign*20]:pin(x,y,height(x,y),1.06,.065,ink)
    for x in range(21,68,2):pin(x,42+sign*20,6.0,1.12,.057,ink)
    rod((21,42+sign*20,7.12),(67,42+sign*20,7.12),.076,sunset)
    finish('DeckSafety'+str(sign+1))
for x in [24,47,70]:line('Quarter'+str(x),[(x+i,-33) for i in range(-8,9)],.076,False)
# Sections of rolled stainless pool coping along the rim.
for side in [-1,1]:
    coords=[]
    for j in range(121):
        a=j*2.32/120-1.16
        r=29+side*(13.1+2.55*cos(2.65*a+2.75)-1.6*a)
        coords.append((-41+r*sin(a),59-r*cos(a)))
    line('Carve'+str(side+1),coords,.055,False)
for side in [-1,1]:
    a=side*1.16
    r=13.1+2.55*cos(2.65*a+2.75)-1.6*a
    cap=[(-41+29*sin(a)+r*sin(a+side*pi*i/48),59-29*cos(a)-r*cos(a+side*pi*i/48)) for i in range(49)]
    line('DeepEnd'+str(side+1),cap,.055,False)
# Continuous bullnose tile rim over the mesh boundary.
def rim_section(coords):
    bands=[(-.225,.13,bone),(.13,.8,granite),(.8,1.14,sunset),(1.14,1.25,bone)]
    for (x,y,dx,dy),(u,v2,du,dv) in zip(coords,coords[1:]):
        for a,b,c in bands:
            panel([(x+a*dx,y+a*dy,.028),(u+a*du,v2+a*dv,.028),(u+b*du,v2+b*dv,.028),(x+b*dx,y+b*dy,.028)],c)
for s in [-1,1]:
    coords=[]
    for i in range(121):
        a=i*2.32/120-1.16
        r=29+s*(13.1+2.55*cos(2.65*a+2.75)-1.6*a)
        coords.append((-41+r*sin(a),59-r*cos(a),s*sin(a),-s*cos(a)))
    rim_section(coords)
    a=s*1.16
    r=13.1+2.55*cos(2.65*a+2.75)-1.6*a
    rim_section([(-41+29*sin(a)+r*sin(t),59-29*cos(a)-r*cos(t),sin(t),-cos(t)) for t in (a+s*pi*j/48 for j in range(49))])
finish('PoolTile')
# Board boutique, viewing bleachers, perimeter trees and lights.
rect(0,0,-10,600,600,.4,grass)
for side in [-1,1]:
    if side>0:rect(0,89,0,179,.35,2.2,ink)
    else:
        rect(-76.25,-89,0,26.5,.35,2.2,ink)
        rect(19.25,-89,0,140.5,.35,2.2,ink)
        rect(-57,-100,-.13,12,20,.145,granite)
    rect(side*89,0,0,.35,179,2.2,ink)
    for j in range(-10,11):
        for x,y in [(j*9.4,side*95),(side*95,j*9.4)]:
            if y==-95 and -64<x<-50:continue
            pin(x,y,-5.5,12,.44,timber)
            orb(x,y,5,4.7,4.6,5.71,pine if j%2 else leaf)
            orb(x+2.1,y,6,3.17,3.16,3.9,leaf)
        if j%2:continue
        for x,y in [(j*8.6,87*side),(side*87,j*8.6)]:
            pin(x,y,0,11,.13,ink)
            box(x,y,11,3.55,.38,1.29,granite)
            for k in [-1,0,1]:box(x+k,y-.2,11,.88,.07,.91,white)
finish('Perimeter')
# Shop faces north, at the street entrance.
rect(0,-84,2.45,18,.33,4.9,ink)
for s in [-1,1]:rect(s*8.8,-80,2.45,.27,8,4.9,berm)
rect(0,-80,4.91,19,9,.3,ink)
rect(0,-75.75,4.53,18,.17,1.43,ink)
for h in [3.79,5.25]:rect(0,-75.73,h,18.3,.25,.1,neon)
box(0,-77, .59,13,1,1.18,timber)
box(0,-77,1.25,13.2,1.24,.16,ink)
for i in range(-7,8):
    x=i*1.1
    col=[ice,sunset,bone,neon,berm][i%5]
    box(x,-83.6,2.55,.61,.16,2.35,col,.062)
    for h in [1.4,3.7]:
        orb(x,-83.6,h,.305,.08,.31,col)
        rod((x-.31,-83.42,h),(x+.31,-83.42,h),.048,chrome)
        for side in [-1,1]:pin(x+side*.31,-83.4,h-.09,.18,.09,black)
for x in [-64,62]:
    for j in range(4):
        rect(x,80+j*1.4,.29+j*.22,28,1.38,.58+j*.44,granite)
        rect(x,80+j*1.4,.62+j*.44,28,1.38,.1,timber)
finish('KickturnShop')
# Screen-printed chevrons, parallel racing stripes and seam joints.
for x in [-72,-57,-40,-33,-24]:
    for y in [-71,-69]:
        for side in [-1,1]:
            panel([(x,y+.43,.015),(x+side*.79,y-.4,.015),(x+side*.79,y-.05,.015),(x,y+.78,.015)],ink)
    for side in [-1,1]:
        rect(x+side*.94,-55.5,2.91,.14,8.8,.014,neon)
        for y in [-68,-51]:
            for j in range(8):
                a=y+j
                b=a+1
                panel([(x+side*u,k,height(x+side*u,k)+.017) for u,k in [(.82,a),(1.05,a),(1.05,b),(.82,b)]],bone)
for j in range(-8,9):
    x=j*10
    for y in range(-80,80):
        if height(x,y)==0 and height(x,y+1)==0 and not (x<9 and y>5):
            panel([(x,y,.004),(x+.032,y,.004),(x+.032,y+1,.004),(x,y+1,.004)],granite)
for i in range(-8,9):
    for j in range(2):
        rect(44+2.4*i,42+j*1.2,.013,1.21,1.2,.022,ink if (i+j)%2 else bone)
        rect(45.2+2.4*i,42+j*1.2,.013,1.2,1.2,.022,bone if (i+j)%2 else ink)
for u in [24,47,70]:
    for j in range(-6,7):
        slabcolor=ink if j%2 else neon
        rect(u+j,-32.4,height(u,-32.4)+.018,.98,.75,.021,slabcolor)
finish('Striping')

# Laminated decks. Origins are on the wheel contact plane.
for k,(width,length) in enumerate([(.218,.849),(.255,.927),(.238,.804)]):
    for i in range(28):
        t=i/28
        def cross(t):
            y=(t-.5)*length
            radius=width/2
            taper=max(0,1-max(0,(abs(t-.5)-.385)/.12)**2)**.5
            if k==1 and t<.28:taper=1
            z=.104+(.069 if k!=1 else .048)*sat((abs(t-.5)-.31)/.19)**1.8
            return [(s*taper*radius,y,z+.011*abs(s)**2) for s in [-1,-.46,0,.46,1]]
        a=cross(t);b=cross(t+1/28)
        for j in range(4):
            up=[a[j],a[j+1],b[j+1],b[j]]
            low=[(x,y,z-.018) for x,y,z in up]
            panel(low[::-1],deck)
            panel(up,grip)
            for h in range(4):
                l=(h+1)%4
                if h==0 and i==0 or h==2 and i==27 or h==1 and j==3 or h==3 and j==0:panel([low[h],low[l],up[l],up[h]],timber)
    for s in [-1,1]:
        for x in [-.041,.041]:
            for t in [.19,.235]:pin(x,s*t,.102,.007,.006,chrome)
    rect(0,.13,.11,.181,.017,.003,graphic)
    finish('Deck'+str(k))
for s in [-1,1]:
    rect(0,s*.217,.078,.089,.083,.024,black)
    rod((-.106,s*.217,.038),(.106,s*.217,.038),.014,truck,10)
    for j in [-1,1]:rod((0,s*.217,.079),(j*.057,s*.217,.038),.012,truck)
finish('Trucks')
for s in [-1,1]:
    rod((s*.082,0,0),(s*.114,0,0),.038,wheel,18)
    rod((s*.115,0,0),(s*.117,0,0),.014,black,10)
    rect(s*.118,0,.024,.002,.011,.019,graphic)
finish('Axle')
# Distinct underside prints with inset rails.
for k in range(4):
    z=.084
    if k==0:
        for j in range(5):panel([(-.084,j*.065-.19,z),(-.084,j*.065-.152,z),(.084,j*.065-.072,z),(.084,j*.065-.11,z)],graphic)
    elif k==1:
        for y in [-.121,0,.121]:pin(0,y,z-.003,.003,.052,graphic,8)
    elif k==2:
        for j in range(3):
            for i in range(8):
                if (i+j)%2:rect((j-1)*.051,(i-3.5)*.05,z,.051,.05,.003,graphic)
    else:
        panel([(-.068,.182,z),(.054,.182,z),(-.015,.041,z),(.074,.041,z),(-.058,-.183,z),(-.003,-.027,z),(-.081,-.027,z)],graphic)
    finish('Print'+str(k))
(folder/'Kickturn.json').write_text(json.dumps({'size':N,'samples':samples,'rails':rails},separators=(',',':')))
bpy.ops.export_scene.gltf(filepath=str(folder/'Kickturn.glb'),export_format='GLB')
for i,o in enumerate(scene.objects):
    if o.name.startswith(('Deck0','Deck1','Deck2','Print','Axle','Trucks')):o.location=(i*1.3,-105,1)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(source/'Kickturn.blend'),compress=True)


# A second, assembled Blender source for artists working only on the skateboard.
for ob in list(scene.objects):
    if ob.name not in ['Deck0','Deck1','Deck2','Trucks','Print0','Print1','Print2','Print3','Axle']:
        bpy.data.objects.remove(ob,do_unlink=True)
        continue
    ob.location=(0,0,0)
    if ob.name in ['Deck1','Deck2','Print0','Print1','Print2']:
        ob.hide_set(True)
        ob.hide_render=True
axle=scene.objects['Axle']
axle.location=(0,.217,.038)
rear=axle.copy()
scene.collection.objects.link(rear)
rear.location.y=-.217
exec(Path(__file__).with_name('deck_actions.py').read_text(encoding='utf8'))
bpy.ops.wm.save_as_mainfile(filepath=str(source/'KickturnBoard.blend'),compress=True)
