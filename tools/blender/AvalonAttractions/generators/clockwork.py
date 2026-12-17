"""Chronos machinery: radial tooth profiles, shafts, clock dials and pendulums."""
from core import *
def gear(n,r,teeth,depth,m="gold"):
    # radial 4-sample tooth profile and open hub bore
    N=teeth*4; verts=[]; faces=[]
    for z in (-depth/2,depth/2):
        for outer in (False,True):
            for i in range(N):
                a=math.tau*i/N
                radius=(r*(1 if i%4 in (1,2) else .87)) if outer else r*.20
                verts.append((radius*math.cos(a),radius*math.sin(a),z))
    for i in range(N):
        j=(i+1)%N
        faces.extend([(i,j,N+j,N+i),(2*N+i,3*N+i,3*N+j,2*N+j),
                      (i,2*N+i,2*N+j,j),(N+i,N+j,3*N+j,3*N+i)])
    custom(n+"_Rim",verts,faces,m)
    for i in range(6):
        a=i*math.tau/6
        beam(n+"_Spoke",(r*.22*math.cos(a),r*.22*math.sin(a),0),
             (r*.84*math.cos(a),r*.84*math.sin(a),0),r*.1,"steel")
    cylinder(n+"_Hub",(0,0,0),r*.24,depth*1.6,"steel",20)
def dial(n,x,y,z,angle):
    # face plane normal oriented out from tower, no opaque disk
    with pivot(n,(x,y,z)) as face:
        face.rotation_euler.z=angle
        for i in range(60):
            a=i*math.tau/60; r=5.3
            p=(r*math.sin(a),0,r*math.cos(a))
            q=((r-(.6 if i%5==0 else .22))*math.sin(a),0,(r-(.6 if i%5==0 else .22))*math.cos(a))
            beam(n+"_Tick",p,q,.14 if i%5==0 else .055,"light",1)
        for i in range(48):
            a=i*math.tau/48;b=(i+1)*math.tau/48
            beam(n+"_Bezel",(5.6*math.cos(a),0,5.6*math.sin(a)),
                 (5.6*math.cos(b),0,5.6*math.sin(b)),.2,"gold")
        with pivot("MOVE_CT_Minute_"+n,(0,-.15,0)):
            beam("CT_MinuteHand",(0,0,-.5),(0,0,4.6),.15,"gold")
        with pivot("MOVE_CT_Hour_"+n,(0,-.3,0)):
            beam("CT_HourHand",(0,0,-.4),(0,0,3.1),.3,"dark")
def bell(n,x,y,z):
    with pivot("MOVE_CT_Bell_"+n,(x,y,z)):
        # flared bronze skirt, open bottom, thickened wall
        N=24; rad=[.6,.7,1.0,1.6]; zz=[0,-.5,-1.2,-1.6]
        v=[(r*math.cos(i*math.tau/N),r*math.sin(i*math.tau/N),h)
           for f in (1,.87) for r,h in zip([r*f for r in rad],zz) for i in range(N)]
        faces=[]
        for base in (0,4*N):
            for j in range(3):
                for i in range(N):
                    a=base+j*N+i;b=base+j*N+(i+1)%N
                    faces.append((a,b,b+N,a+N))
        for i in range(N):
            j=(i+1)%N;faces.append((3*N+i,3*N+j,7*N+j,7*N+i))
        custom(n+"_Bronze",v,faces,"gold")
        cylinder(n+"_Clapper",(0,0,-.9),.09,1.5,"steel")
        sphere(n+"_ClapperBall",(0,0,-1.65),(.22,.22,.22),"steel")
def build():
    chunk("CT_ClockMechanisms")
    for i in range(4):
        a=i*math.pi/2
        dial(f"CT_Dial{i}",10.3*math.sin(a),-10.3*math.cos(a),150,a)
    for i,(x,y,z,r,t) in enumerate([(-3,0,50,3.2,32),(1.8,0,50,2.2,22),
        (0,-1,79,4,40),(0,4.9,79,2.7,27),(0,0,110,4.8,48),(6.8,0,110,2.6,26)]):
        with pivot(f"MOVE_CT_Gear_{i:02d}",(x,y,z)):
            gear(f"CT_Gear_{i:02d}",r,t,.65)
        cylinder("CT_DriveShaft",(x,y,z),.22,3.5,"steel",16)
    with pivot("MOVE_CT_Pendulum",(0,0,44)):
        beam("CT_PendulumRod",(0,0,0),(0,0,-23),.33,"steel")
        cylinder("CT_PendulumBob",(0,0,-23),2.3,.65,"gold",32,"Y")
    for x in (-4,4):
        for y in (-4,4): bell(f"B{x}_{y}",x,y,166)
