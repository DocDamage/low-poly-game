"""Detailed monument sections. Blender +Y is the direction of travel."""
def reset_section():
    verts.clear();faces.clear();ids.clear();blocks.clear()

def pyramid_gallery():
    reset_section()
    # Horizontal run 42 m, 21 m rise. Separate slabs at both changes of grade.
    for a,b in [(-35.5,-19.5),(-19.5,22.5),(22.5,35.5)]:
        box(0,(a+b)*.5,-.17,10,b-a,.34,'stone')
    for side in [-1,1]:
        solid_box(2.9*side,-27.5,4.15,16,4,'stone')
        solid_box(3.6*side,1.5,4.92,42,8.6,'sand')
        solid_box(3.83*side,29,2.4,13,5.82,'brick')
        for j in range(7):
            box(side*(1.25-.092*j),1.5,2.8+j*.87,.26,42,.87,'stone' if j%2 else 'sand')
        for j in range(28):
            y=-18.75+j*1.5
            box(side*.94,y,.25,.46,1.46,.5,'stone')
            box(side*1.02,y,.515,.14,.31,.04,'iron')
        for j in range(5):
            box(side*2.56,29,.57+j*1.14,.13,12.99,1.12,'brick' if j%2 else 'iron')
    box(0,-27.5,3.5,3,16,.51,'stone')
    box(0,1.5,8.55,3,42,.38,'sand')
    box(0,29,5.91,6,13,.44,'iron')
    # Seal both changes in vault height above the entrances.
    box(0,-19.5,6.06,3.5,.44,5.76,'stone')
    box(0,22.5,6.84,4,.45,4.14,'brick')
    box(0,35.5,2.93,6,.35,5.86,'brick')
    solid_box(0,33.7,2.3,1,.97,'iron')
    for s in [-1,1]:
        box(s*1.07,33.7,1.06,.16,1,.22,'brick')
        box(0,33.7+.42*s,1.06,2.24,.16,.22,'brick')
    for j in range(12):
        y=-17+j*3.32
        box(-1.08,y,1.56,.17,.5,.29,'light')
    for i,(x,y,z) in enumerate(verts):verts[i]=(x,y,z+max(0,min(21,(y+19.5)*.5)))

def mausoleum():
    # Two storeys of radiating arched niches surround a 24-foot-sided octagon.
    for j in range(8):
        a=j*pi/4
        def pos(u,v):return (u*cos(a)-v*sin(a),u*sin(a)+v*cos(a))
        for t in [-1,1]:
            x,y=pos(8.83,t*2.63)
            pillar(x,y,.77,16,'marble')
            for z in [0,8]:
                box(x,y,4+z,1.5,2.09,8,'cream',a)
                box(x,y,7.81+z,1.67,2.13,.26,'ink',a)
        for z in [0,8]:
            box(*pos(8.83,0),z+7.32,1.52,3.5,1.36,'marble',a)
            for i in range(12):
                def pt(k):return (*pos(8.03,1.72*cos(k*pi/12)),z+4.15+2.54*sin(k*pi/12))
                beam(pt(i),pt(i+1),.21,'teal')
        # Radial partitions with openings into the surrounding ambulatory.
        angle=a+pi/8
        for r in [10,10.8,11.6,12.4]:
            x=r*cos(angle);y=r*sin(angle)
            solid_box(x,y,.8,.8,8,'marble')
        if j!=6:
            for i in range(-5,6):
                x,y=pos(4.25,i*.31)
                box(x,y,1.04,.1,.12,2.08,'marble',a)
                box(x,y,1.16,.16,.16,.21,'teal',a)
                blocks.append([x,-y,.13,.13])
            box(*pos(4.25,0),2.11,.29,3.58,.15,'gold',a)
    for x in [0,-2.14]:
        solid_box(x,0,1.27,2.31,.42,'marble')
        box(x,0,.71,.84,1.9,.61,'cream',0,.83)
        for j in range(7):box(x,.23*(j-3),1.03,.39,.08,.05,'teal')

def parthenon():
    reset_section()
    box(0,0,-.21,31,69.5,.42,'marble')
    box(0,0,11.28,31,69.5,.59,'sand')
    for s in [-1,1]:
        for j in range(8):pillar((j-3.5)*4.17,33.1*s,.89,11,'cream')
        for j in range(1,16):pillar(s*14.595,(j-8)*4.1375,.89,11,'cream')
        solid_box(10*s,0,.77,48,11,'sand')
        for y in [-24,24]:solid_box(6*s,y,8,.71,11,'sand')
        for j in range(10):pillar(s*7,-20+j*2.82,.52,11,'cream')
        for j in [14,20]:pillar(s*4.2,j,.68,11,'marble')
        for j in range(3):pillar(s*(2+j*2.5),7.7,.52,11,'cream')
        solid_box(s*5.89,10,8.1,.72,11,'sand')
        box(s*5.89,10,5.5,8.15,.83,.42,'gold')
    for j in range(9):box(0,-29+j*7.25,10.92,29,.4,.41,'wood')
    for x in [-1.41,1.41]:box(x,0,.02,.09,68,.03,'gold')