"""Blender venue fittings, metres. Pendant pivots at ceiling height."""
from pathlib import Path
exec(Path(__file__).with_name('fixtures.py').read_text(encoding='utf8').split('def panel(')[0])
def lamp(name):
    save(name,.003)
def stalk(length):
    roundel(0,0,-.055,.14,.055,'slate')
    roundel(0,0,-length,.023,length,'bronze',10)
def orb(x,y,z,r,c):
    lathe(x,y,[(z-r*cos(i*pi/10),max(.002,r*sin(i*pi/10))) for i in range(11)],c,16)
stalk(.49)
lathe(0,0,[(-.74,.43),(-.69,.42),(-.57,.2),(-.48,.11)],'teal')
roundel(0,0,-.76,.412,.02,'marble')
orb(0,0,-.745,.081,'light')
lamp('Enamel')
stalk(.48)
orb(0,0,-.57,.252,'marble')
roundel(0,0,-.37,.147,.071,'gold')
lamp('Opal')
for k in [-1,1]:
    box(0,.19*k,-.105,1.5,.18,.097,'slate')
    box(0,.19*k,-.136,1.42,.12,.046,'ice')
lamp('TwinTube')
stalk(.36)
for z,r in [(-.4,.21),(-.5,.28),(-.6,.36),(-.7,.44)]:
    roundel(0,0,z,r,.095,'light',8)
    roundel(0,0,z-.014,r+.012,.029,'bronze',8)
lamp('Deco')
stalk(.31)
for j in range(8):
    a=TAU*j/8
    sweep([(r*cos(a),r*sin(a),z,.023) for r,z in [(0,-.3),(.17,-.77),(.53,-.93),(.74,-.77),(.74,-.58)]],'gold',8)
    roundel(.74*cos(a),.74*sin(a),-.61,.086,.2,'cream')
    orb(.74*cos(a),.74*sin(a),-.39,.065,'light')
orb(0,0,-.83,.124,'gold')
lamp('Chandelier')
stalk(.48)
for j in range(12):
    a=TAU*j/12
    beam((0,0,-.56),(.58*cos(a),.58*sin(a),-.48+.23*sin(3*a)),.031,'bronze')
    orb(.58*cos(a),.58*sin(a),-.48+.23*sin(3*a),.109,'light' if j%2 else 'marble')
lamp('Sputnik')
box(0,0,-.07,1.85,.077,.072,'ink')
for i in [-1,0,1]:
    sweep([(i*.64,0,-.06,.085),(i*.64,.084,-.27,.105)],'slate')
    sweep([(i*.64,.084,-.27,.089),(i*.64,.092,-.291,.089)],'marble')
lamp('Track')
stalk(.28)
roundel(0,0,-.9,.31,.62,'light',6)
for j in range(6):
    a=TAU*j/6
    roundel(.31*cos(a),.31*sin(a),-.93,.029,.69,'iron',8)
for z in [-.95,-.31]:roundel(0,0,z,.36,.066,'wood',6)
lamp('Lantern')
stalk(.3)
for j in range(3):
    r=.36+.19*j
    sweep([(r*cos(a*pi/24),r*sin(a*pi/24),-.3-j*.16,.039) for a in range(49)],['ice','pink','light'][j],8)
for j in range(3):
    a=TAU*j/3
    beam((0,0,-.1),(.74*cos(a),.74*sin(a),-.62),.016,'slate')
lamp('Halo')
stalk(.28)
lathe(0,0,[(-.69,.46),(-.47,.29),(-.38,.14),(-.26,.12)],'slate',12)
for j in range(9):
    a=TAU*j/9
    beam((.12*cos(a),.12*sin(a),-.26),(.33*cos(a),.33*sin(a),-.51),.044,'iron')
roundel(0,0,-.73,.42,.04,'light')
lamp('HighBay')
box(0,0,-.082,1.32,.96,.08,'grey')
box(0,0,-.097,1.21,.87,.021,'marble')
for j in range(6):box(j*.2-.5,0,-.12,.014,.89,.026,'ice')
lamp('Clinical')
stalk(.31)
orb(0,0,-.61,.319,'cream')
for j in range(7):
    z=(j-3)*.083
    roundel(0,0,-.62+z,sqrt(.321**2-z*z),.014,'wood')
lamp('RicePaper')
# Projection hemisphere, normals handled by the double-sided screen material
for j in range(96):
    for k in range(28):
        q=[]
        for a,b in [(j,k),(j+1,k),(j+1,k+1),(j,k+1)]:
            u,v=TAU*a/96,pi*b/56
            q.append((cos(u)*cos(v),sin(u)*cos(v),sin(v)))
        solid(q,[(0,1,2,3)],'ink')
save('SkyShell',0)
orb(0,0,0,.081,'pink')
save('Juggle',0)
box(0,0,-.56,1.94,.075,1.12,'ink')
save('Television',.015)
B.ops.wm.save_as_mainfile(filepath=str(base/'AfterHours.blend'))
for ob in B.context.scene.objects:ob.location=(0,0,0)
B.ops.export_scene.gltf(filepath=str(base/'AfterHours.glb'),export_format='GLB',export_apply=True,export_yup=True)