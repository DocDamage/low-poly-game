"""Dizzy World • fixed Blender scene and matching interactive anchors."""
from pathlib import Path
exec(Path(__file__).with_name("billa_fittings.py").read_text(encoding='utf8'))
import math
navy=m('Midnight','273254')
blue=m('Aegean','3875bc')
mint=m('Mint','46c5ae')
pink=m('Rose','e45377')
sun=m('Buttercup','ffb833')
cream=m('Vanilla','fff0c9')
clay=m('Terra cotta','bc6156')
jade=m('Hedge','21775e')
grass=m('Lawn','84bb65')
tile=m('Promenade','e8bd93')
plum=m('Plum','703d80')
plan={'walls':[],'stops':[],'rail':[]}
def block(x,y,w,d):plan['walls'].append([x,y,w/2,d/2])
def stop(k,label,x,y,job):plan['stops'].append([k,label,x,y,job])
def cone(x,y,z,r,top,h,c,n=12):
    loft([[(x+radius*cos(j*tau/n),y+radius*sin(j*tau/n),a) for j in range(n)] for radius,a in [(r,z),(top,z+h)]],c)
def ring(x,y,z,r,width,c,n=36):
    for i in range(n):
        a=i*tau/n;b=(i+1)*tau/n
        panel([(x+k*cos(t),y+k*sin(t),z) for k,t in [(r,a),(r+width,a),(r+width,b),(r,b)]],c)
def flag(x,y,z,col):
    disk(x,y,z,.07,2.75,brass)
    oval(x,y,z+2.8,.17,.17,.17,sun)
    panel([(x,y,z+2.62),(x+2.6,y,z+2.15),(x,y,z+1.55)],col)
brass=m('Bronze','d18a32')
slab(0,0,-.42,317,291,.8,grass)
for j in [-66,0,66]:
    slab(j,0,0,13,253,.05,tile)
    slab(0,j,.006,266,13,.05,tile)
    for i in [-1,1]:
        slab(j+i*5.7,0,.036,.38,252,.028,cream)
        slab(0,j+i*5.7,.04,265,.38,.028,cream)
for x in [-128,128]:slab(x,0,.01,12,147,.05,tile)
for y in [-120,120]:slab(0,y,.01,145,12,.05,tile)
disk(0,0,.03,26,.04,cream,64)
for r in [15,16,24]:ring(0,0,.085,r,.4,clay)
for j in range(16):
    a=j*tau/16
    panel([(r*cos(t),r*sin(t),.095) for r,t in [(3,a),(9,a-.13),(14,a),(9,a+.13)]],blue if j%2 else sun)
finish('GoldenMile')
# The Brass Palace. The central corridor leads through the open arch.
def pinnacle(x,y,r,h,c):
    disk(x,y,.05,r,h,cream,16)
    for z in [.3,h*.43,h-.7,h]:disk(x,y,z,r*1.08,.36,brass,16)
    for i in range(10):
        a=i*tau/10
        u=x+r*cos(a);t=y+r*sin(a)
        disk(u,t,h*.59,.17*r,h*.25,navy,8)
        oval(u,t,h*.84,.17*r,.17*r,.28*r,navy)
    cone(x,y,h+.35,r*1.29,.18,r*2.52,c,16)
    for j in [1,2,3]:disk(x,y,h+.33+r*.58*j,r*(1.35-.284*j),.14,gold,16)
    oval(x,y,h+r*2.52+.4,.48,.48,.48,sun)
    flag(x,y,h+r*2.52+.6,pink)
    block(x,y,1.92*r,1.92*r)
for side in [-1,1]:
    x=side*10
    slab(x,15,5.4,11,14,10.8,clay)
    block(x,15,11,14)
    for z in [.4,5,10.7]:slab(x,15,z,11.5,14.5,.52,cream)
    for i in range(5):
        slab(x+i*2.2-4.4,8,11.45,1.18,1.14,1.33,cream)
        slab(x+i*2.2-4.4,7.89,7.5,1.08,.24,2.85,navy)
    for u,y,r,h,c in [(16,8,2.7,13,blue),(6.6,8,2.5,17,plum),(14,21,2.9,19,blue),(7,18,3.3,25,blue)]:
        pinnacle(u*side,y,r,h,c)
slab(0,15,10.7,10,14,5.5,cream)
for i in range(15):
    a=i*pi/15;b=(i+1)*pi/15
    rod((4.5*cos(a),7.85,4+4.5*sin(a)),(4.5*cos(b),7.85,4+4.5*sin(b)),.45,gold)
for side in [-1,1]:disk(side*4.5,7.85,0,.46,4,brass)
disk(0,16,13,4.2,16,cream,16)
cone(0,16,29,5,.15,12,plum,16)
flag(0,16,41,pink)
for radius,y,c in [(2.23,7.8,gold),(1.94,7.6,navy)]:
    rod((0,y,11.1),(0,y-.23,11.1),radius,c,32)
for j in range(12):oval(1.63*cos(j*pi/6),7.31,11.1+1.63*sin(j*pi/6),.12,.1,.12,cream)
for x,z in [(1.28,11.9),(-.78,11.73)]:rod((0,7.25,11.1),(x,7.25,z),.085,sun)
finish('BrassPalace')
stop('palace','Palace of Small Print',0,3,'palace')
# Four promenades with independent entry stations.
for x,y,col in [(0,-112,pink),(-66,-80,blue),(66,-80,sun),(-66,49,mint),(66,49,plum)]:
    for side in [-1,1]:pinnacle(x+6.6*side,y,1.48,6.4,col)
    slab(x,y,6.28,12.8,1.12,2.28,navy)
    for i in [-1,1]:slab(x,y,6.28+i*1.16,13,1.23,.14,gold)
    for i in range(-9,10):oval(x+i*.62,y-.64,5.42,.09,.06,.09,white)
finish('Gates')
# Facilities are open on the promenade side.
def facility(x,y,c,kind,title):
    wc=kind=='wc'
    slab(x,y,.096,13,10,.1,cream)
    for side in [-1,1]:
        slab(x+6.35*side,y,2.1,.3,10,4.1,c)
        block(x+6.35*side,y,.3,10)
        slab(x+side*4.7,y-5,2.1,3,.34,4.1,c)
        block(x+side*4.7,y-5,3,.34)
    slab(x,y+5,2.1,13,.35,4.1,c)
    block(x,y+5,13,.35)
    slab(x,y,4.26,13.9,11,.38,navy)
    for j in range(17):
        u=x+(j-8)*.8
        col=c if j%2 else cream
        slab(u,y-5.62,3.67,.81,2.25,.16,col)
        slab(u,y-6.69,3.36,.8,.12,.55,col)
    slab(x,y-5.35,5.1,11,.36,1.65,navy)
    if wc:
        for j in range(4):
            u=x-4.5+j*3
            slab(u-1.44,y+3,1.32,.1,3.78,2.51,navy)
            block(u-1.44,y+3,.1,3.78)
            oval(u,y+3.12,.55,.48,.69,.49,linen)
            box(u,y+3.8,.9,.95,.44,1.33,linen)
            block(u,y+3.33,1,1.7)
            box(u,y-2.74,.63,1.59,.86,1.12,cream)
            oval(u,y-2.74,1.17,.57,.34,.09,sky)
            disk(u,y-2.41,1.12,.043,.36,chrome)
            block(u,y-2.74,1.59,.86)
    else:
        box(x,y, .77,9.3,1.24,1.3,c)
        box(x,y,1.46,9.67,1.37,.14,cream)
        block(x,y,9.67,1.37)
        for j in range(-3,4):
            disk(x+j*1.2,y,1.56,.21,.44,pink if j%2 else mint)
            disk(x+j*1.2,y,2,.24,.04,linen)
            disk(x+j*1.2,y,2,.025,.24,red)
        for i in [-1,1]:
            for j in [-1,1]:slab(x+i*3,y+3,2+j*.54,4,.48,.13,wood)
    stop(kind+str(x)+'_'+str(y),title,x,y-1.62,kind)
for s in [-1,1]:
    facility(18*s,-92,pink if s<0 else mint,'snack','Churro Bankruptcy' if s<0 else 'Cone Alone')
    facility(43*s,-92,blue,'wc','Restrooms')
    facility(98*s,98,blue,'wc','Restrooms')
    facility(37*s,98,sun,'meal','The Daily Deductible' if s<0 else 'Fiscal Fries')
    facility(102*s,-10,plum,'drink','Royal Refills')
finish('Concessions')
# Garden borders, promenade lamps and bunting.
for i in range(3):
    disk(0,0,0,.27,3.65,wood)
    for j in range(6):oval(1.52*cos(j),1.52*sin(j),3.6+(j%2),1.81,1.72,2.04,[leaf,jade,lime][(i+j)%3])
    oval(0,0,6,2.25,2.19,2.35,[leaf,jade,lime][i])
    template('Poplar'+str(i))
for i in range(-18,19):
    for s in [-1,1]:
        if s<0:place('Poplar'+str(i%3),i*7.8,s*130,0,i,1.4)
        place('Poplar'+str(i%3),s*141,i*7.2,0,i,1.39)
for x in [-66,0,66]:
    for y in [-108,-82,-53,-34,-15,32,54,82,106]:
        if x and y in [-82,54]:continue
        for s in [-1,1]:
            u=x+s*5.5
            disk(u,y,0,.105,3.36,navy)
            disk(u,y,0,.24,.49,brass)
            oval(u,y,3.6,.38,.38,.5,white)
            cone(u,y,3.97,.46,.03,.52,navy)
            if x==0 and y<0 or x and y>0:
                place('Poplar'+str(y%3),x+s*9,y,0,y,.91)
for s in [-1,1]:
    for j in range(15):
        x=s*(7.5+j*3.3)
        rod((x,-77,5+.004*(j-7)**2),(x+s*3.3,-77,5+.004*(j-6)**2),.03,navy)
        panel([(x,-77,5+.004*(j-7)**2),(x+s*2,-77,5+.004*(j-7)**2),(x+s,-77,3.62)], [pink,sun,mint][j%3])
    for x in [7.5,57]:disk(x*s,-77,0,.11,5.4,wood)
finish('Lanterns')

# Rides are separate moving assemblies. The origin of each is the actual pivot.
def pivot(key,x,y,z):
    o=finish(key)
    o.location=(x,y,z)
def station(key,name,x,y,r):
    block(x,y,2*r,2*r)
    u=y-r-2.8
    stop(key,name,x,u,'ride')
    slab(x,u,.068,7,5.2,.08,cream)
    for s in [-1,1]:
        disk(x+3.2*s,u,.08,.115,4.38,navy)
        for j in range(4):
            disk(x+s*2.3,u-j*1.55,.09,.072,1.02,brass)
            if j:rod((x+s*2.3,u-j*1.55,1),(x+s*2.3,u-(j-1)*1.55,1),.053,pink)
    box(x,u,4.2,8,.38,1.18,navy)
    for s in [-1,1]:slab(x,u,4.2+s*.59,8,.42,.09,sun)
    for s in [-1,1]:slab(x+s*1.41,u-1,.13,.15,6,.06,brass)
    finish(key+'Station')
def seat(x,y,z,c):
    box(x,y,z,1.33,1.22,.29,c,.1)
    box(x,y-.53,z+.55,1.33,.23,1.19,c,.1)
    for i in [-1,1]:box(x+i*.61,y,z+.37,.14,1.15,.69,c)
    rod((x-.66,y+.38,z+.51),(x+.66,y+.38,z+.51),.053,navy)
def umbrella(r,z):
    for i in range(24):
        a=i*tau/24;b=(i+1)*tau/24
        c=cream if i%2 else pink
        panel([(r*cos(a),r*sin(a),z),(r*cos(b),r*sin(b),z),(0,0,z+3.7)],c)
        rod((r*cos(a),r*sin(a),z),(r*cos(b),r*sin(b),z),.22,gold)
        oval(r*cos(a),r*sin(a),z-.26,.16,.16,.16,white)
    flag(0,0,z+3.7,sun)
colors=[pink,mint,sun,blue,melon,plum]
for name,title,x,y in [('Round','Merry Go Broke',-35,-35),('Tea','Tax Cups',35,-35),('Orbit','Orbital Overdraft',35,35),('Flight','Sky Receipts',-102,34)]:
    station(name,title,x,y,13)
    disk(0,0,0,11.7,.62,blue,48)
    disk(0,0,.63,11.3,.15,cream,48)
    ring(0,0,.79,9.91,.86,pink)
    disk(0,0,0,1.4,6,brass)
    if name=='Round':umbrella(11.95,5.8)
    if name=='Tea':
        oval(0,0,3.2,3.25,3.25,2.8,pink)
        disk(0,0,5.8,1.52,.24,cream)
        oval(0,0,6.29,.55,.55,.55,gold)
        rod((2.7,0,3),(4.4,0,5),.49,pink)
    if name in ['Orbit','Flight']:
        disk(0,0,5,1.05,7,navy)
        oval(0,0,12,2.58,2.58,2.58,sun)
        ring(0,0,12,2.4,1.3,pink)
    for i in range(8):
        a=tau*i/8
        u=8*cos(a);t=8*sin(a)
        if name=='Round':disk(u,t,.72,.074,5.2,gold)
        if name in ['Orbit','Flight']:
            rod((0,0,9),(u,t,9),.21,brass)
            for s in [-1,1]:rod((u+s*.75,t,9),(u+s*.75,t,2.1),.054,navy)
    pivot(name,x,y,0)
    for i in range(8):
        c=colors[i%6]
        seat(0,0,.66,c)
        if name=='Tea':
            for j in range(16):
                a=j*tau/16;b=(j+1)*tau/16
                panel([(r*cos(k),r*sin(k),z) for r,k,z in [(1,a,0),(1,b,0),(1.52,b,1.29),(1.52,a,1.29)]],c)
                rod((1.52*cos(a),1.52*sin(a),1.29),(1.52*cos(b),1.52*sin(b),1.29),.065,cream)
            for j in range(12):
                a=j*tau/12;b=(j+1)*tau/12
                rod((1.62+.57*cos(a),0,.8+.57*sin(a)),(1.62+.57*cos(b),0,.8+.57*sin(b)),.11,c)
        if name=='Round':
            oval(0,0,.4,.58,1.35,.52,c)
            oval(0,1.04,1,.45,.53,.81,c)
            oval(0,1.47,1.28,.38,.52,.38,cream)
            for s in [-1,1]:
                oval(s*.32,1.35,1.56,.09,.09,.1,navy)
                cone(s*.26,1,1.61,.15,.02,.5,c)
                for end in [-1,1]:rod((s*.29,end*.7,.32),(s*.36,end*1.13,-.13),.135,c)
        if name in ['Orbit','Flight']:
            for s in [-1,1]:
                oval(s*.81,0,.4,.34,1.4,.32,c)
                cone(s*.83,-.88,.27,.31,.12,.52,sun)
            if name=='Flight':oval(0,0,3.76,1.59,1.59,1.7,c)
        pivot(name+'Seat'+str(i),x+8*cos(i*pi/4),y+8*sin(i*pi/4),1.15)
station('Wheel','Wheel of Fortune Spent',-102,-40,16)
for side in [-1,1]:
    for dx in [-9,9]:rod((-102+dx,-40+side*4,0),(-102,-40+side*2,17),.54,navy)
finish('WheelFeet')
for j in range(32):
    a=tau*j/32;b=tau*(j+1)/32
    for t in [-1.25,1.25]:
        rod((14*cos(a),t,14*sin(a)),(14*cos(b),t,14*sin(b)),.27,pink)
        rod((0,0,0),(14*cos(a),t,14*sin(a)),.087,gold)
        oval(14*cos(a),t,14*sin(a),.25,.25,.25,white)
rod((0,-2.8,0),(0,2.8,0),1.6,blue)
pivot('Wheel',-102,-40,17)
for i in range(8):
    c=colors[i%6]
    box(0,0,-1.42,2.54,2.12,.82,c)
    for s in [-1,1]:
        for t in [-1,1]:disk(s*1.13,t*.92,-1.1,.06,2.2,navy)
    cone(0,0,1,1.8,.24,.54,c,8)
    seat(0,0,-.94,c)
    pivot('Cab'+str(i),-102+14*cos(i*pi/4),-40,17+14*sin(i*pi/4))
station('Galleon','Ship of Fools',102,-40,16)
for side in [-1,1]:
    for dx in [-8,8]:rod((102+dx,-40+side*3.4,0),(102,-40+side*3,16),.46,brass)
finish('ShipCradle')
for s in [-1,1]:
    for t in [-1,1]:rod((s*6,t*2,-12.8),(0,t*2,0),.19,navy)
    rod((s*7.6,0,-12.9),(s*9.45,0,-10.2),.56,gold)
loft([[(x*w,y*d,z) for x,y in [(-1,0),(-.71,-1),(.71,-1),(1,0),(.71,1),(-.71,1)]] for w,d,z in [(5,1.5,-15),(9,2.8,-12.7)]],wood)
for j in range(-3,4):seat(j*1.48,0,-12.28,pink)
pivot('Galleon',102,-40,16)
station('Plunge','Price Drop',-35,35,10)
for x in [-1,1]:
    for y in [-1,1]:
        disk(-35+2*x,35+2*y,0,.32,33,blue)
        for j in range(8):rod((-35+2*x,35+2*y,4*j),(-35-2*x,35+2*y,4*j+4),.15,brass)
cone(-35,35,33,4,.2,4,pink)
flag(-35,35,37,sun)
finish('Tower')
disk(0,0,0,5,.54,sun,24)
for i in [-2,-1,0,1,2]:seat(i*1.45,-3,.89,pink)
pivot('Plunge',-35,35,1)
exec(Path(__file__).with_name('midway.py').read_text(encoding='utf8'))
# Original walkabout characters: Pip the pear and Moxie the fox.
for key,x,y,c in [('Pip',-3,-28,lime),('Moxie',3,-44,melon)]:
    oval(0,0,0,.58,.51,.56,c)
    if key=='Pip':
        disk(0,0,.48,.052,.31,wood)
        oval(.2,0,.74,.24,.086,.11,leaf)
        oval(0,-.36,-.15,.55,.28,.32,lime)
    else:
        for s in [-1,1]:
            cone(s*.36,0,.27,.26,.015,.61,c)
            cone(s*.36,-.097,.32,.147,.015,.43,navy)
            oval(s*.16,-.46,-.125,.23,.19,.18,cream)
        oval(0,-.63,-.068,.105,.089,.09,navy)
    for s in [-1,1]:
        oval(s*.212,-.479,.119,.103,.062,.151,navy)
        oval(s*.23,-.54,.166,.034,.026,.046,linen)
        oval(s*.351,-.46,-.005,.107,.041,.057,pink)
        oval(s*.139,-.412,-.522,.18,.09,.13,blue)
    for j in range(8):
        a=j*pi/8;b=a+pi/8
        rod((.144*cos(a),-.602,-.215-.079*sin(a)),(.144*cos(b),-.602,-.215-.079*sin(b)),.018,navy)
    pivot(key,x,y,1.84)
    stop(key,key+' the '+('Pear' if key=='Pip' else 'Fox'),x,y,'mascot')
for j in range(3):
    oval(0,0,0,.108,.108,.108,colors[j])
    pivot('Ball'+str(j),-3,-13,2+j*.2)
stop('Juggle','The Three Ball Bailout',-3,-13,'show')
disk(0,0,0,.38,.47,pink)
for z in [0,.46]:disk(0,0,z,.405,.052,cream)
for i in range(12):
    a=i*tau/12;b=a+tau/12
    rod((.389*cos(a),.389*sin(a),.05),(.389*cos(b),.389*sin(b),.46),.016,sun)
pivot('Drum',3,-12, .78)
stop('Drums','The Overdraft Band',3,-13,'show')
for j in range(2):
    rod((0,0,0),(0,-.44,-.14),.021,wood)
    oval(0,-.44,-.14,.045,.045,.045,cream)
    pivot('Stick'+str(j),3+j*.4,-13,1.46)
bpy.ops.export_scene.gltf(filepath=str(folder/'Dizzy.glb'),export_format='GLB')
(folder/'Dizzy.json').write_text(json.dumps(plan,separators=(',',':')))
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(source/'Dizzy.blend'),compress=True)
