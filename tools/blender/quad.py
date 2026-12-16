"""Bellweather campus, Harbor Park and Nine Bells golf links. Metres, north = Blender Y."""
from pathlib import Path
import json
collection_name='locations'
exec(Path(__file__).with_name("model_tools.py").read_text())
def mat(n,c):return material(n,c)
chalk=mat('Chalk','f6f4dd')
brick=mat('Brick','983f34')
cream=mat('Sandstone','dfc7a3')
lead=mat('Slate','344254')
stone=mat('Ashlar','aa9686')
turf=mat('Rough','60864a')
green=mat('Green','a3cd65')
fair=mat('Bentgrass','81b449')
stripe=mat('Stripe','89bb51')
sand=mat('Bunker','ebd69d')
sea=mat('Sound','267e91')
wood=mat('Oak','9f633f')
yellow=mat('Gold','efb94a')
court=mat('Asphalt','264c64')
orange=mat('Leather','df651e')
pine=mat('Cypress','23624b')
lime=mat('Canopy','549044')
parts=[]
def save(k):parts.append(finish(k))
def circle(x,y,z,r,m,n=32):
    panel([(x+r*cos(i*tau/n),y+r*sin(i*tau/n),z) for i in range(n)],m)
def ring(x,y,z,r,w,m,a=0,b=tau,n=48):
    for i in range(n):
        j=a+(b-a)*i/n;k=j+(b-a)/n
        panel([(x+t*cos(q),y+t*sin(q),z) for t,q in [(r,j),(r+w,j),(r+w,k),(r,k)]],m)
def orb(x,y,z,r,m):
    loft([[(x+r*cos(a)*cos(t),y+r*cos(a)*sin(t),z+r*sin(a)) for t in [tau*i/16 for i in range(16)]] for a in [-1.56,-1.1,-.65,-.32,0,.32,.65,1.1,1.56]],m)
def tree(x,y,h=7):
    rod((x,y,0),(x,y,h*.82),h*.037,wood)
    for dx,dy,dz,r,m in [(0,0,.78,.32,pine),(.21,.05,.76,.23,lime),(-.16,-.11,.73,.23,pine)]:
        orb(x+dx*h,y+dy*h,dz*h,h*r,m)
tree(0,0,9)
save("Elm")
# Freestanding newsstand, inset brass rails and fabric-bound Sunday anthologies.
box(0,0,1.16,2.94,.24,2.32,lead)
box(0,0,.1,3.1,.74,.2,wood)
box(0,-.15,2.17,2.98,.1,.29,brick)
for side in (-1,1):
    box(side*1.48,0,1.17,.1,.62,2.34,wood)
for row in range(3):
    h=.34+.56*row
    box(0,-.12,h,2.92,.48,.05,wood)
    rod((-1.46,-.36,h+.08),(1.46,-.36,h+.08),.015,yellow)
    for j in range(7):
        x=(j-3)*.399
        box(x,-.2,h+.26,.35,.12,.49,chalk)
        box(x-.164,-.268,h+.26,.025,.03,.5,[brick,lead,wood][row])
save("Newsstand")
for name,depth in [('Annual',.076),('Issue',.013)]:
    box(0,0,0,.346,depth,.487,chalk)
    box(-.169,0,0,.016,depth+.01,.5,lead)
    for side in (-1,1):box(0,side*(depth/2+.002),0,.355,.004,.5,brick)
    save(name)
orb(0,0,0,.12,orange)
for k in range(3):
    for i in range(32):
        def seam(j):
            a=tau*j/32
            return [(.12*sin(a),.12*cos(a),0),(.12*cos(a),0,.12*sin(a)),(0,.12*cos(a),.12*sin(a))][k]
        rod(seam(i),seam(i+1),.003,seal)
save("Basketball")
box(0,0,-.16,86,72,.22,turf)
box(0,0,-.035,34,21,.07,court)
for side in [-1,1]:
    box(0,7.5*side,.009,28,.075,.012,chalk)
    box(14*side,0,.009,.075,15,.012,chalk)
    box(11.1*side,0,.011,5.8,4.8,.012,paint)
    for s in [-1,1]:
        box(11.1*side,2.4*s,.024,5.8,.06,.015,chalk)
        box(11.65*side,6.6*s,.024,4.7,.06,.015,chalk)
    box(8.2*side,0,.024,.064,4.8,.015,chalk)
    ring(8.2*side,0,.03,1.76,.065,chalk)
    ring(12.42*side,0,.03,7.13,.075,chalk,1.962+(pi if side<0 else 0),tau/2+1.18+(pi if side<0 else 0))
    box(15.3*side,0,1.61,.26,.35,3.22,seal)
    rod((15.3*side,0,2),(12.98*side,0,3.33),.095,rim)
    box(12.98*side,0,3.455,.078,1.85,1.12,chalk)
    for z in [3.07,3.52]:box(12.93*side,0,z,.04,.62,.05,red)
    for s in [-1,1]:box(12.93*side,.29*s,3.3,.04,.048,.45,red)
    box(12.78*side,0,3.05,.31,.1,.06,orange)
    for i in range(20):
        def pt(a,r,z):return (12.42*side+r*cos(a),r*sin(a),z)
        a=i*tau/20
        rod(pt(a,.226,3.05),pt(a+tau/20,.226,3.05),.015,orange)
        for d in [-1,1]:rod(pt(a,.222,3.04),pt(a+d*.75,.136,2.68),.006,chalk)
    for x in [-10,-5,0,5,10]:
        box(x,side*10,.46,4,.13,.62,wood)
        for t in [-1,1]:box(x+t*1.7,side*10,.22,.12,.44,.44,seal)
    for i in range(-4,5):
        tree(4*i,side*(14+i%2),6+i%3)
        box(4*i,side*11.5,1.7,.09,.09,3.4,lead)
    for z in [.22,3.3]:box(0,side*11.5,z,32,.05,.056,lead)
for x in [-16,16]:
    for y in [-9,9]:
        box(x,y,4,.18,.18,8,lead)
        box(x,y,8,1.66,.6,.49,chrome)
box(0,0,.024,.08,15,.014,chalk)
ring(0,0,.025,1.8,.075,chalk)
for j in range(-6,7):
    for side in [-1,1]:
        h=7+(j*j+3*j)%13
        x=6*j;y=side*30
        box(x,y,h/2,5.89,8,h,brick if j%2 else stone)
        for k in range(1,h//3+1):
            for dx in [-1.7,0,1.7]:box(x+dx,y-side*4,3*k-1,.94,.12,1.52,glass)
        box(x,y,h,6,8.2,.35,lead)
for side in [-1,1]:
    for j in range(-5,6):tree(side*24,j*4,8+j%4)
save("Park")
# Tee, dogleg, pin, hazards. Each hole has separate physical and visual fairway limits.
holes=[
('Outbox',4,350,25,13),('Crosswind',5,486,-42,-80),('The Bell',4,314,55,-9),
('Driftwood',4,298,-12,44),('Needle',3,154,-19,-29),('High Tide',5,481,28,72),
('Postage Stamp',3,101,9,29),('Window',4,388,-30,42),('Brig',4,419,40,6),
('Pines',4,392,-48,-12),('Oxbow',4,349,17,-48),('Shelf',3,182,40,43),
('Alder',4,375,-5,-51),('Long Division',5,524,35,-28),('The Fold',4,327,-58,-44),
('Shipwright',4,365,4,58),('Last Light',3,197,-35,-27),('Home Sound',5,504,49,96)]
guide=[]
for i,(title,par,L,b,c) in enumerate(holes):
    path=[[0,0,13],[b*.45,L*.24,19+i%5],[b,L*.51,25-i%7],[(b+c)*.53,L*.8,17+i%4],[c,L,13]]
    traps=[[c-13,L-6,6],[c+14,L+3,5],[b+(-15 if i%2 else 15),.51*L,7+i%3]]
    shore=1 if i in [3,4,5,6,7,8,9,16,17] else 0
    pond=[b-7,L*.62,17] if i in [1,7,11,14] else []
    guide.append(dict(title=title,par=par,path=path,traps=traps,shore=shore,pond=pond))
    box(0,L/2,-1,1100,L+600,2,turf)
    for s in ([-1] if shore else [-1,1]):
        for j in range(12):
            x=s*(116+21*(j%4));y=j*(L+320)/10-86
            loft([[(x+r*cos(a*pi/9),y+r*sin(a*pi/9),z) for a in range(18)] for r,z in [(84,-.5),(54,12+j%4),(22,22+3*(j%5)),(1,28+3*(j%5))]],pine if j%3 else turf)
    if shore:
        box(0,L/2,-.5,1100,L+600,1.03,sea)
    for j in range(4):
        x,y,r=path[j];xx,yy,rr=path[j+1]
        if shore:
            panel([(-280,y,.04),(x+r+8,y,.04),(xx+rr+8,yy,.04),(-280,yy,.04)],turf)
        for k in range(16):
            def edge(a,s):return (x+(xx-x)*a+s*(r+(rr-r)*a),y+(yy-y)*a,.067)
            panel([edge(k/16,-1),edge(k/16,1),edge((k+1)/16,1),edge((k+1)/16,-1)],fair if k%2 else stripe)
    if shore:
        box(-115,-78,.018,279,156,.055,turf)
        circle(c,L,.062,21,turf)
    for j in range(32):
        y=L*j/32
        x=path[j//8][0]+(j%8)*.125*(path[j//8+1][0]-path[j//8][0])
        tree(x-36-7*(j%3),y,6+j%5)
        if not shore:tree(x+39+6*(j%2),y,6+j%4)
        else:
            r=path[j//8][2]+(j%8)*.125*(path[j//8+1][2]-path[j//8][2])
            loft([[(x+r+8+rx*cos(k*pi/4),y+L*.023*sin(k*pi/4),z) for k in range(8)] for rx,z in [(6,-.2),(4,1.3+j%3*.5),(.92,2.+j%4*.59)]],stone)
    for x,y,r in traps:circle(x,y,.08,r,sand)
    if pond:circle(*pond[:2],.081,pond[2],sea)
    circle(c,L,.084,11,green)
    circle(c,L,.092,.16,seal)

    for x in [-1,1]:box(x,0,.16,.3,.28,.16,white)
    save('Links%02d'%i)
    # A street-side first hole without the distant painted hills or sky floor.
    if i==0:
        import bmesh
        front=parts[-1].copy()
        front.data=front.data.copy()
        bpy.context.collection.objects.link(front)
        front.name='FirstTee'
        bm=bmesh.new()
        bm.from_mesh(front.data)
        bmesh.ops.delete(bm,geom=[v for v in bm.verts if abs(v.co.x)>90 or v.co.y< -10 or v.co.y>380 or v.co.z<-.2],context='VERTS')
        bm.to_mesh(front.data)
        bm.free()
        parts.append(front)
        box(0,166,-.15,178,390,.32,turf)
        box(-19,-8,2.1,17,12,4.2,brick)
        box(-19,-8,4.3,20,14,.5,cream)
        box(-19,-8,4.7,19,13,.4,lead)
        for dx in range(-6,7,3):
            box(-19+dx,-14.04,2.1,2.35,.12,3.14,glass)
            box(-19+dx,-15,2.24,.2,.2,4.48,cream)
        box(-19,-15,4.28,18,3,.34,cream)
        for x in [-8,8]:
            for y in [-22,-16,-10]:tree(x,y,6)
        box(0,-17,.042,7,29,.062,sand)
        save('Clubhouse')
(folder/'Links.json').write_text(json.dumps(guide,indent=1))
orb(0,0,0,.054,chalk)
save("GolfBall")
rod((0,0,0),(0,0,2.46),.032,white)
panel([(0,0,2.44),(.89,0,2.22),(0,0,1.92)],red)
save("Flagstick")
for k in range(6):
    rod((0,0,0),(0,0,-1.06),.014,chrome)
    rod((0,0,.11),(0,0,-.17),.022,seal)
    for z in (.09,.04,-.14):rod((0,0,z),(0,0,z+.009),.023,yellow)
    if k<2:
        orb(.035,0,-1.066,.082 if k==0 else .066,lead)
        box(.035,-.063,-1.066,.14,.019,.085,chrome)
    elif k==5:
        box(.035,0,-1.068,.16,.058,.058,seal)
        box(.035,0,-1.036,.009,.056,.007,white)
    else:
        box(.035,0,-1.055,.14,.038,.09,chrome)
        for z in range(4):box(.035,-.02,-1.08+z*.014,.116,.004,.005,lead)
    save("Club"+str(k))
# Fair booths and outdoor seating.
for k,tint in enumerate([paint,brick,lead]):
    for side in [-1,1]:
        for y in [-.68,.68]:rod((side*1.78,y,0),(side*1.78,y,2.68),.044,chrome)
    for j in range(12):
        x=-2+j/3
        shade=tint if j%2 else cream
        for side in (-1,1):
            panel([(x,0,3.32),(x+1/3,0,3.32),(x+1/3,side*1.08,2.74),(x,side*1.08,2.74)],shade)
        box(x+1/6,-1.08,2.61,.334,.08,.28,shade)
    box(0,-.55,.5,3.57,.55,1,tint)
    box(0,-.55,1.02,3.72,.73,.07,wood)
    box(0,-.865,.54,3.21,.047,.66,lead)
    for j in range(6):
        for h in range(1+(j%3)):
            box(-1.36+j*.54,-.56,1.09+h*.07,.39,.32,.063,[brick,lead,yellow][(h+j)%3])
    save('Fair'+str(k))
for x in [-1.2,1.2]:
    for y in [-.22,.22]:box(x,y,.22,.13,.14,.44,lead)
    box(x,.23,.63,.1,.1,.83,lead)
for z in [.71,.95]:box(0,.24,z,3.1,.1,.17,wood)
for y in [-.23,0,.23]:box(0,y,.46,3.1,.2,.09,wood)
save("QuadBench")
# Hand props for practical work, tutorial notes and the registrar.
rod((0,0,0),(0,0,.11),.053,paint)
rod((0,0,.11),(0,0,.19),.025,glass)
rod((0,0,.19),(0,0,.2),.029,amber)
for h in [.025,.055,.085]:box(0,-.052,h,.029,.005,.004,white)
save("SampleVial")
box(0,0,0,.21,.021,.28,wood)
box(0,-.014,0,.19,.008,.26,white)
box(0,-.023,.123,.077,.013,.033,chrome)
for row in range(6):box(0,-.021,.08-.03*row,.13,.006,.005,lead)
save("CourseNotes")
# Academic architecture. The door faces south.
for typ,h in enumerate([12,17,21,16,30,13,18]):
    m=[brick,stone,stone,cream,lead,stone,wood][typ]
    box(0,0,h/2,32,20,h,m)
    if typ in [0,5,6]:
        loft([[(-17,-11,h),(17,-11,h),(17,11,h),(-17,11,h)],[(-15,-.3,h+6),(15,-.3,h+6),(15,.3,h+6),(-15,.3,h+6)]],lead)
        for x in [-12,12]:box(x,0,h+3,1,1,7,brick)
    for s in [-1,1]:
        for z in [1,h-.25,h+.14]:box(0,10.1*s,z,32.65,.52,.37,cream)
        for j in range(11):
            x=(j-5)*2.82
            if typ in [1,2,5]:
                box(x+1.39,10.25*s,h/2,.44,1.02,h+1,cream)
                box(x+1.39,10.2*s,h+1.35,.35,.55,1.87,stone)
            for floor in range(h//4):
                z=floor*4+2.6
                if j==5 and floor==0:continue
                if typ==3:
                    box(x,10.16*s,z,2.53,.44,3.68,white)
                else:
                    box(x,10.1*s,z,1.55,.21,2.56,glass)
                    box(x,10.22*s,z,.09,.09,2.59,cream)
                    box(x,10.22*s,z,1.63,.095,.095,cream)
                    box(x,10.23*s,z-1.33,1.96,.42,.2,cream)
                    if typ in [1,2,5]:
                        for side in [-1,1]:rod((x+side*.82,10.2*s,z+1.14),(x,10.2*s,z+1.78),.119,cream)
        for z in range(3,h,4):
            for y in range(-8,9,4):box(16*s,y,z,.27,1.82,2.48,glass)
    if typ==2:
        box(0,0,32,9,9,64,stone)
        for side in [-1,1]:
            for t in [-1,1]:
                box(4.26*side,4.26*t,33,1.18,1.18,66,cream)
                for k in range(-2,3):box(k*1.5,4.55*side,56,.81,.19,9,seal)
            for z in [28,47,62,64]:box(0,4.48*side,z,9.6,.65,.59,cream)
    if typ==5:
        box(0,-5,18,5,6,17,stone)
        loft([[(cos(t*pi/4)*r,-5+sin(t*pi/4)*r,z) for t in range(8)] for r,z in [(3,26),(.08,40)]],lead)
    box(0,-10.43,2,3.55,.52,4.15,cream)
    box(0,-10.76,1.88,2.72,.24,3.74,wood)
    for x in [-.31,.31]:box(x,-10.96,1.65,.105,.19,.64,yellow)
    save("Hall"+str(typ))
box(0,0,-.15,452,486,.3,turf)
for x in [-145,-95,-46,0,46,95,145]:box(x,0,.007,5,452,.014,cream)
for y in range(-210,211,42):box(0,y,.017,300,6,.018,cream)
for i in range(-9,10):
    for k in [-1,1]:box(k*166,23*i,3,2,1,6,brick)
for x in [-160,160]:box(x,0,1,1.6,450,2,stone)
for i in [-1,1]:
    box(i*8,-203,4,6,5,8,stone)
    box(i*8,-203,8,6.4,5.4,.65,cream)
box(0,-203,7.75,16,4,1.7,stone)
for s in [-1,1]:
    for dx in [5,11]:
        box(s*dx,-203,4,.63,6,8.7,cream)
        box(s*dx,-203,8.7,.88,6.14,.4,lead)
    for k in range(5):
        box(s*8,-205.55,k*1.49+.71,5.76,.19,.105,cream)
    for dx in [6.42,8,9.58]:
        box(s*dx,-205.59,4.22,1.06,.25,3.69,glass)
        box(s*dx,-205.77,4.22,.09,.09,3.86,cream)
        rod((s*dx-.58,-205.72,6.1),(s*dx,-205.72,6.89),.106,cream)
        rod((s*dx+.58,-205.72,6.1),(s*dx,-205.72,6.89),.106,cream)
    for j in range(12,150,3):
        box(s*j,-203,1.06,3,.62,2.12,brick)
        box(s*j,-203,2.11,3,.77,.2,cream)
    rod((s*5,-205,4.77),(0,-205,7.4),.37,cream)
for j in range(-5,6):box(j*1.85,-203,8.88,.84,.81,1.24,cream)
save("Green")
exec(Path(__file__).with_name("academic.py").read_text(encoding="utf-8-sig"))
for role in ['Seminar','Laboratory','Dorm','Library','Chapel','Commons','Studio']:
    box(0,0,-.1,18,16,.19,walnut)
    for strip in range(53):
        box(0,-7.84+strip*.301,-.013,18,.297,.027,wood if strip%5 else walnut,.004)
    for i in [-6,-3,0,3,6]:
        box(0,i,4.85,18,.21,.24,walnut)
        for x in [-4,4]:
            rod((x,i,4.8),(x,i,4.27),.035,brass)
            rod((x,i,4.29),(x,i,4.37),.46,brass,16)
            rod((x,i,4.18),(x,i,4.29),.375,chalk,16)
    for s in [-1,1]:
        box(9*s,0,2.5,.18,16,5,cream)
        box(0,8*s,2.5,18,.18,5,stone)
        for y in [-5,-2,1,4]:
            box(s*8.84,y,2.7,.12,2.26,3.62,glass)
            box(s*8.74,y,2.7,.13,.12,3.63,cream)
    box(0,0,5.06,18,16,.16,lead)
    box(0,-7.8,1.85,2.52,.38,3.71,wood)
    for s in [-1,1]:
        for j in range(4):
            x=s*4.5;y=-4.5+j*3.
            if role=='Library':
                box(x,y,1.6,4.82,.46,3.2,wood)
                for b in range(5):
                    box(x,y-.08,.045+.58*b,4.8,.68,.055,wood)
                    for a in range(14):
                        if b==2 and 2<=a<=11:continue
                        h=[.46,.49,.425,.50,.47][(a+3*b+j)%5]
                        xx=x-2.14+.32*a
                        z=.075+.58*b
                        box(xx,y-.16,z+h/2,.295,.46,h,[brick,lead,paint,wood,lead,brick,paint][(a*3+b+j)%7])
                        for band in [.05,h-.08]:
                            box(xx,y-.395,z+band,.26,.014,.012,yellow)
            elif role=='Dorm':
                box(x,y,.38,4,1.63,.76,wood)
                box(x,y,.82,3.93,1.65,.19,chalk)
                box(x-1.4*s,y,.98,1,1.59,.25,lead)
                box(x+1.4*s,y,.98,.75,1.32,.22,cream)
                box(x+s*2.94,y,1.32,1.36,1.12,2.64,wood)
            else:
                for dx in [-1.95,1.95]:box(x+dx,y,.47,.14,.75,.94,lead)
                box(x,y,.99,4.61,1.14,.15,wood if role!='Laboratory' else chalk)
                for dx in [-1,1]:
                    # Bentwood chairs with an upholstered pad and slatted back.
                    cx=x+dx
                    box(cx,y-.95,.46,.76,.69,.085,walnut)
                    box(cx,y-.94,.534,.71,.62,.1,brick,.039)
                    for side in [-1,1]:
                        for end in [-1,1]:
                            rod((cx+side*.332,y-.95+.29*end,.02),(cx+side*.28,y-.95+.24*end,.45),.043,walnut)
                        rod((cx+side*.31,y-1.24,.42),(cx+side*.31,y-1.35,1.23),.042,wood)
                    box(cx,y-1.35,1.14,.72,.093,.21,walnut,.03)
                    for j2 in [-1,0,1]:
                        rod((cx+j2*.15,y-1.24,.5),(cx+j2*.15,y-1.34,1.05),.026,wood)
                    if role=='Laboratory':
                        # Microscope, eyepiece, focusing knobs and slide stage.
                        u=x+dx-.48
                        box(u,y,1.11,.36,.42,.09,lead)
                        rod((u,y+.12,1.1),(u,y+.12,1.65),.055,chrome)
                        box(u,y,1.32,.31,.29,.04,black)
                        rod((u,y-.07,1.46),(u,y+.1,1.81),.071,chalk)
                        rod((u,y+.1,1.8),(u,y+.14,1.88),.059,black)
                        rod((u-.09,y+.12,1.55),(u+.09,y+.12,1.55),.068,lead)
                        for a in [0,.44]:
                            rod((x+dx+a,y,1.06),(x+dx+a,y,1.38),.151,[paint,red,amber][int(a*3)+1])
                            rod((x+dx+a,y,1.34),(x+dx+a,y,1.57),.065,glass)
                    elif role=='Studio':box(x+dx,y,1.47,1.18,.17,.8,glass)
                    elif role=='Commons':orb(x+dx,y,1.16,.17,red)
                    else:box(x+dx,y,1.11,.75,.52,.09,cream)
    if role=='Chapel':box(0,7.81,2.52,10,.22,3.08,lead)
    elif role not in ['Seminar','Laboratory']:
        for i in [-1,0,1]:
            box(3*i,7.78,2.58,2.68,.19,3.32,walnut)
            box(3*i,7.65,2.58,2.43,.1,3.06,glass)
            for j in [-1,0,1]:box(3*i+j*.62,7.55,2.58,.076,.1,3.06,wood)
            for j in [-1,0,1]:box(3*i,7.55,2.58,2.5,.11,.078,wood)
    for side in [-1,1]:
        for y in [-5,-2,1,4]:
            box(side*8.66,y,.93,.48,2.55,.14,walnut)
            for h in [1.98,3.37]:box(side*8.73,y,h,.14,2.33,.091,wood)
        for j in range(20):box(side*8.84,j*.79-7.46,.4,.17,.76,.8,walnut)
        box(side*8.76,0,.8,.24,16,.07,wood)
    if role=='Chapel':
        for i in range(-6,7):rod((i*.54,7.42,0),(i*.54,7.42,4.3-abs(i)*.31),.19,chrome)
    save(role)
# Book origin at spine. Open in local XY, up points toward top of book.
for binding,key in [(brick,'Claret'),(paint,'Teal'),(lead,'Navy'),(wood,'Hide')]:
    box(.166,0,.0,.322,.515,.123,cream)
    box(.17,0,-.071,.345,.535,.02,binding)
    box(.0,0,0,.039,.537,.167,binding)
    for y in [-.241,-.205,.201,.236]:box(-.001,y,0,.047,.013,.174,yellow)
    for z in [-.051,-.032,.0,.016,.042]:box(.328,0,z,.003,.51,.002,stone)
    save(key)
    box(.17,0,.0,.345,.535,.02,binding)
    for x in [.028,.316]:box(x,0,.012,.004,.477,.003,yellow)
    for y in [-.236,.236]:box(.17,y,.012,.286,.004,.003,yellow)
    for y in [-.144,-.128,.14]:box(.17,y,.013,.19,.004,.003,yellow)
    save(key+'Cover')
for obj in parts:
    if obj.name.removesuffix('Cover') in ['Claret','Teal','Navy','Hide']:
        for vertex in obj.data.vertices:
            x,y,z=vertex.co
            vertex.co=(x,-z,y)
# Paved connections from street edge to entrance, X and south in metres.
def promenade(x,z,dx,dz):
    count=max(1,round(max(abs(dx),abs(dz))/3))
    for i in range(count):
        t=(i+.5)/count
        box(x+dx*t,-z-dz*t,-.05,abs(dx)/count-.024 if dx else 6,abs(dz)/count-.024 if dz else 6,.08,cream if i%4 else stone)
        if i%6==3:
            for sign in [-1,1]:
                a=x+dx*t+(0 if dx else sign*3.42)
                b=-z-dz*t+(0 if dz else sign*3.42)
                rod((a,b,-.1),(a,b,1.14),.098,lead)
                rod((a,b,.82),(a,b,1.03),.104,yellow)
                for j in [-1,1]:orb(a+(j*.66 if dx else 0),b+(j*.66 if dz else 0),.33,.48,pine)
for k,x,z,length in [('skate',-57,90,19),('campus',0,225,49),('dizzy',0,126,27),('hoops',0,16,39)]:
    promenade(x,z,0,length)
    save(k+'Walk')
promenade(0,31,0,12)
promenade(-3,40,-162,0)
save('golfWalk')
promenade(0,79,0,10)
promenade(3,86,266,0)
save('billaWalk')
bpy.ops.export_scene.gltf(filepath=str(folder/'Quad.glb'),export_format='GLB')
for i,o in enumerate(parts):o.location=(i*600,0,0)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(source/'Quad.blend'),compress=True)
