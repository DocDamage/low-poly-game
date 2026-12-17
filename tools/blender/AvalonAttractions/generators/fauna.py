"""Original articulated low-poly wildlife and ranger. Forward is Blender +Y."""
from core import *
PALETTE.update({"fur":("a66a42",0),"cream":("e6cbb0",0),"fox":("c26a30",0),
                "feather":("d6bc66",0),"amber":("e9a638",0),"lime":("98cb51",0)})
def limb(n,p,length,r,color,side):
    with pivot(n,p):
        cylinder(n+"_Shin",(0,0,-length*.46),r,length*.92,color,8)
        sphere(n+"_Paw",(0,.07,-length), (r*1.2,r*1.6,r*.65),"dark")
def quad(n,scale,bodycolor,ears="point",tail=1,antler=False):
    s=scale
    sphere(n+"_Body",(0,0,.76*s),(.29*s,.58*s,.31*s),bodycolor)
    sphere(n+"_Chest",(0,.40*s,.82*s),(.25*s,.28*s,.32*s),bodycolor)
    beam(n+"_Neck",(0,.4*s,.85*s),(0,.58*s,1.11*s),.22*s,bodycolor)
    sphere(n+"_Head",(0,.62*s,1.15*s),(.20*s,.25*s,.23*s),bodycolor)
    sphere(n+"_Muzzle",(0,.85*s,1.10*s),(.13*s,.17*s,.12*s),"cream")
    sphere(n+"_Nose",(0,.98*s,1.115*s),(.09*s,.05*s,.06*s),"black")
    for a in (-1,1):
        sphere(n+"_Eye",(a*.17*s,.69*s,1.21*s),(.042*s,)*3,"black")
        if ears=="round": sphere(n+"_Ear",(a*.14*s,.55*s,1.34*s),(.11*s,.075*s,.12*s),bodycolor)
        else:
            v=[(a*.09*s,.53*s,1.28*s),(a*.23*s,.53*s,1.28*s),(a*.20*s,.57*s,1.57*s),(a*.14*s,.64*s,1.30*s)]
            custom(n+"_Ear",v,[(0,1,2),(0,2,3),(1,3,2),(0,3,1)],bodycolor)
        if antler:
            for k in range(2):
                beam(n+"_Antler",(a*.15*s,.56*s,1.34*s),(a*(.23+.16*k)*s,.50*s,(1.65+.12*k)*s),.045*s,"wood")
    for a in (-1,1):
        for j in (-1,1):limb(f"ACT_Leg_{a}_{j}",(a*.19*s,j*.36*s,.63*s),.56*s,.075*s,bodycolor,a)
    with pivot("ACT_Tail",(0,-.5*s,.78*s)) as tail_joint:
        if ears=="round":tail_joint.rotation_euler.x=-.8
        sphere(n+"_Tail",(0,-tail*.38*s,.17*s),(.15*s,tail*.48*s,.16*s),bodycolor)
        sphere(n+"_TailTip",(0,-tail*.72*s,.19*s),(.11*s,tail*.16*s,.12*s),"cream")
def bird(n,s,color,beak="gold",flight=True):
    sphere(n+"_Torso",(0,0,.45*s),(.23*s,.30*s,.36*s),color)
    sphere(n+"_Belly",(0,.12*s,.38*s),(.19*s,.25*s,.25*s),"cream")
    sphere(n+"_Head",(0,.11*s,.79*s),(.19*s,.18*s,.20*s),color)
    custom(n+"_Beak",[(-.075*s,.24*s,.77*s),(.075*s,.24*s,.77*s),(0,.44*s,.68*s),(0,.24*s,.86*s)],[(0,1,2),(0,2,3),(1,3,2),(0,3,1)],beak)
    for a in (-1,1):
        if n=="Owl":
            sphere(n+"_FacialDisc",(a*.094*s,.244*s,.82*s),(.117*s,.045*s,.118*s),"cream")
            sphere(n+"_Eye",(a*.094*s,.282*s,.84*s),(.052*s,.034*s,.06*s),"amber")
            sphere(n+"_Pupil",(a*.094*s,.311*s,.84*s),(.025*s,.013*s,.034*s),"black")
        else:sphere(n+"_Eye",(a*.13*s,.23*s,.84*s),(.05*s,)*3,"black")
        with pivot(f"ACT_Wing_{a}",(a*.20*s,0,.58*s)) as wing_joint:
            if not flight:wing_joint.rotation_euler.y=a*1.16
            custom(n+"_Wing",[(0,0,0),(a*.65*s,-.15*s,.02*s),(a*.42*s,-.48*s,-.04*s),(0,-.24*s,-.13*s)],[(0,1,2),(0,2,3)],color)
            for j in range(4):
                beam(n+"_Feather",(a*(.18+j*.1)*s,-.11*s,0),(a*(.22+j*.1)*s,-.36*s,-.03*s),.05*s,"feather")
        limb(f"ACT_Leg_{a}_1",(a*.10*s,0,.16*s),.13*s,.04*s,"orange",a)
    sphere(n+"_Tail",(0,-.29*s,.40*s),(.10*s,.25*s,.09*s),color)
def insect(n,s,c):
    sphere(n+"_Abdomen",(0,0,.12*s),(.10*s,.26*s,.10*s),"dark")
    sphere(n+"_Head",(0,.23*s,.14*s),(.09*s,)*3,"black")
    for a in (-1,1):
        beam(n+"_Antenna",(a*.04*s,.25*s,.15*s),(a*.14*s,.43*s,.18*s),.02*s,"dark")
        with pivot(f"ACT_Wing_{a}",(a*.06*s,.07*s,.18*s)):
            sphere(n+"_Forewing",(a*.29*s,.16*s,0),(.28*s,.23*s,.035*s),c)
            sphere(n+"_Hindwing",(a*.24*s,-.13*s,0),(.20*s,.19*s,.025*s),"amber")
            sphere(n+"_Eyespot",(a*.42*s,.17*s,.032*s),(.08*s,.08*s,.015*s),"dark")
def fish(n,s):
    sphere(n+"_Body",(0,0,0),(.16*s,.42*s,.20*s),"orange")
    sphere(n+"_Patch",(0,.12*s,.10*s),(.15*s,.19*s,.115*s),"white")
    for a in (-1,1):
        sphere(n+"_Eye",(a*.14*s,.28*s,.045*s),(.035*s,)*3,"black")
        custom(n+"_Fin",[(0,.05*s,0),(a*.31*s,-.1*s,0),(a*.12*s,-.27*s,0)],[(0,1,2)],"gold")
    with pivot("ACT_Tail",(0,-.33*s,0)):
        custom(n+"_Tail",[(0,0,0),(0,-.32*s,.22*s),(0,-.20*s,0),(0,-.32*s,-.22*s)],[(0,1,2),(0,2,3)],"orange")
def frog(n,s):
    sphere(n+"_Body",(0,0,.19*s),(.27*s,.28*s,.21*s),"green")
    sphere(n+"_Head",(0,.20*s,.24*s),(.27*s,.21*s,.18*s),"lime")
    for a in (-1,1):
        sphere(n+"_Eye",(a*.18*s,.25*s,.37*s),(.10*s,)*3,"amber")
        sphere(n+"_Pupil",(a*.18*s,.33*s,.38*s),(.055*s,.03*s,.06*s),"black")
        with pivot(f"ACT_Leg_{a}_1",(a*.22*s,-.13*s,.18*s)):
            sphere(n+"_Thigh",(a*.09*s,0,0),(.13*s,.15*s,.13*s),"green")
            beam(n+"_Foot",(a*.09*s,0,0),(a*.18*s,.22*s,-.15*s),.06*s,"lime")
def ranger():
    box("Ranger_Boots",(0,0,.08),(.48,.30,.16),"dark")
    for a in (-1,1): limb(f"ACT_Leg_{a}_1",(a*.13,0,.86),.71,.10,"blue",a)
    box("Ranger_Belt",(0,0,.88),(.48,.27,.16),"dark")
    box("Ranger_Jacket",(0,0,1.19),(.49,.28,.52),"teal")
    box("Ranger_Badge",(.13,.15,1.34),(.09,.02,.11),"gold")
    sphere("Ranger_Head",(0,0,1.65),(.15,.14,.19),"cream")
    cylinder("Ranger_Hat",(0,0,1.82),.23,.07,"wood",12)
    for a in (-1,1):
        with pivot(f"ACT_Arm_{a}",(a*.30,0,1.39)):
            beam("Ranger_Sleeve",(0,0,0),(0,0,-.43),.13,"teal")
            sphere("Ranger_Hand",(0,0,-.44),(.08,.07,.10),"cream")
SPECIES={"Deer":lambda:quad("Deer",1.5,"fur",antler=True),
         "Fox":lambda:quad("Fox",.76,"fox",tail=1.4),
         "Squirrel":lambda:quad("Squirrel",.37,"fur","round",1.7),
         "Owl":lambda:bird("Owl",.75,"fur"),
         "Parrot":lambda:bird("Parrot",.62,"green"),
         "Penguin":lambda:bird("Penguin",.85,"dark",flight=False),
         "Butterfly":lambda:insect("Butterfly",.35,"purple"),
         "DesertMoth":lambda:insect("DesertMoth",.29,"cream"),
         "Koi":lambda:fish("Koi",.9),"Frog":lambda:frog("Frog",.45),"Ranger":ranger}
PALETTE["purple"]=("9456bb",0)
def build():
    for name,fn in SPECIES.items():
        c=chunk("WI_"+name);fn()
        for o in c.objects:
            if any(k in o.name for k in ("_Eye","_Pupil","_Feather","_Antenna","_Eyespot","_Badge")):o["detail"]=2
            elif any(k in o.name for k in ("_TailTip","_Clapper","_Paw")):o["detail"]=1
