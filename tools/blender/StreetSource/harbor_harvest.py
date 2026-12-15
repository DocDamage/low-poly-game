"""Blender 5.3. Finished objects use floor pivots. Game axes X right, Y up, Z towards shopper."""
import sys,pathlib,random
sys.path.insert(0,str(pathlib.Path(__file__).parent))
from workshop import *
random.seed(47)
red=material('Coral','e94837')
blue=material('Marina','126582')
water=material('Lagoon','299eab')
lime=material('New growth','a3c945')
grass=material('Basil','428935')
pink=material('Orchid','cf83bb')
orange=material('Tangerine','f99120')
soil=material('Earth','493327')
def tube(x,y,z,w,h,m):
 return piece((x,y,z),(w,h,w),m,min(.004,w*.04),'tube')
def gem(x,y,z,w,h,d,m,a=0):
 return piece((x,y,z),(w,h,d),m,0,'bud',a)
def stick(p,q,w,m):
 v=Vector(p);u=Vector(q)
 ob=tube(*((u+v)/2),w,(u-v).length,m)
 x,y,z=u-v
 ob.rotation_euler=Vector((x,-z,y)).to_track_quat('Z','Y').to_euler()
def fan(x,y,z,size,yaw,tilt,m):
 # Folded serrated blades, seven fingers around one petiole.
 verts=[];faces=[]
 for k in range(-3,4):
  a=k*.46
  r=size*(1-.064*k*k)
  def point(f,h,t):
   dx=r*(f*sin(a)+h*cos(a))
   dy=r*(f*cos(a)-h*sin(a))
   dz=dy*sin(tilt)+t*r
   return (x+dx*cos(yaw)+dz*sin(yaw),-z+dx*sin(yaw)-dz*cos(yaw),y+dy*cos(tilt))
  n=len(verts)
  verts.extend([point(0,0,0),point(.47,0,.042),point(1,0,0)])
  for s in [-1,1]:
   last=n
   for j in range(1,12):
    f=j/12
    verts.append(point(f,s*sin(pi*f)*(.118 if j%2 else .076),0))
    if j>1:faces.append((last,len(verts)-1,n+1))
    last=len(verts)-1
   faces.append((last,n+2,n+1))
 mesh=b.data.meshes.new('Leaf');mesh.from_pydata(verts,[],faces);mesh.materials.append(m)
 ob=b.data.objects.new('Leaf',mesh);b.context.collection.objects.link(ob);parts.append(ob)
for i,color in enumerate([jade,purple,cream]):
 tube(0,.25,0,.49,.50,color)
 tube(0,.46,0,.54,.055,brass)
 tube(0,.51,0,.45,.03,soil)
 height=[1.72,1.35,1.98][i]
 stick((0,.51,0),(0,height,0),.038,grass)
 for j in range(13):
  a=j*2.4
  y=.58+(height-.68)*j/13
  r=.29-.014*j
  x,z=r*sin(a),r*cos(a)
  stick((0,y,0),(x,y+.14,z),.015,grass)
  fan(x,y+.14,z,.31-j*.006,a,.79, [grass,leaf,lime if i!=1 else purple][j%3])
  if j>5:
   gem(x,y+.19,z,.107,.18,.114,grass)
   gem(x,y+.245,z,.082,.116,.08,[lime,pink,cream][i])
 fan(0,height,0,.32,0,.15,grass)
 finish(['FernSativa','FernAmethyst','FernCitrus'][i])
for i,c in enumerate([jade,purple,amber]):
 tube(0,.087,0,.15,.174,c)
 tube(0,.15,0,.155,.012,brass)
 tube(0,.186,0,.131,.035,black)
 tube(0,.21,0,.079,.022,steel)
 tube(0,.248,0,.054,.065,c)
 fan(0,.065,.077,.061,0,.06,cream)
 finish('FernOil'+str(i))
 piece((0,.135,0),(.183,.27,.09),c,.017)
 for y in (.019,.247):piece((0,y,0),(.20,.016,.096),brass,.003)
 fan(0,.105,.049,.097,0,.02,cream)
 finish('FernPouch'+str(i))
 for j in range(3):
  tube(0,.033+j*.067,0,.191,.064,c)
  tube(0,.058+j*.067,0,.196,.016,brass)
  piece((0,.033+j*.067,.096),(.091,.019,.004),cream,0)
 finish('FernTins'+str(i))
piece((0,.042,0),(.46,.084,.31),black,.019)
piece((0,.107,-.035),(.404,.054,.212),steel,.017)
piece((-.064,.088,.117),(.18,.01,.057),mint,0)
for x in (.09,.15):tube(x,.09,.115,.044,.02,brass)
finish('FernScale')
tube(0,.045,0,.34,.09,jade)
tube(0,.1,0,.24,.028,brass)
stick((0,.1,0),(0,.36,0),.024,brass)
fan(0,.32,0,.38,0,0,brass)
finish('FernTrophy')
for j in range(3):
 tube(0,.036+j*.07,0,.178,.066,black if j==1 else brass)
 for k in range(10):
  a=k*pi/5
  tube(.09*sin(a),.036+j*.07,.09*cos(a),.015,.048,steel)
finish('FernGrinder')
tube(0,.035,0,.32,.07,wood)
for j in range(12):
 gem(random.uniform(-.087,.087),.095+j*.009,random.uniform(-.07,.07),.115,.124,.107,[lime,grass,leaf][j%3])
finish('FernFlowerTray')

# Kitchen garden
piece((0,.31,0),(2.44,.59,1.33),soil)
for s in [-1,1]:
 for y in [.16,.46]:
  piece((0,y,s*.686),(2.54,.283,.081),oak)
  piece((1.235*s,y,0),(.081,.283,1.34),wood)
 for x in [-1.18,0,1.18]:
  piece((x,.34,s*.74),(.105,.68,.09),jade)
  for y in [.135,.48]:gem(x,y,s*.795,.045,.045,.034,brass)
for j in [-1,0,1]:piece((0,.60,j*.39),(2.36,.105,.32),soil,.047)
finish('GrowBed')
for crop in ['Sprouts','Carrot','Tomato','Corn']:
 for x in [-.9,-.30,.30,.9]:
  for z in [-.34,.28]:
   if crop=='Carrot':gem(x,.092,z,.24,.33,.23,orange)
   h={'Sprouts':.07,'Carrot':.18,'Tomato':.65,'Corn':1.12}[crop]
   stick((x,0,z),(x,h,z),.033,grass)
   for k in [-1,1]:
    for j in range(2):
     gem(x+k*.107,h*(.62+j*.23),z+.068*j,.135,min(.43,h+.19),.159,[grass,lime][j],k*(.78-j*.31))
    if crop=='Tomato':
     gem(x+.14*k,.414+.113*k,z+.11,.208,.2,.197,red)
     gem(x+.14*k,.512+.113*k,z+.11,.1,.055,.127,grass)
    if crop=='Corn':gem(x+.074*k,.55+.12*k,z,.135,.37,.14,brass,.35*k)
 finish('Grow'+crop)
tube(0,.195,0,.42,.39,water)
tube(0,.385,0,.44,.043,blue)
stick((.11,.092,0),(.58,.43,0),.076,water)
gem(.585,.43,0,.09,.175,.164,brass,-.64)
for a,bp in [((-.15,.3,0),(-.15,.57,0)),((-.15,.57,0),(.15,.57,0)),((.15,.57,0),(.15,.3,0))]:stick(a,bp,.049,blue)
finish('GardenCan')
for i in range(3):
 gem(0,.213+i*.373,0,1.205,.55,.77,[cream,oak,mint][i])
 piece((0,.215+i*.373,.327),(.357,.19,.044),jade)
finish('GardenSacks')
for i in range(3):
 x=(i-1)*.39
 stick((x,0,0),(x,1.46,0),.055,oak)
 if i==0:gem(x,.175,.02,.37,.48,.087,steel)
 if i==1:
  piece((x,.258,0),(.35,.061,.069),steel)
  for k in range(5):stick((x-.15+.075*k,0,0),(x-.15+.075*k,.25,0),.032,steel)
 if i==2:piece((x,.078,.051),(.35,.145,.091),steel)
 piece((x,1.46,0),(.256,.082,.085),jade)
piece((0,.99,-.061),(1.36,.116,.083),wood)
finish('GardenTools')
# Fishing pond, float, rod and fish
piece((0,.176,0),(3.8,.35,2.43),blue,.056)
for s in [-1,1]:
 piece((0,.53,s*1.201),(3.8,.436,.055),blue)
 piece((s*1.876,.53,0),(.054,.436,2.43),blue)
piece((0,.792,0),(3.78,.04,2.42),water)
for s in [-1,1]:
 for y in [.13,.8]:
  piece((0,y,1.245*s),(4.12,.138,.155),oak)
  piece((s*1.97,y,0),(.151,.138,2.4),oak)
 for x in [-1.88,-.94,0,.94,1.88]:
  piece((x,.46,s*1.232),(.122,.744,.106),wood)
  gem(x,.62,s*1.296,.06,.06,.03,steel)
for i in range(18):piece((random.uniform(-1.64,1.64),.815,random.uniform(-1.1,1.1)),(.17,.009,.019),mint,0)
finish('AnglerPool')
tube(0,.117,0,.024,.326,red)
gem(0,.106,0,.147,.153,.147,cream)
tube(0,.117,0,.142,.047,red)
finish('AnglerFloat')
stick((0,0,0),(0,.33,-.28),.072,wood)
stick((0,.33,-.28),(0,1.02,-1.31),.031,black)
gem(0,.23,-.31,.17,.151,.186,brass)
for j in range(5):
 t=j*.2
 gem(0,.33+.69*t,-.28-1.03*t,.057,.066,.055,red)
finish('AnglerRod')
for name,c,m in [('Perch',grass,orange),('Trout',blue,pink),('Koi',orange,cream)]:
 gem(0,0,0,.78,.33,.251,c)
 gem(0,-.045,0,.718,.234,.27,m)
 for s in [-1,1]:
  gem(-.391,s*.073,0,.244,.117,.064,c,s*.68)
  gem(.203,.045,s*.096,.083,.082,.045,cream)
  gem(.216,.045,s*.117,.043,.047,.023,black)
  gem(-.015,-.036,s*.123,.159,.068,.055,c,-.47)
 gem(-.065,.135,0,.257,.129,.057,c,-.23)
 finish('Angler'+name)
piece((0,.21,0),(.83,.42,.53),blue,.043)
piece((0,.43,0),(.88,.091,.58),cream,.025)
for x in [-.27,.27]:piece((x,.37,.281),(.113,.174,.045),steel)
piece((0,.51,0),(.37,.09,.12),black)
finish('AnglerCooler')
tube(0,.219,0,.48,.438,steel)
tube(0,.426,0,.51,.04,cream)
tube(0,.448,0,.45,.015,soil)
for j in range(13):gem(random.uniform(-.143,.143),.464,random.uniform(-.116,.116),.087,.066,.078,amber)
finish('AnglerBait')
for i,o in enumerate(sorted(b.context.scene.objects,key=lambda o:o.name)):
 o.location=((i%6)*4.5,(i//6)*3,0)
print('MODELS',len(b.context.scene.objects))
b.ops.wm.save_as_mainfile(filepath=str(root/'HarborHarvest.blend'))
b.ops.export_scene.gltf(filepath=str(root/'HarborHarvest.glb'),export_format='GLB',export_yup=True)

