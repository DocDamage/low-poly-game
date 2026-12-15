"""Author the playable floors, furniture and collision plans together in metres."""
from pathlib import Path
exec(Path(__file__).with_name('landmarks.py').read_text(encoding='utf8').split('# Eiffel Tower,')[0])
registry=json.loads((base/'landmarks.json').read_text(encoding='utf8'))
plans={}
# The exterior kit extrudes from the base. Interior trim is measured to its centre.
base_box=box
def box(x,y,z,w,d,h,c,r=0,top=1):
    base_box(x,y,z-h*.5,w,d,h,c,r,top)
blocks=[]
def solid_box(x,y,w,d,h,c,z=0):
    base_box(x,y,z,w,d,h,c)
    blocks.append([x,-y,w,d])
def pillar(x,y,r,h,c):
    roundel(x,y,0,r,h,c,12,.89)
    for z in [0,h-.35]:roundel(x,y,z,1.29*r,.35,trim,12)
    blocks.append([x,-y,2.45*r,2.45*r])
def arch(x,y,w,h):
    for j in range(12):
        def pt(i):return (x+w*.5*cos(pi*i/12),y,h+w*.35*sin(pi*i/12))
        beam(pt(j),pt(j+1),.31,trim)
def partition(y,w):
    gap=min(4,w*.4)
    for s in [-1,1]:
        solid_box(s*(w+gap)/4,y,(w-gap)/2,.36,H,wall)
        pillar(s*gap*.5,y,.23,H,accent)
        for k in [-1,1]:
            box(s*(w+gap)/4,y+.2*k,.58,(w-gap)*.5,.07,1.16,accent)
    arch(0,y,gap,2.55)
    box(0,y,(H+4.1)/2,gap,.44,max(.1,H-4.1),wall)
def chair(x,y,c):
    solid_box(x,y,.65,.62,.46,c)
    box(x,y-.29,.78,.65,.12,.74,c)
    for s in [-1,1]:box(x+.31*s,y,.57,.07,.5,.1,"wood")
def desk(x,y,w,c):
    solid_box(x,y,w-.22,.87,.91,c)
    box(x,y,.97,w,1.12,.12,trim)
    for j in range(max(1,int(w/2))):
        u=x-w/2+(j+.5)*w/max(1,int(w/2))
        box(u,y,1.27,.09,.09,.5,"slate")
        box(u,y,1.54,.83,.11,.54,"ink")
        box(u,y-.06,1.54,.76,.02,.46,"pool")
        box(u,y-.33,1.05,.54,.2,.04,"grey")
def plant(x,y,r=1):
    roundel(x,y,0,r*.63,.8,"brick",10,1.3)
    roundel(x,y,.8,.14,2.7,"wood",8)
    blocks.append([x,-y,1.6*r,1.6*r])
    for i in range(9):
        a=i*TAU/9
        p=(x+cos(a)*r,y+sin(a)*r,2.1+.58*sin(i*4))
        beam((x,y,3.2),p,.21,"leaf")
        roundel(*p,.74*r,.97,"leaf" if i%2 else "grass",7,.1)
def shelf(x,y):
    solid_box(x,y,3.4,.55,2.77,"wood")
    for j in range(5):
        box(x,y, .12+j*.53,3.5,.84,.08,"iron")
        for k in range(18):
            box(x-1.55+k*.18,y-.29,.36+j*.53,.15,.15,.36+.07*sin(k),["red","stone","teal","cream","blue","brick"][(k*j+j+k)%6])
exec((base/'atelier.py').read_text(encoding='utf8'))
def art(x,y,c):
    sculpture(x,y,int(x>0)+2*int(y>0)+(4 if site_id=="Forma" or (site_id=="Louvre" and len(plans[site_id])==1 and len(blocks) and any(q[2]==1.58 for q in blocks[:-4])) else 0))
def bed(x,y,medical):
    solid_box(x,y,2.1,3,.46,"grey" if medical else "wood")
    box(x,y,.62,2,2.89,.33,"snow")
    box(x,y-.48,.81,2,1.89,.16,"ice" if medical else accent)
    box(x,y+1,.86,1.51,.62,.22,"marble")
    box(x,y+1.48,.8,2.2,.16,1.56,"ice" if medical else "wood")
    if medical:
        beam((x+1,y+1,.3),(x+1,y+1,2.3),.05,"slate")
        box(x+1,y+1,2,.35,.18,.54,"pool")
exec((base/'deep_time.py').read_text(encoding='utf8'))
def decorate(kind,w,d):
    # Each bay has a through route down the middle. Side rooms open onto it.
    a=w*.29
    b=d*.28
    if kind in ('reels','roulette','ribbon','arena'):
        for s in [-1,1]:
            x=s*a
            if kind in ('arena','ribbon'):
                box(s*(w/2-.45),0,H*.6,.2,d,H*.72,'display')
                box(0,0,H-.41,w-.8,d,.15,'display')
                for j in range(-2,3):
                    solid_box(x,j*3,3,.83,.52,'slate')
                    box(x,j*3+.36,.84,3,.12,.71,'purple')
            elif kind=='reels':
                for j in range(-3,4):
                    xx=x+j*1.48
                    solid_box(xx,1,1.32,1,2.16,'ink')
                    box(xx,.46,1.56,1.24,.14,.89,'display')
                    box(xx,.36,1.17,1.32,.46,.16,trim)
                    for t in [-1,0,1]:
                        box(xx+t*.36,.32,1.57,.28,.16,.46,'cream')
                        box(xx+t*.36,.21,1.57,.16,.06,.16,['red','teal','gold'][(t+j)%3])
                    roundel(xx,-.64,0,.14,.64,'iron')
                    roundel(xx,-.64,.64,.39,.16,'red')
                    blocks.append([xx,.64,.72,.72])
            else:
                for j in [-1,1]:
                    y=j*3.6
                    solid_box(x,y,5,2.4,.93,'wood')
                    box(x,y,.96,4.93,2.33,.08,'teal')
                    roundel(x-1.48,y,1,.89,.15,'gold',36)
                    roundel(x-1.48,y,1.14,.8,.03,'ink',36)
                    for k in range(36):
                        t=k*pi/18
                        box(x-1.48+.68*cos(t),y+.68*sin(t),1.19,.22,.106,.044,'red' if k%2 else 'slate',t)
                        box(x-.39+(k//3)*.234,(k%3-1)*.5+y,1.01,.21,.45,.02,'red' if k%2 else 'ink')
                    roundel(x-1.48,y,1.16,.23,.32,'gold',16,.48)
    elif kind.startswith('bones'):
        which=int(kind[5:])*2
        for j in range(2):mount(list(profiles)[which+j],(j*2-1)*11,0)
    elif kind=='racks':
        for s in [-1,1]:
            for i in range(3):
                x=s*(3.1+i*3)
                for j in range(int(d/3)-1):
                    y=3*j-d*.5+3
                    solid_box(x,y,1.22,2.45,2.56,'ink')
                    for t in range(9):
                        box(x-s*.62,y,.26+t*.247,.04,2.3,.19,'slate')
                        box(x-s*.66,y-.88,.26+t*.247,.04,.19,.08,'pool' if t%4 else 'light')
    elif kind=='panels':
        for s in [-1,1]:
            for i in range(4):
                for j in range(int(d/5)-1):
                    x=s*(4+i*3.45);y=5*j-d*.5+5
                    solid_box(x,y,.28,.28,1.4,'grey')
                    blocks.append([x,-y,3.24,2.65])
                    for t in range(4):
                        box(x,y+.64*t-.97,1.25+t*.17,3.24,.62,.1,'blue')
                        box(x,y+.64*t-.97,1.31+t*.17,.04,.62,.05,'ice')
    elif kind=='turbines':
        for s in [-1,1]:
            for j in [-1,1]:
                y=j*b
                x=s*a
                solid_box(x,y,5.6,5.6,.44,'grey')
                for z,r,h,c in [(.44,2.6,1.6,'teal'),(2,2.79,.19,'gold'),(2.19,2.31,.65,'ice'),(2.84,.7,1.2,'slate')]:
                    roundel(x,y,z,r,h,c,24)
                for i in range(16):box(x+1.5*cos(i*pi/8),y+1.5*sin(i*pi/8),2.96,1.41,.19,.22,'grey',i*pi/8+.4)
    elif kind=='market':
        for s in [-1,1]:
            for j in [-1,1]:
                for u in [4.5,10.6]:
                    x=u*s
                    y=b*j
                    solid_box(x,y,3.96,2,.83,"wood")
                    for k in range(8):
                        for t in range(4):roundel(x+k*.46-1.61,y+.39*t-.58,.84,.21,.35,["red","gold","grass","pink"][(int(u)+t+j)%4],7,.62)
                        box(x-1.75+k*.5,y,2.9,.51,2.66,.21,accent if k%2 else "cream")
                        box(x-1.75+k*.5,y-1.31,2.7,.51,.15,.44,accent if k%2 else "cream")
                    for k in [-1,1]:pillar(x+k*1.9,y,.07,2.9,"wood")
    elif kind=='paintings':
        for s in [-1,1]:
            for j in range(3):
                y=(j-1)*d*.28
                x=s*w*.30
                solid_box(x,y,4,.37,3.4,wall)
    elif kind in ('suite','ward','office','studio','stacks','lab','shops','archive'):
        for s in [-1,1]:
            for j in [-1,1]:
                solid_box(s*2.6,j*(d+3)/4,.22,(d-3)/2,H,wall)
                box(s*2.6,j*1.52,H*.5,.35,.16,H,accent)
            box(2.6*s,0,H-.62,.31,3.2,1.24,accent)
            u=s*(w/4+1.25)
            if kind in ('suite','ward'):
                bed(u,b,kind=='ward')
                if kind=='ward':bed(u,-b,True)
                else:
                    desk(u,-b,3,"wood")
                    chair(u,-b-1,accent)
                    solid_box(s*(w/2-.74),0,1.2,2.2,2.8,"wood")
            elif kind in ('stacks','archive'):
                for j in [-1,1]:
                    shelf(u,b*j)
                    shelf(u,b*j+1.1)
                chair(u,0,accent)
            elif kind=='shops':
                for j in [-1,1]:
                    solid_box(u,b*j,4,1.8,.9,"wood")
                    for k in range(6):
                        for t in range(4):roundel(u+k*.51-1.25,b*j+t*.37-.6,.9,.23,.35,["red","gold","grass","pink"][(t+j)%4],7,.75)
                    for k in range(8):box(u-1.75+k*.5,b*j,2.9,.51,2.5,.17,accent if k%2 else "cream")
                    for k in [-1,1]:pillar(u+k*1.9,b*j,.07,2.9,"wood")
            else:
                for j in [-1,1]:
                    desk(u,b*j,3.6,"wood" if kind=="office" else "grey")
                    chair(u,b*j-1.2,accent)
                if kind=="lab":
                    roundel(u,0,0,.8,2.2,"ice",12)
                    blocks.append([u,0,1.6,1.6])
                    for t in range(4):roundel(u,0,t*.7,.89,.1,"teal")
                if kind=="studio":art(u,0,"red")
    elif kind in ('pool','tank','forest','garden','reef','court','pond'):
        for s in [-1,1]:
            if kind in ('forest','garden','court','pond'):
                for i in range(4):
                    r=1.38 if kind=="forest" else .87
                    blocks.append([s*(a+sin(i)*1.46),-b*(i-1.5)*.9,1.6*r,1.6*r])
                if kind in ('court','pond'):solid_box(s*2.9,0,1.3,d*.78,.21,"pool")
            elif kind=='pool':
                solid_box(s*a,0,w*.29,d*.72,.48,"marble")
                box(s*a,0,.49,w*.29-.37,d*.72-.38,.05,"pool")
                for j in range(7):box(s*a,b*(j-3)/3,.534,w*.22,.05,.03,"ice")
            else:
                blocks.append([s*a,0,w*.26,d*.8])
                box(s*(a+w*.11),0,2,.2,d*.78,4,"blue")
                box(s*a,0,.18,w*.25,d*.78,.15,"sand")
                for t in [-1,1]:
                    box(s*a,t*d*.387,2,w*.25,.16,4,"teal")
                    box(s*(a-w*.124),t*d*.391,2,.21,.24,4,"ink")
                for j,(u,v,angle,size) in enumerate([(-.07,-.29,.7,.78),(.04,-.22,2.1,1.19),(.063,-.12,1.5,.88),(-.046,.05,2.6,.62),(.062,.13,1.19,1.31),(.04,.27,2.25,.77),(-.06,.32,1.36,.91)]):
                    coral(s*(a+w*u),v*d,angle,size)
                for j in [0,3.98]:box(s*a,0,j,w*.26,d*.8,.28,"ink")
    elif kind in ('music','stage','lecture','seats','debate','trial','choir','cinema','feast'):
        for s in [-1,1]:
            for j in range(int(d*.49)):
                y=j*1.08-b
                if kind=='feast':
                    solid_box(s*a,y,w*.28,.88,.83,"wood")
                    for k in range(5):roundel(s*a+(k-2)*.68,y,.83,.27,.05,"cream")
                elif kind=='debate':solid_box(s*a,y,w*.31,.69,.73,"leaf")
                else:
                    for k in range(int(w*.32/.89)):chair(s*(2+k*.89),y,"red" if kind in ('music','stage','cinema') else accent)
            solid_box(s*a,b*1.24,w*.29,2,.49,"wood")
            if kind in ('music','choir','stage'):
                for k in range(10):roundel(s*a+(k-4.5)*.43,b*1.24,.52,.19,2+.36*abs(k-4.5),trim,12)
            elif kind=='cinema':box(s*a,b*1.24,3,w*.29,.14,3,"ice")
            else:desk(s*a,b*1.24,3,"wood")
    elif kind in ('train','jet','motor'):
        for s in [-1,1]:
            x=s*a
            if kind=='train':
                solid_box(x,0,3,12,1,"iron")
                box(x,3,2.4,3,4,3,"red")
                box(x,3,4,3.3,4.3,.26,"ink")
                for j in range(14):
                    t=j*pi/7
                    beam((x+cos(t),-6,2.25+sin(t)),(x+cos(t),1,2.25+sin(t)),.51,"slate")
                roundel(x,-5,3,.48,1.3,"iron",12,1.4)
                for j in range(6):
                    for t in [-1,1]:box(x+t*1.5,j*1.8-5,.74,.36,1.5,1.5,"red",0,.74)
            if kind=='jet':
                def fuselage(y,r,h):
                    return [(x+r*cos(i*pi/8),y,h+.92*r*sin(i*pi/8)) for i in range(16)]
                profile=[(-8,.06,2),(-7,.86,2),(-5,1.35,2.2),(2,1.35,2.2),(7,.5,2.57),(8,.12,2.66)]
                for p,q in zip(profile,profile[1:]):loft(fuselage(*p),fuselage(*q),"marble")
                blocks.extend([[x,0,2.8,16],[x,-1,18,4.5],[x,-6.5,6,2]])
                box(x,-5.47,3.12,1.88,2.26,.86,"glass",0,.58)
                for s in [-1,1]:
                    for j in range(10):box(x+1.31*s,j*.63-4,2.34,.14,.39,.36,"blue")
                    for j in range(7):box(x+s*1.26,j*.83-4,1.87,.21,.84,.18,"red")
                    beam((x+s*1.4,.65,1.34),(x+s*1.4,.65,.3),.17,"grey")
                    box(x+s*1.4,.65,.38,.36,.85,.8,"ink",0,.74)
                    box(x+s*3.7,-.48,1.19,1.12,3.1,1.05,"blue",0,.87)
                    box(x+s*3.7,-2.06,1.2,.94,.12,.87,"ink")
                    loft([(x+s*u,v,1.9) for u,v in [(0,-2),(9,2),(9,3),(0,2)]],[(x+s*u,v,2.16) for u,v in [(0,-2),(9,2),(9,3),(0,2)]],"marble")
                box(x,-5.4,.48,.39,.8,.94,"ink")
                box(x,-5.4,.92,.18,.18,1.37,"grey")
                box(x,6.5,2.73,6,1.4,.19,"marble")
                box(x,6.2,3.97,.38,2.44,3,"red",0,.43)
            if kind=='motor':
                for j in [-1,1]:
                    solid_box(x,b*j,3,3,1.3,"teal")
                    roundel(x,b*j,1.3,1,1.6,"grey",12,.5)
                    roundel(x,b*j,2.9,1.34,.3,"gold",12)
    elif kind in ('field','rink','arena'):
        box(0,0,.025,w*.89,d*.91,.04,{'field':'field','rink':'ice','arena':'sand'}[kind])
        for s in [-1,1]:
            box(s*w*.41,0,.06,.12,d*.83,.02,"snow")
            box(0,s*d*.415,.06,w*.82,.12,.02,"snow")
            for i in range(int(d/2)):
                chair(s*w*.461,i*1.9-d*.46,accent)
        for j in range(32):
            def ring(i):return (5*cos(i*pi/16),5*sin(i*pi/16),.07)
            beam(ring(j),ring(j+1),.11,"snow")
    else:
        for s in [-1,1]:
            if kind in ('lobby','control','bar','cafe','reading','ticket','news'):
                desk(a*s,1,w*.28,accent)
                for j in range(3):chair(a*s+1.1*(j-1),-.38,"wood")
                if kind in ('reading','bar'):shelf(a*s,b)
                elif kind!='control':plant(a*s,-b)
                else:
                    for j in range(4):box(a*s+(j-1.5)*1.4,b,2.14,1.31,.21,1.92,"pool" if j%2 else "ink")
            elif kind in ('tomb','crypt','shrine','altar','throne'):
                if kind in ('tomb','crypt'):
                    solid_box(a*s,0,1.88,3.26,1.16,wall)
                    box(a*s,0,1.28,2.06,3.42,.29,trim,0,.81)
                else:
                    solid_box(a*s,0,2,1.7,.88,accent)
                    box(a*s,.74,1.85,2,.26,3.4,trim)
                    dome(a*s,.74,3.55,1,1,trim)
                for j in [-1,1]:pillar(a*s,b*j,.38,H,accent)
            elif kind in ('art','sculpt','stone'):
                for j in [-1,1]:art(a*s,b*j,"red" if kind=="art" else trim)
            elif kind in ('bell','clock','damper','scope','solar'):
                x=a*s
                if kind=='bell':
                    roundel(x,0,1,.95,1.65,"bronze",20,.5)
                    roundel(x,0,.92,1.08,.24,"gold")
                    beam((x,0,2.5),(x,0,H),.19,"iron")
                elif kind=="scope":
                    telescope(x)
                else:
                    dome(x,0,2.4,2,2,trim)
                    for i in range(8):roundel(x,0,.4+i*.25,2*sqrt(1-((7-i)/8)**2),.26,trim,20)
                    for j in [-1,1]:beam((x+j,0,3.9),(x+j*2,0,H),.11,"iron")
                blocks.append([x,0,2.2 if kind=='bell' else 4,4])
            elif kind=='brace':
                for j in [-1,1]:beam((s*w*.39,j*b,0),(s*w*.39,-j*b,H),.28,"iron")
                blocks.append([s*w*.39,0,.32,b*2])
            elif kind=='bench':
                for j in [-1,1]:solid_box(a*s,j*b,2.1,.77,.61,"wood")
            elif kind=='vault':
                for j in range(6):box(s*(w/2-.24*j),0,H-2.5+.4*j,.6,d,.43,"stone")
            elif kind=='tower':
                for j in [-1,1]:pillar(a*s,b*j,.32,H,accent)
            elif kind!='empty':
                for j in range(4):pillar(a*s,(j-1.5)*b,.39,H,accent)
styles={
'roman':('cream','marble','brick','gold'),'desert':('sand','stone','brick','bronze'),
'iron':('path','slate','iron','bronze'),'jade':('marble','cream','teal','gold'),
'deco':('path','cream','ink','gold'),'night':('slate','blue','ink','light'),
'glass':('path','marble','blue','ice'),'timber':('wood','cream','red','gold'),
'civic':('path','sand','wood','bronze'),'garden':('path','cream','leaf','teal'),
'pearl':('marble','snow','grey','teal'),'stone':('grey','path','slate','stone')}
exec((base/'monuments.py').read_text(encoding='utf8'))
def floor(name,elev,w,h,shape,layout):
    global H
    H=h
    bays=[(part.split(':')[0],float(part.split(':')[1])) for part in layout.split()]
    D=sum(d for _,d in bays)
    outside=shape in ('deck','park','yard','court','bridge')
    circular=shape in ('drum','rotunda','bell')
    opened=outside or shape in ('window','bell','veranda')
    radius=min(w,D)*.5
    if circular:
        roundel(0,0,-.29,radius,.29,ground,48)
        for j in range(48):
            a=(j+.5)*pi/24
            x=radius*cos(a);y=radius*sin(a)
            portal=multiple and y<0 and abs(x)<1.24+radius*.066
            if not portal:box(x,y,.5 if opened else H/2,.38,radius*.134,1 if opened else H,wall,a)
            if not portal:box(x,y,1,.46,radius*.136,.16,trim,a)
            if not portal and j%3==0:pillar(x*.92,y*.92,.27,H,accent)
            if shape=='rotunda':
                sectors=28 if site_id=='Pantheon' else 48
                if j>=sectors:continue
                a=(j+.5)*TAU/sectors
                rings=5 if site_id=='Pantheon' else 7
                span=math.acos(4.45/radius) if site_id=='Pantheon' else 7*pi/16
                def point(row,column,depth=0):
                    angle=a+column*pi/sectors
                    b=row*span/rings
                    r=radius+depth
                    return Vector((r*cos(angle)*cos(b),r*sin(angle)*cos(b),H+r*sin(b)))
                for i in range(rings):
                    def rim(t,depth):
                        return [point(i+u,v,depth) for u,v in [(t,-1+t),(t,1-t),(1-t,1-t),(1-t,-1+t)]]
                    outer=rim(0,0)
                    inner=rim(.13,0)
                    for n in range(4):
                        q=[outer[n-1],outer[n],inner[n],inner[n-1]]
                        loft(q,[p+Vector((0,0,.1)) for p in q],wall)
                    deep=rim(.19,.39)
                    for n in range(4):
                        q=[inner[n-1],inner[n],deep[n],deep[n-1]]
                        loft(q,[p+Vector((0,0,.05)) for p in q],accent)
                    loft(deep,[p+Vector((0,0,.13)) for p in deep],ground)
                    beam(point(i,-1),point(i+1,-1),.16,trim)
                    beam(point(i,-1),point(i,1),.12,trim)
                    if i==rings-1:beam(point(i+1,-1),point(i+1,1),.57,trim)

        if shape!='rotunda':roundel(0,0,H,radius,.3,accent,48)
    else:
        box(0,0,-.22,w,D,.44,"grass" if shape=='park' else ground)
        for s in [-1,1]:
            for along in [True,False]:
                L,R=(w,D) if along else (D,w)
                def strip(z,depth,height,c,offset=0):
                    if multiple and along and s==-1:
                        for t in [-1,1]:box(t*(L+2.6)/4,-R/2+offset,z,(L-2.6)/2,depth,height,c)
                        if z+height/2>3.2:box(0,-R/2+offset,(3.2+z+height/2)/2,2.6,depth,z+height/2-3.2,c)
                        return
                    box(0 if along else s*(R/2-offset),s*(R/2-offset) if along else 0,z,L if along else depth,depth if along else L,height,c)
                if shape!='park':
                    strip(.49,.32,.98,accent)
                    strip(1,.39,.1,trim)
                    if not opened:strip(H*.5,.24,H,wall)
                    if not outside:
                        strip(H-.4,.5,.8,accent)
                        strip(H-.85,.56,.12,trim)
                        n=max(2,int(L/4.7))
                        for j in range(n):
                            p=(j+.5)*L/n-L/2
                            x,y=(p,s*(R/2-.27)) if along else (s*(R/2-.27),p)
                            if multiple and along and s==-1 and abs(p)<(L/n*.5+1.22):continue
                            if shape in ('crypt','vault'):
                                for k in range(int(H)):box(x,y,k+.5,L/n-.05 if along else .22,.22 if along else L/n-.05,.97,wall if (j+k)%3 else ground)
                            else:
                                pillar(x,y,.24,H,accent)
                                if not opened:
                                    box(x,y,H*.5,.62 if along else .23,.23 if along else .62,H*.56,trim)
                                    box(x,y,2.2,.76,.76,.68,"light",0,.56)
                                    if along and j<n-1:arch(x+L/n/2,y,L/n,H-2.58)
        if not outside:
            box(0,0,H+.16,w,D,.32,accent)
            for j in range(int(D/4)):
                y=j*4-D/2+2
                box(0,y,H-.1,w,.22,.25,trim)

            for i in range(-int(w/6),int(w/6)+1):box(i*3,0,H-.1,.24,D,.24,trim)
    if not circular and shape not in ('park','yard','court'):
        for j in range(int(D/2)):box(0,2*j-D/2,.002,w,.028,.004,accent)
        for j in range(int(w/2)):box(2*j-w/2,0,.002,.028,D,.004,accent)
        for s in [-1,1]:
            for x in [1.34,1.54]:box(s*x,0,.009,.064,D,.015,trim)
        if style in ('deco','timber','civic'):box(0,0,.007,2.58,D,.013,accent)
    cursor=-D/2
    stops=[]
    live=[]
    for i,(kind,d) in enumerate(bays):
        if i and shape not in ('park','yard','bridge','court','deck','veranda','rotunda','bell'):
            if w>=19 and shape!='crypt':
                # Three portals form a loop around the central nave.
                for s in [-1,1]:
                    x=w*.30
                    for lo,hi in [(2,x-1.65),(x+1.65,w/2)]:
                        solid_box(s*(lo+hi)/2,cursor,hi-lo,.33,H,wall)
                        box(s*(lo+hi)/2,cursor,.58,hi-lo,.47,1.16,accent)
                    for t in [-1,1]:pillar(s*(x+t*1.65),cursor,.2,H,accent)
                    arch(s*x,cursor,3.3,2.66)
                    box(s*x,cursor,(H+3.88)/2,3.3,.35,H-3.88,wall)
                    pillar(s*2,cursor,.23,H,accent)
                arch(0,cursor,4,2.65)
                box(0,cursor,(H+4.1)/2,4,.36,H-4.1,wall)
            else:partition(cursor,w)
        y=cursor+d/2
        stops.append([0,-y])
        first=len(verts);idx=len(blocks)
        if kind in ('forest','garden','court','pond','reef','tank') or (site_id=='Lagoon' and kind=='pool'):
            live.append([kind,-y,d])
        decorate(kind,w,d)
        for j in range(first,len(verts)):
            x,v,z=verts[j];verts[j]=(x,v+y,z)
        for block in blocks[idx:]:block[1]-=y
        cursor+=d
    if site_id=='Eiffel' and elev>.5:
        for s in [-1,1]:
            for t in [-1,1]:
                x=s*w*.32
                y=t*w*.31
                for k in [-1,1]:
                    beam((x+k*w*.063,y,0),(x-k*w*.063,y,H),.21,"bronze")
                    beam((x+k*w*.063,y,0),(x+k*w*.063,y,H),.27,"iron")
                blocks.append([x,-y,w*.14,.36])
        if elev==61:
            for s in [-1,1]:
                for j in range(7):
                    x=s*7
                    y=-18+j*6
                    roundel(x,y,0,.18,.91,"iron")
                    roundel(x,y,.91,1.2,.13,"wood",16)
                    blocks.append([x,-y,2.44,2.44])
                    for t in [-1,1]:chair(x+1.55*t,y,"red")
                for j in range(4):plant(3.5*s,j*12-18)
            for t in [-1,1]:
                for j in range(14):
                    beam((-31+j*4.4,t*31,1.1),(-26.6+j*4.4,t*31,1.1),.11,"iron")
                    beam((-31+j*4.4,t*31,1.1),(-31+j*4.4,t*31,2.8),.11,"iron")
    if site_id=='Wall' and elev==11:
        for s in [-1,1]:
            for j in range(112):box(s*5.94,j*2-111,1.48,.48,1.1,.94,"stone")
            for j in [-1,1]:
                solid_box(s*4,j*105,3,15,6,"grey")
                for k in range(4):box(s*2.45,j*105+k*3-4.5,2.52,.18,1.3,2.7,"ink")
            box(0,s*105,6.14,14,17,.48,"slate")
            box(0,s*105,7.84,15,18,3,"blue",0,.29)
    if site_id=='Khufu' and elev==10:
        for s in [-1,1]:
            for j in range(7):
                box(s*(4.69-.38*j),1,2.75+j*.74,.92,41,.77,"stone" if j%2 else "sand")
            solid_box(s*2.2,-27.5,2.4,15,7.8,"stone")
    if site_id in ('Pantheon','Sophia','Sun','Cosmos','Capitol') and shape=='rotunda':
        for r in [3,3.5,7,7.3,8,11,11.5]:
            for j in range(64):
                a=j*pi/32
                box(r*cos(a),r*sin(a),.014,.18,r*.1,.022,trim if j%2 else accent,a)
        for i in range(16):
            a=(i+.5)*pi/8
            pillar(.79*radius*cos(a),.79*radius*sin(a),.62,H,wall)
    if multiple:
        for s in [-1,1]:box(s*1.31,-D/2+.05,1.61,.18,.46,3.22,trim)
        box(0,-D/2+.05,3.18,2.8,.48,.18,trim)
    if site_id in ('Colosseum','Bowl') and shape=='yard':
        for j in range(72):
            a=j*pi/36
            for row in range(19):
                rx=w*.69+row*1.8
                ry=D*.69+row*1.55
                x=rx*cos(a);y=ry*sin(a)
                angle=math.atan2(rx*sin(a),ry*cos(a))
                length=.092*sqrt((rx*sin(a))**2+(ry*cos(a))**2)
                box(x,y,row*.72,2.3,length,1.47,("stone" if j%6 else "brick") if site_id=="Colosseum" else ("red" if j%6 else "marble"),angle)
            if site_id=="Colosseum":
                for i in range(3 if j<45 else 2):
                    def vertex(k,z):return (91*cos(k*pi/36),76*sin(k*pi/36),z)
                    beam(vertex(j,i*11),vertex(j,11+i*11),2.3,"sand")
                    beam(vertex(j,11+i*11),vertex(j+1,11+i*11),2.3,"cream")
                    for k in range(8):
                        def bend(t):return vertex(j+.5-.44*cos(t*pi/8),i*11+7+3*sin(t*pi/8))
                        beam(bend(k),bend(k+1),1.3,"stone")
            else:
                beam((x,y,14),(x,y,25),.52,"marble")
                box(x,y,25,16,length,1.2,"marble",angle)
    if site_id=='Louvre' and elev==1:
        for s in [-1,1]:
            for j in range(-7,8):
                beam((j*2,s*13.9,0),(0,0,15.6),.14,"glass")
                beam((s*15.9,j*1.8,0),(0,0,15.6),.14,"glass")
            for j in range(1,8):
                beam((2*j,s*1.75*j,15.6-1.95*j),(-2*j,s*1.75*j,15.6-1.95*j),.14,"ice")
                beam((s*2*j,1.75*j,15.6-1.95*j),(s*2*j,-1.75*j,15.6-1.95*j),.14,"ice")
    if site_id=='Khufu' and elev==10:pyramid_gallery()
    if site_id=='Taj' and shape=='rotunda':mausoleum()
    if site_id=='Parthenon':parthenon()
    key=site_id+'Level'+str(len(plans[site_id]))
    plans[site_id].append(dict(mesh=key,title=name,elevation=elev,width=w,depth=D,height=H,roof=not outside and not circular,round=circular,blocks=blocks.copy(),live=live,points=stops))
    blocks.clear()
    finish(key,name,'',[],0,0)
def building(id,palette,route,*floors):
    global site_id,ground,wall,accent,trim,style,multiple
    multiple=len(floors)>1
    site_id=id;style=palette
    ground,wall,accent,trim=styles[style]
    plans[id]=[]
    anchors={'Burj':[1,10,53,78,108,124,163],'Empire':[1,49,86,102],'Taipei':[1,4,48,94,101],'Regent':[1,2,5,20],'Twist':[1,16,32],'Oasis':[1,4,8],'Medical':[1,2,3,6]}.get(id)
    if anchors:
        route=[(anchors[i]-1,j) for i,j in route]
        for i,spec in enumerate(floors[:-1]):
            floor(*spec)
            interval=anchors[i+1]-anchors[i]
            for j in range(1,interval):
                number=anchors[i]+j
                altitude=spec[1]+j*(floors[i+1][1]-spec[1])/interval
                if id=='Medical':pool=['ward','lab','reading','office']
                elif id in ('Regent','Twist','Oasis') or (id=='Burj' and number<85):pool=['suite','suite','garden','cafe','reading','bench']
                else:pool=['office','control','studio','reading','lab','lobby','cafe','archive']
                first=pool[0] if number%4 else pool[1]
                second=pool[(number//4+2)%len(pool)]
                third=pool[(number*3+1)%len(pool)]
                layout=f'{first}:{13+number%4} {second}:{12+number//4%6} {third}:{13+number//24}'
                width=26+number%3-number//45
                label={'suite':'Guest suites','office':'Office wing','ward':'Patient wing','control':'Operations','lab':'Diagnostics'}[first]
                floor(f'{label} {number}',altitude,width,3.65,'window',layout)
        floor(*floors[-1])
    else:
        for spec in floors:floor(*spec)
    for i,(level,bay) in enumerate(route):
        fl=plans[id][level]
        fl.setdefault('tour',{})[str(i)]=fl['points'][bay]
    for fl in plans[id]:del fl['points']
one=[(0,0),(0,1),(0,2)]
three=[(0,0),(1,0),(2,0)]
two=[(0,0),(0,1),(1,0)]
building('Eiffel','iron',[(0,0),(1,0),(3,0)],
 ('Esplanade',.42,150,12,'park','empty:74 empty:76'),
 ('First floor • brasserie',61,65,6,'deck','brace:22 cafe:19 brace:24'),
 ('Second floor • restaurant',119,38,6,'veranda','brace:10 feast:18 brace:10'),
 ('Summit • observation deck',280,19,4,'veranda','brace:10 bench:9'))
building('Khufu','desert',one,('Ascending passage',10,10,8.6,'vault','vault:16 vault:42 tomb:13'),('Queen’s chamber',19,9,6,'crypt','tower:12 crypt:9'),('Subterranean chamber',.5,12,5,'crypt','vault:18 stone:12'))
building('Colosseum','roman',two,('Arena',.6,76,16,'yard','columns:10 arena:49 columns:10'),('Upper arcade',24,17,10,'veranda','columns:26 bench:18 columns:26'),('Hypogeum',.4,23,5,'crypt','tower:18 motor:14 tower:16'))
building('Taj','jade',one,('Charbagh gardens',.6,66,18,'court','columns:28 pond:102 columns:29'),('Mausoleum',7,32,16,'rotunda','empty:32'),('Inner crypt',1,15,6,'crypt','tower:9 crypt:12'))
building('Westminster','civic',two,('Parliament',1,22,14,'hall','columns:45 debate:26 feast:21'),('Clock tower',62,12,8,'window','clock:12'),('Lords chamber',9,21,9,'hall','throne:12 debate:23 archive:16'))
building('Pisa','roman',[(0,0),(3,0),(7,0)],*[('Base arcade' if not i else 'Bell chamber' if i==7 else 'Circular arcade '+str(i),1.2+6.6*i,12 if i==7 else 15,5.8,'bell','bell:12' if i==7 else 'tower:15') for i in range(8)])
building('Arc','stone',three,('Ceremonial arch',.4,38,25,'yard','columns:18'),('Sculpture hall',36,32,6,'hall','sculpt:14 art:12'),('Paris terrace',49,39,5,'deck','bench:18'))
building('Parthenon','roman',one,('Temple precinct',2,31,11,'veranda','tower:6 columns:7 shrine:28 tower:28.5'))
building('Kukulkan','desert',[(0,0),(4,0),(9,0)],*[('Terrace '+str(i+1),.4+i*2.56,57-5*i,4,'deck','tower:'+str(57-5*i)) for i in range(9)],('Summit shrine',24,12,5,'crypt','altar:10'))
building('Stonecircle','garden',one,('Stone circle',.63,98,6,'park','empty:33 empty:26 empty:39'))
building('Burj','deco',[(0,0),(2,0),(5,0)],('Podium',1,40,9,'window','lobby:17 shops:17 cafe:14'),('Armani suites',35,31,4.8,'window','suite:15 bar:12 suite:15'),('Sky lobby',195,28,6,'window','lobby:14 garden:16'),('Residences',288,26,5,'window','suite:16 suite:16'),('Corporate suites',399,21,5,'window','office:14 feast:13'),('At the Top',455,21,5,'deck','bench:25'),('Cloud lounge',585,16,5,'window','bar:14 bench:10'))
building('Sydney','pearl',two,('Harbour podium',5,52,14,'veranda','columns:18 bench:31 cafe:15'),('Concert hall',16,34,18,'hall','music:38 stage:12'),('Drama theatre',8,24,9,'hall','lobby:12 cinema:21'))
building('Capitol','civic',three,('Public offices',1,27,7,'hall','lobby:15 office:17 archive:15'),('Rotunda',9,28,9,'rotunda','tower:28'),('Council chamber',17,23,7,'hall','debate:20 trial:14'))
building('Lyric','deco',two,('Auditorium',1,29,12,'hall','lobby:14 music:28 stage:11'),('Dress circle',9,24,7,'window','seats:14 bar:14'))
building('GrandTerminal','deco',one,('Station concourse',1,42,14,'window','clock:16 ticket:23 train:43'),('Station offices',8,23,5,'window','office:16 control:12'))
building('Quad','civic',[(0,0),(1,0),(2,0)],('Quadrangle',.45,70,9,'court','garden:41 columns:23'),('Academic wing',1,27,9,'hall','lecture:22 lab:17 office:14'),('College library',10,25,6,'window','stacks:21 reading:14 archive:14'))
building('Medical','pearl',[(0,0),(1,0),(3,0)],('Outpatients',1,32,5,'window','lobby:17 office:18 lab:15'),('Teaching ward',7,24,5,'window','ward:16 ward:16 lecture:16'),('Diagnostics',13,22,5,'window','lab:15 control:12 ward:16'),('Flight terrace',31,32,4,'deck','bench:15 empty:19'))
building('Stacks','civic',two,('Public library',1,24,6,'window','lobby:13 reading:18 stacks:16'),('Special collections',8,22,6,'hall','archive:16 stacks:17 reading:12'))
building('Orbit','night',two,('Research labs',1,24,6,'window','garden:14 control:17 lab:14'),('Observatory',14,21,8,'rotunda','scope:21'))
building('Bowl','jade',two,('Stadium',.45,72,8,'yard','tower:10 field:106 bench:11'),('Press box',22,32,5,'window','news:12 cafe:13'),('Team rooms',2,26,5,'hall','bench:12 ward:16 control:12'))
building('Regent','deco',[(0,0),(1,0),(3,0)],('Concierge',1,28,7,'hall','lobby:14 cafe:14 shops:14'),('Grand ballroom',9,31,8,'hall','columns:24 feast:18'),('Guest suites',20,24,5,'window','suite:16 suite:16 suite:16'),('Sky bar',84,25,5,'window','bar:14 bench:12'))
building('Beacon','glass',three,('Lift hall',1,19,6,'drum','lobby:19'),('Panorama',144,27,5,'bell','bench:27'),('Sky lounge',151,25,6,'bell','bar:25'))
building('GlassGarden','garden',one,('Botanical halls',.45,31,13,'window','garden:19 forest:25 pond:19'),('Canopy walk',9,15,5,'deck','forest:24 bench:14'))
building('Lagoon','night',one,('Oceanarium',1,25,7,'hall','pool:15 tank:26 reef:16'),('Marine lab',8,21,5,'window','lab:16 tank:13'))

building('Pantheon','roman',[(0,0),(1,0),(1,1)],('Portico',.5,32,14,'veranda','columns:17'),('Oculus',1,43.3,21.65,'rotunda','empty:25 altar:18.3'))
building('Petra','desert',one,('Rock chambers',1,21,10,'crypt','columns:9 tower:14 crypt:9'))
building('Sophia','jade',[(0,0),(1,0),(2,0)],('Vestibule',1,45,9,'hall','columns:14 altar:13'),('Great dome',1,51,20,'rotunda','columns:51'),('Mosaic gallery',16,18,8,'window','art:21 columns:32'))
building('Duomo','roman',two,('Cathedral',1,30,20,'hall','columns:25 choir:18 altar:10'),('Lantern',68,11,6,'bell','tower:11'))
building('Harvest','timber',[(0,0),(1,0),(1,1)],('Circular terrace',6,64,6,'bell','empty:64'),('Prayer hall',6,32,14,'rotunda','tower:18 shrine:14'))
building('Himeji','timber',[(0,0),(2,0),(5,0)],*[('Stone gate' if not i else 'Keep '+str(i),1 if not i else 5+6*i,32-3*i,5.5,'window' if i else 'crypt',layout) for i,layout in enumerate(['tower:18 bench:13','columns:21','tower:18','archive:17','shrine:14','bench:13'])])
building('Wall','stone',one,('Mountain rampart',11,12,7,'bridge','tower:16 bench:194 tower:16'),('Watch room',13,14,5,'window','bench:14'))
building('Taipei','jade',[(0,0),(3,0),(4,0)],('Atrium',1,35,10,'window','forest:19 lobby:15'),('Shopping arcade',14,32,6,'hall','shops:16 cafe:14'),('Executive offices',188,28,5,'window','office:17 control:12'),('Damper hall',373,25,10,'drum','damper:25'),('Observation deck',390,31,5,'deck','bench:29'))
building('Empire','deco',three,('Bronze lobby',1,30,10,'hall','lobby:17 columns:19'),('Office suites',183,26,5,'window','office:15 news:12 office:15'),('Observatory',320,31,5,'deck','bench:20'),('Top floor',380,13,5,'bell','tower:13'))
building('Louvre','pearl',three,('Pyramid',1,32,16,'deck','lobby:15 ticket:13'),('Sculpture court',2,42,14,'hall','sculpt:24 columns:21 sculpt:16'),('Painting salons',11,23,7,'hall','paintings:16 studio:15 paintings:20'))
building('Gate','roman',one,('Unity walk',.6,16,14,'veranda','bench:13 columns:49 tower:13'))
building('Pagoda','timber',[(0,0),(2,0),(4,0)],*[('Storey '+str(i+1),1+i*11,41-5*i,8,'bell' if i==4 else 'drum',k+':'+str(41-i*5)) for i,k in enumerate(['shrine','columns','tower','bell','bench'])])
building('Cosmos','night',three,('Solar system',1,32,7,'hall','solar:17 ticket:12'),('Star theatre',2,41,6,'rotunda','seats:41'),('Observing terrace',12,26,6,'deck','scope:26'))
building('Baths','jade',one,('Thermal circuit',1,27,8,'hall','bench:13 pool:19 pond:15'),('Steam rooms',2,19,6,'drum','pool:19'))
building('Market','garden',one,('Exchange',1,29,9,'window','market:19 market:21 cafe:16'),('Merchants’ offices',10,21,5,'hall','office:14 archive:14'))
building('RailHall','iron',two,('Locomotive works',1,34,12,'window','ticket:15 train:35 motor:16'),('Signal cabin',9,18,5,'window','control:14 bench:10'))
building('Forma','pearl',three,('Foyer',.45,30,9,'hall','lobby:14 sculpt:14'),('Artist studios',13,25,8,'window','art:18 studio:15 art:15'),('Roof garden',39,29,6,'deck','sculpt:15 garden:18'))
building('Works','iron',two,('Production line',1,29,10,'window','columns:16 motor:20 lab:16'),('Design loft',11,26,6,'window','studio:16 office:16'))
building('Twist','garden',three,('Courtyard',1,34,6,'window','garden:15 lobby:16'),('Residences',75,30,4.7,'window','suite:15 suite:15'),('Roof terrace',160,40,5,'deck','forest:23 bar:14'))
building('Sun','deco',three,('Palm court',1,32,8,'veranda','pond:22 columns:12'),('Throne room',2,41,15,'rotunda','throne:41'),('Banquet wing',13,28,8,'hall','feast:22 cafe:12'))
building('Justice','civic',two,('Courts',1,26,8,'hall','columns:14 trial:19 office:14'),('Chambers',9,21,6,'hall','stacks:16 reading:14 archive:14'))
building('Ice','glass',two,('Ice hall',1,38,15,'window','ticket:13 rink:60'),('Club lounge',9,23,6,'window','bar:14 bench:14'))
building('Flight','glass',two,('Airfield',1,54,18,'window','ticket:17 jet:39 motor:14'),('Control tower',17,26,6,'window','control:14 news:14'))
building('Oasis','garden',three,('Water garden',1,51,6,'veranda','pond:28 lobby:18'),('Garden suites',19,32,5,'window','suite:17 garden:12 suite:17'),('Rooftop',48,29,6,'deck','forest:16 cafe:13'))
exec((base/'campus_floors.py').read_text(encoding='utf8'))
building('Fossil','stone',three,('Dinosaur gallery',.5,44,9,'hall','bones0:18 bones1:18 bones2:18'),('From land to sea',11,44,9,'hall','bones3:18 bones4:18 bones5:18'),('Mammal gallery',21.5,44,9,'window','bones6:18 bones7:18 bones8:18'))
building('Pearl','night',three,('Arrival',.5,32,7,'hall','ticket:15 lobby:15'),('Infinity room',9,44,21,'hall','arena:23 arena:23'),('Production booth',32,24,6,'window','control:16 studio:16'))
building('Mile','night',one,('Light walk',.3,23,14,'veranda','ribbon:40 ribbon:40 ribbon:40'))
for k,p in [('Flush','timber'),('Cactus','jade'),('Dice','deco')]:
    building(k,p,one,('Casino floor',.4,30,7,'hall','reels:16 roulette:16 cafe:16'))
assert set(plans)==set(registry)
for levels in plans.values():assert sum(len(f.get('tour',{})) for f in levels)==3
(base/'plans.json').write_text(json.dumps(plans,ensure_ascii=False),encoding='utf8')
B.ops.wm.save_as_mainfile(filepath=str(base/'Interiors.blend'))
for ob in B.context.scene.objects:ob.location=(0,0,0)
B.ops.export_scene.gltf(filepath=str(base/'Interiors.glb'),export_format='GLB',export_yup=True)
