"""Second showroom. Uses the studio's coachwork and material palette."""
def trim(name,e,w,roof,belt,a):
    if name in ('Interceptor','Marshal','Ranger','Kestrel'):
        bar(.06,roof+.07,1.17,True)
        for s in (-1,1):
            box(s*w,0,belt-.27,.04,1.88,.36,ivory)
            box(s*w,0,belt-.46,.045,2,.04,gold)
            lettering('SHERIFF' if name=='Marshal' else 'POLICE',s*(w+.026),0,belt-.27,.231,blue,s)
            box(s*.39,e+.11,.59,.09,.12,.49,seal)
            rod((s*.61,-e+.31,belt),(s*.61,-e+.13,roof+.37),.013,seal)
        for z in [.49,.74]:rod((-.59,e+.13,z),(.59,e+.13,z),.036,black)
    if name=='Canyon':
        for s in [-1,1]:
            rod((s*.79,-2.51,1.29),(s*.79,-.54,1.96),.067,seal)
            for j in range(3):rod((s*(.17+.28*j),-.51,2.05),(s*(.17+.28*j),-.41,2.05),.105,white,10)
        box(0,-.53,1.96,1.72,.15,.14,black)
    if name=='Flare':
        for s in [-1,1]:
            for j in range(4):box(s*.42,1.39+j*.13,.965-j*.007,.34,.06,.034,seal)
    if name=='Surf':
        for y in [-1,0]:box(0,y,roof+.09,1.66,.09,.1,black)
        for s in [-1,1]:
            rod((s*.65,-1.81,roof+.2),(s*.65,.94,roof+.2),.068,wood)
        box(0,-.48,roof+.17,1.31,2.93,.09,wood,.029)
    if name=='Metro':
        box(0,-.93,1.98,2*w,6.87,1.94,paint,.14)
        for s in [-1,1]:
            for j in range(6):box(s*w,-3.77+j*1.12,2.17,.058,1.026,1.02,glass,.018)
            box(s*w,-.94,1.44,.071,6.67,.11,ivory)
            lettering('AVALON   /   TRANSIT',s*(w+.04),-.88,1.23,.23,ivory,s)
        box(0,-4.37,2.17,1.97,.07,1.04,glass)
        box(0,-.94,3,1.57,3,.26,ivory,.08)
    if name in ['Cascade','Granite','Atlas','Grove','Foundry']:
        l=e+a-.19;y=(a-e)/2
        box(0,y,1.17,2.29,l,.15,black)
        if name=='Cascade':
            rod((0,-e+.15,2.21),(0,a-.12,2.21),1,rim,16)
            for j in [-.4,-.19,.19,.4]:
                rod((0,y+l*j,2.21),(0,y+l*j+.092,2.21),1.025,paint,16)
            for s in [-1,1]:
                box(s*1.02,y,2.18,.06,l,.24,paint)
                rod((s*.35,-e,1.3),(s*.35,-e,3.32),.036,black)
            for j in range(7):rod((-.35,-e,1.44+j*.29),(.35,-e,1.44+j*.29),.032,black)
        elif name=='Granite':
            for s in [-1,1]:
                box(s*1.12,y,1.86,.14,l,1.28,gold)
                for j in range(6):box(s*1.22,y+l*(j-2.5)*.18,1.86,.09,.12,1.21,paint)
            for t in [-1,1]:box(0,y+t*l*.49,1.89,2.26,.11,1.29,gold)
            box(0,a+.34,2.91,2.45,1.16,.11,gold)
            box(0,a-.12,2.69,2.38,.13,.49,gold)
        elif name=='Atlas':
            loft([[(r*cos(k*tau/16),y+h,2.21+.15*h+r*sin(k*tau/16)) for k in range(16)] for h,r in [(-2.41,.39),(-1.16,1.03),(.92,1.13),(1.92,.61)]],ivory)
            for j in range(3):rod((0,y-.87+j*.51,2.08+j*.076),(0,y-.64+j*.51,2.115+j*.076),1.13,paint,16)
            rod((0,-e+.36,2.25),(0,-e-.34,1.48),.21,black,10)
        elif name=='Grove':
            for s in [-1,1]:
                for j in [-.39,0,.39]:box(s*1.07,y+l*j,2.24,.098,.12,2.15,seal)
            for j in range(3):
                for i in range(4-j):rod(((i-1.5+j/2)*.49,y-l/2,1.53+.44*j),((i-1.5+j/2)*.49,y+l/2,1.53+.44*j),.244,wood,10)
        else:
            box(0,y,2.21,2.32,l,2.04,paint,.29)
            for s in [-1,1]:
                for i in range(4):rod((s*1.17,y-2+i*.87,1.48),(s*1.17,y-1.35+i*.87,2.97),.074,ivory)
                rod((s*.96,-e,1.06),(s*.96,-e+.31,2.85),.102,gold)
            box(0,-e,1.86,1.76,.14,1.09,seal)
            box(0,-e,1.32,2.18,.64,.21,gold)
    if name in ['Quake','Ruckus','Mayhem']:
        # Lift the coachwork above the live axles.
        v[:]=[(x,y,z+1.39) for x,y,z in v]
        specs[name][1:3]=[1.52,.88]
        specs[name][5]+=1.39
        box(0,0,1.53,1.41,2.15,.45,seal)
        for y in specs[name][3]:
            rod((-1.55,y,.88),(1.55,y,.88),.139,black,10)
            for s in [-1,1]:
                rod((s*.98,y,.88),(s*.51,0,1.51),.078,rim)
                for k in [-1,1]:
                    rod((s*1.03,y,.88),(s*.92,y+k*.54,1.99),.085,gold)
                    rod((s*1.03,y,.88),(s*.98,y+k*.27,1.44),.097,seal)
        for s in [-1,1]:
            for j in range(4):rod((s*.61,j*.18,1.61),(s*1.27,j*.18-.19,1.83),.074,rim,10)
            lettering(name.upper(),s*(w+.04),0,2.27,.36,ivory,s)

def coach(name,kind,*args):
    types[name]=kind
    body(name,*args)
coach('Flare','Street V8',4.58,1,.36,[1.44,-1.4],51,'e65320',.98,1.34,(-1.54,-.84,.26,1.19),.84,.91,'muscle')
coach('Ion','EV fastback',4.95,.98,.37,[1.64,-1.59],54,'57cdd4',.96,1.42,(-2.19,-.99,.52,1.58),.76,.94,'wedge')
coach('Surf','Beach wagon',4.62,.94,.349,[1.47,-1.38],33,'f07b60',1.04,1.58,(-2.19,-1.88,.43,1.29),.88,1,'wagon')
coach('Regent','Limousine',6.73,1,.37,[2.31,-2.28],36,'252435',1.08,1.58,(-2.51,-2.05,1.38,1.97),.93,.98,'classic')
coach('Canyon','Baja pickup',5.42,1.11,.434,[1.79,-1.79],41,'efa024',1.21,1.94,(-.42,-.39,.48,1.37),1.11,1.09,'pickup')
coach('Interceptor','Police pursuit',4.55,1.05,.36,[1.38,-1.36],62,'182034',.94,1.26,(-1.69,-.81,.28,1.21),.71,.91,'race')
coach('Marshal','Sheriff SUV',5.26,1.04,.417,[1.69,-1.66],42,'385438',1.22,1.99,(-2.51,-2.24,.56,1.47),1.13,1.16,'utility')
coach('Ranger','Police pickup',5.76,1.08,.431,[1.82,-1.78],39,'203455',1.19,2.02,(-1.27,-1.17,.71,1.54),1.11,1.16,'crew')
coach('Kestrel','Police compact',4.13,.91,.33,[1.29,-1.24],44,'2154a9',1,1.59,(-1.92,-1.54,.41,1.27),.81,.96,'mini')
coach('Quake','Monster pickup',5.61,1.11,.42,[1.91,-1.87],37,'d82929',1.21,1.91,(-.67,-.56,.54,1.32),1.13,1.12,'crew')
coach('Mayhem','Monster coupe',5.33,1.09,.405,[1.81,-1.76],43,'862bc4',1.1,1.59,(-1.89,-1.06,.29,1.32),.99,1.04,'muscle')
coach('Ruckus','Monster van',5.39,1.1,.412,[1.84,-1.8],33,'31988c',1.24,2.15,(-2.51,-2.27,1.06,2.16),1.01,1.18,'van')
coach('Metro','City bus',8.84,1.18,.48,[3.14,-2.86],22,'188ab6',1.23,2.94,(2.51,2.54,4.12,4.33),1.32,1.24,'special')
coach('Cascade','Tanker',8.22,1.17,.51,[2.98,-1.88,-3.08],24,'2976a6',1.15,2.73,(1.52,1.58,3.16,3.87),1.21,1.12,'special')
coach('Granite','Dump truck',7.26,1.21,.539,[2.46,-1.51,-2.67],22,'ca6125',1.19,2.71,(1.04,1.13,2.39,2.79),1.38,1.16,'special')
coach('Atlas','Mixer truck',7.88,1.19,.53,[2.84,-1.61,-2.81],23,'da4225',1.18,2.61,(1.38,1.44,3.36,3.79),1.39,1.12,'special')
coach('Grove','Logging truck',9.42,1.17,.508,[3.55,-2.53,-3.72],25,'387555',1.16,2.83,(1.98,2.06,3.41,3.78),1.36,1.11,'special')
coach('Foundry','Refuse truck',8.01,1.21,.52,[2.94,-1.64,-2.82],21,'479453',1.16,2.68,(1.56,1.63,3.44,3.87),1.32,1.12,'special')
# Wheels in common .344 m reference radius
wheels_by_type={}
for key,width,inner,n in [('Spokes',.035,.297,20),('Disc',.087,.223,7),('Roller',.093,.198,5),('Mud',.183,.154,9)]:
    def circle(x,r):
        return [(x,r*cos(i*tau/32),r*sin(i*tau/32)) for i in range(32)]
    # Open-centred tyres, alloy rim and brakes
    for x1,r1,x2,r2,m in [(-width,inner,-width,.313,tire),(-width,.313,-width*.69,.336,tire),(-width*.69,.336,width*.69,.336,tire),(width*.69,.336,width,.313,tire),(width,.313,width,inner,tire),(width,inner,-width,inner,rim)]:
        p=circle(x1,r1);q=circle(x2,r2)
        for i in range(32):panel([p[i-1],p[i],q[i],q[i-1]],m)
    for i in range(n):
        t=i*tau/n
        rod((0,0,0),(0,inner*cos(t),inner*sin(t)),.006 if n==20 else .027,rim)
    rod((-width,0,0),(width,0,0),inner*.33,black,12)
    if key=='Mud':
        for i in range(24):
            for s in [-1,1]:
                t=i*tau/24
                rod((0,.334*cos(t),.334*sin(t)),(s*.154,.334*cos(t+.15),.334*sin(t+.15)),.021,black)
    wheels_by_type[key]=finish(key)
rod((-.125,0,0),(.125,0,0),.044,black,10)
for s in [-1,1]:
    rod((s*.11,0,0),(s*.11,0,s*.139),.016,rim)
    box(.163*s,0,s*.139,.096,.086,.027,black)
crank=finish('Crank')
def cycle(name,kind,r,front,rear,speed,color,seat,barheight):
    scooter=seat==0
    pedal=kind.endswith('bicycle')
    specs[name]=[front+rear+r*2,0,r,[front,-rear],speed,1.96 if scooter else seat+1.02,color]
    types[name]=kind
    stem=.39 if scooter else .36
    box(0,stem,barheight,.66,.045,.045,rim)
    for s in [-1,1]:
        rod((s*.19,stem,barheight),(s*.34,stem,barheight),.031,seal)
        x=s*(.062 if pedal else .113)
        rod((x,front,r),(x*.49,stem,barheight-.06),.022 if pedal else .042,paint)
        if not scooter:
            rod((x,-rear,r),(x,0,.33),.029,black)
            rod((x,-rear,r),(x,-.19,seat-.09),.024,rim)
    rod((0,stem,barheight),(0,stem+.047,barheight-.27),.036,black)
    if scooter:
        box(0,-.03,.147,.217,.86,.084,paint,.026)
        box(0,-.03,.197,.186,.76,.021,seal)
        rod((0,.37,.15),(0,stem,barheight),.041,paint)
        box(0,-rear,r*2+.026,.125,.24,.049,black)
        if name=='Volt':
            box(0,.374,.56,.132,.11,.56,black,.034)
            for s in [-1,1]:rod((s*.074,-rear,r),(s*.074,-.25,.2),.027,gold)
    else:
        box(0,-.19,seat-.033,.207 if pedal else .32,.26 if pedal else .55,.079,seal,.026)
        rod((0,0,.32),(0,-.19,seat),.032,black)
        rod((0,0,.32),(0,.413,barheight-.17),.042,paint)
        rod((0,-.14,.47 if name=='Belle' else seat-.14),(0,.41,barheight-.18),.036,paint)
        if pedal:
            for z in [-.05,.05]:rod((.085,0,.32+z),(.085,-rear,r+z),.009,seal)
            if name=='Belle':
                box(0,.55,.91,.39,.29,.21,wood,.05)
                for i in range(3):box(0,.55,.841+i*.069,.397,.299,.017,chrome)
            if name=='Peak':rod((0,.21,.64),(0,-.25,.44),.037,gold)
            if name=='Velour':
                for s in [-1,1]:rod((s*.29,.36,barheight),(s*.29,.49,barheight-.16),.021,seal)
        else:
            box(0,.026,.46,.38,.53,.364,black,.079)
            for i in range(5):box(0,.054,.39+i*.052,.405,.34,.017,rim)
            loft([shell(.57,.183,.271,.159,.065),shell(seat+.076,.214,.219,.19,.093),shell(seat+.149,.116,.127,.188,.05)],paint)
            rod((.211,.216,.49),(.211,.016,.25),.047,rim)
            rod((.211,.016,.25),(.211,-rear,.433),.071,chrome,10)
            box(0,-.51,seat-.081,.303,.419,.132,paint,.044)
            if name in ['Vector','Badge']:
                loft([shell(.42,.225,.207,.36,.09),shell(.95,.29,.201,.55,.12),shell(1.05,.18,.107,.61,.064)],paint)
                loft([shell(1,.179,.1,.61,.05),shell(1.246,.114,.044,.47,.035)],glass)
            if name in ['Badge','Nomad']:
                for s in [-1,1]:
                    box(s*.254,-.53,.596,.222,.449,.39,ivory if name=='Badge' else wood,.055)
                    box(s*.254,-.53,.786,.231,.455,.076,seal)
                    if name=='Badge':
                        box(s*.254,-.53,.873,.155,.204,.11,blue if s<0 else red)
                        lettering('POLICE',s*.372,-.53,.6,.087,blue,s)
            if name=='Talon':box(0,front,.77,.19,.48,.063,paint)
    rod((0,.407,barheight-.132),(0,.795 if name in ['Vector','Badge'] else .49,barheight-.132),.054 if pedal or scooter else .094,white,12)
    box(0,-rear-.071,seat-.075 if not scooter else r*2+.036,.108,.127,.062,red)
    if pedal:rod((0,-rear-.04,seat-.084),(0,-.19,seat-.084),.022,rim)
    models.append(finish(name))
cycle('Belle','City bicycle',.333,.608,.49,9,'48c4a4',.897,1.18)
cycle('Peak','MTB bicycle',.36,.68,.462,12,'f49b19',.91,1.084)
cycle('Velour','Road bicycle',.341,.588,.443,16,'e63843',.938,1.016)
cycle('Kicker','BMX bicycle',.261,.53,.393,10,'9256db',.771,.978)
cycle('Vector','Sport bike',.317,.752,.68,65,'da222c',.79,1.025)
cycle('Badge','Police bike',.337,.794,.731,52,'21385b',.813,1.124)
cycle('Nomad','Cruiser',.348,.927,.744,39,'7a3628',.721,1.228)
cycle('Talon','Dirt bike',.351,.811,.636,34,'8bdc2f',.898,1.17)
cycle('Zip','E-scooter',.113,.451,.476,7,'3bdac1',0,1.233)
cycle('Volt','E-scooter',.153,.51,.563,12,'ff7733',0,1.31)
exec((source.parent/"heron_land.py").read_text(encoding="utf-8-sig"))
def wheel_key(name):
    _,track,r,*_=specs[name]
    if r>.8:return 'Mud'
    if track:return 'Wheel'
    if r<.2:return 'Roller'
    return 'Spokes' if types[name].endswith('bicycle') else 'Disc'
wheel_keys={name:wheel_key(name) for name in specs}
wheels_by_type['Wheel']=wheel
