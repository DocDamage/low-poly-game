"""Eight independent enclosed biomes and a connected pedestrian concourse."""
from core import *
from architecture import cabinet,table,seat
from flora import plant
PALETTE.update({"pink":("e6a0b0",0),"purple":("7852b3",0),"sand":("c6a479",0),
                "ice":("a9d5e1",0),"moss":("3e6747",0)})
NAMES=["Emerald_Canopy","Crimson_Dunes","Frozen_Frontier","Midnight_Garden",
       "Ancient_Earth","Wetlands","Eternal_Spring","Project_Genesis"]
GROUND=["moss","sand","white","basalt","green","moss","green","dark"]
def shell(n,x,y,r,entrance):
    N=32; rings=8
    # Separate transparent shell and opaque structural ribs with a genuine open portal.
    v=[]
    for j in range(rings+1):
        t=(j/rings)*math.pi/2; rr=max(.08,r*math.cos(t)); z=r*.74*math.sin(t)
        for i in range(N):
            a=i*math.tau/N;v.append((x+rr*math.cos(a),y+rr*math.sin(a),z))
    faces=[]
    for j in range(rings):
        for i in range(N):
            a=i*math.tau/N; b=(i+1)*math.tau/N
            if j==0 and abs(math.sin((a+b)/2)-entrance)<.08: continue
            u=j*N+i;w=j*N+(i+1)%N
            faces.append((u,w,w+N,u+N))
    custom(n+"_Glazing",v,faces,"glass")
    for i in range(0,N,2):
        for j in range(rings):
            if j==0 and abs(math.sin(i*math.tau/N)-entrance)<.10: continue
            beam(n+"_Meridian",v[j*N+i],v[(j+1)*N+i],.16,"steel")
    for j in (1,3,5,7):
        for i in range(N):
            beam(n+"_Ring",v[j*N+i],v[j*N+(i+1)%N],.11,"steel",1)
    for i in range(N):
        a=(i+.5)*math.tau/N
        if abs(math.sin(a)-entrance)<.08: continue
        p=v[i];q=v[(i+1)%N];d=Vector(q)-Vector(p)
        box(n+"_BaseCurb",((p[0]+q[0])/2,(p[1]+q[1])/2,.55),
            (d.length,.32,1.1),"steel",True,rot=math.atan2(d.y,d.x))
def terrain(n,i,x,y):
    cylinder(n+"_Floor",(x,y,-.32),23,.64,GROUND[i],48)
    # collision floor uses true footprint via custom shallow prism top.
    v=[(x+23*math.cos(j*math.tau/48),y+23*math.sin(j*math.tau/48),0) for j in range(48)]
    custom(n+"_WalkSurface",v,[tuple(range(48))],GROUND[i],True)
    box(n+"_VisitorPath",(x,y,.06),(3.6,44,.12),"concrete",True)
    box(n+"_CrossPath",(x,y,.07),(40,3.5,.14),"concrete",True)
    for k in range(4):
        a=(k+.5)*math.pi/2
        px=x+10*math.cos(a);py=y+10*math.sin(a)
        if i in (0,5,6):
            cylinder(n+"_PondRim",(px,py,.12),3.5,.24,"rock",24)
            cylinder(n+"_Water",(px,py,.26),3.22,.06,"water",24)
        elif i in (1,2,4):
            for j in range(3):
                sphere(n+"_Outcrop",(px+j*1.3,py,.75),(2.0,1.6,1.5+j*.5),"ice" if i==2 else "rock2")
        elif i==7:
            cylinder(n+"_SpecimenBase",(px,py,.36),2,.72,"steel",20)
            cylinder(n+"_SpecimenTank",(px,py,2),1.8,3,"glass",24)
            plant(n+"_Specimen",i,px,py,.72,k+10)
        else:
            sphere(n+"_GlowRock",(px,py,.55),(2.3,1.3,1.3),"purple")
    # plant beds flank both pedestrian paths, 16 varied specimens per biome
    for j in range(16):
        a=(j+.5)*math.tau/16; rr=16+(j%2)*2
        px=x+rr*math.cos(a); py=y+rr*math.sin(a)
        cylinder(n+"_Planter",(px,py,.17),1.25,.34,"rock2",12)
        cylinder(n+"_Soil",(px,py,.35),1.12,.045,"moss",12)
        plant(n+f"_Plant{j:02d}",i,px,py,.37,i*100+j)
def build():
    chunk("EN_Concourse")
    box("EN_MainWalk",(0,0,-.15),(226,10,.3),"concrete",True)
    marker("EN_Entry",(-110,0,0))
    sign("EN_Welcome","EDEN NEXUS",(-106,-4,2.8),.8)
    for i in range(4):
        x=(i-1.5)*54
        box("EN_AccessTunnel",(x,0,-.12),(4.2,24,.24),"concrete",True)
        for s in (-1,1):
            for y in (-9,0,9):
                box("EN_ArchPost",(x+s*2.2,y,1.5),(.18,.18,3),"steel")
            beam("EN_TunnelRail",(x+s*2.2,-11,3),(x+s*2.2,11,3),.18,"steel")
        cabinet("EN_InfoDesk",x+6,-2,0,2.3)
    for i,n in enumerate(NAMES):
        x=(i%4-1.5)*54;y=-34 if i<4 else 34
        chunk(f"EN_{n}")
        shell(n,x,y,23,1 if i<4 else -1)
        terrain(n,i,x,y)
        py=y+(21 if i<4 else -21)
        sign(n+"_Sign",n.replace("_"," ").upper(),(x,py,2.7),.48)
        marker("EN_"+n+"_Entry",(x,py,0))
        cabinet(n+"_ClimateConsole",x+6,py-2 if i<4 else py+2,0,2)
        table(n+"_SamplingStation",x-6,y,0,"steel")
        seat(n+"_SamplingSeat",x-6,y+1,0)
        with pivot("MOVE_EN_Fan_"+str(i),(x+6,py,3.2)):
            cylinder(n+"_FanHub",(0,0,0),.25,.22,"steel")
            for j in range(5):
                a=j*math.tau/5
                box(n+"_Blade",(math.cos(a)*.62,math.sin(a)*.62,0),(1.0,.25,.08),"steel",rot=a)
