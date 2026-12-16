"""Habitat and bird station kit. Export placement coordinates beside the mesh library."""
# Broad canopy, buttress roots, lianas, fan palms and flowering ground cover.
for n in range(3):
    h=[17,11,8][n]
    link([(0,0,-.2),(.5,.3,h*.37),(-.5,.4,h)],[.82,.49,.21],dark)
    for j in range(7):
        a=j*tau/7
        spike((0,0,2),(cos(a)*2,sin(a)*2,.09),.45,.08,wood)
        p=(cos(a)*3.2,sin(a)*3.2,h-R(.2,4))
        rod((0,0,h*.51),p,.21,wood)
        if n!=2:
            egg(*p,3.61,3.13,2.43,[moss,leaf,forest,fern][j%4])
            if n==0:
                rod(p,(p[0],p[1],h*.32),.052,olive)
                for k in range(5):egg(p[0]+.08*(-1)**k,p[1],h*.32+k*.42,.19,.12,.31,lime)
        else:
            for side in [-1,1]:
                for k in range(6):
                    t=k*.15
                    point=Vector((-.5,.4,h))+Vector((cos(a)*5*t,sin(a)*5*t,4*t-6*t*t))
                    spread=Vector((-sin(a)*side,cos(a)*side,-.31))
                    spike(point,point+spread*(1-t)+Vector((.8*cos(a),.8*sin(a),-.42)),.29,.028,leaf if k%2 else fern)
    egg(-.5,.4,h,.93 if n==2 else 4,1 if n==2 else 4,1.1 if n==2 else 3,lime if n==1 else moss)
    finish('Crown'+str(n))
for j in range(12):
    a=j*2.4
    spike((0,0,0),(cos(a)*1.25,sin(a)*1.25,R(.47,1.62)),.22,.013,[moss,lime,leaf][j%3])
for j in range(5):egg(.19*cos(j*2),.19*sin(j*2),1.2+.18*j,.16,.19,.23,melon if j%2 else amber)
finish('Bromeliad')
for j in range(4):egg(R(-1.4,1.4),R(-1.4,1.4),.41,1.55,1.8,R(1.4,3.2),stone if j%2 else slate)
finish('Basalt')
for j in range(11):
    a=j*tau/11
    rod((cos(a)*.2,sin(a)*.2,0),(cos(a+.88)*.22,sin(a+.88)*.22,.11),.038,reed)
egg(0,0,.032,.21,.21,.055,umber)
finish('Nest')
rod((0,0,0),(0,.35,.04),.012,straw)
finish('Twig')
egg(0,0,0,.035,.055,.035,melon)
finish('Berry')
for j in range(9):egg(.22*cos(j*2.4),.18*sin(j*2.4),.085+j*.019,.14,.18,.14,[melon,straw,lime][j%3])
finish('Treat')
for j in range(5):egg(.16*cos(j*2.4),.12*sin(j*2.4),.053+j*.019,.12,.11,.09,russet)
finish('Chow')
for i in range(12):
    spike((0,0,.02),(.23*cos(i*2.4),.24*sin(i*2.4),.31+.09*sin(i)),.065,.01,leaf if i%2 else lime)
finish('Greens')
# Tangled branches on two old snags, under a broadleaf crown.
for x in [-9,9]:
    spike((x,0,0),(x,0,11),.41,.12,dark)
    egg(x,0,12,3,3,2,leaf)
    rod((x,0,6),(x*.52,0,9.11),.123,wood)
rod((-10,0,9),(10,0,9),.131,wood)
finish('Roost')
for side in [-1,1]:
    for j in range(4):
        disk(side*1.15,(j-2)*.18,0,.09,.45,ink)
        box(0,(j-2)*.18,.47,3,.17,.085,deck)
    disk(side*1.15,.29,.33,.052,.69,ink)
for j in [0,1]:box(0,.29,.76+j*.19,3,.076,.15,deck)
finish('Bench')
for j in range(15):
    a=j*2.4
    spike((cos(a)*.6,sin(a)*.6,0),(cos(a),sin(a),.35+sin(a)*.11),.155,.023,lime if j%2 else olive)
finish('Tuft')
for j in range(4):
    rod((j*1.53,0,0),(j*1.53,0,3.5+j*.44),.17,wood)
    for k in range(6):disk(j*1.53,0,k*.53,.184,.061,straw)
for j in range(3):
    box(j*1.53+.72,0,2.7+j*.51,1.84,1.38,.13,deck)
    rod((j*1.53,0,3.5+j*.44),(j*1.53+1.53,0,3.94+j*.44),.059,reed)
finish('Climber')
for j in range(4):
    spike((-3,j*.41,.26),(2.7,j*.42,.27),.21,.23,dark)
    rod((2.7,j*.42,.27),(2.74,j*.42,.27),.178,straw)
finish('Logs')
for s in [-1,1]:
    disk(s*13,0,0,.154,8.5,dark)
    box(s*13,0,7.89,.17,3,.19,wood)
    for y in [-1,0,1]:disk(s*13,y,7.94,.09,.35,aqua)
for y in [-1,0,1]:
    for j in range(26):
        def cable(x):return (x,y,7.5+.79*(x/13)**2)
        rod(cable(j-13),cable(j-12),.027,black)
disk(0,-4,0,.09,1.58,dark)
box(0,-4,1.52,1.07,.81,.12,deck)
for s in [-1,1]:
    disk(s*.43,-4,1.53,.036,.55,wood)
    spike((s*.55,-4,2.01),(0,-4,2.26),.19,.19,russet)
for j in range(28):egg(R(-.32,.32),R(-4.19,-3.81),1.59,.028,.025,.015,gold)
disk(4,-3,0,.12,2.83,wood)
box(4,-3,2.86,.62,.59,.09,deck)
finish('BirdGarden')
for i in range(6):egg(2*i-5,R(-.8,.8),-.54,1.17,1.17,1.33,slate if i%2 else stone)
finish('Breakwater')
# All fixed placements below are also linked in the editable .blend.
def add(key,x,z,size=1,y=0,angle=0):
    placements.append([key,round(x,3),round(z,3),round(size,3),round(y,3),round(angle,3)])
def gate(x,z,wide):
    for s in [-1,1]:
        for d in [-1,1]:disk(x+s*5,-z+d,0,.29,5.1,wood)
        for h in [1,3.7,4.5]:disk(x+s*5,-z,h,.33,.15,gold)
    for i in range(6):box(x,-z,5.44+i*.24,13-i*.92,4.6-i*.56,.33,reed if i%2 else straw)
    box(x,-z,4.34,10,.37,1.18,forest)
    for s in [-1,1]:box(x,-z,4.34+s*.52,10.1,.41,.051,gold)
    for i in [-1,1]:
        add('Crown2',x+8*i,z,.86)
        for j in range(6):add('Bromeliad',x+i*(6+j),z+1,.7)
def path(x,z,w,h):slab(x,-z,.005,w,h,.05,sand)
placements=book['lots']['zoo']=[]
slab(0,0,-.08,300,278,.16,moss)
for i in range(7):path(-144+i*48,0,6,275)
for i in range(6):path(0,-135+i*54,294,6)
path(179,27,68,6)
gate(0,27,10)
# Enclosure templates with a low stone sill, high transparent viewing panel, rails and shade shelter.
clear=m('Habitat glass','96dacc')
gl=mats[clear]
gl.node_tree.nodes.get('Principled BSDF').inputs['Alpha'].default_value=.056
gl.surface_render_method='BLENDED'
finish('ZooGround')
for j in range(4):
    slab(0,0,-.04,38,42,.15,[olive,moss,sand,fern][j])
    for side in [-1,1]:
        for axis in range(2):
            def wall(p,h,w,t,c):
                if axis:slab(side*19,p,h,t,w,.16,c)
                else:slab(p,side*21,h,w,t,.16,c)
            width=21 if axis else 19
            for height in [.17,.36,3.22]:wall(0,height,width*2,.31,stone if height<1 else dark)
            if axis:slab(side*19,0,1.8,.052,42,2.8,clear)
            else:slab(0,side*21,1.8,38,.052,2.8,clear)
            for k in range(-4,5):
                x,y=(19*side,k*5.25) if axis else (k*4.75,21*side)
                disk(x,y,0,.095,3.39,wood)
                disk(x,y,3.31,.117,.13,amber)
        for b in [-1,1]:disk(side*4,14+b*2.6,0,.2,4.7,dark)
    for k in range(5):box(0,14,4.7+k*.28,10-k*1.41,7-k*1.12,.32,reed if k%2 else straw)
    egg(10,6,.057,8 if j==1 else 5,7 if j==1 else 4,.052,pool)
    for n in range(22):
        a=n*tau/22
        egg(10+cos(a)*(8 if j==1 else 5),6+sin(a)*(7 if j==1 else 4),.047,.82,.8,.37,stone if n%2 else slate)
    for n in range(8):
        a=n*.71
        egg(11*cos(a),12*sin(a),.036,3+n%3,3.7,.014,[fern,forest,straw,olive][j])
    box(0,-19,.15,3.14,1.1,.19,wood)
    for x in [-1.4,1.4]:disk(x-4,-22,0,.093,1.64,wood)
    box(-4,-22,1.5,3.31,.17,.83,forest)
    finish('Habitat'+str(j))
order='Giraffe Tiger Elephant Zebra Panda Caiman Rhino Lemur Hippo RedPanda Camel Lion SnowLeopard Capybara Jaguar Tapir Okapi Llama Gazelle Fox Wolf Tortoise Bison Anteater Deer Boar Bear Howler Macaw Toucan'.split()
for i,key in enumerate(order):
    x=(i%6)*48-120
    z=(i//6)*54-108
    book['zoo'].append([key,x,z])
    habitat=2 if key in ['Giraffe','Lion','Zebra','Camel','Gazelle','Elephant','Rhino'] else 1 if key in ['Caiman','Hippo','Tapir','Jaguar'] else 3 if key in ['Panda','Lemur','RedPanda','Howler','Macaw','Toucan'] else 0
    add('Habitat'+str(habitat),x,z)
    if habitat==3:add('Climber',x-12,z+1,1.36)
    if habitat==1:add('Logs',x-9,z+6,1.5)
    if habitat==0:add('Basalt',x-11,z-6,1.35)
    if habitat==2:add('Crown1',x-11,z+5,.49)
    for j in range(48):
        a=j*2.4
        add('Tuft',x+R(9,17)*cos(a),z+R(10,17)*sin(a),R(.44,1.36),.05)
    for j in range(4):
        add('Crown1',x+R(-16,16),z-18,R(.49,.92))
    add('Bench',x+12,z+22.1,1,0,pi)
    add('Crown1',x+16,z+22,.54)
    for k in [-14,-11,8,16]:add('Bromeliad',x+k,z+22.2,.62)
    for s in [-1,1]:
        add('Crown'+str(i%3),x+s*13,z-14,.74)
        add('Basalt',x+s*15,z+9,.88)
        for j in range(5):add('Bromeliad',x+s*16,z+3*j-12,.85)
    for a,b,w,h in [[19,0,.32,42],[-19,0,.32,42],[0,21,38,.32],[0,-21,38,.32]]:book['walls'].append([x+a,z+b,w,h])
for area,w in [('jungle',490),('reserve',410)]:
    placements=book['lots'][area]=[]
    slab(0,0,-.1,w*2,600,.2,forest if area=='jungle' else olive)
    gate(0,293,10)
    path(0,34,6,651)
    for z in [-211,0,211]:path(0,z,w*1.81,4)
    for s in [-1,1]:path(s*w*.9,0,4,424)
    # Meandering oxbows with stepping-stone banks, interrupted at the three path crossings.
    for j in range(-69,69):
        z=j*4
        if min(abs(z-t) for t in [-211,0,211])<6:continue
        def river(z):return 83+27*sin(z*.041)
        panel([(river(k)+s*8,-k,.062) for k,s in [(z,-1),(z+4,-1),(z+4,1),(z,1)]],pool)
        if j%3==0:add('Basalt',river(z)+9,z,.52)
    for j in range(4500 if area=='jungle' else 1050):
        x=R(-w+5,w-5);z=R(-296,296)
        if abs(x)<7 or abs(abs(x)-w*.9)<5 or min(abs(z-t) for t in [-211,0,211])<6 or abs(x-river(z))<12:continue
        add('Crown'+str(j%3),x,z,R(.64,1.61),0,R(0,6.28))
        add('Bromeliad',x+1,z,R(.61,2.3))
        if j%9==0:add('Basalt',x-2,z,R(.75,2.8))
    for s in [-1,1]:
        for j in range(45):
            add('Basalt',s*(w-4),j*13-288,R(3,6))
    for z in range(-299,290,3):
        for side in [-1,1]:
            add('Tuft',side*R(3.55,4.12),z,R(.68,1.31))
            if z%9==0:add('Bromeliad',side*R(4.5,6),z,R(.53,1.12))
            if z%21==0:add('Crown2',side*R(7,10),z,R(.83,1.32))
    for z in [-226,-20,188,283]:
        for side in [-1,1]:add('Bench',side*4,z,1,0,side*1.57)
    finish(area.title()+'Ground')
book['herds']['jungle']='Jaguar Tapir Caiman Howler Capybara Anteater Boar Tortoise'.split()
book['herds']['reserve']='Elephant Tiger RedPanda Okapi'.split()
