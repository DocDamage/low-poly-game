# Section drawings for the exhibition collection. Z up, front -Y.
def sweep(path,c,n=12):
    pts=[Vector(p[:3]) for p in path]
    rings=[]
    side=Vector((1,0,0))
    for i,pt in enumerate(pts):
        axis=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized()
        if abs(axis.dot(side))>.985:side=axis.orthogonal()
        side=(side-axis*side.dot(axis)).normalized()
        cross=axis.cross(side)
        r=path[i][3]
        rings.extend(tuple(pt+r*(side*cos(j*TAU/n)+cross*sin(j*TAU/n))) for j in range(n))
    end=len(rings)-n
    polys=[tuple(reversed(range(n))),tuple(range(end,end+n))]
    for i in range(0,end,n):
        for j in range(n):
            a=i+j;b=i+(j+1)%n
            polys.append((a,b,b+n,a+n))
    solid(rings,polys,c)
def lathe(x,y,profile,c,n=24):
    sweep([(x,y,z,r) for z,r in profile],c,n)
def coral(x,y,angle,scale):
    # Staghorn colony with contrasting growing tips
    def twig(ctrl):
        path=[(x+scale*(u*cos(angle)-v*sin(angle)),y+scale*(u*sin(angle)+v*cos(angle)),.25+scale*z,r*scale) for u,v,z,r in ctrl]
        sweep(path,'brick' if angle<2 else 'red',7)
        u,v,z,r=path[-1]
        sweep([(u,v,z-.02,r),(u,v,z+.045,r*.93),(u,v,z+.065,r*.45)],'pink',7)
    twig([(0,0,0,.14),(.08,0,.25,.11),(.02,.03,.51,.083),(.14,.02,.78,.055),(.11,0,1.03,.04)])
    twig([(.06,0,.21,.09),(-.28,0,.38,.067),(-.44,.06,.6,.054),(-.38,.07,.81,.032)])
    twig([(-.27,0,.38,.057),(-.21,-.12,.53,.044),(-.24,-.17,.71,.029)])
    twig([(.04,.02,.47,.068),(.39,.08,.58,.061),(.48,.09,.87,.034)])
    twig([(.39,.08,.6,.046),(.58,.11,.68,.034),(.63,.09,.81,.026)])
    twig([(.07,0,.27,.078),(.17,-.28,.44,.063),(.15,-.31,.64,.041)])
    twig([(.12,.02,.76,.046),(-.05,.1,.87,.034),(-.08,.13,1.01,.026)])
def sculpture(x,y,variant):
    solid_box(x,y,1.58,1.58,.12,'slate')
    lathe(x,y,[(.12,.69),(.17,.71),(.23,.65),(.29,.55),(.68,.53),(.74,.63),(.79,.64)],'marble')
    lathe(x,y,[(.79,.61),(.82,.61),(.85,.54)],'gold')
    box(x,y-.555,.46,.45,.04,.18,'bronze')
    if variant==4:
        # Tidal arch, a curling ribbon with a pierced centre and enamel crest
        for v in [-1,1]:
            sweep([(x+v*u,y+v*d,z,r) for u,d,z,r in [(0,0,.84,.18),(.41,0,1.11,.19),(.55,.04,1.55,.13),(.42,.1,1.96,.1),(.09,.22,2.19,.071),(-.32,.27,2.46,.045),(-.52,.24,2.8,.012)]],'teal' if v<0 else 'gold',18)
        lathe(x,y,[(1.66-.26*cos(i*pi/12),max(.005,.26*sin(i*pi/12))) for i in range(13)],'bronze')
        roundel(x,y,.85,.017,.81,'bronze')
    elif variant==5:
        # Ancient oil vessel with fluted shoulder
        lathe(x,y,[(.84,.31),(.97,.34),(1.01,.23),(1.23,.41),(1.48,.59),(1.79,.6),(1.94,.49),(2.13,.13),(2.47,.11),(2.51,.19),(2.56,.17)],'teal',40)
        for z,r in [(.91,.34),(1.47,.6),(1.84,.58),(2.15,.145),(2.51,.205)]:roundel(x,y,z,r,.034,'gold',36)
        for j in range(24):
            a=TAU*j/24
            sweep([(x+r*cos(a),y+r*sin(a),z,t) for r,z,t in [(.594,1.51,.008),(.61,1.68,.024),(.592,1.79,.008)]],'cream',6)
        sweep([(x+.38,y,1.98,.07),(x+.61,y,2.17,.052),(x+.46,y,2.43,.042),(x+.11,y,2.37,.055)],'bronze')
    elif variant==6:
        # Folded crane
        for s in [-1,1]:
            beam((x+.1*s,y,.84),(x+.08*s,y,1.46),.044,'gold')
            q=[(x+u,y+s*v,z) for u,v,z in [(-.13,0,1.41),(-.46,.54,2.51),(.35,.31,1.74),(.41,0,1.43)]]
            loft(q,[(a,b,c+.049) for a,b,c in q],'marble')
        sweep([(x+u,y,z,r) for u,z,r in [(-.78,1.84,.012),(-.27,1.53,.18),(.14,1.52,.24),(.39,1.67,.11),(.3,1.97,.073),(.38,2.22,.066),(.55,2.31,.097)]],'marble',8)
        sweep([(x+.54,y,2.31,.067),(x+.8,y,2.21,.005)],'gold')
    elif variant==7:
        # Three intersecting rings
        for j,c in enumerate(['red','gold','slate']):
            a=j*pi/3
            sweep([(x+.51*cos(t)*cos(a),y+.51*cos(t)*sin(a),1.39+.42*j+.52*sin(t),.094) for t in [TAU*i/40 for i in range(41)]],c)
    elif variant in [0,1]:
        # Twin-handled amphora and narrow-necked ewer
        body='blue' if variant else 'brick'
        lathe(x,y,[(.85,.34),(.91,.37),(.96,.32),(1.04,.18),(1.18,.26),(1.57,.49),(1.92,.57),(2.08,.54),(2.24,.35),(2.28,.22),(2.54,.19),(2.62,.28),(2.67,.29)],body,32)
        for z,r,h in [(.9,.38,.035),(1.76,.548,.04),(1.81,.558,.025),(2.04,.561,.04),(2.28,.24,.046),(2.61,.3,.067)]:
            roundel(x,y,z,r,h,'gold',32)
        roundel(x,y,2.676,.21,.006,'ink',32)
        for s in [-1,1]:
            sweep([(x+s*u,y,z,r) for u,z,r in [(.49,2.05,.072),(.65,2.19,.057),(.67,2.42,.055),(.56,2.54,.058),(.21,2.5,.06)]],'bronze',12)
        for j in range(20):
            a=TAU*j/20
            sweep([(x+r*cos(a),y+r*sin(a),z,t) for r,z,t in [(.275,1.21,.009),(.496,1.59,.024),(.53,1.72,.008)]],'gold',6)
    elif variant==2:
        # Ribbon study, an asymmetrical pierced bronze figure
        for sign in [-1,1]:
            sweep([(x+sign*u,y+sign*v,z,r) for u,v,z,r in [(0,0,.83,.19),(-.24,.12,1.17,.15),(-.43,.17,1.6,.11),(-.33,.08,1.96,.13),(.14,-.1,2.42,.18),(.25,-.15,2.78,.13),(.1,-.08,3.06,.065),(0,0,3.16,.017)]],'bronze' if sign==1 else 'gold',16)
    else:
        # Armillary sphere
        lathe(x,y,[(.85,.34),(.93,.32),(1.03,.12),(1.38,.09)],'bronze')
        for t in [.25,1.15,2.2]:
            sweep([(x+.74*cos(a)*cos(t),y+.74*cos(a)*sin(t),2+.74*sin(a),.038) for a in [TAU*j/48 for j in range(49)]],'gold',8)
        sweep([(x-.28,y,1.25,.03),(x+.28,y,2.75,.03)],'iron')
        lathe(x,y,[(2-.32*cos(i*pi/12),max(.005,.32*sin(i*pi/12))) for i in range(13)],'teal')
def telescope(x):
    lathe(x,0,[(0,.98),(.14,.98),(.2,.89),(.22,.56),(.36,.51),(.42,.39),(1.96,.33),(2.1,.52),(2.32,.5)],'slate',32)
    for h,r in [(.18,.91),(.39,.5),(1.74,.36),(2.28,.53)]:roundel(x,0,h,r,.055,'gold',32)
    for s in [-1,1]:
        sweep([(x,0,2.1,.21),(x+s*.62,0,2.4,.16),(x+s*.62,0,2.78,.18)],'bronze')
    def part(start,end,r,t,c,off=0):
        sweep([(x+off,v,2.72+.64*v,w) for v,w in [(start,r),(end,t)]],c,32)
    part(-2.23,-1.88,.125,.13,'ink')
    part(-2.25,-2.23,.095,.095,'pool')
    part(-2.12,-2.03,.156,.156,'gold')
    part(-1.91,-1.55,.21,.39,'bronze')
    part(-1.55,1.72,.39,.52,'blue')
    for v,r in [(-1.55,.43),(-.96,.458),(-.2,.49),(.19,.51),(1.38,.55)]:part(v,v+.09,r,r,'gold')
    part(1.67,2,.59,.62,'iron')
    part(2,2.04,.63,.63,'gold')
    part(2.04,2.05,.53,.53,'glass')
    part(-1.48,-.26,.095,.129,'marble',.49)
    part(-1.62,-1.47,.063,.063,'ink',.49)
