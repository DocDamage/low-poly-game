"""Avalon Motors bodywork. Dimensions and hardpoints in metres. Run via avalon_motors.py."""
import json
blue=material("Cobalt","164ba4")
gold=material("School","ffb629")
ivory=material("Porcelain","eef1ef")
rescue=material("Rescue","c72a28")
wood=material("Oak","ac7142")
specs={m.name:[4.34,.846,.345,[1.32,-1.32],speed,1.44,color] for m,speed,color in zip(models,[32,30,41],['288080','c09844','bc3924'])}
def lettering(text,x,y,z,size,ink,side):
    font=bpy.data.curves.new('Coach lettering','FONT')
    font.body=text
    font.align_x='CENTER';font.align_y='CENTER'
    font.size=size
    font.resolution_u=3
    tmp=bpy.data.objects.new('Type',font)
    scene.collection.objects.link(tmp)
    bpy.context.view_layer.update()
    mesh=tmp.to_mesh()
    put([(x,y+side*p.co.x,z+p.co.y) for p in mesh.vertices],[list(p.vertices) for p in mesh.polygons],ink)
    tmp.to_mesh_clear()
    bpy.data.objects.remove(tmp,do_unlink=True)
    bpy.data.curves.remove(font)
def bar(y,z,w,police=False):
    box(0,y,z,w,.28,.075,seal)
    for s in (-1,1):
        box(s*w*.26,y,z+.08,w*.46,.245,.12,(blue if s<0 else red) if police else amber,.035)
def body(name,L,w,r,axles,speed,color,belt,roof,cabin,nose,tail,style):
    # Longitudinal stations specify rear glass, roof ends and windshield foot.
    a,b,c,d=cabin
    e=L/2
    specs[name]=[L,w-.112*r/.345+.064,r,axles,speed,roof,color]
    heavy=r>.438
    sill=r*.76
    def section(y,x,h):
        return [(u,y,t) for u,t in [(-x*.87,sill),(x*.87,sill),(x,sill+.14),(x,h-.11),(x*.9,h),(-x*.9,h),(-x,h-.11),(-x,sill+.14)]]
    loft([section(-e,w*.92,tail),section(-e+.23,w,tail+.045),section(a,w,belt),section(d,w,belt),section(e-.25,w,nose+.065),section(e,w*.91,nose)],paint)
    top=w*(.91 if heavy else .77)
    if style!='open':
        loft([shell(belt-.07,w*.96,(d-a)/2,(d+a)/2,.12),shell(roof-.06,top,(c-b)/2,(b+c)/2,.1)],glass)
        box(0,(b+c)/2,roof-.038,top*2+.04,c-b+.045,.105,black if style in ['cop','mini','buggy'] else paint,.04)
    else:
        box(0,(a+d)/2,belt,1.43,d-a,.11,seal)
        for s in [-1,1]:
            box(s*.39,b+.22,belt+.11,.52,.2,.39,wood,.08)
            rod((s*.39,b+.22,belt+.29),(s*.39,b+.22,belt+.43),.15,black,12)
        panel([(-w*.94,d,belt),(w*.94,d,belt),(top,c,roof),(-top,c,roof)],glass)
    for s in [-1,1]:
        for y,t in [(a,b),(d,c)]:
            if style=='open' and y==a:continue
            rod((s*w*.892,y,belt-.02),(s*(top-.055),t,roof-.04),.057,paint)
        if c-b>1.03:
            for u in ([.27,.65] if c-b>2.25 else [.5]):
                rod((s*w*.968,a+(d-a)*u,belt-.03),(s*top,b+(c-b)*u,roof-.05),.052,seal)
                box(s*w,(a+(d-a)*u)-.18,belt-.18,.046,.19,.046,chrome)
        box(s*w*.98,d-.19,belt+.065,.26,.16,.135,black,.042)
        box(s*w*1.045,d-.274,belt+.07,.119,.012,.073,rim)
        box(s*w*.996,0,sill+.081,.065,L-.52,.115,seal)
        for y in axles:
            for j in range(8):
                def arch(k):
                    t=k*pi/8
                    return (s*w,y+(r+.048)*cos(t),r+(r+.048)*sin(t))
                rod(arch(j),arch(j+1),.043 if heavy else .025,black)
        for end,z,mat in [(e,nose,white),(-e,tail,red)]:
            box(s*w*.666,end,z-.172,w*.448,.062,.186,seal)
            if style in ['classic','buggy','mini','muscle'] and end==e:
                for u in [.59,.78]:rod((s*w*u,end,z-.17),(s*w*u,end+.046,z-.17),.075,mat,12)
            else:
                box(s*w*.65,end*1.001,z-.147,w*.364,.077,.077,mat)
                box(s*w*.82,end,z-.235,.072,.076,.04,amber)
        rod((s*.55,-e+.15,sill),(s*.55,-e-.06,sill),.058,rim,10)
    for end in [-e,e]:
        box(0,end,sill+.064,1.81*w,.108,.13,chrome if style=='classic' else black,.035)
        box(0,end,sill+.16,.414,.133,.096,ivory)
    box(0,e,nose-.19,.86*w,.066,.25,seal)
    for j in range(3):box(0,e+.039,nose-.28+j*.076,.77*w,.02,.018,chrome)
    if style in ['wing','race','muscle']:
        for s in [-1,1]:
            box(s*.58,.16-e,tail+.113,.055,.13,.24,seal)
            rod((s*.34,d,belt+.02),(s*.34,e-.25,nose+.08),.035,black)
        box(0,.16-e,tail+.238,w*1.86,.24,.059,black)
    if style in ['race','wedge','open']:
        for s in [-1,1]:
            panel([(s*(w+.01),-.19,sill+.16),(s*(w+.01),-1.04,belt-.105),(s*(w+.01),-.79,sill+.15)],seal)
        box(0,e,sill,1.95*w,.17,.046,black)
    if style in ['wagon','utility','buggy']:
        for s in [-1,1]:rod((s*top*.84,b,roof+.06),(s*top*.84,c,roof+.06),.038,rim)
        if style=='buggy':rod((0,-e,1.21),(0,-e-.23,1.21),.37,tire,16);rod((0,-e,1.21),(0,-e-.24,1.21),.22,rim,12)
    if style in ['cop','taxi']:
        if style=='cop':bar(0,roof+.063,1.34,True)
        else:box(0,0,roof+.12,.61,.32,.23,gold,.05)
        for s in [-1,1]:
            box(s*w,0,belt-.34,.025,1.99,.455,ivory if style=='cop' else gold)
            lettering('POLICE' if style=='cop' else 'AVALON CAB',s*(w+.021),0,belt-.33,.277,blue if style=='cop' else seal,s)
            if style=='taxi':
                for j in range(20):box(s*(w+.02),-.95+j*.1,belt-.156-.06*(j%2),.018,.099,.06,seal)
    if style=='classic':
        for s in [-1,1]:
            rod((s*w,-e+.16,tail+.19),(s*w,-.28,belt-.19),.055,chrome)
            box(s*w*.97,-e+.27,tail+.041,.089,.56,.24,paint)
    if style in ['pickup','crew']:
        box(0,(-e+a)/2,belt,1.73,e+a,.075,black)
        for j in range(-5,6):box(j*.129,(-e+a)/2,belt+.042,.035,e+a,.028,rim)
        for s in [-1,1]:box(s*(w-.083),(-e+a)/2,belt+.12,.15,e+a,.31,paint)
        box(0,-e,belt+.105,1.88*w,.086,.296,paint)
        if style=='crew':
            for s in [-1,1]:rod((s*.81,a-.7,belt+.25),(s*.81,a-.14,roof),.064,black)
            box(0,a-.14,roof,1.71,.13,.13,black)
    if heavy:workshop(style,e,w,a,roof,belt)
    if "trim" in globals():trim(name,e,w,roof,belt,a)
    models.append(finish(name))

def workshop(style,e,w,a,roof,belt):
    y=(a-e)/2
    l=e+a-.12
    for s in [-1,1]:
        box(s*(w+.09),e-1.01,1.94,.13,.18,.52,black,.031)
        box(s*w,e-1.94,.511,.19,.49,.091,rim)
        for j in range(3):box(s*(.25+.26*j),e-.65,roof+.039,.12,.18,.073,amber)
    if style=='special':return
    if style in ['tow','flat']:
        box(0,y,belt+.03,2.42,l,.171,black)
        for s in [-1,1]:
            box(s*1.15,y,belt+.15,.097,l,.139,amber)
            for j in range(int(l/.41)):box(s*1.204,-e+.27+j*.41,belt+.144,.025,.22,.074,ivory)
            rod((s*.99,a-.21,belt),(s*.99,a-.21,roof+.12),.076,seal)
            if style=='tow':
                rod((s*.99,a-1.21,belt),(s*.99,a-.21,roof-.34),.071,rim)
                box(s*.71,y,belt+.12,.32,l,.052,rim)
        if style=='tow':
            bar(a-.21,roof+.13,2)
            rod((-.59,a-.41,1.27),(.59,a-.41,1.27),.164,amber,12)
        return
    if style=='tractor':
        for s in [-1,1]:
            rod((s*.95,a-.24,1),(s*.95,a-.24,3.46),.089,rim,12)
            rod((s*.95,-.32,.69),(s*.95,a-.34,.69),.23,rim,16)
        box(0,-1.15,belt+.02,1.46,1.32,.124,seal)
        return
    h={'fire':2.48,'medic':2.69,'cargo':2.55,'semi':3.81,'chill':3.26}.get(style,3.14)
    x=1.18 if style!='cargo' else w
    floor=belt
    if style=='semi':l-=.43;y-=.215
    box(0,y,(floor+h)/2,2*x,l,h-floor,paint if style in ['fire','cargo'] else ivory,.09)
    for s in [-1,1]:
        box(s*x,y,floor+.27,.029,l-.05,.162,rescue if style=='medic' else gold if style=='fire' else blue)
        for j in range(int(l/.68)):box(s*(x+.018),-e+.33+j*.68,floor+.088,.028,.22,.058,amber)
        box(s*x*.478,-e+.054,(floor+h)/2,x*.927,.061,h-floor-.136,black)
        box(s*x*.478,-e+.018,(floor+h)/2,x*.89,.031,h-floor-.19,paint if style=='fire' else ivory)
        rod((s*.13,-e,floor+.17),(s*.13,-e,h-.14),.031,rim)
        for j in [floor+.26,h-.26]:box(s*x*.856,-e,j,.22,.064,.087,red)
        if style=='medic':
            for t in [0,pi/3,-pi/3]:
                rod((s*(x+.02),y-.95-.424*sin(t),2-.424*cos(t)),(s*(x+.02),y-.95+.424*sin(t),2+.424*cos(t)),.097,blue)
            lettering('EMS',s*(x+.024),y+.52,2.01,.52,blue,s)
            lettering('AMBULANCE',s*(x+.024),y,1.57,.212,rescue,s)
        elif style=='fire':
            for j in range(3):
                cy=y+(j-1)*l*.31
                box(s*x,cy,1.73,.056,l*.284,1.16,seal)
                for k in range(10):box(s*(x+.033),cy,1.23+k*.111,.036,l*.261,.1,rim)
                box(s*(x+.062),cy,1.35,.051,.348,.081,seal)
            rod((s*.46,-e+.19,h+.24),(s*.46,e-.18,h+.33),.076,chrome)
            rod((s*.86,-e+.19,h+.137),(s*.86,a-.23,h+.137),.113,gold,12)
            lettering('FIRE',s*(w+.025),e-1.42,1.14,.31,ivory,s)
        else:
            lettering({'cargo':'COURIER','semi':'AVALON FREIGHT','chill':'ICE BAY'}.get(style,'PARCEL'),s*(x+.022),y,(h+floor)/2+.14,min(.8,l*.156),ivory if style=='cargo' else blue,s)
            if style=='semi':
                for j in range(19):box(s*(x+.015),-e+.28+j*.51,h-.22,.04,.07,.33,rim)
    if style=='fire':
        for j in range(22):rod((-.46,-e+.24+j*.35,h+.24+.004*j),(.46,-e+.24+j*.35,h+.24+.004*j),.039,rim)
    if style in ['fire','medic']:bar(e-.83,roof+.067,1.78,True)
    if style=='chill':
        box(0,a-.02,2.94,1.43,.48,.65,ivory,.084)
        for j in range(6):box(0,a+.229,2.76+j*.069,1.14,.038,.028,black)
# body, length, half beam, tyre radius, axle stations, speed, enamel, belt, roof, glass stations, hood and boot
body('Pip',3.12,.795,.289,[1.03,-1],28,'f59b39',.91,1.54,(-1.36,-1.11,.42,1.08),.76,.89,'mini')
body('Estate',4.91,.94,.35,[1.52,-1.51],34,'689b79',1.04,1.56,(-2.28,-1.97,.36,1.32),.87,1,'wagon')
body('Harrier',4.82,.993,.373,[1.51,-1.44],43,'944bb2',.987,1.36,(-1.79,-.9,.17,.94),.943,.971,'muscle')
body('Solstice',3.97,.89,.318,[1.26,-1.25],39,'248ee1',.839,1.23,(-.96,-.86,.16,.68),.736,.887,'open')
body('Belmont',5.31,1,.367,[1.69,-1.64],31,'d5697a',1.01,1.52,(-1.43,-1,.51,1.09),.934,.902,'classic')
body('Vertex',4.43,1.032,.355,[1.4,-1.32],58,'f6901f',.889,1.131,(-1.87,-.62,.32,1.48),.652,.864,'wedge')
body('Comet',4.67,1.042,.381,[1.46,-1.5],63,'dc2733',.94,1.224,(-1.69,-.78,.21,1.26),.731,.946,'race')
body('Rally',4.06,.922,.34,[1.31,-1.28],46,'2750b0',1.032,1.447,(-1.9,-1.41,.42,1.16),.92,1,'wing')
body('Mesa',4.04,.986,.414,[1.32,-1.28],27,'879146',1.21,1.914,(-1.84,-1.69,.51,.88),1.15,1.19,'buggy')
body('Ridgeline',5.15,1.034,.412,[1.65,-1.58],33,'325264',1.19,1.932,(-2.38,-2.12,.51,1.42),1.143,1.18,'utility')
body('Shuttle',4.83,.976,.342,[1.51,-1.56],28,'b2c4d5',1.078,1.87,(-2.22,-2.03,.7,1.91),.848,1,'van')
body('Ranch',5.13,1.03,.392,[1.61,-1.64],31,'b35733',1.074,1.815,(-.41,-.34,.64,1.27),1.067,1.044,'pickup')
body('Summit',5.94,1.091,.431,[1.93,-1.87],30,'345780',1.18,2.034,(-1.22,-1.17,.73,1.52),1.19,1.151,'crew')
body('Patrol',4.98,.978,.375,[1.58,-1.54],48,'192130',1.05,1.51,(-1.68,-1.06,.47,1.31),.961,1,'cop')
body('Taxi',4.72,.937,.349,[1.49,-1.48],32,'ffb118',1.05,1.639,(-1.81,-1.35,.52,1.29),.893,1,'taxi')
body('Courier',5.66,1.052,.444,[1.88,-1.75],27,'199995',1.11,2.52,(.56,.64,1.59,2.39),.976,1.09,'cargo')
body('Parcel',6.92,1.119,.471,[2.39,-2.08],25,'2c53b4',1.135,2.59,(1.36,1.46,2.96,3.32),1.31,1.113,'box')
body('Frost',7.55,1.149,.483,[2.65,-2.32],24,'99ddeb',1.138,2.48,(1.48,1.54,2.72,3.29),1.209,1.1,'chill')
body('Recovery',7.68,1.137,.458,[2.68,-2.37],25,'ee9d22',.921,2.435,(1.27,1.38,2.76,3.36),1.12,.927,'tow')
body('Medic',6.37,1.055,.45,[2.11,-1.92],35,'eeeeeb',1.031,2.151,(.62,.68,1.63,2.42),1.134,1.04,'medic')
body('Engine',8.17,1.199,.513,[2.72,-1.86,-3],27,'d92325',1.156,2.541,(.91,1,3.69,3.97),1.51,1.125,'fire')
body('Hauler',5.98,1.166,.497,[1.87,-.89,-2.05],29,'5b3062',1.096,2.92,(.31,.38,1.89,2.19),1.382,1.062,'tractor')
body('Interstate',14.26,1.19,.515,[6.01,3.5,2.31,-4.9,-6.09],23,'25509a',1.19,3.36,(3.98,4.03,6.63,6.94),1.469,1.17,'semi')
types={
    "Saloon": "Sedan",
    "Touring": "Hatchback",
    "Sprint": "Coupe",
    "Pip": "City car",
    "Estate": "Wagon",
    "Harrier": "Muscle car",
    "Solstice": "Roadster",
    "Belmont": "Classic",
    "Vertex": "Supercar",
    "Comet": "Hypercar",
    "Rally": "Sport hatch",
    "Mesa": "Off-road",
    "Ridgeline": "SUV",
    "Shuttle": "Minivan",
    "Ranch": "Pickup",
    "Summit": "Crew cab",
    "Patrol": "Police cruiser",
    "Taxi": "City cab",
    "Courier": "Delivery van",
    "Parcel": "Box truck",
    "Frost": "Refrigerated truck",
    "Recovery": "Tow truck",
    "Medic": "Ambulance",
    "Engine": "Fire engine",
    "Hauler": "Road tractor",
    "Interstate": "Tractor-trailer"
}
exec((source.parent/"additional_motors.py").read_text(encoding="utf-8-sig"))
assert specs.keys()==types.keys()
(base/'scripts/world/fleet_specs.gd').write_text('extends RefCounted\n# Blender hardpoints: length, half track, radius, axles, top m/s, roof, paint.\nconst DATA='+json.dumps(specs,indent=1)+'\nconst TYPES='+json.dumps(types,indent=1)+'\nconst WHEELS='+json.dumps(wheel_keys,indent=1)+'\n',encoding='utf8')
