"""Period sets for the Bell Street story and the New Avalon plazas."""
def prop(key):
    save(key,((len(objects)%8)*17,-390-(len(objects)//8)*17,0))
for taxi in [True,False]:
    m=grain if taxi else paint
    box(0,0,.67,1.56,4.07,.64,m,.14)
    box(0,-.49,1.125,1.66,2.72,.63,m,.096)
    loft([shell(1.23,.821,1.32,-.49,.12),shell(1.92,.76,1.21,-.51,.13)],glass)
    box(0,-.51,1.96,1.72,2.64,.161,seal,.073)
    box(0,1.39,1.083,1.18,1.39,.47,m,.141)
    box(0,2.084,.91,1.03,.099,.77,chrome,.045)
    for j in range(-6,7):prism(j*.069,2.136,.907,.039,.028,.67,seal)
    for s in [-1,1]:
        box(s*.87,-.03,.39,.37,1.84,.11,black)
        box(0,s*2.14,.417,2.04,.129,.134,rim,.046)
        for y in [-1.71,-.58,.72]:rod((s*.77,y,1.26),(s*.742,y,1.96),.056,m)
        rod((s*.725,1.97,.978),(s*.725,2.16,.978),.162,rim,14)
        rod((s*.725,2.16,.978),(s*.725,2.18,.978),.136,white,14)
        box(s*.61,-2.05,.72,.208,.112,.155,red)
        for j in range(7):box(s*.594,1.09+j*.103,1.063,.026,.046,.25,black)
        for y in [1.32,-1.35]:
            for j in range(12):
                def pt(k):return (s*.88,y+.54*cos(pi*k/12),.48+.54*sin(pi*k/12))
                rod(pt(j),pt(j+1),.145,seal)
        if taxi:
            for j in range(15):
                for k in [0,1]:prism(s*.836,.49-.14*j,.71+.132*k,.025,.14,.132,seal if (j+k)%2 else cream)
    if taxi:box(0,-.27,2.141,.81,.35,.241,grain,.071)
    prop("Hack" if taxi else "Vintage")
rod((-.132,0,0),(.132,0,0),.459,tire,24)
for s in [-1,1]:
    rod((s*.131,0,0),(s*.143,0,0),.357,cream,24)
    rod((s*.141,0,0),(s*.15,0,0),.277,black,24)
    for j in range(10):rod((s*.152,0,0),(s*.152,.27*cos(j*pi/5),.27*sin(j*pi/5)),.019,rim)
    rod((0,0,0),(s*.194,0,0),.091,grain,12)
prop('Wirewheel')
box(0,0,0,.35,.16,.23,clay,.022)
for s in [-1,1]:box(s*.15,0,0,.025,.17,.24,teak)
for j,(r,m) in enumerate([(.094,black),(.08,grain),(.055,glass)]):rod((0,.07+.038*j,0),(0,.11+.038*j,0),r,m,16)
box(-.09,0,.137,.08,.05,.045,grain)
prop('Brownie')
box(0,0,0,.22,.006,.153,cream)
box(0,-.004,.004,.19,.002,.12,teak)
prop('Print')
for s in [-1,1]:box(s*.95,0,1,.09,.1,2,teak)
box(0,0,1.63,2.7,.11,1.19,navy)
prop('Banner')
for z,r,h,m in [(0,.253,.034,clay),(.071,.181,.147,teak),(.038,.186,.035,seal)]:rod((0,0,z-h/2),(0,0,z+h/2),r,m,18)
box(0,0,-.83,.48,.299,.48,clay,.06)
prop('Fedora')
for j,tint in enumerate(['935348','447873','955841','536663','664633','825c49']):
    wall=material('Masonry'+str(j),tint)
    box(0,0,3.87,8,5,7.75,wall)
    for s in [-1,1]:
        for k in range(15):prism(s*3.826,-2.48,.28+.501*k,.37,.28,.47,cream if k%2 else teak)
    for x in [-2.68,0,2.68]:
        for z in [1.59,5.89]:
            box(x,-2.57,z,2,.22,2.54,cream)
            box(x,-2.61,z,1.75,.24,2.24,glass)
            box(x,-2.74,z,.09,.07,2.24,teak)
            box(x,-2.74,z+.31,1.77,.07,.09,teak)
            box(x,-2.71,z-1.23,2.16,.42,.13,cream)
            if j%2:box(x,-2.7,z+1.24,2.16,.29,.18,teak)
    box(0,-2.74,1.42,1.59,.1,2.84,clay)
    for s in [-1,1]:
        box(s*.37,-2.805,1.82,.61,.04,1.59,glass)
        rod((s*.11,-2.84,1),(s*.11,-2.84,1.44),.031,grain)
    box(0,0,7.8,8.25,5.38,.36,black)
    box(0,-2.54,3.95,8.1,.33,.96,navy)
    for k in range(16):
        x=k*.5-3.75
        loft([[(x+s*.25,y,z+d) for s,d in [(-1,0),(1,0),(1,.11),(-1,.11)]] for y,z in [(-2.53,3.29),(-3.61,2.97)]],(brick if j%2==0 else paint) if k%2 else cream)
    prop('Front'+tint)
for j in range(24):prism(0,j*.5-5.75,-.1,11,.492,.2,clay if j%3 else teak)
for s in [-1,1]:
    box(5*s,0,2.4,.2,12,5,clay)
    box(0,5*s,2.4,10,.2,5,brick)
    for y in range(-4,5,2):box(4.88*s,y,2,.12,.14,4,grain)
box(0,2.85,.55,6,1.25,1.1,clay)
box(0,2.85,1.12,6.22,1.43,.11,teak)
for x in range(7):
    for z in range(3):
        box(-1.9+x*.64,4.79,1.25+z*.45,.51,.25,.34,grain if x==6 else seal)
        box(-1.9+x*.64,4.65,1.25+z*.45,.21,.05,.071,cream)
prop("Lobby")
box(0,0,.76,2.65,8.75,.84,brick,.13)
box(0,0,1.92,2.4,8.5,1.65,glass,.11)
box(0,0,2.9,2.78,9,.34,black,.155)
box(0,0,3.15,1.81,6.9,.22,teak,.088)
for s in [-1,1]:
    for k in range(7):box(s*1.22,3.9-k*1.3,1.93,.13,.105,1.35,grain)
    for z in [1.22,2.55]:box(s*1.22,0,z,.16,8.61,.12,cream)
    for t in [-1,1]:
        rod((s*.83,t*4.36,1),(s*.83,t*4.49,1),.172,white,12)
        rod((s*.96,t*2.84,.37),(s*1.28,t*2.84,.37),.355,black,16)
        box(s*.47,t*4.28,1.91,.093,.103,1.39,grain)
prop("Carriage")
for length,key in [(66,'Rails'),(32,'Spur')]:
    for s in [-1,1]:box(s*.85,0,.085,.13,length,.19,steel)
    for j in range(length):prism(0,j-length/2,.065,2.8,.3,.15,clay)
    prop(key)
for j in range(10):box(-j*.67,0,0,.67,.16,.19,paper if j%2 else brick)
prop("Barrier")
rod((0,0,-1),(0,0,1),.16,steel)
prop("Post")
rod((0,-.15,1),(0,.15,1),.23,red,16)
prop("Beacon")
box(0,110,-.15,9,245,.3,coal)
box(0,110,5.4,9,245,.45,black)
for s in [-1,1]:
    box(s*4.45,110,2.5,.38,245,6,steel)
    box(s*.85,110,.11,.13,245,.13,rim)
    rod((s*4.19,-12,1.27),(s*4.19,232,1.27),.11,teak)
for j in range(0,224,2):
    prism(0,j,.05,2.53,.24,.08,teak)
    if j%8:continue
    for s in [-1,1]:
        prism(s*4,j,2.58,.32,.42,5.3,black)
        rod((s*4,j,3.63),(s*1.83,j,5.21),.24,black)
    box(0,j,5,1.3,.28,.14,white)
save('Tunnel',(603,0,0))
box(0,0,.2,8,.52,.04,grain)
box(-3,0,1,.8,.68,1.4,teak)
for k in range(3):box(-3.2+.2*k,-.36,1.28,.13,.15,.16,amber)
prop('Relay')
for k in range(-8,9):rod((k*.5,0,0),(k*.5,0,5),.078,steel)
for z in [.51,4.49]:box(0,0,z,8.2,.14,.16,steel)
prop("Grate")

for j,m in enumerate([cream,teak,rim,clay]):
    rod((0,0,-.01),(0,0,.058),11.5,m,24)
    for x,y in [(3.1,56),(56,3.1)]:
        prism(0,0,.052 if x<4 else .058,x,y,.04,cream)
        for s in [-1,1]:prism(s*1.61 if x<4 else 0,0 if x<4 else s*1.61,.056,.12 if x<4 else x,y if x<4 else .12,.044,clay)
    save('Plaza'+str(j),(681+64*j,0,0))
for s in [-1,1]:
    rod((s*.89,0,0),(s*.89,0,.45),.069,navy)
    box(s*.89,0,.043,.16,.47,.081,steel)
    box(s*.89,0,.38,.14,.48,.073,steel)
for j in range(4):box(0,j*.138-.207,.47,2.31,.124,.107,teak,.025)
prop('Bench')
box(0,0,.43,2.8,1.3,.94,clay,.07)
for s in [-1,1]:
    box(s,0,1,.08,.1,2.2,teak)
    box(s,0,.47,.14,1.34,.99,grain)
box(0,-.68,.48,.24,.12,.25,grain)
prop('Cache')
rod((0,0,-.5),(0,0,.5),.045,cream)
prop('Line')
for i in range(24):
    def ring(k):return (.555*cos(k*pi/12),0,.555*sin(k*pi/12))
    rod(ring(i),ring(i+1),.069,amber)
prop('Hoop')
box(0,0,0,.94,.55,.76,clay,.105)
box(0,-.24,.18,.93,.113,.37,teak,.058)
for s in [-1,1]:box(s*.31,0,0,.107,.59,.78,black)
box(0,-.3,0,.17,.087,.18,grain)
prop('Postbag')
rod((0,0,-.5),(0,0,.5),.5,clay,14)
prop('Mud')
rod((-.044,0,0),(.044,0,0),.2,black,18)
rod((-.046,0,0),(.046,0,0),.15,teak,18)
rod((-.051,0,0),(.051,0,0),.061,steel,12)
prop("Cartwheel")
box(0,0,.37,.72,.86,.12,paint)
for s in [-1,1]:
    box(s*.34,0,.52,.055,.86,.34,paint)
    box(0,s*.41,.51,.64,.04,.3,grain)
    rod((s*.28,.3,.66),(s*.28,-.8,.66),.035,steel)
for i,m in enumerate([red,grain,paper,brick]):
    x=.15 if i%2 else -.15
    y=.18 if i<2 else -.18
    z=.91+.055*(i%3)
    rod((x,y,.43),(x,y,.71),.128,brick,10)
    rod((x,y,.71),(x,y,z),.017,leaf)
    for k in range(6):rod((x,y,z),(x+.11*cos(k*pi/3),y+.11*sin(k*pi/3),z+.046),.048,m)
    rod((x,y,z),(x,y,z+.064),.047,grain)
prop("Flowercart")
