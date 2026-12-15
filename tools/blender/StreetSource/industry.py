"""Utility, computing and health campuses. Electrical ratings use city capacity units."""
def campus(k,title,program,route,price,pop,power=0,health=0,load=0):
    add(k,title,program,route,price,pop)
    manifest[k].update(group='Power' if power else 'Medical' if health else 'Data & Tech',
                       output=power,care=health,demand=load)
def stack(x,y,h):
    roundel(x,y,0,3.4,h,'cream',20,.76)
    for j in range(3):roundel(x,y,h-5-j*6,2.97,3,'red')
def cooling(x,y):
    for j in range(18):
        a=j*pi/9
        beam((x+18*cos(a),y+18*sin(a),.25),(x+16*cos(a+.2),y+16*sin(a+.2),8),1,'grey')
    for j in range(12):
        def rad(k):return 10+.084*(k-9)**2
        roundel(x,y,8+4*j,rad(j),4,'path',32,rad(j+1)/rad(j))
    roundel(x,y,56,10.2,.17,'ink',32)
def pipes(x,y,n):
    for j in range(n):
        u=x+j*4
        roundel(u,y,0,1,8,'ice')
        beam((u,y,8),(u,y+17,8),1.6,'grey')
        roundel(u,y+17,0,1,8,'ice')
site(158,116)
for x in [-42,0,42]:cooling(x,29)
facade(0,-18,0,88,34,19,3,'stone','blue')
for x in [-54,54]:stack(x,-12,82)
pipes(-26,-45,14)
campus('SteamWorks','Watt a Steal • Steam Station','Power hour','Boiler hall|Generator row|Dispatch',92,160,1280)
site(119,97)
for x in [-33,0,33]:
    facade(x,5,0,28,48,14,2,'slate','ice')
    for j in [-1,1]:stack(x+j*6,34,39)
    for i in range(5):roundel(x-10+i*5,-24,0,2,10,'grey')
facade(0,-32,0,38,11,8,1,'blue')
campus('GasWorks','Gas You Later • Combined Cycle','Grid open house','Turbine hall|Heat recovery|Controls',74,125,960)
site(159,133)
for s in [-1,1]:
    cooling(49*s,32)
    roundel(29*s,-12,0,18,29,'marble',32)
    dome(29*s,-12,29,18,16,'marble',32)
    roundel(29*s,-12,17,18.1,3,'teal',32)
facade(0,-44,0,90,19,13,2,'ice')
campus('Fission','Nucleus of Attention • Atomic Energy','Science weekend','Visitor concourse|Energy theatre|Viewing lounge',219,650,3200)
site(110,97)
for j in range(5):
    x=-38+j*19
    roundel(x,22,0,8,18,'teal')
    dome(x,22,18,8,5,'ice')
    pipes(x-4,-6,3)
facade(0,-24,0,62,25,12,2,'stone')
campus('Geo','Deep Heat • Geothermal Works','Hot springs day','Geology hall|Steam engines|Control loft',81,170,800)
def panel(x,y,h=2):
    for s in [-1,1]:roundel(x+3*s,y,0,.17,h,'grey')
    for j in range(6):
        for t in range(3):
            box(x+j*1.85-4.625,y+t*1.32-1.32,h+t*.46,1.77,1.31,.16,'blue')
            box(x+j*1.85-4.625,y+t*1.32-1.32,h+t*.46+.16,.052,1.31,.04,'ice')
site(178,126,False)
for i in range(13):
    for j in range(10):panel((i-6)*12,(j-4)*10)
facade(0,-51,0,28,13,5,1,'marble')
campus('SunFarm','Ray of Pay • Solar Farm','Sun festival','Panel walk|Inverters|Battery shed',38,75,640)
site(88,71)
for x in [-26,0,26]:
    for i in [-1,1]:
        for j in range(4):panel(x+i*5.62,j*4.4-13,4)
    for j in range(4):box(x+j*4-6,-17,0,1,.65,2,'teal')
facade(0,19,0,68,14,7,1,'teal')
campus('SunCharge','Park & Spark • Solar Carports','Electric rally','Charging plaza|Solar canopy|Storage',18,40,240)
def turbine(x,y,h,r,offset):
    roundel(x,y,0,2.5,h,'marble',12,.48)
    box(x,y,h,3,8,3,'marble')
    for j in range(3):
        a=j*TAU/3+offset
        def pts(d,w):
            return [(x+d*cos(a)-t*w*sin(a),y-5+u*.4,h+d*sin(a)+t*w*cos(a)) for t,u in [(-1,-1),(1,-1),(1,1),(-1,1)]]
        loft(pts(1,1),pts(7,1.78),'cream')
        loft(pts(7,1.78),pts(r,.18),'marble')
    box(x,y-5,h,3.8,3,3.8,'red')
site(226,128,False)
for i in [-1,0,1]:turbine(i*70,28 if i else -23,72,32,.5+i*.31)
facade(0,-49,0,28,14,6,1,'teal')
campus('Breeze','Fan Club • Wind Farm','Kite weekend','Tower base|Rotor workshop|Viewpoint',58,95,720)
site(108,86)
for i in range(5):
    x=i*19-38
    roundel(x,12,0,1.4,38,'grey')
    for s in [-1,1]:
        for j in range(16):
            a=j*.16
            def pt(t):return (x+s*7*cos(t),12+s*7*sin(t),13+t*9)
            beam(pt(a),pt(a+.16),1.66,'teal' if s<0 else 'ice')
        for a in [0,2.56]:beam(pt(a),(x,12,13+a*9),.91,'grey')
facade(0,-21,0,67,19,8,1,'slate')
campus('HelixWind','Twist & Shout • Wind Works','Breeze lab','Wind gallery|Drive trains|Roof turbines',29,60,400)
site(193,129,False)
box(0,24,0,184,75,27,'pool')
box(0,-34,.21,180,45,.4,'pool')
for i in range(-8,9):
    x=i*10
    box(x,-13,0,9.98,28,33,'path',0,.71)
    box(x,-19,31,10,12,3,'grey')
    if abs(i)<5:beam((x,-24,28),(x,-39,.66),5,'ice')
facade(0,-49,1,64,17,12,2,'stone')
campus('Hydro','Dam Good • Hydroelectric Station','River day','Intake hall|Turbines|Crest walk',139,300,1760)
site(154,92,False)
box(0,0,.22,149,86,.51,'pool')
for i in range(-3,4):
    x=i*19
    for t in [-1,1]:box(x+t*7,0,0,2,14,12,'path')
    box(x,0,12,19,7,2,'marble')
    for j in range(12):
        a=j*pi/6
        box(x,6*cos(a),6+6*sin(a),11,1.6,1.6,'teal')
        beam((x,0,6),(x,6*cos(a),6+6*sin(a)),.47,'grey')
facade(0,-25,1,42,21,9,1,'glass')
campus('Tide','Current Affairs • Tidal Array','Tide watch','Wave hall|Generator gallery|Sea deck',72,145,880)
def chill(x,y,z):
    box(x,y,z,8,8,2,'grey')
    roundel(x,y,z+2,3.3,.3,'ink',16)
    for j in range(4):box(x,y,z+2.3,6,.56,.14,'ice',j*pi/4)
for k,(key,name,c,demand) in enumerate([('Cache','Cache Me Outside • Cloud Campus','teal',300),('Byte','Byte Me • Compute Centre','red',520),('Frost','Cold Storage • Data Vault','ice',210)]):
    site(168,128)
    for j in range(2+k):
        w=134/(2+k)
        x=(j-(1+k)*.5)*w
        facade(x,5,0,w-5,79,14+k*6,2+k,'slate',c,9)
        for i in range(7):chill(x,10*i-25,15+k*6)
        for i in [-1,1]:box(x+i*(w*.5-3),-35,0,2,3,17+k*6,c)
    facade(0,-44,0,50,16,9,1,c)
    campus(key,name,'Cloud open day','Network operations|Server racks|Cooling plant',67+23*k,140+65*k,load=demand)
site(206,194)
for j in range(48):
    a=j*pi/24
    x=72*cos(a);y=72*sin(a)
    box(x,y,0,28,9.74,19,'glass',a)
    for z in [4,9,14,19]:box(x,y,z,31,9.82,.52,'marble',a)
for i in range(30):tree(40*cos(i*pi/15),40*sin(i*pi/15),1.8)
dome(0,0,0,18,7,'ice')
campus('Pear','Pear Park • The Fruit Loop','Product reveal','Orchard|Design studios|Keynote theatre',165,470,load=80)
site(173,122)
for j,c in enumerate(['blue','red','gold','leaf']):
    x=-57+j*38
    facade(x,12*(-1)**j,0,34,58,16+j*4,3+j,'marble',c)
    box(x,12*(-1)**j,16+j*4,36,60,3,c)
for j in range(2):box(0,0,7+j*6,121,12,4,'ice')
campus('Gaggle','Gaggleplex • Search Labs','Search party','Innovation lobby|Search labs|Skybridge',133,350,load=110)
site(167,148)
for x in [-36,36]:
    for y in [-33,33]:
        facade(x,y,0,60,52,24,5,'grey',['red','blue','gold','leaf'][int(x>0)*2+int(y>0)])
        box(x,y,24,61,53,1,'marble')
box(0,0,8,97,11,6,'glass')
campus('Macro','MacroHard • Window Works','Patch Tuesday','Window court|Software studio|Systems lab',125,330,load=95)
site(169,116)
for i in [-1,1]:
    for j in range(24):
        a=j*pi/12
        x=i*35+35*cos(a);y=30*sin(a)
        box(x,y,0,16,10,13+6*cos(2*a),'glass',a)
        box(x,y,13+6*cos(2*a),18,10,.74,'leaf',a)
campus('Mehta','Mehta • Infinite Scroll Labs','Virtual open house','Social lounge|Reality lab|Garden loop',112,325,load=105)
site(159,131)
for x,y,r in [(-35,8,28),(13,14,25),(35,-20,19)]:
    dome(x,y,0,r,r*1.49,'glass',32)
    for j in range(14):
        a=j*pi/7
        for t in range(8):
            def p(k):return (x+r*cos(a)*cos(k*pi/16),y+r*sin(a)*cos(k*pi/16),r*1.49*sin(k*pi/16))
            beam(p(t),p(t+1),.82,'ice')
facade(-12,-39,0,51,18,11,2,'ink','gold')
campus('Amazing','Amazing • Same Day Spheres','Prime time','Rainforest|Robotics floor|Cloud suite',141,365,load=150)
site(148,113)
for i in range(3):
    x=i*42-42
    facade(x,0,0,37,71,18,3,'ink','leaf')
    pediment(x,0,18,48,77,18,'grass')
    for k in range(6):box(x-15+k*6,-36,0,.71,1,19,'leaf')
campus('Envy','EnvyDia • Silicon Valley','Pixel expo','Chip gallery|Rendering lab|Compute hall',148,390,load=280)
site(195,132)
facade(0,9,0,161,78,19,3,'marble','red')
for j in range(12):
    x=-72+j*13
    pediment(x,9,19,13,78,6,'ice')
    panel(x,-8,23)
facade(0,-42,0,58,20,10,2,'red','ink')
campus('TestLa','Test La • Giga Workshop','Electric showcase','Design office|Assembly line|Battery lab',102,280,load=125)
def cross(x,y,z):
    box(x,y,z,8,.8,2.4,'red')
    box(x,y,z-2.8,2.4,.9,8,'red')
for k,(key,name,c) in enumerate([('Pulse','Heart & Sole • Cardiac Institute','red'),('Kids','Small Wonders • Children’s Hospital','gold'),('Neuro','Brain Trust • Neuroscience Campus','blue'),('Recovery','Joint Venture • Rehab Gardens','teal')]):
    site(156,132)
    for j in range(2+k):
        a=j*TAU/(2+k)
        x=49*cos(a);y=34*sin(a)
        h=[41,24,55,14][k]+j*2
        facade(x,y,0,38,33,h,int(h/4),'cream',c)
        cross(x,y-17,h-6)
        box(x*.5,y*.5,7,60,9,5,'glass',a)
        if not j:
            roundel(x,y,h+1,12,.36,'grey',32)
            for t in [-1,1]:box(x+3*t,y,h+1.4,1.4,10,.12,'snow')
            box(x,y,h+1.4,7,1.5,.12,'snow')
    facade(0,-36,0,56,28,16,3,'marble',c)
    cross(0,-51,9)
    campus(key,name,'Community health day',['Admissions|Cardiac ward|Heart lab','Play atrium|Children’s ward|Family suites','Diagnostics|Research ward|Neuro lab','Garden walk|Therapy rooms|Recovery suites'][k],86+k*11,170+k*35,health=[1200,1000,1400,900][k])