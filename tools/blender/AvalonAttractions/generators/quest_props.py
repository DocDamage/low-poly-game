"""Reusable story-specific props, physically modelled at human scale."""
from core import *
def tag():
    box("Meridian_Tag",(0,0,.025),(.18,.32,.05),"steel")
    box("Meridian_Inset",(0,0,.053),(.14,.24,.008),"dark")
    for i in range(4):box("Tag_Trace",(-.055+i*.035,0,.059),(.012,.16,.005),"gold",detail=1)
    cylinder("Tag_Rivet",(0,.135,.057),.021,.015,"gold",12)
def logbook():
    box("Logbook_Back",(0,0,.018),(.22,.31,.036),"wood")
    box("Logbook_Pages",(0,0,.052),(.205,.293,.04),"cream")
    box("Logbook_Cover",(0,0,.081),(.222,.312,.018),"fabric")
    box("Logbook_Spine",(-.108,0,.055),(.032,.32,.09),"wood")
    for i in range(4):box("Page_Lines",(.06,.03-i*.035,.092),(.12,.008,.003),"gold",detail=1)
    box("Logbook_Latch",(.102,0,.07),(.045,.035,.055),"gold")
def transmitter():
    box("Transmitter_Case",(0,0,.07),(.26,.40,.14),"dark")
    box("Transmitter_Display",(0,.084,.145),(.18,.12,.012),"cyan")
    for i in range(4):cylinder("Radio_Dial",(-.08+i*.052,-.085,.15),.019,.022,"steel",12,detail=1)
    beam("Radio_Antenna",(-.10,.17,.10),(-.10,.29,.38),.024,"steel")
    for i in range(3):box("Radio_Vent",(0,-.16+i*.017,.145),(.18,.008,.01),"steel",detail=1)
def schematic():
    box("Schematic_Sheet",(0,0,.009),(.42,.30,.018),"blue")
    for i in range(5):
        for j in range(3):
            box("Schematic_Grid",(i*.07-.14,j*.08-.08,.019),(.045,.003,.003),"light",detail=1)
    for r,d in ((.09,0),(.048,1)):
        for k in range(16):
            a=k*math.tau/16
            b=(k+1)*math.tau/16
            beam("Gear_Diagram",(r*math.cos(a)+.10*d,r*math.sin(a),.022),(r*math.cos(b)+.10*d,r*math.sin(b),.022),.008,"white")
    for s in (-1,1):cylinder("Schematic_Roller",(s*.21,0,.026),.026,.31,"wood",12,"Y")
def capsule():
    cylinder("Capsule_Shell",(0,0,.10),.10,.51,"steel",20,"Y")
    for y in (-.24,.24):cylinder("Capsule_End",(0,y,.10),.12,.055,"gold",20,"Y")
    for y in (-.14,.14):cylinder("Capsule_Band",(0,y,.10),.105,.035,"dark",20,"Y")
    box("Capsule_Lock",(0,0,.20),(.13,.09,.04),"gold")
def vial():
    cylinder("Vial_Base",(0,0,.025),.067,.05,"steel",16)
    cylinder("Vial_Glass",(0,0,.16),.058,.24,"glass",20)
    cylinder("Vial_Specimen",(0,0,.11),.048,.12,"cyan",16)
    cylinder("Vial_Cap",(0,0,.30),.073,.06,"dark",16)
    for i in range(5):box("Vial_Grip",(.069*math.cos(i*math.tau/5),.069*math.sin(i*math.tau/5),.30),(.014,.014,.058),"steel",detail=1)
def tablet():
    box("FieldTablet_Housing",(0,0,.025),(.24,.34,.05),"dark")
    box("FieldTablet_Screen",(0,0,.055),(.205,.285,.008),"teal")
    for i in range(7):box("Reading_Bar",(-.072+i*.023,-.04,.063),(.014,.05+i*.019,.008),"cyan",detail=1)
    box("FieldTablet_Button",(0,-.148,.055),(.04,.012,.012),"steel")
PROPS={"AccessTag":tag,"EngineerLog":logbook,"Transmitter":transmitter,
       "Schematic":schematic,"TimeCapsule":capsule,"Vial":vial,"Tablet":tablet}
def build():
    for name,fn in PROPS.items():chunk("QP_"+name);fn()
