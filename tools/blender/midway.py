# Iron Ledger: metre-accurate paired rails with transported frames, speed and banking.
station('Bolt','The Iron Ledger',102,34,24)
course=[]
def smooth(t):return t*t*(3-2*t)
def section(n,fn,bank=lambda t:0):
    for j in range(n):
        t=j/n
        course.append((Vector(fn(t)),bank(t)))
def cubic(a,b,c,d,n=80):
    section(n,lambda t:Vector(a)*(1-t)**3+Vector(b)*3*t*(1-t)**2+Vector(c)*3*t*t*(1-t)+Vector(d)*t**3)
section(30,lambda t:(102,32+25*t,1.46))
section(165,lambda t:(102+76*smooth(t),57+101*t,1.46+90*smooth(t)))
cubic((178,158,91.46),(178,184,91.46),(178,162,6),(178,200,6),140)
def loop(x,y,r,dir):
    # A separate lateral lane for each entry and exit.
    section(160,lambda t:(x+16*smooth(t),y+dir*r*sin(tau*t),6+r*(1-cos(tau*t))))
loop(178,200,26,1)
section(70,lambda t:(194,200+60*t,6+8*sin(pi*t)**2))
loop(194,260,18,1)
def cork(x,y,d,n):
    section(120*n,lambda t:(x+8*sin(n*tau*smooth(t)),y+d*t,6+8*(1-cos(n*tau*smooth(t)))),lambda t:-n*tau*smooth(t))
cork(210,260,100,2)
# Banked high turnaround.
section(140,lambda t:(252-42*cos(pi*t),360+42*sin(pi*t),6+26*sin(pi*t)**2),lambda t:-1.14*sin(pi*t))
section(95,lambda t:(294,360-87*t,6+13*sin(pi*t)**2),lambda t:tau*smooth(t))
loop(294,273,21,-1)
section(115,lambda t:(310,273-85*t,6+55*smooth(t)))
cubic((310,188,61),(310,161,61),(310,182,6),(310,140,6),108)
cork(310,140,-74,1)
section(100,lambda t:(277+33*cos(pi*t),66-33*sin(pi*t),6+7*sin(pi*t)**2),lambda t:-1.04*sin(pi*t))
section(96,lambda t:(244,66+76*t,6+13*sin(pi*t)**2),lambda t:-tau*smooth(t))
section(106,lambda t:(219+25*cos(pi*t),142+25*sin(pi*t),6+10*sin(pi*t)**2),lambda t:1.14*sin(pi*t))
section(140,lambda t:(194-46*smooth(t),142-110*t,6+17*sin(pi*t)**2-4.54*smooth(t)),lambda t:tau*smooth(t))
section(100,lambda t:(125+23*cos(pi*t),32-23*sin(pi*t),1.46))
# Keep an authored reference right-vector through vertical tangents.
from mathutils import Quaternion
frames=[]
right=Vector((1,0,0))
for j,(p,roll) in enumerate(course):
    tangent=(course[(j+1)%len(course)][0]-course[j-1][0]).normalized()
    # Use the loop's lateral axis at vertical tangents. Other sections bank
    # around the path's horizontal normal, including the two helices.
    if 195<=j<495 or 565<=j<725 or 1200<=j<1360 or 1475<=j<1583:
        east=Vector((-1 if j>=1200 else 1,0,0))
        right=(east-tangent*east.dot(tangent)).normalized()
    else:
        right=Vector((tangent.y,-tangent.x,0)).normalized()
    frames.append((tangent,right,roll))

for j,(p,roll) in enumerate(course):
    forward,axis,bank=frames[j]
    side=Quaternion(forward,bank)@axis
    up=side.cross(forward).normalized()
    plan['rail'].append([*p,*side,*forward])
    if j%3==0:rod(p-side,p+side,.107,navy)
    if j%22==0 and up.z>.69 and p.z>2.2 and p.x>140:
        foot=Vector((p.x,p.y,0))
        rod(foot,p,.38,blue)
        rod(foot+Vector((4,0,0)),p,.21,brass)
    if j%18==0 and p.y<160 and p.x<178 and p.z>2:
        rod((p.x,p.y,0),p,.27,blue)
for j,row in enumerate(plan['rail']):
    prev=plan['rail'][j-1]
    for s in [-.78,.78]:
        rod(Vector(prev[:3])+Vector(prev[3:6])*s,Vector(row[:3])+Vector(row[3:6])*s,.128,pink)
finish('BoltTrack')
box(0,0,.32,2.17,3.17,.49,pink,.17)
for y in [-.74,.74]:seat(0,y,.71,blue)
for x in [-.77,.77]:
    for y in [-1,1]:rod((x-.19,y,.13),(x+.19,y,.13),.27,black,12)
pivot('Bolt',102,32,1.46)
# North fairground. Four longitudinal avenues, a speedway, and a lakeside train.
slab(0,183,-.45,316,148,.85,grass)
slab(240,199,-.65,225,449,1.25,grass)
for x in [-132,-66,0,66,132]:slab(x,178,0,12,131,.08,tile)
for y in [129,188,241]:
    slab(0,y,.02,270,11,.08,tile)
    for i in [-1,1]:slab(0,y+i*4.9,.067,270,.42,.02,cream)
for j in range(-16,17):
    place('Poplar'+str(j%3),j*8.6,249,0,j,1.6)
    for s in [-1,1]:
        if j%4:place('Poplar'+str(j%3),j*8,188+s*8,0,j,.8)
finish('NorthMidway')
for key,title,x,y in [('Sprint','Taxicab Tornado',-99,155),('Frog','Hopportunity',-33,155),('Disco','Disco Dividend',33,155),('Carpet','Flying Invoice',99,155),('Float','Balloon Bust',-99,215),('Tug','Rock the Boat',-33,215),('Crash','Fender Lenders',33,215),('Train','The Last Cent Express',99,215)]:
    station(key,title,x,y,18)
    if key in ['Sprint','Train']:
        disk(x,y,0,18,.23,navy,64)
        ring(x,y,.24,10,6,wood,64)
        for r in [11.6,14.4]:ring(x,y,.26,r,.2,cream,64)
        for i in range(8):
            place('Poplar'+str(i%3),x+5*cos(i*pi/4),y+5*sin(i*pi/4),.23,i,.85)
        finish(key+'Road')
        for i in range(5):
            c=colors[i]
            box(0,0,.52,1.8,3,.53,c)
            seat(0,0,.86,c)
            for side in [-1,1]:
                for end in [-1,1]:rod((side*.78,end,.4),(side*1.03,end,.4),.39,black,10)
                if key=='Train':
                    for j in [-1,1]:disk(side*.8,j*1.23,.74,.077,2,brass)
            if key=='Train':
                box(0,0,2.74,2.13,3.4,.18,navy)
                if i==0:cone(0,1.32,1,.2,.35,2.4,black)
            pivot(key+'Car'+str(i),x,y-13,.26)
    elif key=='Frog':
        for i in [-1,0,1]:
            disk(x+i*7,y+2,0,.55,14,leaf)
            oval(x+i*7,y+2,14,1.95,1.68,1.34,lime)
            for s in [-1,1]:
                oval(x+i*7+s*.78,y+1,14.92,.53,.53,.53,cream)
                oval(x+i*7+s*.78,y+.52,14.92,.21,.21,.21,navy)
        finish('Frogs')
        for i in range(3):
            box(0,0,0,5.8,2.24,.44,lime)
            for k in range(-1,2):seat(k*1.62,0,.62,leaf)
            pivot(key+str(i),x+(i-1)*7,y,1)
    elif key in ['Disco','Float','Crash']:
        disk(x,y,0,17,.42,navy,48)
        ring(x,y,.43,14.3,2,colors[2])
        finish(key+'Base')
        if key=='Disco':
            disk(0,0,0,10,.36,plum,40)
            for i in range(8):ring(0,0,.37,i+1,.49,colors[i%6])
            pivot(key,x,y,6)
        for i in range(8):
            if key=='Float':
                oval(0,0,6.4,2.56,2.56,3.1,colors[i%6])
                for s in [-1,1]:
                    for j in [-1,1]:rod((s,j,.2),(1.5*s,1.5*j,5),.042,wood)
                box(0,0,0,2,2,.84,wood)
            else:
                disk(0,0,0,1.47,.28,black)
                disk(0,0,.29,1.28,.29,colors[i%6])
            seat(0,0,.76,colors[i%6])
            pivot(key+'Seat'+str(i),x+8*cos(i*pi/4),y+8*sin(i*pi/4),1.2)
    else:
        for s in [-1,1]:
            disk(x+s*9,y,0,.39,14,navy)
            oval(x+s*9,y,14,.86,.86,.86,sun)
        finish(key+'Supports')
        box(0,0,0,16,4,.57,plum if key=='Carpet' else blue)
        for i in range(-4,5):seat(i*1.6,0,.68,pink)
        for i in [-1,1]:
            if key=='Tug':cone(i*7,0,.26,1,.1,3,cream)
            else:
                for j in range(-8,9):rod((i*7.7,j*.22,.22),(i*8.44,j*.22,.41),.09,sun)
        pivot(key,x,y,4)

# Backlot: teal reservoir, candy-coloured cliffs and a ring tunnel over the final roll.
slab(0,0,-2.25,3900,3900,1.2,m("Blue reservoir","329ca2"))
for j in range(50):
    a=j*tau/50
    x=95+420*cos(a)
    y=142+435*sin(a)
    h=R(30,114)
    r=R(49,96)
    cone(x,y,-8,r,r*.57,h,colors[j%6] if j%6==0 else jade,10)
    cone(x,y,h-8,r*.57,r*.47,h*.082,lime,10)
    cone(x,y,h-8+h*.082,r*.46,r*.12,h*.19,leaf,10)
finish('Backdrop')
for i in range(182):
    x=R(160,331)
    y=R(16,403)
    if any((p.x-x)**2+(p.y-y)**2<100 for p,_ in course[::4]):continue
    place("Poplar"+str(i%3),x,y,0,i,R(.65,1.8))
for x,y in [(242,211),(259,304),(184,308),(268,115),(162,380)]:
    for k in range(3):
        h=R(12,29)
        u=x+k*4
        disk(u,y,0,.36,h,cream)
        oval(u,y,h,3.58,1.22,3.58,colors[(x+k)%6])
        for j in range(3):
            r=1+j*.87
            for i in range(16):
                a=tau*i/16;b=a+tau/16
                rod((u+r*cos(a),y-1.22,h+r*sin(a)),(u+r*cos(b),y-1.22,h+r*sin(b)),.119,cream)
finish("CandyQuarry")
for j in range(2012,2120,5):
    r=plan['rail'][j]
    p=Vector(r[:3]);side=Vector(r[3:6]);up=side.cross(Vector(r[6:9]))
    def hoop(a):return p+4.8*(side*cos(a)+up*sin(a))
    for k in range(18):rod(hoop(k*tau/18),hoop((k+1)*tau/18),.17,sun if j%2 else mint)
finish("PennyTunnel")
# Pivoted linkages and gondola underframes.
for s in [-1,1]:
    rod((0,0,0),(0,-6,0),.2,brass)
    disk(0,0,-.3,.52,.6,pink)
    pivot('Lever'+str(int((s+1)/2)),99+s*8.8,155,7.5)
    rod((-42,215+s*1.68,3),(-33,215+s*1.68,.68),.246,brass)
    rod((-33,215+s*1.68,.68),(-24,215+s*1.68,3),.246,brass)
    finish('Guide'+str(s+2))
for j in range(8):
    rod((0,0,0),(0,0,-1),.15,navy)
    pivot('BalloonArm'+str(j),-99,215,0)
disk(-99,215,0,1.29,16,brass)
cone(-99,215,16,2.56,.3,3.5,pink)
flag(-99,215,19.5,mint)
finish('CloudHub')
