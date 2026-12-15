"""Reconstruction drawings in side elevation. X along the skeleton, Y across.
Individual bone paths sweep the shaft between expanded articular ends."""
# nose, occiput, shoulder, sacrum, tail midpoint and tip, plus rib depth
profiles={
'Rex':([(5,3.65),(3.48,3.72),(2,3.36),(0,3.68),(-3.9,2.93),(-7.1,2.38)],1.57),
'Allo':([(4.4,2.4),(3.29,2.66),(2.2,2.84),(0,2.67),(-2.9,1.84),(-5.6,1.47)],1.21),
'Bronto':([(10,6.4),(9,6.52),(3.3,3.7),(-1.6,4.26),(-8,2.23),(-12.8,1.42)],2.69),
'Diplo':([(11.3,5.04),(10.5,5.16),(3,3.33),(-1.5,4.1),(-9,2.56),(-14,1.5)],2.22),
'Trike':([(4,1.52),(2.43,2.43),(1.4,2.58),(-1.15,2.64),(-2.7,1.75),(-4.6,.99)],1.62),
'Stego':([(4.1,1.13),(3.53,1.34),(1.66,2.09),(-.79,2.66),(-3.04,1.64),(-4.6,1.3)],1.36),
'Campto':([(3.2,2.2),(2.69,2.4),(1.23,2.28),(-.32,2.36),(-2.01,1.54),(-3.66,1.24)],1.16),
'Ornitho':([(1.18,.91),(.93,1.03),(.6,.84),(0,.96),(-.69,.69),(-1.42,.66)],.42),
'Ichthyo':([(2.7,2.1),(1.47,2.08),(.82,2.24),(-.85,2.25),(-1.72,2.01),(-2.5,1.14)],.89),
'Plesio':([(3.4,2.87),(2.96,2.86),(.44,2.32),(-1,2.31),(-1.76,2),(-2.5,1.91)],.92),
'Elasmo':([(7,3.77),(6.35,3.92),(.31,2.52),(-3.02,2.29),(-4.3,1.9),(-5.6,1.75)],1.42),
'Clidastes':([(3.35,2.32),(2.45,2.4),(1.55,2.34),(-.45,2.25),(-2.3,1.82),(-3.8,1.16)],.86),
'Mammoth':([(2.9,3.14),(1.95,3.7),(1.22,3.56),(-1.35,3.03),(-1.87,2.32),(-1.81,1.51)],1.92),
'Mastodon':([(2.7,2.73),(1.78,3.14),(1.23,3.01),(-1.09,2.86),(-1.56,2.24),(-1.54,1.41)],1.74),
'Elk':([(2.05,2.21),(1.53,2.61),(.62,2.07),(-.93,1.93),(-1.16,1.7),(-1.26,1.4)],.96),
'Brontops':([(2.58,1.77),(1.56,2.27),(.82,2.35),(-1.19,2.18),(-1.61,1.46),(-1.77,1)],1.32),
'Rhino':([(2.44,1.04),(1.43,1.68),(.85,1.99),(-1.11,1.77),(-1.35,1.38),(-1.54,.92)],1.19),
'Glypto':([(1.69,.75),(1.22,.84),(.76,1.14),(-.67,1.25),(-1.16,.71),(-1.93,.56)],.81)}
def mount(name,x,y):
    path,depth=profiles[name]
    nose,head,shoulder,hip,tail,end=path
    big=name in ('Bronto','Diplo')
    marine=name in ('Ichthyo','Plesio','Elasmo','Clidastes')
    runner=name in ('Allo','Rex','Ornitho','Campto')
    elephant=name in ('Mastodon','Mammoth')
    shade='cream' if name in ('Rex','Elasmo','Mastodon','Diplo','Stego','Elk','Campto','Ichthyo','Rhino') else 'stone'
    def bone(a,b,r,c=shade):
        a=Vector(a);b=Vector(b)
        sweep([(*a.lerp(b,t),r*m) for t,m in [(0,1.26),(.11,1.46),(.28,.89),(.72,.82),(.9,1.38),(1,1.23)]],c,7)
    def spine(i,t):
        a,b=path[i:i+2]
        return a[0]+t*(b[0]-a[0]),a[1]+t*(b[1]-a[1])+sin(t*pi)*depth*(.16 if i==2 else .052)
    length=nose[0]-end[0]
    first=len(verts)
    for i in range(1,5):
        count=max(5,int(math.dist(path[i],path[i+1])/(depth*.146)))
        for j in range(count):
            t=j/count;u,h=spine(i,t);v,k=spine(i,(j+.87)/count)
            r=depth*.067*(1 if i<3 else max(.16,1-(i-3+t)*.42))
            bone((u,0,h),(v,0,k),r)
            bone((u,0,h),(u-r,0,h+r*(4.4 if i==2 else 2.6)),r*.38)
    for j in range(15):
        t=j/15;u,h=spine(2,t)
        rad=depth*(.49+.51*sin(pi*(t+.11)))
        for s in [-1,1]:
            sweep([(u-d*depth,s*w*rad,h-v*rad,r*depth) for d,w,v,r in [(0,0,0,.033),(.04,.32,.07,.026),(.09,.43,.32,.024),(.14,.36,.69,.019),(.26,.11,.98,.012)]],shade,7)
    for u,h in (hip,shoulder):
        beam((u,0,0),(u,0,h),.037,'iron')
        bone((u,-depth*.32,h-.23*depth),(u,depth*.32,h-.23*depth),depth*.08)
    for s in [-1,1]:
        for front,(u,h) in enumerate([hip,shoulder]):
            w=depth*.34*s
            z=h-depth*.26
            bone((u-.3*depth,w,h+.05*depth),(u+.14*depth,w,z),depth*.081)
            if marine:
                span=depth*(1.53 if front else 1.01)
                bone((u,w,z),(u-.12,w+s*span*.42,z-.18),.081*depth)
                for f in range(5):
                    for j in range(6):
                        def fp(t):return (u-.12+span*((f-2)*.085-t*.41),w+s*span*(.42+t*(.83-.12*abs(f-2))),z-.18-t*.22)
                        bone(fp(j/6),fp((j+.9)/6),depth*.022)
                continue
            short=runner and front
            down=(.23 if name=='Rex' else .48)*z if short else z
            r=depth*(.031 if short else .066)
            a=(u,w,z)
            b=(u+down*((-.18 if front else .23)+s*.09),w*1.08,z-down*.39)
            c=(u+down*(.13*s+(.18 if front else -.14)),w*1.09,z-down*.75)
            e=(u+down*(.17*s+.04),w*1.18,z-down*.94)
            bone(a,b,r*1.21);bone(b,c,r*.86)
            bone(b,(c[0]+r*1.5,c[1],c[2]),r*.46)
            bone(c,e,r*.7)
            for f in [-1,0,1]:
                toe=(e[0]+down*.16,e[1]+r*1.64*f,z-down*.99)
                bone(e,toe,r*.38)
                bone(toe,(toe[0]+down*.051,toe[1],z-down),r*.23)
    # Skull, open temporal and orbital windows, lower jaw and individual teeth
    l=head[0]-nose[0];jaw=abs(l)*(.73 if elephant else .43 if not marine else .24)
    def face(t,w,v):return (head[0]-t*l,w*jaw,head[1]*(1-t)+nose[1]*t+v*jaw)
    for s in [-1,1]:
        for a,b,r in [((0,.24,.24),(.42,.39,.27),.14),((.42,.39,.27),(1,.16,-.03),.13),((1,.16,-.03),(.16,.4,-.31),.08),((.16,.4,-.31),(0,.24,.24),.09),((.49,.39,.21),(.42,.32,-.23),.07),((.11,.32,-.36),(.95,.14,-.6),.075),((.11,.32,-.36),(.16,.4,-.31),.06)]:
            bone(face(a[0],a[1]*s,a[2]),face(b[0],b[1]*s,b[2]),r*jaw)
        for j in range(10):
            t=.49+.05*j
            sweep([(*face(t,s*(.4-.24*t),-.36+t*.31),jaw*.039),(*face(t,s*(.4-.24*t),-.53+t*.31),.003)],'marble',6)
        if name=='Trike':
            sweep([(*face(.19,s*.33,.3),.14),(*face(.78,s*.57,1.31),.01)],shade)
            sweep([(*face(u,s*w,h),.089) for u,w,h in [(0,.2,-.17),(-.26,1,.42),(-.53,.84,1.15),(-.58,0,1.34)]],shade)
        if elephant:
            sweep([(*face(u,s*w,h),r) for u,w,h,r in [(.72,.32,-.12,.115),(1.27,.63,-.9,.11),(1.98,.97,-1.47,.085),(2.57,.89,-1.34,.064),(2.97,.58,-.63,.04),(3.12,.23,.09,.006)]],'marble')
        if name=='Elk':
            for j in range(7):
                w=.23+j*.28
                bone((1.56,s*w,2.64+w*.42),(1.56,s*(w+.27),2.64+(w+.27)*.42),.055)
                bone((1.56,s*w,2.64+w*.42),(1.77,s*(w+.04),2.92+w*.53),.036)
    for t in [0,.42,.98]:bone(face(t,-.29,.09),face(t,.29,.09),jaw*.095)
    if name in ('Trike','Rhino','Brontops'):
        sweep([(*face(.85,0,0),.137),(*face(1.18,0,1.96 if name=='Rhino' else .85),.012)],shade)
    if name=='Stego':
        for j in range(18):
            u,h=spine(1+j//6,j%6/6)
            r=.19+.75*sin(pi*j/18)
            q=[(u+dx*r,.1*(-1)**j,h+dz*r) for dx,dz in [(-.22,0),(.22,0),(.29,.65),(-.05,1.21),(-.37,.72)]]
            loft(q,[(a,b+.084,c) for a,b,c in q],shade)
        for s in [-1,1]:
            for t in [.6,.84]:
                u,h=spine(4,t);bone((u,0,h),(u-.47,s*.63,h+.24),.055)
    if name=='Glypto':
        for i in range(17):
            a=pi*i/16
            for j in range(11):
                b=pi*j/10
                roundel(cos(a),.67*sin(a)*cos(b),.79+.79*sin(a)*sin(b),.105,.12,shade,6)
    scale=min(2.25,14.6/length) if length<3 else min(1,14.6/length)
    mid=(nose[0]+end[0])*.5
    for j in range(first,len(verts)):
        u,v,h=verts[j];verts[j]=(x+(u-mid)*scale,y+v*scale,.37+h*scale)
    width=min(16,length*scale+1.65+(2 if elephant else 0))
    solid_box(x,y,width,4.54,.3,'slate')
    box(x,y,.33,width-.16,4.38,.06,'bronze')
    box(x,y,.365,width-.24,4.3,.04,'iron')
    for t in [-1,1]:
        for j in range(5):roundel(x+width*.23*(j-2),y+t*2.12,.38,.043,.59,'gold',8)
        beam((x-width*.46,y+t*2.12,.95),(x+width*.46,y+t*2.12,.95),.039,'gold')
