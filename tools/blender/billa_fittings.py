from pathlib import Path
import json,random
collection_name='locations'
exec(Path(__file__).with_name('model_tools.py').read_text())
from mathutils import noise
random.seed(41)
R=random.uniform
def m(k,c):return material(k,c,0,.8)
wood,dark,deck,pale,linen,aqua,melon,leaf,lime,forest,sand,gold,reed,straw,shade,sky=[m(k,c) for k,c in zip('Iroko Ironwood Teak Ash Linen Marine Papaya Frond Lime Grove Coral Brass Pandanus Straw Woven Reef'.split(),'8a482b 492920 ad6a42 bc8150 fff4da 008c94 fa6944 3b823a 80b944 175e44 e9c794 eab353 c89150 e1ad64 995d35 37cec6'.split())]
def disk(x,y,z,r,h,c,n=16):rod((x,y,z),(x,y,z+h),r,c,n)
def oval(x,y,z,w,d,h,c):
    loft([[(x+w*cos(q)*cos(i*tau/12),y+d*cos(q)*sin(i*tau/12),z+h*sin(q)) for i in range(12)] for q in [-1.45,-.55,0,.68,1.45]],c)
def slab(x,y,z,w,d,h,c):
    loft([[(x+i*w/2,y+j*d/2,z+k*h/2) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]] for k in [-1,1]],c)
def plank(x,y,z,w,d):
    n=round(d/.24)
    for i in range(n):slab(x,y-d/2+(i+.5)*d/n,z-.09,w,d/n-.007,.18,pale if i%6==0 else deck)
def roof(w,d,h,rise):
    def row(t,lip):
        a=w*(1-t)+.36*t+lip
        b=d*(1-t)+1.42*t+lip
        return [(x*a,y*b,h+rise*t+.28*t*t) for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    for i in range(11):loft([row(i/11,.14),row((i+1)/11,.04)], [shade,reed,reed,straw,reed][i%5])
    rod((0,-1.62,h+rise+.26),(0,1.62,h+rise+.26),.28,shade)
    for x in [-1,1]:
        for y in [-1,1]:rod((w*x,d*y,h),(.34*x,1.4*y,h+rise+.3),.105,straw)
        for j in range(81):
            t=(j-40)/40
            for a,b in [(x*w,t*d),(t*w,x*d)]:
                panel([(a-.09,b-.09,h+.06),(a+.09,b+.09,h+.06),(a*1.025,b*1.025,h-R(.06,.25))],random.choice([reed,shade,straw]))
def lounger(x,y,z,c):
    box(x,y,z+.28,.84,2,.14,wood)
    box(x,y,z+.4,.81,1.93,.16,linen,.055)
    box(x,y-.51,z+.5,.83,.36,.06,c)
    box(x,y+.61,z+.57,.71,.39,.21,c,.08)
    for i in [-.32,.32]:
        for j in [-.73,.73]:slab(x+i,y+j,z+.14,.11,.11,.28,dark)
def post(x,y,z,h):
    disk(x,y,z,.13,h,dark,8)
    for t in [.21,h-.25]:disk(x,y,z+t,.146,.13,reed,8)
def counter(w):
    box(0,0,1.84,w,.91,1.1,wood)
    for j in range(-int(w*4),int(w*4)):slab(j*.12,-.47,1.82,.085,.07,.93,deck)
    box(0,0,2.42,w+.25,1.12,.12,linen)
    for i in [-1,1]:
        disk(i*(w/2-.3),0,2.48,.17,.28,aqua)
        for j in range(6):oval(i*(w/2-.3)+.17*sin(j),.16*cos(j),2.81,.12,.11,.14,melon if j%2 else lime)
def villa(c):
    plank(0,1,1.3,9,13)
    plank(0,-7.6,1.3,2,4.4)
    for i in [-1,1]:
        for j in [-5,-2,2,5,7.2]:post(i*4.18,j,-1,2.3)
        for j in [-3.75,0,3.75]:post(i*3.72,j,1.3,3.3)
        slab(i*3.72,0,2.8,.16,7.5,3,linen)
        for j in range(-15,16):slab(i*3.84,j*.23,2.9,.14,.12,3.1,wood)
        for j in [-3.75,3.75]:
            slab(i*2.77,j,2.81,1.84,.15,3,deck)
            slab(i*1.84,j,2.81,.12,.24,3.1,dark)
            for k in range(4):slab(i*(2.1+k*.39),j,2.9,.055,.2,3,wood)
        for j in [-9.2,-7,-5,4.1,5.5,7.3]:post(i*(.95 if j<0 else 4.32),j,1.3,1)
        for x,y,d in [(.95,-7.25,4.5),(4.32,5.7,3.4)]:slab(i*x,y,2.29,.1,d,.1,wood)
        for y in [-3.75,3.75]:slab(0,y,4.23,7.6,.26,.26,dark)
    # Glazed side panels, carved transoms and a woven mat.
    for side in [-1,1]:
        for y in [-1.95,1.95]:
            slab(3.97*side,y,2.99,.07,2.46,1.91,glass)
            for k in [-1,1]:
                slab(4.02*side,y+k*1.22,2.99,.11,.12,2.1,dark)
                slab(4.02*side,y,2.99+k*.98,.13,2.5,.12,dark)
            slab(4.02*side,y,2.99,.09,.09,2,dark)
        for i in range(12):
            x=-1.8+i*.3
            rod((x,side*3.76,4.1),(x+.15,side*3.76,3.82),.033,pale)
            rod((x+.15,side*3.76,3.82),(x+.3,side*3.76,4.1),.033,pale)
    slab(.32,0,1.317,2.51,4,.03,reed)
    for j in [-1,1]:
        for k in range(3):slab(.32,j*(1.67+.105*k),1.34,2.52,.061,.019,c)
    roof(4.45,4.55,4.38,3.7)
    box(-2.4,0,1.59,2.27,2.65,.58,wood)
    box(-2.4,0,1.99,2.23,2.64,.36,linen,.11)
    for y in [-.56,.56]:box(-3.04,y,2.24,.56,.96,.23,linen,.09)
    box(-1.76,0,2.19,.65,2.67,.08,c)
    box(2.94,0,1.7,1.14,3.1,.78,c,.13)
    box(3.4,0,2.16,.25,3.1,.87,linen)
    disk(0,0,4.05,.48,.46,reed)
    for x in [-2.8,-1.5]:lounger(x,5.65,1.3,c)
    disk(2.3,5.7,1.3,.12,.7,dark)
    disk(2.3,5.7,2,.71,.09,wood)
    for x in [1.3,3.3]:disk(x,5.7,1.3,.35,.43,reed)
    for x in [-.46,.46]:rod((x,7.6,-.4),(x,7.6,1.95),.05,chrome)
    for i in range(6):rod((-.46,7.61,i*.23),(.46,7.61,i*.23),.043,wood)
templates={}
def template(k):
    ob=finish(k)
    templates[k]=ob.data
    bpy.data.objects.remove(ob,do_unlink=True)
def place(k,x,y,z=0,a=0,s=1):
    ob=bpy.data.objects.new(k,templates[k])
    scene.collection.objects.link(ob)
    ob.location=(x,y,z)
    ob.rotation_euler.z=a
    ob.scale=(s,s,s)
    return ob
for key,col in [('Lagoon',aqua),('Hibiscus',melon)]:
    villa(col)
    template(key)
for k in range(3):
    h=R(7.5,10.5)
    for j in range(13):
        t=j/13
        rod((1.45*t*t,0,t*h),(1.45*((j+1)/13)**2,0,(j+1)/13*h),.29-t*.15,wood if j%3 else shade,8)
    for j in range(19):
        a=j*2.4
        length=R(3.4,5.4)
        lift=R(.6,3.7)
        def tip(t,side):
            width=.68*max(0,sin(t*pi))**.74*side
            return (1.45+length*t*cos(a)-width*sin(a),length*t*sin(a)+width*cos(a),h+lift*t-3.15*t*t-abs(width)*.63)
        for i in range(9):
            t=i/9
            for side in [-1,1]:
                loft([[tip(t,0),tip(t+.014,side),tip(t+.098,side),tip(t+.111,0)],[(x,y,z+.024) for x,y,z in [tip(t,0),tip(t+.014,side),tip(t+.098,side),tip(t+.111,0)]]], [leaf,forest,lime][j%3])
    for j in range(5):oval(1.45+.3*cos(j),.3*sin(j),h-.3,.23,.23,.29,lime)
    template('Palm'+str(k))
