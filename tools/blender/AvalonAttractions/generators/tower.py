"""180 m clock tower, ring decks, working express lift, furnished museum and workroom."""
from core import *
from architecture import table,seat,cabinet,rail
def ring(n,z,w=20,inner=12):
    t=(w-inner)/2; c=(w+inner)/4
    for s in (-1,1):
        box(n+"_Deck",(s*c,0,z-.2),(t,w,.4),"concrete",True)
        box(n+"_Deck",(0,s*c,z-.2),(inner,t,.4),"concrete",True)
        # inner edge guard rails, leave lift opening on east edge
        for a,b in [((-inner/2,s*inner/2,z),(inner/2,s*inner/2,z))]:
            rail(n,a,b)
    rail(n,(-inner/2,-inner/2,z),(-inner/2,inner/2,z))
def build():
    chunk("CT_BaseMuseum")
    box("CT_Plaza",(0,0,-.5),(44,44,1),"concrete",True)
    box("CT_LobbyFloor",(0,0,.1),(20,20,.2),"white",True)
    marker("CT_Entry",(0,-15,0))
    sign("CT_Entrance","CHRONOS TOWER",(0,-10.6,4.0),.75)
    for x in (-6,6):
        cabinet("CT_TicketDesk",x,-6,.2,3)
        table("CT_MuseumDisplay",x,2,.2,"gold")
        seat("CT_MuseumChair",x,3,.2)
    for i in range(5):
        x=-8+i*4
        box("CT_ExhibitPlinth",(x,8,.7),(1.6,1.2,1.1),"dark",True)
        cylinder("CT_HistoricClock",(x,8,2.0),.72,.3,"gold",20,"Y")
    chunk("CT_StoneFrame")
    for z in range(0,168,12):
        w=20
        for s in (-1,1):
            for t in (-1,1):
                box("CT_Buttress",(s*9.8,t*9.8,z+6),(.95,.95,12),"rock",True)
                box("CT_Trim",(s*10.25,t*10.25,z+11.8),(1.45,1.45,.55),"gold",detail=1)
        # open architecture with tall Gothic-style lancet openings, no invisible door walls
        for s in (-1,1):
            for u in (-7,-3,3,7):
                if z==144: continue
                box("CT_Mullion",(u,s*10,z+6),(.55,.55,12),"rock",True)
                box("CT_Mullion",(s*10,u,z+6),(.55,.55,12),"rock",True)
            box("CT_BeltCourse",(0,s*10,z+11.7),(20,.8,.6),"rock2",True)
            box("CT_BeltCourse",(s*10,0,z+11.7),(.8,20,.6),"rock2",True)
    chunk("CT_Galleries")
    for z in range(12,169,12):
        ring(f"CT_Level_{z:03d}",z)
        sign("CT_LevelSign",f"LEVEL {z:03d} M",(8,-7,z+2.1),.4)
        marker(f"CT_Stop_{z:03d}",(8,0,z))
        if z in (12,36,72,120,156):
            cabinet("CT_ServiceBench",-8,4,z,2.7)
            table("CT_Worktable",-8,-4,z)
            seat("CT_WorkSeat",-8,-3,z)
    chunk("CT_LiftAndRoof")
    # inner lift shaft on east, aligns with ring deck, stops 0-168
    for y in (-1.8,1.8):
        box("CT_LiftGuide",(4.5,y,84),(.18,.18,168),"steel")
    with pivot("MOVE_CT_Lift",(4.5,0,.38)):
        box("CT_LiftPlatform",(0,0,0),(3.2,3.4,.35),"steel",True)
        for s in (-1,1):
            box("CT_LiftRail",(0,s*1.65,.6),(3.2,.14,1.2),"gold",True)
    box("CT_ObservationRoof",(1.5,0,174),(17,20,.5),"rock",True)
    for s in (-1,1):
        for t in (-1,1): beam("CT_SpireRib",(s*9,t*9,174),(0,0,180),.42,"gold")
    cylinder("CT_SpireFinial",(0,0,179.7),.22,.6,"gold",12)
    marker("CT_RoofJump",(0,9,174.25))
    from architecture import bridge
    bridge("CT_RoofStair",(-8,-8,168),(-8,8,174.25),2.5)
    bridge("CT_RoofLanding",(-8,8,174.25),(-5.8,8,174.25),2.5)
