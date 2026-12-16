"""Blender fittings for Quad, in room coordinates. Local -Y faces the class."""
walnut=mat('Carved walnut','643822')
slate=mat('Honed slate','183d38')
dust=mat('Chalk traces','31554d')
bluechalk=mat('Blue chalk','97d7eb')
rose=mat('Rose chalk','ff9a83')
brass=mat('Antique brass','d2a346')
def lettering(word,x,z,height,c,y=7.494):
    curve=bpy.data.curves.new('School lettering','FONT')
    curve.body=word
    curve.align_x='CENTER'
    curve.align_y='CENTER'
    curve.size=height
    curve.resolution_u=3
    obj=bpy.data.objects.new('School lettering',curve)
    scene.collection.objects.link(obj)
    bpy.context.view_layer.update()
    mesh=obj.to_mesh()
    mesh.calc_loop_triangles()
    put([(x+p.co.x,y,z+p.co.y) for p in mesh.vertices],[tuple(t.vertices) for t in mesh.loop_triangles],c)
    obj.to_mesh_clear()
    bpy.data.objects.remove(obj,do_unlink=True)
    bpy.data.curves.remove(curve)
def mark(a,b,c=chalk,r=.012):
    rod((a[0],7.49,a[1]),(b[0],7.49,b[1]),r,c,5)
def stroke(points,c=chalk,r=.012):
    for a,b in zip(points,points[1:]):mark(a,b,c,r)
def ellipse(x,z,w,h,c):
    stroke([(x+w*cos(i*tau/36),z+h*sin(i*tau/36)) for i in range(37)],c)
def chalkboard(subject):
    box(0,7.71,2.59,10.6,.28,3.34,walnut,.055)
    for x,w in [(-3.55,3.25),(0,3.62),(3.55,3.25)]:
        box(x,7.55,2.59,w,.09,3.03,slate)
        for s in [-1,1]:
            box(x+s*w/2,7.48,2.59,.05,.06,3.07,brass)
            box(x,7.48,2.59+s*1.53,w,.06,.042,brass)
        for j in range(12):
            a=x+.97*sin(j*4)
            b=1.4+2.35*(j%7)/7
            rod((a,7.502,b),(a+.23,7.502,b+.015),.006,dust)
    for z in [.92,4.26]:
        box(0,7.48,z,10.77,.27,.13,wood,.03)
        box(0,7.334,z,10.62,.04,.028,brass)
    box(0,7.29,1.01,10.54,.4,.08,walnut)
    box(0,7.09,1.056,10.54,.06,.1,wood)
    for i,c in enumerate([chalk,bluechalk,yellow,rose,chalk]):
        rod((i*.32-1,7.21,1.08),(i*.32-.78,7.22,1.08),.025,c,9)
    for x in [2.25,-3.9]:
        box(x,7.25,1.1,.42,.19,.09,lead)
        box(x,7.25,1.16,.42,.19,.06,wood)
    topic,formula,note=[
        ('OPTICS','n = c / v','Refraction'),('NATURAL HISTORY','A  >  B  >  C','Stratigraphy'),
        ('ASTRONOMY','P²  /  a³  =  k','Orbital period'),('ECOLOGY','N = K / 2','Carrying capacity'),
        ('FLUID DYNAMICS','A1 v1 = A2 v2','Continuity'),('ACOUSTICS','f = v / 2L','Standing waves')][subject]
    lettering('FAIL   /   0'+str(subject+1),-3.56,3.66,.25,yellow)
    lettering(topic,-3.56,3.13,.299,chalk)
    mark((-4.81,2.84),(-2.34,2.86),bluechalk)
    lettering(note,-3.56,2.35,.29,bluechalk)
    lettering(formula,-3.56,1.77,.34,chalk)
    lettering('FIELD NOTES',3.55,3.65,.29,yellow)
    for i,s in enumerate(['01    Observe','02    Measure','03    Compare','04    Explain']):
        lettering(s,3.53,3.12-.5*i,.27,chalk)
    if subject==0:
        stroke([(-.84,1.7),(-.08,3.6),(.68,1.7),(-.84,1.7)])
        mark((-1.63,2.31),(-.5,2.54))
        for i,c in enumerate([rose,yellow,lime,bluechalk]):
            stroke([(-.5,2.54),(.32,2.59-i*.054),(1.61,2.94-i*.32)],c,.021)
    if subject==1:
        for j,c in enumerate([yellow,rose,bluechalk,chalk]):
            stroke([(-1.47+i*.14,1.59+j*.53+.15*sin(i*.36+j*.23)) for i in range(22)],c)
        stroke([(.59+.019*i*cos(i*.37),2.48+.019*i*sin(i*.37)) for i in range(33)],chalk)
    if subject==2:
        for i,c in enumerate([bluechalk,rose,yellow]):
            ellipse(0,2.53,.61+.45*i,.33+.29*i,c)
            ellipse(.61+.45*i,2.53,.07,.07,chalk)
        ellipse(-.22,2.53,.154,.154,yellow)
    if subject in [3,5]:
        stroke([(-1.45,3.68),(-1.45,1.5),(1.48,1.5)])
        for j,c in enumerate([yellow,bluechalk]):
            stroke([(-1.44+i*.048,2.5+.81*(math.tanh((i-24-j*11)*.12) if subject==3 else sin(i*pi/60*(2+j)))) for i in range(61)],c)
    if subject==4:
        for j in range(-3,4):
            stroke([(-1.52+i*.1,2.6+j*(.13+.18*cos(i*pi/30)**2)) for i in range(31)],bluechalk if abs(j)<3 else chalk)
    save('LectureSlate'+str(subject))
for i in range(6):chalkboard(i)
# Registrar office. Recessed cubbies with envelopes, clock and a brass header.
box(0,7.75,2.45,10,.28,3.31,walnut)
lettering('F A I L     /     S T U D E N T    S E R V I C E S',0,3.68,.37,cream)
for i,title in enumerate(['REGISTRAR','BURSAR','ADVISER']):
    x=(i-1)*3.15
    lettering(title,x,3.08,.249,yellow)
    for j in range(4):
        box(x,7.35,1.19+j*.46,2.91,.62,.058,wood)
        for k in range(4):
            box(x+(k-1.5)*.7,7.33,1.37+j*.46,.57,.37,.23,[cream,brick,lead][(k+j)%3])
            box(x+(k-1.5)*.7,7.136,1.37+j*.46,.26,.025,.062,chalk)
save('Registrar')
