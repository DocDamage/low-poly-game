# Second collection, executed from landmarks.py.
def add(key,title,event,route,price,pop):
    finish(key,title,event,route.split('|'),price*1000,pop)
def spire(x,y,z,r,h):
    roundel(x,y,z,r,h*.56,"cream",12)
    roundel(x,y,z+h*.51,r*1.13,h*.08,"gold",12)
    roundel(x,y,z+h*.59,r*1.2,h*.41,"slate",12,.01)
site(78,96)
roundel(0,8,.2,28,23,"brick",48)
for i in range(5):roundel(0,8,21+i*1.2,29-i,1.2,"stone",48)
dome(0,8,24,24,19,"path",48)
roundel(0,8,42.6,4.7,.6,"ink",32)
for j in range(3):portico(0,-33+j*6,.22,32,14,8)
pediment(0,-27,16,38,16,6,"cream")
add("Pantheon","Pantheon of Rome","Oculus concert","Portico|Rotunda|High altar",65,175)

site(92,48,False)
for s in [-1,1]:
    facade(19*s,9,0,12,17,36,3,"brick","iron")
    for z,h in [(1,13),(18,10)]:
        portico(s*8,-6,z,10,h,3,"stone")
        pediment(s*8,-6,z+h*1.14,14,5,5,"stone")
    roundel(11*s,-5,30,2,4,"sand",8,.04)
portico(0,-6,1,24,13,6,"sand")
pediment(0,-6,16,26,6,5,"stone")
roundel(0,-5,19,4,10,"stone")
dome(0,-5,29,4,4,"sand")
box(0,3,0,30,12,34,"brick")
box(0,-3.1,0,5,.4,10,"ink")
add("Petra","Petra Treasury","Canyon lantern night","Rock portico|Inner hall|Carved chamber",58,160)

site(155,142)
box(0,0,0,71,77,24,"brick")
roundel(0,0,24,19,13,"cream",32)
dome(0,0,37,19,19,"slate",32)
for i in [-1,1]:
    dome(0,26*i,23,18,15,"grey")
    for j in [-1,1]:
        spire(i*45,j*45,0,3,68)
        for k in range(3):dome(i*26,j*(8+k*13),24,8,8,"grey")
    portico(0,40*i,0,60,13,10)
add("Sophia","Hagia Sophia","Mosaic evenings","Narthex|Great dome|Upper gallery",128,420)

site(92,99)
facade(0,0,0,45,46,28,3,"marble","teal")
for s in [-1,1]:
    for t in [-1,1]:
        spire(s*21,t*21,0,5.2,47)
        box(s*9,t*23,0,3,1,26,"teal")
roundel(0,0,28,22,12,"marble",8)
for i in range(8):
    a=(i+.5)*pi/4
    x=20*cos(a);y=20*sin(a)
    box(x,y,30,2,6,8,"glass",a)
    beam((22*cos(a),22*sin(a),39),(3*cos(a),3*sin(a),70),1,"cream")
roundel(0,0,40,22,31,"brick",8,.15)
spire(0,0,71,3,9)
add("Duomo","Florence Cathedral","Choir festival","Marble nave|Choir|Lantern lookout",119,410)

site(144,140)
for i in range(3):roundel(0,0,i*2,48-i*5,2,"marble",48)
stairs(0,-64,14,22,6,20)
for i in range(3):
    z=6+10*i;r=17-3*i
    roundel(0,0,z,r,6,"red",32)
    for j in range(24):roundel(r*cos(j*pi/12),r*sin(j*pi/12),z,.45,6,"gold",8)
    roundel(0,0,z+6,r+5,1,"gold",40)
    roundel(0,0,z+7,r+5,3+6*(i==2),"blue",40,.06 if i==2 else .64)
dome(0,0,42,1.5,3,"gold")
add("Harvest","Hall of Prayer for Good Harvests","Harvest procession","Circular terrace|Dragon pillars|Painted vault",74,200)

site(129,115)
for x,y,k in [(-32,-18,3),(31,12,3),(0,0,6)]:
    box(x,y,0,43,40,11,"grey",top=.8)
    for i in range(k):
        w=31-i*3
        z=11+6*i
        facade(x,y,z,w,w*.8,5,1,"marble","ink",3)
        box(x,y,z+5,w+6,w*.8+6,4,"slate",top=.57)
        if i%2==0:pediment(x,y-w*.4,z+5,w*.6,3,4,"cream")
add("Himeji","Himeji Castle","Cherry blossom court","Stone gate|Timber keep|White heron lookout",96,290)

site(294,69,False)
for i in range(-4,5):
    x=i*30;y=10*sin(i*1.4)
    box(x,y,0,31,17,11,"grey",top=.8)
    for s in [-1,1]:
        box(x,y+s*6,11,30,1,1,"stone")
        for j in range(10):box(x-14+j*3,y+s*6,12,1.5,1,1,"stone")
    if i%2==0:
        facade(x,y,10,15,16,8,1,"stone","ink",4)
        box(x,y,18,19,20,5,"slate",top=.3)
add("Wall","Great Wall • Mountain Pass","Beacon relay","West watchtower|Rampart|East watchtower",91,260)

site(95,95)
facade(0,0,0,57,57,58,9,"grey")
for i in range(8):
    roundel(0,0,58+42*i,28,40,"teal",4,1.24)
    for j in range(8):roundel(0,0,60+42*i+5*j,28.7+j*.82,1,"ice",4)
    roundel(0,0,98+42*i,36,2,"gold",4)
roundel(0,0,394,16,45,"teal",8,.58)
spire(0,0,439,4,69)
add("Taipei","Taipei 101","Sky lantern gala","Bamboo lobby|Damper hall|Skyline deck",190,650)
site(112,89)
for z,w,d,h in [(0,91,67,39),(39,68,48,45),(84,53,37,196),(280,41,32,38),(318,29,23,23)]:
    facade(0,0,z,w,d,h,int(h/4),"path","ink",3)
    for i in range(-4,5):
        for s in [-1,1]:box(i*w/10,s*d/2,z,.8,1,h,"cream")
spire(0,0,341,9,102)
add("Empire","Empire State Building","Deco lights","Deco lobby|Office suites|Observation terrace",164,560)

site(175,159)
for i in [-1,1]:
    facade(i*66,0,0,24,128,21,3,"stone")
    box(i*66,0,21,26,130,11,"slate",top=.75)
facade(0,54,0,120,22,22,3,"cream")
box(0,0,.25,36,36,22,"glass",top=.001)
for j in range(-8,9):
    for s in [-1,1]:
        beam((2*j,s*18,.3),(0,0,22.5),.31,"ice")
        beam((s*18,2*j,.3),(0,0,22.5),.31,"ice")
        if j>0:
            for axis in [0,1]:
                def end(k):return ((s*j*2,k*j*2) if axis else (k*j*2,s*j*2))+(22.4-j*2.46,)
                beam(end(-1),end(1),.23,"ice")
add("Louvre","Louvre Courtyard","Art after dark","Glass pyramid|Sculpture court|Painting salons",154,490)

site(118,75)
for s in [-1,1]:
    facade(34*s,0,0,15,19,13,1,"sand","iron")
    portico(34*s,-11,0,14,11,5,"stone")
for y in [-6,0,6]:portico(0,y,0,44,16,6,"sand")
box(0,0,18,53,18,6,"cream")
for i in [-3,-1,1,3]:
    box(i,0,25,1.4,3,2,"teal")
    beam((i,-1,26),(i,-2,29),1,"teal")
    for j in [-1,1]:box(i,j,24,.7,.6,2,"teal")
add("Gate","Brandenburg Gate","Unity procession","Guardhouse|Column walk|East pavilion",38,110)

site(118,126)
for i in range(5):
    r=23-3*i;z=7+i*11
    roundel(0,0,z-7,r,9,"red",8)
    roundel(0,0,z+2,r+7,5,"slate",8,.56)
    for j in range(8):
        a=j*pi/4
        beam(((r+1)*cos(a),(r+1)*sin(a),z+3),((r+8)*cos(a),(r+8)*sin(a),z+5),.72,"gold")
spire(0,0,58,1.7,16)
add("Pagoda","Five Storey Pagoda","Lantern ascent","Temple threshold|Central pillar|Eaves balcony",57,160)
site(104,90)
roundel(0,5,0,35,10,"blue",40)
dome(0,5,10,31,28,"ice",40)
for i in range(16):
    a=i*pi/8
    beam((35*cos(a),5+35*sin(a),.3),(28*cos(a),5+28*sin(a),20),1,"marble")
facade(0,-30,0,39,16,9,1,"slate","glass")
add("Cosmos","Meridian Planetarium","Meteor night","Solar promenade|Projection dome|Star terrace",56,165)
site(100,90)
for x in [-29,0,29]:
    facade(x,0,0,27,49,10,1,"cream","teal")
    for y in [-12,12]:dome(x,y,10,13,10,"teal")
portico(0,-29,0,70,8,12,"stone")
add("Baths","Azure Thermal Baths","Steam evening","Changing hall|Hot pools|Cooling court",49,140)
site(115,97)
for x in [-32,0,32]:
    facade(x,0,0,30,67,10,1,"brick","glass")
    pediment(x,0,10,32,70,10,"teal")
    for j in range(12):
        box(x-14+j*2.5,-36,5,2.5,6,.45,"marble" if j%2 else "red")
add("Market","Old Exchange Market","Harvest fair","Fruit hall|Spice aisle|Food court",35,100)
site(122,179)
for x in [-33,0,33]:
    facade(x,12,0,32,116,16,2,"brick","ice")
    pediment(x,12,16,34,118,9,"slate")
    for t in [-1,1]:
        box(x+t,-44,.25,.3,80,.2,"iron")
    box(x,-46,0,12,1,12,"ink")
    for j in range(15):box(x,-84+j*2.4,.24,4,.6,.1,"wood")
add("RailHall","National Railway Museum","Steam festival","Ticket office|Engine shed|Signal room",64,190)
site(123,110)
for x,y,z,w,d,c in [(-21,8,0,55,59,"brick"),(21,15,0,40,51,"slate"),(0,-16,0,67,31,"glass"),(0,0,13,93,31,"marble"),(11,0,26,34,74,"red")]:
    box(x,y,z,w,d,13,c,.19)
    box(x,y,z+10,w+.4,d+.4,2,"ice",.19)
add("Forma","Forma Modern Art Centre","Open studios","Sunken lobby|Colour rooms|Sculpture roof",59,165)
site(108,96)
for i in range(7):
    x=-36+i*12
    facade(x,0,0,12,59,14,2,"brick","ice")
    pediment(x,0,14,13,60,8,"slate")
for s in [-1,1]:roundel(s*35,34,0,4,52,"brick",12,.65)
add("Works","Riverside Maker Foundry","Invention fair","Assembly hall|Machine shop|Design loft",45,125)
site(77,78)
for i in range(32):
    a=i*.049
    box(0,0,i*5,40,40,4.8,"glass",a)
    box(0,0,i*5+4.8,43,43,.48,"marble",a)
add("Twist","Helix Residences","Open homes","Garden lobby|Apartments|Sky garden",122,410)
site(101,103)
for j in range(7):
    a=TAU*j/7
    x=27*cos(a);y=27*sin(a)
    roundel(x,y,0,15,17,"marble",8)
    dome(x,y,17,15,10,"gold",16)
roundel(0,0,0,23,30,"sand",24)
dome(0,0,30,23,25,"gold")
add("Sun","Sunflower Palace","Golden masquerade","Reception court|Throne room|Banquet wing",107,345)
site(96,87)
facade(0,0,0,69,51,16,2,"stone","slate")
portico(0,-29,0,61,15,10)
pediment(0,-28,17,67,11,11,"marble")
for i in [-1,1]:spire(29*i,19,16,5,31)
add("Justice","High Court of Justice","Mock trial","Hall of justice|Courtroom|Judges’ library",43,120)
site(154,121)
for i in range(-5,6):
    h=19+8*cos(i*.6)
    box(i*12,0,0,12,85,h,"glass")
    box(i*12,0,h,12,94,1,"marble")
    for s in [-1,1]:beam((i*12,s*51,0),(i*12,s*42,h+2),2,"ice")
add("Ice","Glacier Ice Arena","Winter games","Skate hire|Ice rink|Club lounge",86,245)
site(150,136)
for i in [-1,1]:
    facade(49*i,0,0,25,87,16,2,"cream")
for i in range(17):
    a=i*pi/17
    b=(i+1)*pi/17
    for y in [-44,44]:beam((39*cos(a),y,9+31*sin(a)),(39*cos(b),y,9+31*sin(b)),1,"iron")
    beam((39*cos(a),0,9+31*sin(a)),(39*cos(b),0,9+31*sin(b)),7,"blue")
    box(39*cos(a),0,9+31*sin(a),7,87,1,"ice",a)
facade(0,-46,0,65,10,10,1,"blue")
add("Flight","Pioneer Aviation Hall","Flight expo","Arrivals|Aircraft hangar|Control gallery",95,275)
site(117,105)
for i in range(8):
    r=44-4*i
    box(0,0,i*6,2*r,2*r,5.5,"glass")
    box(0,0,i*6+5.5,2*r+2,2*r+2,.5,"grass")
    for j in range(8):
        a=j*pi/4
        roundel((r-1)*cos(a),(r-1)*sin(a),i*6+6,2,3,"leaf",7,.2)
add("Oasis","Hanging Gardens Hotel","Rooftop picnic","Water garden|Garden suites|Palm terrace",112,375)
