"""Biome-specific procedural plant morphology; deterministic palette and proportions."""
from core import *
import random
def leaf(n,a,b,width,m):
    a,b=Vector(a),Vector(b); d=b-a
    side=d.cross(Vector((0,0,1)))
    if side.length<.01: side=Vector((1,0,0))
    side.normalize(); side*=width
    mid=a+d*.47; top=mid+Vector((0,0,width*.25))
    return custom(n,[a,mid+side,b,mid-side,top],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],m)
def palm(n,x,y,z,h,rng):
    cylinder(n+"_Trunk",(x,y,z+h/2),.18*h/4,h,"wood",8)
    for i in range(9):
        a=i*math.tau/9
        end=(x+math.cos(a)*h*.55,y+math.sin(a)*h*.55,z+h*.74)
        leaf(n+"_Frond",(x,y,z+h),end,h*.115,"green")
def cactus(n,x,y,z,h,rng):
    cylinder(n+"_Column",(x,y,z+h/2),h*.15,h,"teal",10)
    sphere(n+"_Cap",(x,y,z+h),(h*.15,h*.15,h*.16),"teal")
    for j,s in enumerate((-1,1)):
        a=(x,y,z+h*(.38+j*.13)); b=(x+s*h*.35,y,z+h*(.52+j*.13))
        beam(n+"_Arm",a,b,h*.19,"teal")
        cylinder(n+"_ArmTip",(b[0],b[1],b[2]+h*.16),h*.10,h*.32,"teal",8)
def conifer(n,x,y,z,h,rng):
    cylinder(n+"_Trunk",(x,y,z+h*.3),.13,h*.6,"wood",8)
    for i in range(4):
        r=h*(.31-i*.053); bottom=z+h*(.18+i*.16); top=bottom+h*.48
        v=[(x+r*math.cos(j*math.tau/9),y+r*math.sin(j*math.tau/9),bottom) for j in range(9)]
        v.append((x,y,top)); custom(n+"_Needles",v,[(j,(j+1)%9,9) for j in range(9)]+[tuple(reversed(range(9)))],"green")
def fungi(n,x,y,z,h,rng):
    cylinder(n+"_Stem",(x,y,z+h*.36),h*.12,h*.72,"white",8)
    sphere(n+"_Cap",(x,y,z+h*.76),(h*.5,h*.5,h*.25),"cyan")
    for i in range(6):
        a=i*math.tau/6
        sphere(n+"_Spore",(x+h*.31*math.cos(a),y+h*.31*math.sin(a),z+h*.88),(h*.05,)*3,"light",1)
def fern(n,x,y,z,h,rng):
    for i in range(10):
        a=i*math.tau/10; end=Vector((x+h*.7*math.cos(a),y+h*.7*math.sin(a),z+h*.75))
        start=Vector((x,y,z)); beam(n+"_Rachis",start,end,.035,"green",1)
        for j in range(1,5):
            mid=start+(end-start)*j/5
            for s in (-1,1):
                direction=Vector((math.cos(a+s*.95),math.sin(a+s*.95),.4))
                leaf(n+"_Pinna",mid,mid+direction*h*.30*(1-j*.12),h*.075,"green")
def reed(n,x,y,z,h,rng):
    for i in range(8):
        a=i*math.tau/8; q=(x+math.cos(a)*h*.24,y+math.sin(a)*h*.24,z+h*rng.uniform(.65,1.0))
        beam(n+"_Stem",(x,y,z),q,.045,"green")
        sphere(n+"_Seedhead",q,(.065,.065,h*.10),"wood",1)
def blossom(n,x,y,z,h,rng):
    cylinder(n+"_Trunk",(x,y,z+h*.45),h*.09,h*.9,"wood",9)
    for i in range(6):
        a=i*math.tau/6; p=(x+h*.32*math.cos(a),y+h*.32*math.sin(a),z+h*rng.uniform(.68,.98))
        beam(n+"_Branch",(x,y,z+h*.48),p,h*.055,"wood")
        sphere(n+"_Blossom",p,(h*.25,h*.25,h*.17),"pink")
def alien(n,x,y,z,h,rng):
    cylinder(n+"_Spine",(x,y,z+h*.44),h*.11,h*.88,"teal",9)
    for j in range(4):
        for i in range(3):
            a=i*math.tau/3+j*.8; zz=z+h*(j+1)/5
            leaf(n+"_Spiral",(x,y,zz),(x+h*.52*math.cos(a),y+h*.52*math.sin(a),zz+h*.22),h*.15,"purple")
    sphere(n+"_Heart",(x,y,z+h),(h*.25,h*.25,h*.29),"cyan")
FORMS=[palm,cactus,conifer,fungi,fern,reed,blossom,alien]
def plant(n,biome,x,y,z,seed):
    rng=random.Random(seed)
    h=rng.uniform(1.05,3.8)
    FORMS[biome](n,x,y,z,h,rng)
