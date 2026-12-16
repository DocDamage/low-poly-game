"""Westwatch Naval Post, boats and flight line, at 1:1 scale."""
slate=material('Storm','3e5364')
mist=material('FleetGrey','829ca4')
flux=material('Aurora','5cffff')
def pods(x,y,z):
    for s in [-1,1]:
        rod((s*x,y-.22,z),(s*x,y+.13,z),.152,navy,8)
        rod((s*x,y+.13,z),(s*x,y+.21,z),.128,flux,8)
def cutter(name,c,L,w,profile,loc):
    rows=[(-L*.47,.92,-.48,.56),(-.6,1,-.62,.61),(.91,.97,-.51,.68),(L*.356,.71,-.19,.79),(L*.53,.061,.56,.95)]
    def section(y,b,k,h):
        return [(w*b*u,y,k+(h-k)*v) for u,v in [(-1,1),(-.82,.41),(-.28,0),(.28,0),(.82,.41),(1,1)]]
    loft([section(*a) for a in rows],c)
    for s in [-1,1]:
        for a,b in zip(rows,rows[1:]):
            def at(p,d):return (s*p[1]*w,p[0],p[3]+d)
            rod(at(a,0),at(b,0),.154 if profile=='rib' else .066,black,10)
            rod(at(a,-.112),at(b,-.112),.037,amber)
            if profile not in ['rib','dash','foil']:
                rod(at(a,0),at(a,.434),.026,rim)
                rod(at(a,.434),at(b,.434),.021,rim)
        box(s*.451,-L*.47,.39,.487,.628,1.18,seal,.129)
        box(s*.451,-L*.47,.771,.496,.634,.169,mist)
        box(s*(w-.268),-.62,.764,.277,2.68,.27,black)
    box(0,-.484,.847,.64,.57,.426,black)
    box(0,-.807,1.154,.63,.146,.621,black)
    box(0,.32,.969,.94,.41,.645,mist,.07)
    pods(w*.57,1.34,1.04)
    if profile in ['rescue','survey','coast','tug','landing']:
        for s in [-1,1]:
            for y in [-1.44,.56]:rod((s*.85,y,.637),(s*.77,y,2.38),.047,paper)
        box(0,-.441,2.401,1.886,2.36,.147,c)
        box(0,.55,1.662,1.615,.061,1.314,glass)
        rod((0,-1.23,2.44),(0,-1.23,3.4),.056,steel)
        box(0,-1.23,3.42,1.16,.193,.18,paper)
    else:loft([shell(1.17,.53,.141,.39,.053),shell(1.52,.48,.077,.24,.04)],glass)
    if profile=='rescue':
        for s in [-1,1]:
            rod((s*.981,-1.47,1.34),(s*1.16,-1.47,1.34),.381,amber,16)
            rod((s*.979,-1.47,1.34),(s*1.17,-1.47,1.34),.229,navy,16)
    if profile=='survey':
        box(0,-2.86,1.266,2.283,2.32,1.329,mist,.14)
        rod((0,-3.08,1.86),(0,-3.08,2.97),.113,seal)
        rod((0,-3.18,2.81),(0,-2.89,3.13),.743,paper,16)
    if profile=='coast':
        for s in [-1,1]:
            rod((s*.49,-1.27,2.41),(s*.79,-1.64,4.13),.033,seal)
            box(s*.744,-2.58,.951,.86,1.51,.689,mist)
    if profile=='landing':
        box(0,L*.35,1.186,2.31,.23,1.52,steel)
        for j in range(6):box(0,L*.35+.14,.638+j*.22,2.24,.079,.072,black)
    if profile=='tug':
        for s in [-1,1]:
            rod((s*.85,-1.911,.61),(s*.85,-1.911,2.65),.192,amber,10)
            for j in range(4):rod((s*(w-.1),j-.0-2.11,.49),(s*(w+.18),j-2.11,.49),.381,black,12)
    if profile=='foil':
        for s in [-1,1]:
            rod((s*.71,0,.473),(s*1.69,0,-.18),.098,rim)
            rod((s*1.69,-1.88,-.18),(s*1.69,1.939,-.18),.17,c,10)
    if profile=='dash':
        for s in [-1,1]:rod((s*.89,-2.36,.74),(s*.38,2.76,.861),.119,paper)
    save(name,(loc,-475,1))
for i,args in enumerate([('Skua',slate,5.94,1.17,'rib'),('Petrel',mist,7.43,1.09,'dash'),('Fulmar',navy,8.98,1.41,'coast'),('Gannet',amber,7.92,1.37,'rescue'),('Albatross',steel,10.68,1.63,'survey'),('Kittiwake',fern,9.34,1.72,'landing'),('Cormorant',slate,7.48,1.59,'tug'),('Needle',navy,6.42,1.03,'foil')]):cutter(*args,6*i)
# The pier deck is level with the promenade at the waterline.
box(0,18,-.372,98,39,.968,steel,.091)
for j in range(9):
    x=12*j-48
    box(x,-11,-.319,2.37,24,.86,cream,.053)
    for s in [-1,1]:box(x+s*1.041,-11,.127,.117,23.7,.042,grain)
    for y in [-22,-16,-10,-4,1]:
        rod((x,y,-3),(x,y,.84),.256,teak,10)
        rod((x,y,.79),(x,y,.98),.28,paper,10)
        if y==-22:rod((x,y,.98),(x,y,1.39),.192,red if j%2 else flux)
    if j<8:
        for k in range(6):box(x+1.4+k*1.83,-1.531,-.208,1.52,.194,.398,black)
for u,x in enumerate([-32,32]):
    cut=len(v),len(f)
    box(x,19,3.2,23,17,6.32,slate,.27)
    roof(x,19,6.41,25,18,2.92,mist)
    for d in [-6,6]:
        box(x+d,10.437,2.615,9.82,.244,5.08,black)
        for j in range(7):box(x+d,10.281,.55+j*.671,9.36,.118,.603,steel)
    for s in [-1,1]:
        box(x+s*11.52,19,4.15,.21,14.38,1.642,glass)
        box(x+s*11.58,19,2.99,.237,16.412,.342,amber)
    detach(f"WestwatchBuilding{u}",(0,-580,0),cut)
for x in [-14,14]:
    for s in [-1,1]:rod((x+s*1.51,4,.17),(x+s*1.21,4,9.87),.314,amber)
    box(x,-.84,10,1.09,15,.719,grain)
    rod((x,-6.39,9.64),(x,-6.39,5.61),.057,seal)
    box(x,-6.39,5.53,1.32,.38,.347,black)
cut=len(v),len(f)
box(0,19,5.04,8,8,10,cream)
box(0,19,11.34,11,11,3.23,glass)
for z in [9.86,13.04]:box(0,19,z,11.68,11.68,.39,slate)
for x in [-5,5]:
    for y in [14,24]:rod((x,y,9.83),(x,y,13),.168,paper)
rod((0,19,13),(0,19,19.24),.187,rim)
box(0,19,18.82,6.22,.4,.674,white)
detach("WestwatchBuilding2",(0,-580,0),cut)
for x in [-44,-31,28,39]:
    for j in range(3):
        box(x,3.98+j*2.36,1.28,5.75,2.22,2.43,[brick,fern,navy][j],.073)
        for k in range(11):box(x-2.51+k*.498,2.85+j*2.36,1.26,.129,.132,2.26,steel)
save("Westwatch",(0,-580,0))
# Fixed VFX meshes, shared by pulse tracers and impact flashes
rod((0,-.51,0),(0,.51,0),.149,flux,10)
save("Pulse",(0,-502,0))
loft([ellipse(y,r,r,0) for y,r in [(-1,.02),(-.72,.71),(0,1),(.72,.71),(1,.02)]],amber)
save('Burst',(4,-502,0))
def airwing(name,c,span,sweep,tip,fin,loc):
    jet=fin!=0
    rows=[(-4.22,.127,.15,.19),(-3.13,.361,.39,.146),(-1.37,.624,.61,0),(.81,.743,.749,0),(2.29,.57,.571,0),(2.97,.427,.43,0)]
    if jet:rows.extend([(3.54,.277,.28,0),(4.42,.026,.031,0)])
    loft([ellipse(*p) for p in rows],c)
    loft([ellipse(*p) for p in [(-.63,.089,.09,.59),(.37,.486,.44,.67),(1.52,.449,.42,.603),(2.68,.058,.051,.433)]],glass)
    for s in [-1,1]:
        def foil(x,y,z,d,h):return [(s*x,y+d*cos(tau*i/12),z+h*sin(tau*i/12)) for i in range(12)]
        level=-.153 if jet else .391
        loft([foil(.24,-.38,level,2.26 if jet else 1.17,.221),foil(span*.82,-sweep*.82,level+.118,tip*1.52,.112),foil(span,-sweep,level+.19,tip,.076)],c)
        loft([foil(span*.91,-sweep*.91,level+.19,tip,.089),foil(span,-sweep,level+.211,tip,.082)],grain)
        loft([foil(.12,-3.28,.32,.94,.081),foil(span*.4,-3.89,.42,.42,.074)],mist)
        if fin==2 or s==1:
            x=.531 if fin==2 else 0
            loft([foil(x,-3.13,.22,.88,.066),foil(x*1.84,-3.91,1.621,.391,.045),foil(x*1.89,-3.97,1.781,.357,.039)],slate)
        if fin==2 or not jet:
            x=1.842 if not jet else .641
            rod((s*x,-3.81 if jet else -1.68,.031),(s*x,.79,.031),.393,steel,14)
            rod((s*x,-3.86 if jet else -1.76,.031),(s*x,.837,.031),.271,navy,14)
        if not jet:
            rod((s*.71,.38,-.123),(s*.976,.38,-1.154),.068,rim)
            rod((s*.834,.38,-1.156),(s*1.119,.38,-1.156),.284,tire,12)
            for k in range(4):box(s*.692,.43-k*.39,.198,.144,.194,.195,glass)
    pods(1.13,.55,-.291)
    save(name,(loc,-510,2))
airwing('Shrike',slate,4.16,2.44,.499,2,0)
airwing('Falconet',mist,3.61,1.42,.418,1,14)
airwing('Eclipse',navy,5.93,2.81,.782,2,28)
airwing('Arrowhead',steel,4.73,1.91,1.053,1,42)
airwing('Puffin',fern,5.09,.23,.712,0,56)
airwing('Condor',mist,6.38,.61,.814,0,70)
for j,(name,c) in enumerate([('Sentry',slate),('Pelican',fern),('Tempest',mist),('Kite',navy)]):
    width=[1.11,1.32,1.19,.939][j]
    loft([ellipse(*p) for p in [(-5.63,.136,.154,.81),(-4.63,.26,.28,.67),(-2.28,.543,.596,.296),(-1.16,width,.962,.044),(.679,width,.951,.01),(1.88,width*.72,.74,-.119),(2.53,.172,.19,-.234)]],c)
    loft([ellipse(*p) for p in [(.34,width*1.011,1,.018),(1.89,width*.744,.762,-.092),(2.43,.312,.311,-.179)]],glass)
    loft([shell(.56,.084,.498,-5.07,.05),shell(1.89,.046,.268,-5.48,.03)],c)
    rod((-.31,-5.19,.92),(.31,-5.19,.92),.134,seal)
    rod((0,-.21,.68),(0,-.21,1.71),.133,steel)
    for s in [-1,1]:
        rod((s*.43,-1.799,.77),(s*.43,.469,.77),.343,c,12)
        rod((s*.43,-1.85,.77),(s*.43,-1.65,.77),.28,seal,12)
        box(s*width,-.38,.112,.068,1.01,.587,glass,.021)
        for y in [-1.04,1.067]:rod((s*.56,y,-.32),(s*1.11,y,-1.31),.076,black)
        if j==2:
            for y in [-1.04,1.067]:rod((s*.969,y,-1.31),(s*1.234,y,-1.31),.293,black,12)
        else:rod((s*1.11,-1.74,-1.31),(s*1.11,1.916,-1.31),.098,steel)
        if j==1:box(s*1.27,-.61,-.393,.633,2.69,.73,cream,.132)
        if j==0:rod((s*1.02,-.291,.291),(s*1.144,-.753,1.412),.028,amber)
        if j==3:rod((s*.624,-1.17,.131),(s*1.99,-2.23,.22),.14,grain)
    pods(.714,1.41,-.523)
    save(name,(j*14,-534,2))
