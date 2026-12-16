# Lagoon-side bathhouse, adjoining the existing spa.
for cx,job,title in [(-132,'sauna','Cedar Sauna'),(-109,'massage','Lagoon Massage'),(-86,'plunge','Cold Plunge'),(-63,'yoga','Sun Salutation')]:
    plank(cx,-32,1.3,13,9)
    floor(cx,-32,13,9)
    poi(title,cx,-34.5,job)
    if job in ['sauna','massage']:
        for side in [-1,1]:
            for y in [-36,-28]:post(cx+6*side,y,1.3,3.6)
            for j in range(14):slab(cx+side*6,-32,1.43+j*.227,.2,8.1,.213,pale if j%3 else deck)
            solid(cx+side*6,-32,.2,8)
        for j in range(14):slab(cx,-28,1.43+j*.227,12,.17,.214,deck)
        solid(cx,-28,12,.19)
        slab(cx,-32,4.88,13.4,9.5,.26,dark)
        for x in range(-6,7):slab(cx+x,-32,5.13,.82,9.7,.25,reed)
        if job=='sauna':
            for side in [-1,1]:
                for j in range(3):
                    x=cx+side*(3.2+j*.9)
                    for t in range(5):slab(x+(t-2)*.17,-32,1.75+.43*j,.155,6.9,.1,pale)
                    slab(x+side*.34,-32,1.55+j*.215,.12,6.87,.43+j*.43,wood)
                solid(cx+side*4.1,-32,2.78,6.9)
            disk(cx,-29.5,1.3,.76,1,black)
            for j in range(14):oval(cx+R(-.54,.54),-29.5+R(-.49,.49),2.34,.19,.18,.17,black if j%4 else amber)
            solid(cx,-29.5,1.62,1.62)
        else:
            for x in [-3,0,3]:
                for s in [-1,1]:
                    for y in [-33,-31]:disk(cx+x+s*.44,y,1.3,.068,.8,wood)
                box(cx+x,-32,2.1,1.18,2.68,.24,linen,.095)
                box(cx+x,-32.62,2.23,1.21,.83,.08,aqua)
                oval(cx+x,-31.02,2.26,.45,.32,.14,linen)
                solid(cx+x,-32,1.23,2.67)
    elif job=='plunge':
        disk(cx,-31,1.3,2.36,.84,wood,36)
        disk(cx,-31,2.15,2.18,.08,sky,36)
        for j in range(32):
            a=j*tau/32
            disk(cx+2.36*cos(a),-31+2.36*sin(a),1.3,.12,.98,pale)
        solid(cx,-31,4.8,4.8)
    else:
        for j in range(-2,3):box(cx+2*j,-32,1.33,1.34,2.54,.05,aqua if j%2 else melon)
# Timed kayak circuit outside the eastern piers.
plan['race']=[[151,17],[168,40],[167,67],[182,83],[186,53],[171,18],[146,7]]
for i,(x,y) in enumerate(plan['race']):
    for side in [-1,1]:
        u=x+side*3
        oval(u,y,.24,.5,.5,.47,linen)
        disk(u,y,.41,.056,2.45,wood)
        panel([(u,y,2.94),(u,y,2.12),(u+1.1*side,y,2.64)],aqua if i%2 else melon)
poi('Lagoon Sprint',155,-4,'race')
finish('Wellness')
