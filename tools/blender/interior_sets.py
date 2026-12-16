"""Twelve-metre room kit and shop fittings. Front wall is south."""
box(0,0,-.1,12,12,.2,teak)
prop("Subfloor")
for tiled in [False,True]:
    for j in range(-11,12):
        prism(j*.5,0,.002,.012,12,.004,clay)
        if tiled:prism(0,j*.5,.002,12,.012,.004,clay)
        else:
            for k in range(-2,2):prism(j*.5+.25,-k*3-math.fmod(j,3)*.65,.003,.49,.012,.004,clay)
    prop('Tile' if tiled else 'Plank')
box(0,0,4.1,12,12,.2,cream)
for s in [-1,1]:
    box(0,6*s,2,12,.18,4,cream)
    box(s*5.92,0,3.62,.2,12,.76,cream)
    for y in [-4.9,0,4.9]:box(s*5.92,y,2.16,.2,2.04,2.18,cream)
prop("Plaster")
for s in [-1,1]:
    box(0,5.88*s,.5,12,.1,1,navy)
    for x in range(-11,12):box(x*.5,5.816*s,.54,.057,.05,.83,navy)
    box(s*5.92,0,.55,.2,12,1.1,navy)
    for y in [-5.45,.08,5.45]:box(s*5.74,y,2,.22,.22,4,navy)
prop("Wainscot")
for s in [-1,1]:
    box(0,5.81*s,1.03,12,.14,.08,teak)
    box(0,5.8*s,.1,12,.1,.2,navy)
    box(s*5.74,0,3.89,.12,12,.139,teak)
    for y in [-2.46,2.46]:
        x=s*5.81
        box(x,y,1.1,.46,3.18,.12,cream)
        box(x,y,3.23,.3,3.18,.14,navy)
        for off in [-1.49,0,1.49]:box(x,y+off,2.17,.13,.08,2.16,navy)
        box(x,y,2.74,.13,3,.06,navy)
        box(x-s*.061,y,2.13,.042,.15,.053,grain)
prop('Casement')
for j in range(-11,12):box(j*.5,0,3.91,.105,11.8,.17,teak)
box(0,3.32,.52,8.6,.84,1.04,navy)
for k in range(-22,23):box(k*.189,2.88,.55,.14,.05,.88,teak)
box(0,3.32,1.06,8.92,1.12,.14,teak,.046)
box(0,2.82,.94,8.66,.03,.036,amber)
rod((-4.31,2.7,.173),(4.31,2.7,.173),.035,grain,10)
for x in [-4,-2,0,2,4]:rod((x,2.7,.173),(x,2.94,.173),.03,grain)
prop('Dining')
for k in range(2):
    for j in range(-20+k,21,2):box(j*.26,5.74,1.95,.19,.13,3.9,teak)
    prop('Lath'+str(k))
box(0,5.7,2.18,5.6,.22,2.35,teak,.043)
box(0,5.55,2.18,5.4,.09,2.16,material('Blackboard','174c42'))
box(0,5.41,1.09,5.56,.28,.08,teak)
for k in range(3):
    rod((-1.76+k*.22,5.36,1.16),(-1.6+k*.22,5.36,1.16),.026,paper)
    for j in range(4):box(1.37+j*.23,5.45,1.66+k*.245,.16,.02,.15,cream if k%2 else grain)
prop("Schoolboard")
box(0,5.66,2.68,7.46,.19,1.25,paint,.077)
box(-2.87,5.53,2.66,.7,.05,.19,paper)
box(-2.87,5.53,2.66,.19,.05,.7,paper)
box(0,3.44,.55,5.45,.86,1.1,paint,.146)
box(0,3.44,1.14,5.63,1,.1,paper,.045)
for j in range(3):box(0,2.99,.24+j*.11,5.45,.04,.035,paper)
prop("Reception")
# South branch of the river. Contours follow the open ground west of the bank.
rows=[(-393,98,111,124),(-386,81,113,133),(-375,72,116,137),(-361,65,114,138),(-348,60,111,136),(-335,62,114,135),(-321,66,116,134),(-309,74,114,131),(-299,89,111,126),(-293,102,110,119)]
def pathline(row):
    z,l,x,r=row
    return [(a,-z,.035) for a in [l,l*.55+x*.45,x-2.1,x-1,x+1,x+2.1,r]]
for j in range(len(rows)-1):
    a=pathline(rows[j])
    b=pathline(rows[j+1])
    for k,m in enumerate([leaf,fern,grain,teak,grain,fern]):
        panel([a[k],a[k+1],b[k+1],b[k]],m)
    for k in [0,1,5]:
        for p in range(13):
            t=(p+.4)/13
            frac=[.17,.46,.28,.75,.82][p%5]
            mid=Vector(a[k]).lerp(Vector(b[k]),t).lerp(Vector(a[k+1]).lerp(Vector(b[k+1]),t),frac)
            for s in [-1,1]:
                for q in range(3):
                    root=mid+Vector((s*.22,q*.17,0))
                    panel([root,root+Vector((.11,.09,0)),root+Vector((s*.24,.08,q*.136+.18))],leaf if q%2 else fern)
save("Meadow",(100,-1000,0))
