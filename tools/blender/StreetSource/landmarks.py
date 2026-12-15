"""Build the editable landmark showcase in Blender. Units are metres, front is -Y."""
import bpy as B, bmesh, math, pathlib, json
from math import sin,cos,pi,sqrt
from mathutils import Vector,Matrix
B.ops.wm.read_factory_settings(use_empty=True)
base=pathlib.Path(__file__).parent
TAU=2*pi
colors={"stone":"D9B47C","sand":"E7CC96","cream":"FFE8BE","marble":"FAF4E6","iron":"603F39","bronze":"AD6442","gold":"E9A340","slate":"334151","glass":"3C899F","ice":"99D3D9","teal":"207976","blue":"2E557A","red":"A73731","brick":"B96145","light":"FFCE69","ink":"1A303C","path":"C1B6A2","grass":"79A452","leaf":"39795A","pool":"54B9C8","grey":"777B85","pink":"E99788","purple":"6967A5","snow":"FFFFFF","wood":"834B36","field":"3B9258"}
colors['display']='FF00CC'
mats={}
for k,v in colors.items():
    m=B.data.materials.new(k)
    m.diffuse_color=tuple((n/255)**2.2 for n in bytes.fromhex(v))+(1,)
    m.roughness=.22 if k in ("glass","gold","ice") else .78
    m.metallic=.35 if k in ("iron","bronze","gold","glass") else 0
    mats[k]=m
verts=[]; faces=[]; ids=[]; manifest={}
def solid(points,polys,c):
    k=len(verts)
    verts.extend(points)
    faces.extend(tuple(i+k for i in poly) for poly in polys)
    ids.extend([c]*len(polys))
def loft(low,high,c):
    n=len(low)
    solid(low+high,[tuple(reversed(range(n))),tuple(range(n,n*2))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],c)
def box(x,y,z,w,d,h,c,r=0,top=1):
    def corners(level,s):
        return [(x+s*(i*w*cos(r)-j*d*sin(r))*.5,y+s*(i*w*sin(r)+j*d*cos(r))*.5,level) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    loft(corners(z,1),corners(z+h,max(.002,top)),c)
def roundel(x,y,z,r,h,c,n=16,t=1,aspect=1):
    def rim(level,s):return [(x+r*s*cos(a*TAU/n),y+r*s*sin(a*TAU/n)*aspect,level) for a in range(n)]
    loft(rim(z,1),rim(z+h,max(.002,t)),c)
def beam(a,b,width,c):
    a,b=Vector(a),Vector(b)
    r=(b-a).to_track_quat('Z','Y').to_matrix()
    ring=[r@Vector((i*width/2,j*width/2,0)) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    loft([tuple(a+p) for p in ring],[tuple(b+p) for p in ring],c)
def dome(x,y,z,r,h,c,n=20,onion=False):
    profile=[(0,.78),(.27,1),(.52,.91),(.72,.65),(.88,.24),(1,.014)] if onion else [(sin(i*pi/14),max(.004,cos(i*pi/14))) for i in range(8)]
    for (a,b),(d,e) in zip(profile,profile[1:]):roundel(x,y,z+h*a,r*b,h*(d-a),c,n,e/b)
def stairs(x,y,w,d,h,count=6):
    for i in range(count):box(x,y+d*(i+.5)/count,0,w,d/count,h*(i+1)/count,"path")
def portico(x,y,z,w,h,n,c="marble"):
    for i in range(n):
        u=x-w/2+i*w/(n-1)
        radius=min(w/(n-1)*.25,h*.082)
        roundel(u,y,z,radius,h,c,12,.82)
        for v in [0,h*.91]:box(u,y,z+v,radius*2.5,radius*2.5,h*.09,c)
    box(x,y,z+h,w+radius*4,3*radius,h*.15,c)
def pediment(x,y,z,w,d,h,c):
    loft([(x-w/2,y-d/2,z),(x+w/2,y-d/2,z),(x,y-d/2,z+h)],[(x-w/2,y+d/2,z),(x+w/2,y+d/2,z),(x,y+d/2,z+h)],c)
def facade(x,y,z,w,d,h,levels,c="cream",glass="glass",pitch=5):
    box(x,y,z,w,d,h,c)
    for j in range(levels):
        f=h/levels
        for side in [-1,1]:
            for length,along in [(w,True),(d,False)]:
                count=max(1,int(length/pitch))
                for i in range(count):
                    a=length*((i+.5)/count-.5)
                    tint="light" if glass=="glass" and (i+3*j)%13==7 else glass
                    box(x+(a if along else side*w/2),y+(side*d/2 if along else a),z+f*(j+.21),length/count*.61 if along else .19,.19 if along else length/count*.61,f*.61,tint)
    box(x,y,z+h,w+.7,d+.7,.65,"slate")
def tree(x,y,s=1):
    roundel(x,y,.1,.23*s,3*s,"wood",6)
    roundel(x,y,1.6*s,1.52*s,4.3*s,"leaf",7,.13)
def site(w,d,trees=True):
    box(0,0,0,w,d,.22,"path")
    for s in [-1,1]:
        box((w/2-1.2)*s,0,.22,2.35,d,.1,"grass")
        if trees:
            for i in range(max(2,int(d/10))):tree((w/2-1.3)*s,-d/2+5+10*i)
    for i in [-1,1]:box(i*w*.28,-d*.46,.23,w*.34,d*.04,.08,"grass")
def finish(key,title,event,tour,cost,pop):
    mesh=B.data.meshes.new(key)
    mesh.from_pydata(verts,[],faces)
    palette=list(dict.fromkeys(ids))
    for c in palette:mesh.materials.append(mats[c])
    mesh.polygons.foreach_set("material_index",[palette.index(c) for c in ids])
    bm=bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.to_mesh(mesh);bm.free()
    mesh.update()
    ob=B.data.objects.new(key,mesh)
    B.context.collection.objects.link(ob)
    ob.location=(len(manifest)%6*380,len(manifest)//6*650,0)
    ob["public_name"]=title
    ob["event"]=event
    manifest[key]=dict(title=title,event=event,tour=tour,cost=cost,pop=pop,group="Wonders" if len(manifest)%24<12 else "City landmarks")
    verts.clear();faces.clear();ids.clear()

# Eiffel Tower, splayed iron lattice piers with observation decks.
site(160,160)
levels=[(.25,55,14),(23,42,12),(57,27,10),(82,20,8),(115,13,7),(150,9,5),(205,6,4),(276,4,3)]
for i in [-1,1]:
    for j in [-1,1]:
        for (z,r,w),(zz,rr,ww) in zip(levels,levels[1:]):
            for side in [-1,1]:
                def pt(f,s):
                    a=r+(rr-r)*f
                    u=s*(w+(ww-w)*f)/2
                    return (i*(a+u),j*(a+side*(w+(ww-w)*f)/2),z+(zz-z)*f)
                for s in [-1,1]:beam(pt(0,s),pt(1,s),1.14,"iron")
                count=math.ceil((zz-z)/8)
                for k in range(count):
                    for sign in [-1,1]:beam(pt(k/count,sign),pt((k+1)/count,-sign),.58,"bronze")
                    beam(pt(k/count,1),pt(k/count,-1),.63,"iron")
        box(i*55,j*55,0,17,17,5,"stone",top=.82)
for z,w in [(55,70),(113,40),(274,21)]:
    box(0,0,z,w,w,4,"iron");box(0,0,z+4,w*.92,w*.92,2,"gold")
for side in [-1,1]:
    for j in range(18):
        def p(i):return (43*cos(i*pi/18),side*(42-11*sin(i*pi/18)),19+28*sin(i*pi/18))
        a,b=p(j),p(j+1)
        beam(a,b,2,"iron");beam((a[1],a[0],a[2]),(b[1],b[0],b[2]),2,"iron")
roundel(0,0,280,10,18,"bronze",12,.27)
roundel(0,0,298,2.8,32,"cream",8,.13)
finish("Eiffel","Eiffel Tower","Ironwork light show",["Riveted arches","First deck","Summit observatory"],125000,400)

# Great Pyramid, pale stepped limestone courses
site(264,264,False)
for i in range(114):
    w=230*(1-i/114)
    box(0,0,i*1.28+.22,w,w,1.28,("cream" if i>=108 else ["stone","sand","sand","stone","sand"][i%5]),top=max(.05,1-1.5/w))
box(0,-104,10,7,9,5,"ink")
pediment(0,-104,15,13,10,6,"cream")
finish("Khufu","Great Pyramid of Giza","Desert stargazing",["North entrance","Grand Gallery","King’s Chamber"],98000,350)

# Colosseum. Three arcades with real openings, uneven surviving rim and radial tiers.
site(212,180,False)
for i in range(80):
    a=i*TAU/80
    def point(t,z,r=1):return (94*r*cos(t),78*r*sin(t),z)
    b=a+TAU/80
    for level in range(4 if i<46 else 2):
        z=.2+level*12
        x,y,_=point(a,0)
        box(x,y,z,5,2.15,12,"sand",a)
        beam(point(a,z+11),point(b,z+11),2.3,"cream")
        for k in range(6):
            def arc(j):return point(a+(b-a)*(.5-.42*cos(j*pi/6)),7+z+3*sin(j*pi/6))
            beam(arc(k),arc(k+1),1.24,"stone")
    for j in range(11):
        r=.42+j*.046
        u,v,_=point((a+b)/2,0,r)
        box(u,v,.22,4.6,r*7.7,1.85*(j+1),"brick" if i%10==0 else "stone",a)
roundel(0,0,.22,39,.13,"sand",48,aspect=.71)
finish("Colosseum","Colosseum","Arena concert",["East arcade","Arena floor","Upper ring"],115000,350)

# Taj Mahal complex with raised river terrace, paired halls, garden and forecourt
site(306,576,False)
box(0,0,.22,300,570,.21,"grass")
box(0,218,.43,300,133,5,"brick")
box(0,217,5.43,98,98,5,"marble")
for x in [-48,48]:
    for y in [169,265]:
        roundel(x,y,10,3.8,39,"marble",16,.67)
        for z in [22,35,48]:roundel(x,y,z,4,1,"sand")
        dome(x,y,49,3.3,5,"marble")
box(0,217,10,56,56,25,"marble")
for k in range(4):
    a=k*pi/2
    x,y=28*sin(a),217-28*cos(a)
    box(x,y,10,21,6,30,"cream",a)
    box(31*sin(a),217-31*cos(a),10,14,1,19,"slate",a)
    for i in range(9):
        box((31.1)*sin(a),217-31.1*cos(a),29+i,14*sqrt(1-(i/9)**2),1,1.04,"slate",a)
roundel(0,217,35,17,8,"marble",28)
dome(0,217,43,18,27,"marble",32,True)
roundel(0,217,70,.9,7,"gold",8,.12)
for s in [-1,1]:
    for j in [-1,1]:
        roundel(s*20,217+20*j,35,5,7,"sand",12)
        dome(s*20,217+20*j,42,6,7,"marble",16,True)
    facade(s*117,217,5.4,38,80,16,2,"brick","ink",8)
    for j in [-1,0,1]:dome(117*s,217+j*23,22,11,14,"cream",16,True)
    box(s*149,0,.45,2,570,6,"brick")
    box(s*76,-156,.45,144,7,7,"brick")
    box(s*112,-220,.45,55,56,5,"sand")
    box(s*112,-220,5.45,41,44,.5,"grass")
    for j in range(32):tree(10*s,-143+j*9,1.2)
    for j in [-1,1]:
        for k in range(3):
            box(s*(36+42*k),j*75,.48,2,140,.19,"cream")
            box(76*s,j*(33+42*k),.47,138,2,.2,"cream")
box(0,0,.48,300,10,.18,"cream");box(0,0,.48,15,300,.23,"cream")
box(0,0,.73,7,300,.1,"pool");box(0,0,.85,24,24,.18,"pool")
facade(0,-156,.5,44,22,23,2,"brick","ink",7)
box(0,-260,.5,300,7,6,"brick")
facade(0,-260,.5,30,15,13,1,"brick","ink")
finish("Taj","Taj Mahal","Garden illumination",["Great gate","Reflection pool","Marble terrace"],160000,550)

# Palace of Westminster
site(292,128)
for y in [-36,32]:
    facade(0,y,.24,258,24,27,3,"stone","ink",4)
    pediment(0,y,28,257,23,7,"slate")
    for i in range(-16,17):
        box(i*7.8,y-12,.3,1.3,2,32,"sand")
        box(i*7.8,y-12,32,1.5,2,4,"stone",top=.02)
for x in [-114,-50,28,105]:facade(x,0,.24,20,54,24,3,"stone","ink",4)
for x,y,w,h in [(-118,-32,29,87),(119,-36,14,72),(0,7,21,61)]:
    facade(x,y,.3,w,w,h,9,"stone","ink",4)
    for i in [-1,1]:
        for j in [-1,1]:
            box(x+i*w*.46,y+j*w*.46,1,2,2,h+6,"sand")
            box(x+i*w*.46,y+j*w*.46,h+7,2,2,6,"gold",top=.02)
    box(x,y,h,w+.7,w+.7,2,"cream")
    box(x,y,h+2,w,w,14 if x<0 else 21,"slate",top=.04)
    if x==119:
        for k in range(4):
            a=k*pi/2
            def clock(u,v,d=.0):return (x+(7.4+d)*sin(a)+u*cos(a),y-(7.4+d)*cos(a)+u*sin(a),61+v)
            for i in range(28):
                t=i*TAU/28
                beam(clock(0,0),clock(3.7*cos(t),3.7*sin(t)),.94,"cream")
            beam(clock(0,0,.55),clock(2,1,.55),.31,"ink")
            beam(clock(0,0,.55),clock(-2.7,1.4,.55),.32,"ink")
finish("Westminster","Palace of Westminster","Public debate",["Westminster Hall","Commons chamber","Clock gallery"],142000,500)

# Leaning tower. Rotate the entire assembly around its foot.
site(46,46)
start=len(verts)
roundel(0,0,.25,7.75,48,"cream",40,.94)
for level in range(8):
    z=.35+level*6.76
    radius=7.7 if level<7 else 5.9
    roundel(0,0,z,radius+.4,.68,"stone",36)
    roundel(0,0,z+.69,radius+.44,.28,"marble",36)
    for j in range(30):
        a=j*TAU/30
        roundel(radius*cos(a),radius*sin(a),z+.7,.34,6.2,"marble",8)
        box((radius-.46)*cos(a),(radius-.46)*sin(a),z+1,.55,1.08,4.6,"iron",a)
roundel(0,0,54,6.35,.68,"marble",36)
for i in range(start,len(verts)):
    x,y,z=verts[i];verts[i]=(x+.068*z,y,z-.068*x+.45)
finish("Pisa","Leaning Tower of Pisa","Bell recital",["Base arcade","Spiral stair","Bell chamber"],45000,150)

# Arc de Triomphe with open arch, reliefs and attic entablature
site(76,65)
for s in [-1,1]:
    box(13.5*s,0,.2,16,22,39,"sand")
    for side in [-1,1]:
        box(13.5*s,11*side,3,10,.9,18,"stone")
        for i in range(5):roundel(s*13.5+i*1.6-3.2,11.5*side,5,1,6+i%3*2,"cream",6,.4)
for j in range(22):
    x=(j-10.5)*.5
    z=21+sqrt(30.25-x*x)
    box(x,0,z,.51,22,40-z,"sand")
    box(x,0,z,.52,22.5,1.4,"cream")
for z,w,h,c in [(39,44,3,"cream"),(42,43,6,"stone"),(48,45,2,"cream")]:box(0,0,z,w,24,h,c)
for j in range(15):box((j-7)*2.8,-12,43,2,.5,4,"sand")
finish("Arc","Arc de Triomphe","Ceremonial parade",["Relief court","Attic gallery","Roof terrace"],52000,200)

# Parthenon
site(56,92)
for i in range(3):box(0,0,.22+i*.48,35-i*1.4,74-i*1.4,.48,"cream")
for s in [-1,1]:
    portico(0,33.5*s,1.66,28,10.4,8,"sand")
    for j in range(1,16):
        y=33.5-j*67/16
        roundel(14*s,y,1.66,1,10.4,"sand",16,.78)
        box(14*s,y,11.35,2.2,2.2,.85,"cream")
    box(14*s,0,12,3.1,67,1.62,"sand")
    box(9*s,0,1.66,1.4,46,9.8,"stone")
    pediment(0,33*s,13.6,31,3,4.5,"cream")
    pediment(0,34.57*s,13.8,25,.3,3.1,"stone")
finish("Parthenon","Parthenon","Acropolis lecture",["East pediment","Outer colonnade","Sanctuary"],55000,200)

# Temple of Kukulcan
site(82,82)
for i in range(9):
    box(0,0,.25+i*2.6,55-4.25*i,55-4.25*i,2.6,"stone",top=.94)
for j in range(4):
    a=j*pi/2
    for i in range(46):
        r=29-i*.45
        box(r*sin(a),-r*cos(a),.22,7,.5,(i+1)*.509,"sand",a)
    for s in [-1,1]:
        beam((4*s*cos(a)+29*sin(a),4*s*sin(a)-29*cos(a),1),(4*s*cos(a)+8*sin(a),4*s*sin(a)-8*cos(a),24),1,"cream")
facade(0,0,23.6,13,11,5.9,1,"sand","ink",4)
finish("Kukulkan","Temple of Kukulcán","Equinox gathering",["North staircase","Nine terraces","Summit temple"],39000,150)

# Stonehenge and enclosing bank
site(122,122,False)
roundel(0,0,.2,60,.42,"grass",64)
for j in range(80):
    a=TAU*j/80
    if j not in [0,1,2]:box(52*cos(a),52*sin(a),.5,4,4.4,1.1,"leaf",a,.77)
for j in range(30):
    a=TAU*j/30
    if j in [2,6,7,8,14,17,22,28]:continue
    box(15*cos(a),15*sin(a),.6,1.3,2.2,4.1+.45*sin(j),"grey",a,.86)
    if j in [0,3,4,10,11,12,18,19,20,23,24,25]:
        b=a+pi/30
        box(15*cos(b),15*sin(b),4.65,1.63,3.4,1,"grey",b)
for j in range(5):
    a=pi*(.05+.9*j/4)
    for s in [-1,1]:box(8*cos(a)+1.4*s*sin(a),8*sin(a)-1.4*s*cos(a),.6,1.6,2.4,6,"grey",a,.86)
    box(8*cos(a),8*sin(a),6.5,2,5.5,1.2,"grey",a)
finish("Stonecircle","Stonehenge","Solstice walk",["Earth bank","Sarsen ring","Trilithon horseshoe"],22000,75)

# Burj Khalifa, staggered Y-shaped buttresses
site(190,190)
for i in range(3):
    a=i*TAU/3
    for j in range(6):
        x,y=(12+j*10)*cos(a),(12+j*10)*sin(a)
        h=578-77*j-22*i
        roundel(x,y,.24,13,h,"glass",12,.8)
        for z in range(6,h,8):roundel(x,y,z,13.15-z/h*2.6,.85,"ice",12)
        for s in [-1,1]:beam((x+s*12*sin(a),y-s*12*cos(a),0),(x+s*10*sin(a),y-s*10*cos(a),h),1.24,"marble")
for z,r,h in [(0,14,615),(615,10,69),(684,6,43),(727,2.8,101)]:
    roundel(0,0,z,r,h,"ice",16,.7)
    if z>600:roundel(0,0,z,r+1,2,"marble",16)
finish("Burj","Burj Khalifa","Skyline gala",["Y-shaped podium","Sky lobby","Cloud terrace"],245000,750)

# Sydney Opera House, stepped podium and ribbed shell segments
site(140,204,False)
for i in range(9):box(0,i*2,.2+i,122-i,182-4*i,1,"bronze" if i%2 else "stone")
for side in [-1,1]:
    for j in range(4):
        cy=-51+j*33
        cx=26*side
        h=[23,38,52,32][j]*(1 if side<0 else .82)
        def shell(u,v):
            return (cx+23*u*(1-.64*v),cy-16+46*v-6*u*u,9+h*(1-u*u)*sin(v*1.48)+5*v)
        for k in range(12):
            u=k/6-1
            for l in range(8):
                a,b=l/8,(l+1)/8
                pts=[shell(u,a),shell(u+1/6,a),shell(u+1/6,b),shell(u,b)]
                loft([(x,y,z-.65) for x,y,z in pts],pts,"marble" if k%3 else "cream")
                if k%2==0:beam(pts[0],pts[3],.8,"snow")
            x,y,z=shell(u,1)
            beam((x,y,9),(x,y,z),1.5,"blue")
finish("Sydney","Sydney Opera House","Harbour opera",["Monumental steps","Shell walk","Concert hall"],135000,450)


# Twelve original public buildings
site(108,76)
facade(0,4,.23,85,38,18,3,"cream","teal")
stairs(0,-30,34,12,2)
portico(0,-19,2,30,15,8)
pediment(0,-18,19.3,35,10,6,"sand")
roundel(0,4,19,14,7,"marble",24)
for j in range(16):
    a=j*TAU/16
    roundel(14*cos(a),4+14*sin(a),19,.77,8,"stone",8)
dome(0,4,27,15,13,"teal",24)
roundel(0,4,40,2,5,"gold",8,.1)
finish("Capitol","Grand City Hall","Citizen assembly",["Council steps","Rotunda","Council chamber"],48000,120)

site(114,88)
roundel(0,6,.24,43,21,"ink",36,aspect=.75)
for i in range(28):
    a=i*TAU/28
    x,y=43*cos(a),6+32*sin(a)
    box(x,y,.2,4.4,6,25+6*sin(3*a),"gold" if i%4 else "bronze",a,.82)
roundel(0,6,21,39,5,"brick",32,.92,.74)
facade(0,-27,.25,54,14,11,2,"bronze","ice")
box(0,-34,10,60,10,1.2,"cream")
finish("Lyric","Lyric Concert Hall","Symphony night",["Brass foyer","Orchestra pit","Upper circle"],61000,175)

site(142,214)
facade(0,-70,.3,120,29,18,2,"brick","ice",7)
for i in range(3):
    x=(i-1)*34
    for s in [-1,1]:box(x+14*s,22,.25,2.1,154,9,"slate")
    for j in range(14):
        a,b=j*pi/14,(j+1)*pi/14
        def roof(t,y):return (x+15*cos(t),y,9+13*sin(t))
        loft([roof(a,-56),roof(b,-56),roof(b,99),roof(a,99)],[(p,q,r+.46) for p,q,r in [roof(a,-56),roof(b,-56),roof(b,99),roof(a,99)]],"ice" if j%4 else "slate")
    for lane in [-5,5]:
        for rail in [-.77,.77]:box(x+lane+rail,21,.28,.14,160,.19,"iron")
facade(0,-74,0,18,25,33,3,"stone","ink")
box(0,-74,33,21,27,13,"teal",top=.09)
portico(0,-88,0,24,13,6)
finish("GrandTerminal","Central Terminal","Heritage train day",["Clock entrance","Ticket arcade","Glass train shed"],85000,225)

site(190,146)
for s in [-1,1]:
    for y in [-31,30]:
        facade(66*s,y,.25,33,50,15,3,"brick","blue",4)
        pediment(66*s,y,15.8,34,51,8,"slate")
facade(0,48,.25,104,27,19,3,"brick","blue",4)
box(0,48,19.8,108,30,6,"slate",top=.78)
portico(0,31,0,30,15,7)
pediment(0,31,17.4,34,6,6,"cream")
facade(0,48,20,17,16,16,2,"sand","blue")
box(0,48,36,20,19,16,"teal",top=.18)
box(0,-16,.25,92,91,.21,"grass")
for i in [-1,1]:
    box(0,-16,.5,123,3,.12,"sand",i*pi/4)
    for j in range(9):tree(39*i,-55+j*10)
roundel(0,-16,.63,9,1,"marble",24);roundel(0,-16,1.65,8,.06,"pool",24)
finish("Quad","Founders University","Graduation day",["College green","Great hall","Faculty library"],110000,325)

site(145,112)
facade(0,0,.24,123,70,11,2,"marble")
for s in [-1,1]:
    facade(32*s,5,12,33,51,36,8,"ice","blue",4)
    for i in [-1,1]:box(32*s+i*14,5,12,2.7,52,37,"marble")
facade(0,8,12,34,24,26,6,"teal","glass")
box(0,-38,6,59,13,1,"teal")
for s in [-1,1]:box(24*s,-42,.25,1,1,6,"teal")
roundel(32,5,49,15,1,"slate",32)
for s in [-1,1]:box(32+s*4,5,50,1.4,13,.13,"gold")
box(32,5,50,8,1.5,.14,"gold")
for s in [-1,1]:box(0,-35.3,5,11,.36,1.4,"teal" if s==1 else "blue",0)
finish("Medical","Harbour Medical Centre","Community health fair",["Admissions","Teaching ward","Helipad gallery"],93000,240)

site(94,76)
for i in range(4):
    facade((i%2-.5)*9,0,i*6+.22,62,46,5.55,1,"cream" if i%2 else "bronze","blue",3)
    box((i%2-.5)*9,0,i*6+5.7,68,49,.57,"wood")
for i in range(16):box((i-7.5)*3,-25,6,.5,1.5,17,"stone",.4)
box(0,-30,.23,22,10,5,"glass")
box(0,0,24.35,20,26,2.5,"ice",top=.85)
finish("Stacks","Civic Library","Book festival",["Book return","Reading gallery","Rare books room"],31000,75)

site(126,116)
for s in [-1,1]:
    facade(31*s,12,.25,40,65,15,3,"grey","ice",5)
    roundel(31*s,24,16,17,5,"marble",24)
    dome(31*s,24,21,17,16,"marble",24)
    for i in range(9):
        a=i*pi/18;b=(i+1)*pi/18
        beam((31*s,24-16.8*cos(a),21+16.2*sin(a)),(31*s,24-16.8*cos(b),21+16.2*sin(b)),2.3,"ink")
facade(0,-25,.25,72,24,10,2,"blue","ice")
for s in [-1,1]:
    roundel(44*s,-32,.25,6,2,"slate")
    roundel(44*s,-32,2,2,9,"cream")
    roundel(44*s,-32,11,3,5,"ice",20,3.2)
    roundel(44*s,-32,16,9.5,.5,"marble",20)
    roundel(44*s,-32,16,.3,5,"ink",6)
finish("Orbit","Orbital Research Institute","Telescope night",["Signal garden","Control room","Telescope dome"],76000,275)

site(216,184,False)
box(0,0,.23,107,70,.17,"field")
for i in range(6):box(i*18-45,0,.42,9,69,.04,"grass")
for x in [-52,0,52]:box(x,0,.47,.25,68,.1,"marble")
for y in [-34,34]:box(0,y,.47,104,.25,.1,"marble")
for i in range(60):
    a=i*TAU/60
    for j in range(9):
        r=.65+j*.037
        box(100*r*cos(a),81*r*sin(a),.25,5.7,11*r,2.75*j+2,"blue" if (i//5+j//3)%2 else "ice",a)
    x,y=99*cos(a),80*sin(a)
    box(x,y,0,4.5,10,27,"cream" if i%3 else "glass",a)
    beam((x,y,22),(x*1.04,y*1.04,35),1.25,"gold")
    beam((x*1.04,y*1.04,35),(x*.77,y*.77,29),.52,"slate")
    box(x*.88,y*.88,28,25,11,1.4,"marble",a)
finish("Bowl","Metropolitan Stadium","Championship final",["Players’ gate","Pitch gallery","Press box"],135000,500)

site(104,92)
facade(0,0,.2,82,49,13,2,"stone","teal",5)
for i in range(4):
    w=67-i*11
    facade(0,7,13.9+i*18,w,31,17.4,4,"cream","teal",3.6)
    box(0,7,31.5+i*18,w+2,33,1,"gold")
for s in [-1,1]:
    for i in range(4):box((8+3*i)*s,-9,13.9,1,2,73-9*i,"bronze")
box(0,-28,6,32,14,1.3,"gold")
for s in [-1,1]:roundel(14*s,-33,.25,.6,6,"iron")
box(0,-13,86,23,1,5,"teal")
finish("Regent","Regent Grand Hotel","Rooftop gala",["Porte cochère","Ballroom","Sky bar"],79000,250)

site(90,90)
roundel(0,0,.22,33,8,"cream",32,.88)
roundel(0,0,8,9,171,"marble",18,.48)
for i in range(4):
    a=TAU*i/4
    beam((24*cos(a),24*sin(a),4),(3*cos(a),3*sin(a),127),3.9,"stone")
for z,r,h,t,c in [(127,7,12,3.4,"slate"),(139,24,5,1,"gold"),(144,24,8,1,"glass"),(152,26,8,.29,"marble"),(171,9,6,1,"teal"),(177,3,43,.22,"red")]:
    roundel(0,0,z,r,h,c,32,t)
finish("Beacon","Beacon Observation Tower","Sunset viewing",["Lift lobby","Panorama deck","Sky lounge"],67000,200)

site(130,100)
box(0,0,.24,122,91,.2,"grass")
for x,y,r,h in [(-35,8,22,20),(35,8,22,20),(0,0,28,36)]:
    roundel(x,y,.4,r,5,"teal",24)
    dome(x,y,5,r,h,"ice",24)
    for i in range(12):
        a=i*TAU/12
        def rib(t):return (x+(r+.2)*cos(t)*sin(a),y+(r+.2)*cos(t)*cos(a),5+h*sin(t))
        for j in range(7):beam(rib(j*pi/14),rib((j+1)*pi/14),.53,"marble")
    roundel(x,y,5+h,3,2,"teal")
facade(0,-30,.5,22,14,8,1,"cream","glass")
for s in [-1,1]:
    for i in range(6):tree(s*(16+i*7),-30,1.4)
finish("GlassGarden","Royal Conservatory","Orchid exhibition",["Palm house","Cloud forest","Orchid pavilion"],42000,100)

site(142,89)
for i in range(3):
    x=(i-1)*37
    roundel(x,4,.25,24,17+i*4,"blue",24,1,1.16)
    roundel(x,4,3,24.5,9,"pool",24,1,1.16)
    roundel(x,4,17+i*4,24.6,2,"marble",24,1,1.16)
for i in range(42):
    x=i*2.9-59
    z=15+4*sin(i*.24)
    box(x,-23,.25,.68,3,z,"teal")
    box(x,-25,z,3,11,1.1,"ice")
facade(0,-29,.25,30,17,9,2,"glass","blue")
finish("Lagoon","Blue Lagoon Aquarium","Reef discovery",["Tidal pools","Ocean tunnel","Coral nursery"],53000,150)

exec((base/"atlas.py").read_text(encoding="utf8"))
exec((base/"industry.py").read_text(encoding="utf8"))
# Natural history museum. Glazed barrel vault with limestone wings and a ribbed central lantern.
site(72,90,False)
facade(0,0,.24,54,70,32,3,'sand','blue',5.3)
for s in [-1,1]:
    facade(s*21,-35,.23,12,9,35,4,'brick','glass')
    dome(s*21,-35,35,6,4,'teal')
    for i in range(14):
        y=i*5-32.5
        box(s*27.1,y,.25,1.24,1.31,33,'cream')
        box(s*27.1,y,33.25,1.54,1.57,1,'bronze')
for j in range(19):
    a=j*pi/19;b=(j+1)*pi/19
    def roof(t,y):return (14*cos(t),y,32.54+7*sin(t))
    q=[roof(a,-35),roof(a,35),roof(b,35),roof(b,-35)]
    loft(q,[(x,y,z+.13) for x,y,z in q],'glass')
    for y in range(-35,36,5):beam(roof(a,y),roof(b,y),.39,'bronze')
portico(0,-38,.3,26,13,8,'marble')
pediment(0,-38,14.7,29,5,5,'cream')
for j in range(11):
    beam((-8+j*1.6,-40.61,15.35),(-7.65+j*1.6,-40.61,16.9-.2*abs(5-j)),.19,'bronze')
box(0,-35.28,.34,5,.65,7,'ink')
stairs(0,-42.5,28,4,1.23)
finish('Fossil','Deep Time Museum','Night at the dig',['Giants of the Mesozoic','Ancient oceans','Lost mammals'],69000,175)
manifest['Fossil']['group']='City landmarks'
exec((base/'strip.py').read_text(encoding='utf8'))
assert len(manifest)==78
(base/"landmarks.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding="utf8")
B.ops.wm.save_as_mainfile(filepath=str(base/"Landmarks.blend"))
for ob in B.context.scene.objects:ob.location=(0,0,0)
B.ops.export_scene.gltf(filepath=str(base/"Landmarks.glb"),export_format="GLB",export_yup=True)

