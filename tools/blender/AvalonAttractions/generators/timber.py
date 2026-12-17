"""Twenty canopy residences linked by walkable cable bridges; separate lift and lookout."""
from core import *
from architecture import *
def tree(n,x,y,h,seed):
    import random
    r=random.Random(seed)
    rad=1.45+h*.035
    cylinder(n+"_Bole",(x,y,h*.48),rad,h*.96,"wood",10)
    collider(n+"_Bole",(x,y,h*.48),(rad*1.45,rad*1.45,h*.96))
    for j in range(5):
        a=j*math.tau/5+.3
        p=(x+math.cos(a)*rad*4,y+math.sin(a)*rad*4,.15)
        beam(n+"_Root",(x,y,2.5),p,rad*.65,"wood")
        end=(x+math.cos(a)*h*.18,y+math.sin(a)*h*.18,h*(.78+r.random()*.15))
        beam(n+"_Branch",(x,y,h*.56),end,rad*.85,"wood")
        sphere(n+"_Crown",end,(h*.19,h*.17,h*.13),"green",1)
    sphere(n+"_Apex",(x,y,h),(h*.18,h*.17,h*.14),"green",1)
def platform(n,x,y,z,w=13):
    box(n+"_Deck",(x,y,z-.18),(w,w,.36),"wood",True)
    for s in (-1,1):
        beam(n+"_Brace",(x+s*w/2,y-w/2,z-.3),(x,y,z-5),.4,"wood")
        beam(n+"_Brace",(x+s*w/2,y+w/2,z-.3),(x,y,z-5),.4,"wood")
def build():
    chunk("TH_Ground")
    box("TH_ForestGround",(0,0,-.5),(170,170,1),"green",True)
    marker("TH_Entry",(65,-13,0))
    sign("TH_Entrance","TIMBERHAVEN",(65,-10,2.8),.65)
    points=[]
    for i in range(20):
        a=math.tau*i/20
        points.append((65*math.cos(a),65*math.sin(a),8+min(i,20-i)*2.0))
    for i,(x,y,z) in enumerate(points):
        chunk(f"TH_Home_{i+1:02d}")
        # tree is just outside the rear of the house; deck supports span to trunk
        tree(f"TH_Tree_{i:02d}",x,y+8,z+14,i)
        platform(f"TH_Platform_{i:02d}",x,y,z)
        house(f"TH_Residence_{i:02d}",x,y,z,i)
        for side in (-1,1):
            for v in (-1,1):
                box("TH_LanternPost",(x+side*5.7,y+v*5.7,z+.8),(.16,.16,1.6),"wood")
                sphere("TH_Lantern",(x+side*5.7,y+v*5.7,z+1.65),(.21,.21,.23),"light",1)
        marker(f"TH_Climb_{i:02d}",(x,y+6,z))
    chunk("TH_CanopyBridges")
    for i,p in enumerate(points):
        q=points[(i+1)%20]
        d=Vector(q)-Vector(p); u=Vector((d.x,d.y,0)).normalized()
        a=Vector(p)+u*5.8; b=Vector(q)-u*5.8
        bridge(f"TH_Link_{i:02d}",a,b)
    chunk("TH_AccessLift")
    x,y=65,-9
    platform("TH_LiftLanding",x,y,8,5.5)
    bridge("TH_AccessBridge",(x,y+2.3,8),(65,-6,8))
    for s in (-1,1):
        box("TH_LiftMast",(x+s*1.85,y,4.2),(.25,.35,8.4),"steel",True)
        cylinder("TH_RopeSheave",(x+s*1.85,y,8.6),.45,.22,"steel",16,"Y")
    # Landing must not block lift shaft: lift beside platform
    with pivot("MOVE_TH_Lift",(x,y-4.4,.16)):
        box("TH_LiftCar",(0,0,0),(3.5,3.2,.3),"wood",True)
        for s in (-1,1): box("TH_CarRailing",(s*1.65,0,.55),(.13,3.1,1.1),"steel",True)
    marker("TH_LiftCall",(x,y-4.4,0))
    chunk("TH_Adventure")
    tree("TH_Monarch",0,12,66,99)
    # switchback lookout ramps with landing transitions; 60 m summit
    for i in range(15):
        z=i*4; nx=-10 if i%2==0 else 10
        ox=-nx
        yy=-15+i*.85
        bridge(f"TH_SummitRamp_{i}",(nx,yy,z),(ox,yy+.85,z+4),2.4)
    platform("TH_Observatory",10,7.75,60,6)
    sign("TH_Summit","MONARCH LOOKOUT",(10,-5,62.5),.5)
    marker("TH_ZipStart",(10,-2.25,60))
    marker("TH_ZipEnd",(58,0,8.2))
    beam("TH_ZipCable",(10,-2.25,62),(58,0,10.3),.09,"steel")
    with pivot("MOVE_TH_Zip",(10,-2.25,60.8)):
        cylinder("TH_Trolley",(0,0,1.15),.22,.2,"steel",12,"Y")
        box("TH_HarnessBar",(0,0,.4),(.65,.12,.13),"gold")
        box("TH_RiderPlatform",(0,0,-.7),(1.1,1.1,.17),"wood",True)
