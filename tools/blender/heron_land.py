"""Fort Heron ground pool. Uses Avalon Motors rolling gear."""
field=material("Field","485742")
sand=material("CanvasKhaki","b5a379")
aqua=material("Flux","4cfff9")
def rover(name,role,L,w,r,axles,speed,tint,kit):
    top=r*2+(.99 if L<5.2 else 1.39)
    types[name]=role
    specs[name]=[L,w-.034,r,axles,speed,top,tint]
    e=L*.5
    split=e-2.12 if kit in ('tender','bridge','cargo','relay','crane') else (-e+.39 if kit in ('carrier','aid','command') else -.47)
    belt=r*2+.32
    loft([shell(.42,w*.81,e-.29,0,.19),shell(.81,w,e,0,.254),shell(belt,w*.93,e-.19,0,.278)],paint)
    front=e-(.38 if split>0 else 1.11)
    cabin=(front-split)*.5
    mid=(front+split)*.5
    loft([shell(belt-.045,w*.92,cabin,mid,.176),shell(top-.103,w*.739,cabin-.197,mid-.041,.161)],glass)
    box(0,mid-.041,top-.06,w*1.56,2*cabin-.29,.144,paint,.04)
    for s in (-1,1):
        for j in range(1+max(1,round(cabin*1.65))):
            t=j/max(1,round(cabin*1.65))
            y=mid+cabin*(2*t-1)
            rod((s*w*.83,y,belt),(s*w*.666,y-.041-.197*(2*t-1),top),.074,paint)
        for y in axles:
            box(s*w,y,2*r+.101,.47,2*r+.28,.137,black,.041)
            for k in [-1,1]:rod((s*w,y+k*r,2*r+.11),(s*w,y+k*(r+.22),1.52*r),.079,black)
        for y,m in [(e,white),(-e,red)]:
            box(s*w*.62,y,.945,.379,.109,.191,m,.039)
        box(s*w*.97,front-.26,belt+.18,.29,.157,.266,black,.049)
        box(s*w,0,.665,.136,L-.68,.139,field)
        lettering('FH  '+str(10+len(specs)),s*(w+.007),.014,.859,.167,ivory,s)
        rod((s*.432,e+.119,.638),(s*.432,e+.119,1.206),.058,seal)
        # Paired luminous game energy cells
        rod((s*.497,mid,top),(s*.497,mid,top+.152),.161,seal,8)
        rod((s*.497,mid,top+.142),(s*.497,mid,top+.221),.133,aqua,8)
    for z in [.71,1.11]:rod((-.86,e+.111,z),(.86,e+.111,z),.061,seal)
    for j in range(-4,5):box(j*.093,e,.943,.055,.093,.304,seal)
    y=(split-e)*.5
    d=e+split-.17
    if kit=='tender':
        for s in [-1,1]:rod((s*.48,-e,belt+.55),(s*.48,split-.11,belt+.55),.526,sand,14)
        for k in [-.32,.32]:box(0,y+k*d,belt+1.064,1.44,.148,.094,black)
    if kit=='bridge':
        for s in [-1,1]:
            for z in [.18,.58]:
                box(s*.618,y,belt+z,.78,d,.308,field)
                for j in range(12):box(s*.618,y+d*(j-5.5)/12,belt+z+.181,.83,.109,.067,sand)
    if kit in ('relay','cargo','camp'):
        loft([shell(belt,w*.929,d/2,y,.044),shell(top,w*.924,d/2,y,.048),shell(top+.301,w*.67,d/2,y,.07)],sand)
        for j in range(5):
            for s in [-1,1]:rod((s*w*.925,y+d*(j-2)*.22,belt),(s*w*.925,y+d*(j-2)*.22,top),.046,field)
    if kit in ('relay','command'):
        rod((0,y,top),(0,y,top+.69),.093,black)
        rod((0,y-.144,top+.69),(0,y+.119,top+.869),.548,ivory,14)
    if kit in ('scout','buggy','crane'):
        box(0,y,belt,w*1.61,d,.104,seal)
        for s in [-1,1]:box(s*w*.84,y,belt+.17,.129,d,.42,paint)
        if kit=='crane':
            rod((0,split-.57,belt),(0,split-.57,top+.42),.239,amber)
            rod((0,split-.57,top+.42),(0,-e,top-.31),.195,amber)
            rod((0,-e,top-.31),(0,-e,belt+.18),.046,black)
        else:
            rod((0,-e,1.36),(0,-e-.19,1.36),r,tire,14)
            rod((0,-e,1.36),(0,-e-.21,1.36),r*.48,rim,14)
    if kit=='aid':
        for s in [-1,1]:
            box(s*w*.902,-.83,belt+.254,.139,1.06,.679,ivory)
            for a,b in [(.539,.137),(.137,.529)]:box(s*w*.902,-.83,belt+.254,.155,a,b,fern_land)
    if kit=='carrier':
        for j in [-1.11,0,1.11]:rod((0,j,top),(0,j,top+.095),.462,field,12)
    if kit=='runner':
        for s in [-1,1]:rod((s*.71,-e+.21,belt),(s*.64,-.43,top),.083,sand)
    models.append(finish(name))
fern_land=material("AidGreen","238356")
rover("Marten","Scout 4x4",4.25,.985,.429,[1.41,-1.36],39,"707951","scout")
rover("Dingo","Desert buggy",3.82,1.051,.478,[1.32,-1.29],44,"c09d63","buggy")
rover("Oryx","Fast response",5.02,1.13,.483,[1.67,-1.69],46,"414e56","runner")
rover("Bison","Troop carrier",7.11,1.31,.594,[2.53,.82,-.82,-2.53],28,"586644","carrier")
rover("Beacon","Mobile command",6.58,1.244,.531,[2.24,-.87,-2.21],29,"4b675e","command")
rover("Cedar","Field ambulance",5.99,1.19,.51,[1.94,-1.99],36,"d3cfb3","aid")
rover("Badger","Field shelter",5.67,1.14,.497,[1.84,-1.86],31,"8b764e","camp")
rover("Mammoth","Cargo 6x6",7.92,1.23,.573,[2.87,-1.49,-2.89],26,"635d43","cargo")
rover("Torrent","Water tender",8.34,1.24,.549,[3.02,-1.61,-3.04],25,"52706d","tender")
rover("Viaduct","Bridge transport",9.81,1.29,.602,[3.72,2.34,-2.34,-3.72],22,"776947","bridge")
rover("Pioneer","Recovery crane",7.51,1.22,.563,[2.57,-1.21,-2.56],24,"a4773b","crane")
rover("SummitLink","Relay truck",7.95,1.23,.549,[2.91,-1.57,-2.9],27,"52625c","relay")
