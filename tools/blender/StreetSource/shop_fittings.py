import sys, pathlib
sys.path.insert(0,str(pathlib.Path(__file__).parent))
from workshop import *
# Visible artwork occupies a 4 x 1 metre aperture at z=0. The inner lip overlaps by 5 mm.
for name,body,trim,edge in [('WalnutFrame',wood,brass,oak),('MetroFrame',black,steel,black),('BotanicalFrame',jade,brass,cream)]:
 piece((0,0,-.071),(4.17,1.17,.122),body,.026)
 for side in [-1,1]:
  piece((0,.542*side,.008),(4.18,.09,.086),body,.014)
  piece((side*2.044,0,.008),(.092,1.066,.086),body,.014)
  piece((0,.504*side,.054),(4.04,.018,.015),trim,.004)
  piece((side*2.009,0,.054),(.018,1,.015),trim,.004)
  piece((0,.571*side,.052),(4.14,.011,.011),edge,.002)
  for end in [-1,1]:
   bolt=piece((side*2.046,end*.535,.06),(.034,.011,.034),trim,.002,'tube')
   bolt.rotation_euler.x=pi/2
 finish(name)
# Solid dimensional lettering on the dispensary fascia.
piece((0,0,-.035),(4,1,.07),jade,.012)
text('FERN & FOG',.37,.108,.016,2.86,.374,cream)
text('C A N N A B I S    D I S P E N S A R Y',.37,-.222,.016,2.81,.107,brass)
for j in range(-3,4):
 a=j*.426
 r=.36-.049*abs(j)
 piece((-1.52+sin(a)*r,-.19+cos(a)*r,.027),(.108,r*1.92,.056),mint if j%2 else brass,0,'bud',a)
piece((-1.52,-.244,.032),(.022,.23,.03),brass)
finish('FernWordmark')
piece((0,0,-.035),(4,1,.07),black)
for i,(a,c) in enumerate([('HARBOR HAZE',mint),('VIOLET TIDE',cream),('FOG TEA',brass)]):
 x=(i-1)*1.33
 text('0'+str(i+1),x,.243,.014,.18,.12,brass)
 text(a,x,.002,.014,1.08,.146,c)
 text(['FLOWER','RESERVE','BOTANICALS'][i],x,-.215,.014,.61,.072,cream)
 if i:piece((x-.665,0,.014),(.009,.7,.014),brass)
finish('FernMenu')
# Modular open-front illuminated counter with a recessed display well.
piece((0,.31,0),(2.32,.62,.88),jade,.034)
piece((0,.06,0),(2.38,.1,.92),black)
piece((0,.63,0),(2.38,.065,.94),brass)
for i in range(-12,13):piece((i*.087,.345,.447),(.037,.443,.029),wood)
piece((0,.68,0),(2.29,.045,.88),cream)
piece((0,1.087,0),(2.42,.075,.976),oak,.017)
for s in [-1,1]:
 for t in [-1,1]:piece((s*1.126,.862,t*.41),(.046,.4,.046),brass)
finish('FernCase')
for idx,c in enumerate([leaf,purple,amber]):
 piece((0,.088,0),(.153,.176,.153),c,.009,'tube')
 piece((0,.093,0),(.156,.072,.156),cream,.002,'tube')
 piece((0,.19,0),(.165,.04,.165),brass,.004,'tube')
 piece((0,.093,.079),(.042,.042,.009),c,0,'bud')
 finish('FernJar'+str(idx))
piece((0,.105,0),(.14,.21,.1),jade)
piece((0,.12,.052),(.105,.115,.008),cream)
piece((0,.12,.059),(.06,.075,.009),leaf,0,'bud')
piece((0,.187,0),(.145,.012,.105),brass)
finish('FernBox')
piece((0,1.22,0),(2.25,2.44,.13),wood,.026)
for s in [-1,1]:piece((1.1*s,1.22,.13),(.09,2.44,.456),oak)
for y in [.13,.58,1.03,1.48,1.93,2.38]:
 piece((0,y,.165),(2.22,.069,.427),oak)
 piece((0,y,.382),(2.2,.018,.014),brass)
finish('FernShelf')
piece((0,.27,0),(.61,.54,.61),jade,.018,'tube')
piece((0,.51,0),(.64,.045,.64),brass,.005,'tube')
piece((0,.95,0),(.045,1.02,.045),leaf,0,'tube')
for j in range(16):
 a=j*2.4
 r=.32 if j<9 else .19
 ob=piece((r*cos(a),.72+j*.055,r*sin(a)),(.186,.75-j*.017,.094),leaf if j%2 else mint,0,'bud')
 ob.rotation_euler=Vector((cos(a),-sin(a),.48+j*.07)).to_track_quat('Z','Y').to_euler()
finish('FernPlanter')
# Recessed window displays facing the sidewalk.
for index in range(2):
 piece((0,0,0),(3.51,2.16,.13),jade,.028)
 for s in [-1,1]:
  piece((1.71*s,0,.13),(.105,2.24,.39),wood)
  piece((1.656*s,0,.33),(.024,2.06,.015),brass)
  piece((0,1.051*s,.13),(3.53,.125,.42),wood)
  piece((0,.99*s,.33),(3.43,.028,.018),brass)
 text(['FLOWER','BOTANICALS'][index],0,.654,.084,2.48,.31,cream)
 for i in range(2):
  level=-.924+i*.68
  piece((0,level,.2),(3.3,.059,.37),oak)
  piece((0,level,.39),(3.3,.024,.02),brass)
  for j in range(7):
   x=(j-3)*.446
   color=[leaf,purple,amber][(i+j//3+index)%3]
   f='box' if index else 'tube'
   piece((x,level+.24,.211),(.306,.404,.267),color,.028,f)
   piece((x,level+.229,.211),(.31,.182,.272),cream,.006,f)
   piece((x,level+.455,.211),(.314,.081,.278),brass,.009,f)
   piece((x,level+.226,.35),(.089,.11,.015),jade,0,'bud')
 finish('FernWindow'+str(index))
# Spread the finished models on the workshop floor for inspection in Blender.
for i,o in enumerate(sorted(b.context.scene.objects,key=lambda o:o.name)):
 o.location=((i%3)*5,(i//3)*3,0)
b.ops.wm.save_as_mainfile(filepath=str(root/'ShopFittings.blend'))
b.ops.export_scene.gltf(filepath=str(root/'ShopFittings.glb'),export_format='GLB',export_yup=True)
