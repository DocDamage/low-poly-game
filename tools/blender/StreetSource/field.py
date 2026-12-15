import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).parent))
from workshop import *
sky=material('Glacier','4cdffe')
rose=material('Persimmon','f15a41')
night=material('Ink','212849')
lime=material('Meadow','88ac48')
for name,title,m,c,products in [
 ('Luna','L U N A   L E A F',night,sky,['MOON MINT','NIGHT BLOOM','STAR BALM']),
 ('Mesa','MESA  BOTANICS',amber,brass,['CANYON GOLD','PEACH SUN','SAGE TONIC'])]:
 piece((0,0,-.035),(4,1,.07),m)
 text(title,.34,.10,.014,2.88,.331,cream)
 text('C A N N A B I S    D I S P E N S A R Y',.34,-.23,.014,2.57,.088,c)
 if name=='Luna':
  for x,y,w,col,z in [(-1.52,0,.67,c,.024),(-1.41,.08,.567,m,.055)]:
   piece((x,y,z),(w,.03,w),col,.002,'tube').rotation_euler.x=pi/2
  for x,y in [(-1.28,-.06),(-1.49,.14),(-1.28,.28)]:piece((x,y,.08),(.075,.14,.025),cream,0,'bud')
 else:
  piece((-1.52,.11,.03),(.55,.04,.55),c,.002,'tube').rotation_euler.x=pi/2
  for i in range(4):piece((-1.52,-.04-.081*i,.064),(.78-.074*i,.06,.026),cream)
 finish(name+'Wordmark')
 piece((0,0,-.035),(4,1,.07),m)
 for i,p in enumerate(products):
  x=(i-1)*1.32
  text('0'+str(i+1),x,.26,.014,.18,.124,c)
  text(p,x,.016,.014,1.105,.139,cream)
  text((['MINTS','FLOWER','BALM'] if name=='Luna' else ['RESERVE','GUMMIES','DRINK'])[i],x,-.222,.014,.62,.093,c)
  if i:piece((x-.66,0,.016),(.016,.68,.018),c)
 finish(name+'Menu')
piece((0,.91,0),(.45,1.86,.45),wood,0,'tube')
for j in range(4):
 r=3.42-j*.57
 piece((0,2.02+j*.87,0),(r,2.93,r),[jade,leaf,leaf,lime][j],0,'bud')
finish("FieldFir")
for i in range(7):
 piece((cos(i)*.54,.46+.23*sin(i),sin(i)*.49),(1.04,1.09,1.12),[jade,leaf,lime][i%3],0,'bud')
finish("FieldBriar")
piece((0,0,0),(.29,.184,.094),night,.021)
piece((0,.1,0),(.113,.062,.089),steel)
for i,c in enumerate([brass,black,sky]):
 w=.146-i*.024
 piece((0,0,-.074-i*.034),(w,w,.04),c,.005,'tube').rotation_euler.x=pi/2
finish('FieldCamera')
# Floating fantasy relics with free-spinning crystal motifs.
for name,c,s in [('CometRifle',sky,1.),('NovaShotgun',rose,.69)]:
 piece((0,0,0),(.16,.18,.52*s),night,.045)
 piece((0,.042,-.26*s),(.093,.128,.81*s),c,0,'bud')
 for side in [-1,1]:
  piece((side*.077,.032,-.14*s),(.052,.117,.57*s),brass,.018)
  for i in range(1 if s==1 else 3):
   piece((side*(.115+.038*i),.06*i,-.34*s),(.075,.098,.47*s),c,0,'bud')
 for j in range(3):
  w=.26-.045*j
  b.ops.mesh.primitive_torus_add(major_radius=w*.5,minor_radius=.012,major_segments=12,minor_segments=5,location=(0,(.38+.11*j)*s,.043),rotation=(pi/2,0,0))
  ob=b.context.object; ob.data.materials.append(brass if j==1 else c);parts.append(ob)
 finish(name)
for i in range(8):
 a=i*2.4
 piece((sin(a)*.17,.11+.025*cos(i),cos(a)*.17),(.071,.25+.055*cos(i),.061),[mint,lime,leaf][i%3],0,'bud',.55*sin(i))
finish('FieldRush')
for i in range(5):
 a=i*2.4
 piece((sin(a)*.7,.15,cos(a)*.7),(.96,.41+.3*sin(i),.84),[steel,night,black][i%3],0,'bud',.14*i)
finish('FieldStone')
for i,o in enumerate(b.context.scene.objects):o.location=((i%3)*5,(i//3)*4,0)
b.ops.wm.save_as_mainfile(filepath=str(root/'Field.blend'))
b.ops.export_scene.gltf(filepath=str(root/'Field.glb'),export_format='GLB',export_yup=True)
