"""Furnished canopy architecture, doors, railings and walkable pitched links."""
from core import *
def rail(n,a,b):
    a,b=Vector(a),Vector(b); d=b-a
    for i in range(max(2,int(d.length/1.8))+1):
        q=a+d*i/max(2,int(d.length/1.8))
        box(n+"_Post",q+Vector((0,0,.55)),(.12,.12,1.1),"wood",detail=2)
    for h in (.48,1.05):
        beam(n+"_Rope",a+Vector((0,0,h)),b+Vector((0,0,h)),.07,"gold",1)
def bridge(n,a,b,width=2.6):
    a,b=Vector(a),Vector(b); d=b-a
    side=Vector((-d.y,d.x,0)).normalized()*width/2
    # continuous planar collision surface; rendered individual timber slats
    verts=[a+side,a-side,b-side,b+side]
    custom(n+"_Deck",verts,[(0,1,2,3)],"wood",True)
    count=max(3,int(d.length/.55))
    for i in range(count):
        q=a+d*(i+.5)/count
        plank=box(n+"_Slat",q+Vector((0,0,.025)),(width,.45,.055),"wood",detail=2)
        plank.rotation_euler.z=math.atan2(side.y,side.x)
    for v in (-side,side):
        rail(n,a+v,b+v)
        for i in range(8):
            u=i/8; w=(i+1)/8
            p=a+d*u+v+Vector((0,0,1.4-1.0*math.sin(math.pi*u)))
            q=a+d*w+v+Vector((0,0,1.4-1.0*math.sin(math.pi*w)))
            beam(n+"_Catenary",p,q,.12,"gold",1)
def bed(n,x,y,z):
    box(n+"_Frame",(x,y,z+.22),(1.55,2.1,.42),"wood",True)
    box(n+"_Mattress",(x,y,z+.48),(1.45,2,.22),"white")
    box(n+"_Quilt",(x,y+.25,z+.62),(1.45,1.4,.11),"fabric")
    box(n+"_Pillow",(x,y-.68,z+.66),(1.15,.44,.17),"white")
def table(n,x,y,z,material="wood"):
    box(n+"_Top",(x,y,z+.79),(1.4,.85,.12),material,True)
    for i in (-.57,.57):
        for j in (-.32,.32):
            box(n+"_Leg",(x+i,y+j,z+.36),(.1,.1,.72),"dark",detail=1)
def seat(n,x,y,z):
    box(n+"_Seat",(x,y,z+.43),(.52,.52,.12),"wood")
    box(n+"_Back",(x,y+.25,z+.72),(.52,.1,.57),"fabric")
    for i in (-.2,.2):
        for j in (-.2,.2): box(n+"_Leg",(x+i,y+j,z+.2),(.07,.07,.4),"wood",detail=2)
def cabinet(n,x,y,z,w=1.5):
    box(n+"_Cabinet",(x,y,z+.46),(w,.55,.92),"wood",True)
    box(n+"_Counter",(x,y,z+.94),(w+.12,.63,.09),"dark")
    for k in (-.24,.24):
        box(n+"_Handle",(x+k,y-.3,z+.55),(.2,.05,.045),"gold",detail=1)
def house(n,x,y,z,variant):
    w=7.4+variant%3*.65; d=6.4+(variant//3)%3*.5; h=3.4
    m=["wood","teal","red","green","blue"][variant%5]
    box(n+"_Floor",(x,y,z-.13),(w,d,.26),"wood",True)
    # Front opening 1.6m, glazed segments on remaining walls
    for s in (-1,1):
        box(n+"_Front",(x+s*(w+1.6)/4,y-d/2,z+h/2),((w-1.6)/2,.18,h),m,True)
        box(n+"_SideLower",(x+s*w/2,y,z+.55),(.18,d,1.1),m,True)
        box(n+"_SideUpper",(x+s*w/2,y,z+2.95),(.18,d,.9),m,True)
        box(n+"_Glass",(x+s*w/2,y,z+1.8),(.08,d-.4,1.4),"glass")
        for j in (-d/2,0,d/2):
            box(n+"_Mullion",(x+s*w/2,y+j,z+1.85),(.23,.18,1.65),"wood",True,1)
    box(n+"_Back",(x,y+d/2,z+h/2),(w,.18,h),m,True)
    # Closed gable ridge, roof slabs
    r=1.35+(variant%4)*.24
    for s in (-1,1):
        pts=[(x,y-d/2-.35,z+h+r),(x,y+d/2+.35,z+h+r),
             (x+s*(w/2+.35),y+d/2+.35,z+h),(x+s*(w/2+.35),y-d/2-.35,z+h)]
        custom(n+"_Roof",pts,[(0,1,2,3)],"dark",True)
        for j in range(5):
            a=y-d/2+j*d/4
            beam(n+"_RoofRib",(x,a,z+h+r+.03),(x+s*(w/2+.35),a,z+h+.03),.08,"gold",1)
    for s in (-1,1):
        a=y+s*d/2
        custom(n+"_Gable",[(x-w/2,a,z+h),(x+w/2,a,z+h),(x,a,z+h+r)],[(0,1,2)],m)
    bed(n,x-w/2+1.05,y+d/2-1.25,z)
    cabinet(n,x+w/2-1.3,y+d/2-.5,z,2.2)
    table(n,x+w/2-1.45,y-.4,z)
    seat(n,x+w/2-1.45,y-1.2,z)
    box(n+"_WashBasin",(x-w/2+.65,y+.2,z+.84),(.65,.6,.16),"white",True)
    box(n+"_WashStand",(x-w/2+.65,y+.2,z+.38),(.54,.52,.76),"wood")
    sign(n+"_Address",f"CANOPY {variant+1:02d}",(x,y-d/2-.12,z+2.75),.23)
    marker(n+"_Entry",(x,y-d/2-1,z))
