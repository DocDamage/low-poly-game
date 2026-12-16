"""New Avalon: exhibition miniatures, sporting equipment and effects."""
import json
from mathutils import Matrix
layouts=json.loads(Path(__file__).with_name('exhibits.json').read_text())
layouts.update(json.loads(Path(__file__).with_name("east_ridge.json").read_text()))
for key,parts in layouts.items():
    for cube,ink,origin,a,b,c in parts:
        mat='Ink'+ink
        if mat not in mats:material(mat,ink)
        first=len(v)
        if cube:box(0,0,0,1,1,1,mat,.06)
        elif key=="climb":
            loft([[(.5*cos(t*pi/4)*cos(q),.5*sin(q),.5*sin(t*pi/4)*cos(q)) for t in range(8)] for q in [-1.44,-.43,.52,1.41]],mat)
        else:rod((0,-.5,0),(0,.5,0),.5,mat,16)
        transform=Matrix([a,b,c]).transposed()
        for j in range(first,len(v)):v[j]=transform@Vector(v[j])+Vector(origin)
    if key in ['climb','parkour']:save('Show'+key,(512 if key=='climb' else 552,-413,0))
    else:prop('Show'+key)
mint=material('Mint','53fcd0')
def hoop(r,t,m,upright=False):
    def point(j):
        a=tau*j/64
        return (r*cos(a),0,r*sin(a)) if upright else (r*cos(a),r*sin(a),0)
    for j in range(64):rod(point(j),point(j+1),t,m,8)
for i,(r,t) in enumerate([(1,.15),(.78,.22),(.32,.083)]):
    hoop(r-t/2,t/2,navy)
    prop("Ring"+str(i))
for i in range(2):
    hoop(39,1.6 if i else .7,grain if i else mint,True)
    if i:
        hoop(42.2,.45,navy,True)
        for j in range(12):
            a=tau*j/12
            rod((37*cos(a),0,37*sin(a)),(41*cos(a),0,41*sin(a)),2.18,paper if j%3 else navy)
    save('Skygate'+str(i),(740+100*i,-100,50))
for i,(r,m) in enumerate([(34,navy),(32,mint),(17,cream),(14,brick),(5,grain)]):
    rod((0,0,.11),(0,0,.17+i*.012),r,m,64)
for s in [-1,1]:
    for x,y in [(35*s,0),(0,35*s)]:
        rod((x,y,0),(x,y,3),.15,navy)
        rod((x,y,3),(x,y,3.3),.31,amber)
save('Landing',(730,-212,0))
for j in range(9):
    def cell(x,r):return [(x,1.19*cos(k*pi/8),4.15-x*x*.092+r*sin(k*pi/8)) for k in range(16)]
    x=(j-4.5)*.75
    loft([cell(x,.22),cell(x+.375,.372),cell(x+.75,.22)],[navy,mint,cream,brick,grain,brick,cream,mint,navy][j])
for j in range(10):
    x=(j-4.5)*.75
    for s in [-1,1]:rod((math.copysign(.25,x),0,0),(x,.78*s,3.99-x*x*.092),.011,navy)
prop('Canopy')
box(0,-.22,.25,.37,.24,.49,navy,.065)
box(0,-.35,.26,.32,.055,.33,grain,.025)
for s in [-1,1]:box(s*.13,-.018,.25,.05,.38,.5,navy,.018)
prop('Harness')
for j,m in enumerate([grain,mint]):
    for k,(z,r,h,r2,col) in enumerate([(-.175,.98,.75,.75,navy),(.55,.72,.8,.48,m),(1.35,.48,.3,.4,paper),(1.62,.41,1,.16,brick)]):
        loft([[(a*cos(t*pi/8),a*sin(t*pi/8),b) for t in range(16)] for a,b in [(r,z),(r2,z+h)]],col)
    rod((0,0,2),(0,0,5),.048,navy)
    box(.9,0,4.42,1.8,.1,1.1,m)
    prop('Buoy'+str(j))
rod((0,0,-.32),(0,0,.32),.26,grain,16)
prop("Spool")
loft([[(r*cos(t*pi/6),r*sin(t*pi/6),z) for t in range(12)] for r,z in [(.635,-.145),(.44,.019),(.25,.106),(.025,.154)]],paint)
prop("Umbrella")
for name,r,m in [('Puff',.5,cream),('Foam',1,paper),('Bubble',.028,glass),('Flash',.48,mint),('Orange',.094,amber),('Grip',.5,steel)]:
    loft([[(r*cos(a)*cos(t*pi/6),r*cos(a)*sin(t*pi/6),r*sin(a)) for t in range(12)] for a in [-1.55,-1,-.52,0,.52,1,1.55]],m)
    if name=='Orange':rod((0,0,.084),(.042,0,.105),.014,leaf)
    prop(name)
box(-.082,0,0,.211,.037,.043,grain)
prop('Knob')
box(0,-.042,0,.041,.062,.019,rim)
box(0,-.081,0,.058,.027,.036,navy)
prop('Ignition')
box(0,0,0,1,.21,.003,black)
prop('Tread')
for s in [-1,1]:
    for j in range(4):rod((s*6,0,j*.72),(s*6,0,(j+1)*.72),.16,mint if j%2==0 else navy)
prop('Raceposts')
for j in range(32):prism(j*.5-7.75,0,-.1,.486,8,.2,teak)
for j in range(-4,5):rod((j,-1,0),(j,-1,1.16),.057,clay)
rod((-7,-1,1.04),(7,-1,1.04),.071,teak)
for i in range(10):box(-9+i*2,-9,0,1.61,1.5,1+i%3,steel,.36)
prop('Wharf')
# Tower, springboard, slalom jump and wearable harnesses.
box(0,14,-50.64,6.8,7.6,.48,navy)
for s in [-1,1]:
    for y in [12,16]:
        rod((s*2.5,y,-59),(s*2.5,y,-3),.29,navy,8)
        for j in range(6):
            z=-51+j*8
            rod((s*2.5,y,z),(-s*2.5,y,z+8),.144,paint)
            rod((s*2.5,12,z),(s*2.5,16,z+8),.12,rim)
    rod((s*1.62,12,-16),(s*1.62,.5,-3.1),.22,grain)
    rod((s*1.6,.4,-3),(s*1.6,.4,.15),.08,brick)
    for y in [10,7,4,1]:rod((s*1.62,y,-2.8),(s*1.62,y,-1.8),.064,navy)
    rod((s*1.62,.4,-1.8),(s*1.62,12,-1.8),.077,grain)
box(0,14,-3.06,6.1,5.6,.52,brick)
box(0,6,-3.02,3.6,12.8,.44,navy)
box(0,-.16,-2.8,3.6,.48,.06,grain)
for i in range(5):box(0,i*2+1,-2.78,.42,.22,.05,paper)
rod((-1.72,.4,0),(1.72,.4,0),.123,brick)
save("Tower",(352,-355,60))
loft([[(-4.5,y,-.09),(4.5,y,-.09),(4.5,y,h),(-4.5,y,h)] for y,h in [(-8,0),(0,1.6)]],navy)
for s in [-1,1]:
    rod((s*4.22,-8,0),(s*4.22,0,1.6),.135,brick)
    for y in [-6,-4,-2]:rod((s*2.45,y-.7,(y+7.3)*.2),(0,y+.6,(y+8.6)*.2),.121,grain)
box(0,-.13,.66,9,.32,1.45,brick)
prop("Ramp")
for rescue in [False,True]:
    for s in [-1,1]:box(s*.112,0,.28,.08,.286,.4,brick if rescue else grain,.026)
    if rescue:
        box(0,0,.25,.345,.31,.32,brick,.057)
        for z in [.16,.29]:box(0,0,z,.354,.325,.046,paper)
    prop('Vest' if rescue else 'Straps')
box(0,0,.05,.36,.28,.09,navy,.023)
prop("Belt")
box(0,0,0,.43,.33,.09,navy,.03)
box(-.12,-.18,-.05,.13,.1,.17,grain,.02)
box(-.12,-.18,.04,.15,.12,.034,paper)
prop("Chalk")
box(0,0,1.8,6.4,.32,3.6,navy)
box(0,-.18,1.82,6.2,.05,3.37,steel)
for i in range(5):box(-2.4+1.2*i,-.23,1.8,.07,.07,3.37,brick)
prop('Muralframe')
for s in [-1,1]:rod((s*1.2,0,3.8),(0,0,2.9),.166,mint)
prop("Arrow")
cab=material("Cabinet vinyl","1b2038")
box(0,0,.52,1.38,1.05,1.04,cab,.085)
box(0,.182,1.51,1.36,.76,1.02,seal,.063)
box(0,-.311,1.026,1.44,.69,.112,black,.07)
box(0,.018,2.105,1.456,1.087,.33,cab,.054)
for side in [-1,1]:
    box(.677*side,.142,1.516,.078,.91,.95,cab)
    box(.079*side,-.54,.59,.126,.083,.255,tire)
    box(.079*side,-.59,.68,.07,.014,.052,amber)
    for j in range(4):box(side*.421,-.534,.212+.047*j,.198,.02,.016,tire)
rod((-.336,-.424,1.075),(-.336,-.424,1.26),.029,rim,10)
rod((.103,-.482,1.084),(.103,-.482,1.135),.052,paper,12)
prop("Cabinet")
for side in [-1,1]:
    box(.677*side,-.32,1.516,.032,.018,.95,mint)
    box(.563*side,-.536,.49,.036,.021,.745,mint)
box(0,-.536,2.259,1.35,.014,.02,mint)
box(0,-.596,.938,1.38,.032,.034,mint)
rod((-.336,-.424,1.21),(-.336,-.424,1.318),.069,mint,12)
for j in [1,2]:rod((.103+.135*j,-.482+.047*j,1.084),(.103+.135*j,-.482+.047*j,1.135),.052,mint,12)
prop("Neon")
loft([[(590*cos(a)*cos(t*pi/32),590*cos(a)*sin(t*pi/32),590*sin(a)) for t in range(64)] for a in [-pi*.49999+i*pi*.99998/32 for i in range(33)]],navy)
save("Horizon",(-1480,0,0))
