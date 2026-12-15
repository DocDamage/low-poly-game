# Fronts face the boulevard (-Y). The displays share one continuous mapping per venue.
def strip(key,title,event,tour,price):
    finish(key,title,event,tour,price,200)
    manifest[key]['group']='City landmarks'
site(142,140,False)
roundel(0,0,.22,54,12,'ink',96)
for j in range(-14,25):
    a=j*pi/50;b=(j+1)*pi/50
    roundel(0,0,45+55*sin(a),55*cos(a),55*(sin(b)-sin(a)),'display',112,cos(b)/cos(a))
for j in range(4):roundel(0,0,1+j*2.9,54.3, .35,'light',96)
box(0,-55,.22,33,12,7,'glass')
box(0,-56,7,38,14,.6,'gold')
for i in range(-5,6):box(i*3,-61,.24,.26,.34,6.8,'ink')
strip('Pearl','The Neon Pearl','Orbital premiere',['Ticket atrium','Immersion bowl','Projection gallery'],155000)
site(52,134,False)
for s in [-1,1]:
    facade(s*18,0,.22,11,120,16,4,'ink','glass')
    box(s*12,0,4,1,120,12,'display')
    for i in range(-6,7):
        y=i*10
        box(s*11,y,.22,.6,.66,16,'gold')
        beam((s*11,y,15),(s*6,y,20),.55,'ink')
        beam((s*6,y,20),(0,y,21),.55,'ink')
    beam((s*11,-60,4),(s*11,60,4),.3,'light')
for i in range(-8,8):
    x=i*1.5
    beam((x,-60,21.6-x*x*.036),(x+1.5,-60,21.6-(x+1.5)**2*.036),.32,'light')
    box(x+.75,0,21.6-(x+.75)**2*.036,1.56,120,.23,'display')
strip('Mile','Mirage Mile','Midnight buskers',['Neon gate','Ribbon of light','Street stage'],85000)
for j,(key,name,c,m) in enumerate([('Flush','Royal Flush Club','red','gold'),('Cactus','Lucky Succulent','teal','ice'),('Dice','Paradice Palace','purple','pink')]):
    site(84,74)
    facade(0,0,.22,63,53,11,2,c,'ink')
    for i in range(3):
        w=56-12*i
        if j==1:roundel(0,4,11+i*5,w*.5,5,'glass',48,.88,.6)
        else:facade(0,4,11+i*5,w,32-6*i,5,1,c,'glass')
        box(0,-12+i*3,15+i*5,w,.5,.48,m)
    for s in [-1,1]:
        for n in range(3):
            x=s*(21+4*n)
            h=15+(n if j==0 else 3-n)*3
            roundel(x,-26,.22,2,h,c,8)
            for z in [1,6,h-1,h]:roundel(x,-26,z,2.1,.41,'light',8)
            if j==1:dome(x,-26,h,2.2,4,m)
            elif j==0:roundel(x,-26,h,2.1,5,m,8,.01)
            else:
                box(x,-26,h,4,4,4,'cream')
                for t in [-1,0,1]:roundel(x+t,-28,h+2+t,.37,.53,'ink')
    box(0,-27,5,38,1,6,'display')
    box(0,-29,4.52,40,9,.54,m)
    for x in range(-18,19,2):
        if abs(x)>3:roundel(x,-32,.22,.17,4.32,m)
        for z in [4.8,11.2]:roundel(x,-27.6,z,.19,.34,'light')
    strip(key,name,['Swing night','Desert lights','High roller revue'][j],['Reel hall','Roulette salon','Show lounge'],73000+j*8000)
