"""Cast concrete and exposed frame details for damaged architecture.
Unit footprint and height allow a kit to fit the bays of the live building.
"""
aggregate=material('Aggregate','827c72',0,.91)
chalky=material('BrokenFace','aaa093',0,.84)
rust=material('Oxide','734737',.18,.8)
for n,outline in enumerate([
    [(-.49,-.48),(.41,-.49),(.49,-.18),(.31,.08),(.44,.39),(.01,.49),(-.46,.43)],
    [(-.46,-.31),(-.34,-.48),(.48,-.43),(.49,.48),(.1,.39),(-.09,.16),(-.48,.11)],
    [(-.47,-.48),(.09,-.49),(.17,-.23),(.45,-.04),(.43,.39),(-.17,.47),(-.48,.29)]
]):
    loft([[(x,y,z) for x,y in outline] for z in [-.093,.051]],aggregate)
    loft([[(x*.98,y*.98,z) for x,y in outline] for z in [.047,.094]],chalky)
    for j in [-.28,-.16,.043,.23]:
        rod((j,-.23,-.012),(j,.49,-.009),.008,rust)
        rod((j,.49,-.009),(j+.042,.569,-.121 if j>0 else .043),.008,rust)
    for k in range(4):rod((-.46,-.28+k*.18,0),(.49,-.28+k*.18,0),.008,rust)
    save("Spall"+str(n),(n*3,-615,0))
for x in [-.09,.09]:
    box(x,0,0,.031,.21,1,steel)
box(0,0,0,.16,.022,1,steel)
for j in [-.37,.37]:
    box(0,0,j,.234,.241,.038,rust)
save("Girder",(10,-615,0))
loft([[(-.32,-.19,-.11),(.31,-.2,-.11),(.12,.24,-.15),(-.24,.11,-.15)],[(-.18,-.19,.17),(.18,-.11,.09),(.036,.14,.16),(-.18,.12,.09)]],chalky)
save("Chip",(13,-615,0))
