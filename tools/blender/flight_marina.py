"""Marina and hangar display models. Local origin is the waterline or flight centre."""
lagoon=material('Lagoon','10bbab')
violet=material('Plum','7043be')
police_blue=material('Beacon','276ae9')
def marine(name,color,stations,x):
    ski=len(stations)==4
    def band(h,m):
        loft([[(u*w,y,k+(z-k)*t+h) for u,t in [(-1,1),(-.8,.4),(-.19,0),(.19,0),(.8,.4),(1,1)]] for y,w,k,z in stations],m)
    band(0,navy if ski or name=='Harbor' else paper)
    for side in [-1,1]:
        for a,b in zip(stations,stations[1:]):
            def edge(p,dz):return (side*p[1],p[0],p[3]+dz)
            rod(edge(a,0),edge(b,0),.069 if ski else .104,color,8)
            rod(edge(a,-.079),edge(b,-.079),.026,seal)
            if name=='Reef':rod(edge(a,.073),edge(b,.073),.207,black,10)
            if name in ['Harbor','Angler']:
                rod(edge(a,0),edge(a,.37),.022,rim)
                rod(edge(a,.37),edge(b,.37),.024,rim)
    if ski:
        loft([shell(.26,.332,.87,-.55,.14),shell(.657,.189,.679,-.46,.11),shell(.784,.16,.31,-.79,.087)],seal)
        loft([shell(.29,.46,.59,.86,.18),shell(.64,.321,.412,.84,.14),shell(.84,.189,.161,.56,.08)],color)
        rod((0,.63,.72),(0,.397,1.057),.068,black)
        rod((-.42,.397,1.057),(.42,.397,1.057),.036,seal)
        for s in [-1,1]:
            box(s*.397,-.44,.331,.192,1.34,.064,tire)
            rod((s*.31,.397,1.057),(s*.43,.397,1.057),.046,color)
            rod((s*.28,-1.12,.55),(s*.39,.11,.32),.039,color)
            if name=='Ripple':box(s*.59,-.76,.201,.19,1.56,.274,lagoon,.061)
        if name=='Surge':
            loft([shell(.794,.233,.132,.67,.063),shell(1.007,.207,.053,.54,.033)],glass)
            box(0,-1.31,.539,.61,.49,.396,black,.09)
        if name=='Spark':
            box(0,-1.19,.67,.86,.168,.081,paper)
            for s in [-1,1]:rod((s*.31,-1.11,.31),(s*.31,-1.19,.66),.039,color)
        rod((0,stations[0][0],.081),(0,stations[0][0]-.17,.081),.122,black,12)
    else:
        stern=stations[0][0]
        box(0,-.49,.866,.589,.63,.42,black,.09)
        box(0,-.84,1.127,.61,.136,.616,color,.044)
        box(0,.31,.872,.826,.45,.612,paper,.079)
        loft([shell(1.14,.401,.176,.31,.06),shell(1.47,.364,.082,.21,.038)],glass)
        for s in [-1,1]:
            box(s*.462,stern-.186,.37,.389,.47,1.096,navy,.125)
            box(s*.462,stern-.186,.729,.398,.474,.169,color,.045)
            if name=='Twinfin':
                rod((s*1.08,stern,.089),(s*1.08,2.38,.089),.327,rim,12)
                rod((s*1.08,2.38,.089),(s*1.08,2.59,.237),.292,rim,12)
                box(s*.854,-.821,.78,.39,3.32,.392,cream,.117)
            if name=='Arrow':
                rod((s*.761,-2.41,.71),(s*.791,1.24,.779),.127,color)
                rod((s*.761,1.24,.779),(s*.08,3.72,.933),.107,color)
                box(s*.64,-2.16,.821,.282,1.27,.183,seal,.059)
            if name in ['Angler','Harbor','Twinfin']:
                for y in [-1.39,.56]:rod((s*.731,y,.58),(s*.708,y,2.369),.046,rim)
            if name=='Angler':
                for j in range(3):rod((s*.85,stern+.46+j*.13,.64),(s*1.32,stern-.49+j*.47,2.44),.018,black)
                box(s*.824,-1.98,.83,.37,.81,.48,teak)
            if name=='Reef':
                for j in range(4):box(s*.659,-1.99+j*.16,.77,.19,.09,.21,gold_marine)
        if name in ['Angler','Harbor','Twinfin']:
            box(0,-.416,2.402,1.81,2.24,.13,color,.041)
        if name=='Harbor':
            for s in [-1,1]:
                box(s*.39,-.24,2.56,.671,.308,.19,red if s<0 else police_blue,.05)
                rod((s*.47,-1.32,2.41),(s*.47,-1.54,3.51),.023,seal)
            box(0,.54,1.576,1.44,.079,1.429,glass)
            box(0,-2.15,.835,1.82,.78,.391,paper,.088)
    save(name,(x,-396,0))
gold_marine=grain
marine('Arrow',brick,[(-2.8,.88,-.41,.59),(.41,1,-.52,.63),(1.39,.76,-.31,.73),(2.54,.39,.09,.82),(3.87,.039,.66,.89)],0)
marine('Reef',amber,[(-2.34,.964,-.37,.46),(-.6,1.02,-.39,.49),(1.52,.94,-.21,.53),(2.44,.56,.07,.69),(2.81,.06,.36,.77)],5)
marine('Harbor',police_blue,[(-2.94,1.03,-.49,.59),(-.1,1.19,-.58,.62),(1.82,1.04,-.32,.72),(2.86,.59,.121,.81),(3.57,.061,.49,.89)],10)
marine('Twinfin',lagoon,[(-2.54,1.19,-.12,.59),(-.2,1.21,-.14,.62),(1.69,1.19,-.09,.63),(2.31,1.08,.03,.59),(2.54,.86,.281,.54)],15)
marine('Angler',navy,[(-2.66,1.086,-.389,.55),(-.6,1.18,-.51,.59),(1.31,1.06,-.32,.64),(2.21,.689,.08,.69),(2.93,.08,.37,.74)],20)
marine('Spark',violet,[(-1.39,.41,-.19,.226),(.41,.57,-.23,.29),(1.14,.32,.13,.354),(1.58,.052,.31,.402)],25)
marine('Ripple',lagoon,[(-1.53,.56,-.21,.271),(.54,.61,-.197,.31),(1.12,.484,.08,.38),(1.48,.157,.21,.459)],28)
marine('Surge',brick,[(-1.61,.492,-.164,.234),(.63,.611,-.25,.304),(1.22,.459,.08,.421),(1.77,.054,.25,.489)],31)
def aircraft(name,color,span,sweep,level,x):
    jet=name=='Meridian'
    rows=[(-4.21,.081,.084,.31),(-3.31,.22,.24,.28),(-1.24,.582,.609,.09),(.94,.659,.682,0),(1.91,.607,.62,0),(2.47,.531,.547,0),(2.96,.064 if jet else .448,.064 if jet else .448,0)]
    for a,b,m in zip(rows,rows[1:],[color,paper,color,paper,navy,color]):loft([ellipse(*a),ellipse(*b)],m)
    loft([ellipse(*p) for p in [(-1.43,.061,.039,.44),(-.52,.476,.47,.56),(.95,.526,.478,.56),(1.86,.061,.069,.49)]],glass)
    loft([shell(.29,.105,.87,-3.32,.049),shell(1.59,.069,.411,-3.85,.031),shell(1.72,.042,.29,-3.89,.026)],color)
    for s in [-1,1]:
        def foil(x,y,z,r,t):return [(x*s,y+r*cos(k*pi/6),z+t*sin(k*pi/6)) for k in range(12)]
        loft([foil(0,-3.43,.42,.729,.09),foil(1.97,-3.79,.46,.337,.059)],color)
        for z in ([level,1.37] if name=='Barnstorm' else [level]):
            sections=[foil(0,.29,z,1.05,.151),foil(span*.71,.29-sweep*.71,z+.111,.714,.098),foil(span*.82,.29-sweep*.82,z+.141,.64,.089),foil(span*.94,.29-sweep*.94,z+.17,.561,.081),foil(span,.29-sweep,z+(.629 if jet else .211),.311,.049)]
            for a,b,m in zip(sections,sections[1:],[color,paper,navy,color]):loft([a,b],m)
        if name=='Barnstorm':
            for k in [1.09,3.21]:
                for d in [-1,1]:rod((s*k,.17,level),(s*k,.17+d*.47,1.49),.049,black)
        if name=='Otter':
            for d in [-1,1]:
                rod((s*.41,d*.91,-.329),(s*1.11,d*1.24,-1.48),.081,rim)
                rod((s*.529,d*.41,-.341),(s*3.14,d*.41,.54),.046,navy)
            loft([[(u+s*1.11,y,h) for u,y,h in ellipse(*p)] for p in [(-2.41,.139,.187,-1.46),(1.84,.29,.32,-1.491),(2.66,.164,.153,-1.27),(2.96,.032,.046,-1.19)]],paper)
        elif jet:
            rod((s*.87,-2.39,.31),(s*.87,-.79,.31),.392,paper,14)
            rod((s*.87,-2.44,.31),(s*.87,-.74,.31),.297,seal,14)
            for i in range(4):box(s*.641,.59-i*.356,.17,.059,.198,.193,glass,.019)
        else:
            rod((s*.34,.84,-.29),(s*.879,.93,-1.184),.062,navy)
            rod((s*.76,.93,-1.184),(s*.99,.93,-1.184),.25,tire,14)
    save(name,(x,-419,2))
aircraft('Barnstorm',brick,4.27,.12,-.39,0)
aircraft('Otter',grain,5.49,.21,.49,14)
aircraft('Meridian',navy,5.69,2.37,-.36,28)
aircraft('Swift',lagoon,3.88,1.11,-.131,42)
def helicopter(name,color,x):
    width={'Scenic':.91,'Watch':1.06,'Lifeline':1.22}[name]
    rows=[(-5.55,.13,.14,.68),(-4.83,.194,.204,.62),(-1.94,.346,.381,.244),(-1.32,width*.78,.76,.07),(-.606,width,.962,0),(.56,width,.994,0),(.682,width,.971,0),(1.58,width*.809,.813,-.03),(2.17,width*.45,.49,-.146),(2.34,.093,.112,-.106)]
    for a,b,m in zip(rows,rows[1:],[paper,color,color,paper,glass,color,glass,glass,color]):loft([ellipse(*a),ellipse(*b)],m)
    loft([shell(.56,.084,.498,-5.07,.05),shell(1.89,.046,.268,-5.48,.03)],color)
    box(0,-4.211,.76,2.211,.466,.088,paper)
    rod((0,-.21,.82),(0,-.21,1.69),.115,steel,12)
    rod((-.28,-5.19,.92),(.28,-5.19,.92),.119,steel,10)
    rod((0,.71,.95),(0,2.35,-.125),.041,color)
    for s in [-1,1]:
        rod((s*.446,-1.671,.694),(s*.446,.281,.694),.341,color,12)
        rod((s*.446,-1.746,.694),(s*.446,-1.56,.694),.253,seal,12)
        rod((s*width*.961,-.72,-.262),(s*width*.961,.73,-.262),.144,color)
        rod((s*width*.998,.04,-.19),(s*width*.918,.04,.461),.042,paper)
        for y in [-.84,.918]:rod((s*.41,y,-.467),(s*.966,y,-1.28),.069,rim)
        rod((s*.966,-1.716,-1.28),(s*.966,1.62,-1.28),.081,black)
        rod((s*.966,1.62,-1.28),(s*.966,1.971,-1.066),.081,black)
        if name=='Lifeline':
            box(s*1.021,-.574,-.578,.491,1.871,.62,paper,.113)
            box(s*1.278,-.574,-.578,.026,.49,.15,brick)
            box(s*1.282,-.574,-.578,.027,.15,.49,brick)
        if name=='Watch':
            box(s*.794,-.981,.49,.269,.411,.142,red if s<0 else police_blue)
            rod((s*.421,1.25,-.591),(s*.421,1.25,-.881),.16,seal)
            rod((s*.421,1.25,-.882),(s*.421,1.25,-.912),.14,white)
    save(name,(x,-440,2))
helicopter('Scenic',lagoon,0)
helicopter('Watch',navy,14)
helicopter('Lifeline',brick,28)
for s in [-1,1]:
    for a,b,m in [(.13,4.36,black),(4.36,4.69,amber)]:
        box(s*(a+b)/2,0,0,b-a,.24,.046,m)
        box(0,s*(a+b)/2,0,.24,b-a,.046,m)
rod((0,0,-.111),(0,0,.111),.294,steel,12)
save('MainRotor',(0,-440.21,3.69))
for s in [-1,1]:
    box(0,0,s*.394,.051,.117,.788,black)
    box(0,0,s*.807,.051,.117,.089,amber)
save('TailRotor',(.28,-445.19,2.92))
