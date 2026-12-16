extends "res://scripts/world/operations/site.gd"
var wildlife:={}
var exhibits:=[]
var cast:=[]
var fx:=[]
var ball:Node3D
var fountain:Node3D
var elevator:Node3D
var scoreboard:Label3D
var curtains:=[]
var mower:Node3D
var riders:=[]
var gate:Node3D
var lamp:Node3D

func construct() -> void:
	match kind:
		"Arena":
			period=42
			yard(63,44,GRASS)
			box(Vector3(0,.07,0),Vector3(29,.08,15),wood)
			for side in [-1,1]:
				for x in [-13,0,13]:box(Vector3(x,.14,0),Vector3(.14,.04,14),CREAM)
				box(Vector3(0,.14,side*7),Vector3(26,.04,.14),CREAM)
				model(z(25,20),Vector3(side*12,.15,0),3.6,-side*90)
				for j in 4:
					box(Vector3(0,.36+j*.36,side*(10+j*1.35)),Vector3(37,.7+j*.72,1.34),INK if j%2 else TEAL)
					for i in 6:
						var fan:=person(Vector3((i-2.5)*5.4+j*.5,.76+j*.72,side*(10+j*1.35)),i+j*8,0 if side==1 else 180)
						fan.sit(false)
				for j in 3:cast.append(person(Vector3(side*6,.16,j*3-3),j+10+side*5,-side*90))
			ball=model(z(25,3),Vector3.ZERO,.36)
			scoreboard=placard("",Vector3(0,6,-14),1.1)
			box(Vector3(0,6,-14.1),Vector3(17,3,.25),INK)
			for i in 32:
				fx.append(box(Vector3.ZERO,Vector3.ONE*.34,[GOLD,RED,CREAM,BLUE][i%4],null,true))
		"Commons":
			period=62
			yard(45,42,GRASS)
			fountain=model(z(6,284),Vector3.ZERO,8,0,null,true)
			for i in 12:
				var a:=i*PI/6
				tree(cos(a)*18,0,sin(a)*18)
				fx.append(oval(Vector3.ZERO,Vector3(.22,.55,.22),BLUE))
			for i in 2:
				cast.append(model(z(23,[2,28][i]),Vector3.ZERO,1.6-i*.54))
			for i in 4:
				var n:=person(Vector3.ZERO,i,0,true)
				cast.append(n)
			for x in [-9,9]:
				model("@local/HanX Park::Bench_Park",Vector3(x,0,0),2.2,-signf(x)*90)
			model("@local/HanX School::Tile_Playground",Vector3(-10,0,-11),9)
			mower=model(z(10,122),Vector3.ZERO,3.1)
		"Boulevard":
			period=33
			yard(79,30)
			box(Vector3(0,.08,0),Vector3(78,.12,10),ROAD)
			for i in 14:box(Vector3(-35+i*5,.16,0),Vector3(3,.02,.12),CREAM)
			for i in 10:box(Vector3(0,.16,i-4.5),Vector3(4,.02,.47),CREAM)
			for i in 3:
				var n:=moving(road_vehicle("Parcel",Vector3.ZERO,5.4) if i==2 else build_node(),["Cycle hire","Scooter hire","Crosstown truck"][i],"Interiors_Truck" if i==2 else "")
				if i<2:
					model(z(10,[150,152][i]),Vector3.ZERO,[1.87,1.27][i],180,n)
					var rider:=person(Vector3(0,.4 if i==0 else .12,0),18+i,0,false,n)
					if i==0:rider.sit(false)
				cast.append(n)
			for i in 5:riders.append(person(Vector3.ZERO,i+12))
			for i in 6:
				tree(-32+i*12,0,12)
				model("@local/HanX Park::Lamp_Park",Vector3(-32+i*12,0,-6),4)
			lamp=box(Vector3(2.5,2.4,6),Vector3(.45,.76,.3),RED,null,true)
			box(Vector3(2.5,1.13,6),Vector3(.13,2.26,.13),INK)
		"Museum":
			period=54
			yard(48,42)
			model(z(6,182),Vector3(-12,.06,-10),18,0,null,true)
			model(z(14,9),Vector3(12,.06,-10),15,0,null,true)
			box(Vector3(0,.78,6),Vector3(28,1.56,11),TEAL)
			for i in 6:box(Vector3(0,.14*(6-i),12+i*.53),Vector3(5,.28*(6-i),.58),CREAM)
			for i in 3:
				exhibits.append(model(z(23,16+i),Vector3((i-1)*7,1.6,6),5.4))
			for i in [-1,1]:curtains.append(box(Vector3(i*7,4.5,10),Vector3(14,6,.32),RED))
			elevator=build_node(Vector3(16,0,6))
			box(Vector3(0,.09,0),Vector3(3,.18,3),INK,elevator)
			person(Vector3(0,.18,0),11,180,false,elevator)
			for s in [-1,1]:box(Vector3(16+s*1.52,2,6),Vector3(.23,4,.24),navy_color())
			moving(elevator,"Gallery lift")
			for i in 8:cast.append(person(Vector3(i*2-8,0,15),i))
		"Reserve","River":nature()

func navy_color() -> Color:return INK

func trail_animals() -> void:
	for species in ["Owl","Crows","Raven","Thrush"]:
		var owl:bool=species=="Owl"
		var coat:=wood if owl or species=="Thrush" else Color("222433")
		var bird:=build_node()
		wildlife[species]=bird
		oval(Vector3(0,.28,0),Vector3(.42,.56,.47),coat,bird)
		oval(Vector3(0,.55,-.11),Vector3.ONE*(.46 if owl else .31),coat,bird)
		oval(Vector3(0,.52,-.31),Vector3(.1,.09,.29),GOLD if owl else INK,bird)
		if owl or species=="Thrush":oval(Vector3(0,.29,-.14),Vector3(.31,.36,.23),CREAM,bird)
		for sign_x in [-1,1]:
			var eye:=Vector3(sign_x*.095,.58,-.30 if owl else -.225)
			oval(eye,Vector3.ONE*(.135 if owl else .06),GOLD,bird)
			oval(eye+Vector3.FORWARD*(.048 if owl else .02),Vector3.ONE*(.074 if owl else .04),INK,bird)
			var wing:=build_node(Vector3(.16*sign_x,.38,0),bird)
			wing.name="Left" if sign_x==-1 else "Right"
			oval(Vector3(.29*sign_x,0,.05),Vector3(.79,.11,.32),coat.darkened(.17),wing)
		if species=="Thrush":bird.scale=Vector3.ONE*.55
	var perch:=Vector3(-13,3.2,-2)
	box(perch*.5+Vector3(-6.5,0,-1),Vector3(.18,3.2,.18),wood)
	box(perch,Vector3(2,.14,.28),wood)
	for key in ["Owl","Thrush"]:
		wildlife[key].position=perch+Vector3(.6,.07,0)
		wildlife[key].rotation.y=2.5
		wildlife[key].get_node("Left").rotation.z=1.25
		wildlife[key].get_node("Right").rotation.z=-1.25
	var dog:=build_node()
	wildlife.Coyote=dog
	var fur:=Color("af845d")
	oval(Vector3(0,.57,0),Vector3(.39,.5,1.15),fur,dog)
	oval(Vector3(0,.83,-.52),Vector3(.38,.42,.48),fur,dog)
	oval(Vector3(0,.84,-.77),Vector3(.21,.2,.39),CREAM,dog)
	oval(Vector3(0,.88,-.96),Vector3.ONE*.1,INK,dog)
	oval(Vector3(0,.41,.69),Vector3(.24,.26,.78),fur,dog).rotation.x=.64
	for side in [-1,1]:
		oval(Vector3(side*.125,1.04,-.49),Vector3(.12,.32,.16),fur,dog)
		oval(Vector3(side*.12,.91,-.69),Vector3.ONE*.055,INK,dog)
		for end in [-1,1]:
			var leg:=build_node(Vector3(side*.14,.49,end*.35),dog)
			oval(Vector3(0,-.21,0),Vector3(.12,.57,.15),fur,leg)
			riders.append(leg)

func nature() -> void:
	trail_animals()
	period=72
	yard(66,54,GRASS)
	for i in 19:
		var x:float=(i%2*2-1)*(13+i%4*4)
		tree(x,.05,-23+i*2.6,6+i%5)
	for i in 10:
		var n:=model(z(23,27 if i<6 else 25),Vector3.ZERO,.59 if i<6 else 1.16)
		cast.append(n)
	for i in 4:
		var duck:=build_node()
		oval(Vector3.ZERO,Vector3(.48,.31,.76),wood,duck)
		oval(Vector3(0,.26,-.27),Vector3.ONE*.33,TEAL,duck)
		box(Vector3(0,.25,-.45),Vector3(.18,.06,.2),GOLD,duck)
		cast.append(duck)
	if kind=="River":
		for i in 13:
			var depth:float=-24+i*4
			var width:=4+i*.68
			box(Vector3(sin(i*.72)*2,.1,depth),Vector3(width,.1,4.1),BLUE)
			box(Vector3(10,.11,depth),Vector3(3,.1,4.1),CREAM)
		for i in 12:
			oval(Vector3((i%2*2-1)*(4+i%3),1,-22+i*.44),Vector3(6,7+i%4,6),ROAD)
			fx.append(oval(Vector3.ZERO,Vector3(.4,1.2,.38),CREAM))
		box(Vector3(0,3.2,-19),Vector3(4,6.4,1.1),BLUE)
		box(Vector3(0,.63,2),Vector3(20,.48,3.5),wood)
	else:
		oval(Vector3(0,.05,0),Vector3(23,.52,23),BLUE)
		model(z(23,21),Vector3(14,0,-5),2.4)
		model(z(23,19),Vector3(-12,0,-10),2.55)

func animate(dt:float) -> void:
	match kind:
		"Arena":sport()
		"River","Reserve":wild()
		"Boulevard":street(dt)
		"Commons":park()
		"Museum":
			for i in 3:
				var slot:float=posmod(i+floori(data.elapsed/period),3)-1
				exhibits[i].position.x=7*slot
				exhibits[i].rotation.y=t*.22 if slot==0 else 0.0
				exhibits[i].scale=Vector3.ONE*(1.25 if slot==0 else .7)
			var curtain:=smoothstep(6,12,t)*(1-smoothstep(43,50,t))
			for i in 2:curtains[i].scale.x=14*(1-.97*curtain)
			elevator.position.y=1.58*pingpong(t/5,1)
			if crossed(5) or crossed(10):sound("Interiors_Elevator",elevator.position)
			if crossed(13):board(25,2)
			if crossed(44):sound("Neighborhood_Theater_Applause")
			if crossed(1):sound("Services_Church_Bell",Vector3(12,2,-10))
			if crossed(29):sound("Services_Tower_Bell",Vector3(-12,5,-10))
			state="Exhibit open" if curtain>.5 else "Changing exhibit"

func sport() -> void:
	var q:=fmod(t,7.0)
	var side:=1 if int(t/7)%2==0 else -1
	for i in cast.size():
		var n:Node3D=cast[i]
		n.position.x=side*(lerpf(-7,6,smoothstep(0,5,q))+(i/3)*2.5-1)
		n.pose(t*9,0.65 if q<5 else 0)
		n.rotation.y=-side*PI/2
	var k:=smoothstep(4.7,6.38,q)
	ball.position=Vector3(lerpf(cast[1].position.x,side*11.3,k),lerpf(.36+absf(sin(q*5))*1.18,3.16,k)+sin(k*PI)*3.1,0)
	if q<4.6 and int(q*5/PI)!=int(fmod(prev,7)*5/PI):sound("Neighborhood_Basketball",ball.position)
	for i in range(6,42,7):
		if crossed(i+.3):
			var team:="east" if side==1 else "west"
			data[team]=data.get(team,0)+(3 if i==34 else 2)
			sound("Neighborhood_Game_Winner" if i==41 else ("Neighborhood_Crowd_Roar" if i==34 else "Neighborhood_Stadium_Cheer"))
	if crossed(1):
		sound("Neighborhood_Referee_Whistle")
		data.east=0
		data.west=0
		board(80,4)
	scoreboard.text="GULLS   %d   •   %d   TIDES"%[data.get("east",0),data.get("west",0)]
	state=scoreboard.text
	var boom:=fmod(t,3.0)
	for i in fx.size():
		var n:Node3D=fx[i]
		n.visible=data.mode==1
		n.position=Vector3(sin(i*3.8)*boom*3,11+cos(i*3.8)*boom*3-boom*boom,2*sin(i)*boom)
	if data.mode and boom<fmod(prev,3.0):sound("Neighborhood_Firework")
	if data.mode and crossed(float(data.get("end",10))):data.mode=0

func park() -> void:
	for i in fx.size():
		var a:=i*PI/6
		var f:=fmod(t+i*.24,1.6)/1.6
		fx[i].position=Vector3(sin(a)*f*2.7,1+sin(f*PI)*2.52,cos(a)*f*2.7)
	for i in cast.size():
		var r:=6+i
		var a:=t*.4+i*2
		cast[i].position=Vector3(r*sin(a),.05,r*cos(a))
		cast[i].rotation.y=a-PI/2
		if i>=2:cast[i].pose(t*8,1)
	if crossed(4):sound("Neighborhood_Small_Dog",cast[1].position)
	if crossed(25):sound("Neighborhood_Large_Dog",cast[0].position)
	if crossed(42):sound("Neighborhood_Dog_In_Distance",Vector3(27,0,-18))
	mower.visible=bool(data.mode)
	if mower.visible:
		mower.position=Vector3(14,.07,pingpong(t*1.3,24)-12)
		loop("mower","Neighborhood_Mower",mower)
	state="Grounds crew" if data.mode else "Dog run"

func street(dt:float) -> void:
	var walk:bool=(t>=11 and t<20) or data.mode==1
	lamp.material_override.albedo_color=TEAL if walk else RED
	for i in 3:
		var n:Node3D=cast[i]
		var key:="street"+str(i)
		var x:float=data.get(key,-35.0+i*14)
		if not (walk and x>=-6 and x<0):x+=dt*(4+i*1.9)
		if x>38:x=-38
		data[key]=x
		n.position=Vector3(x,.21,[-3.8,-2.4,2][i])
		n.rotation.y=-PI/2
		if absf(x)<dt*4 and not walk:sound(["Streets_Bicycle_Pass","Streets_Scooter_Pass","Streets_Truck_Pass"][i],n.position)
	for i in riders.size():
		riders[i].position=Vector3(i*.62-1.24,.18,6-12*smoothstep(11,20,t))
		riders[i].pose(t*9,1 if walk else 0)
	if crossed(11):sound("Streets_Crosswalk")
	if crossed(10):sound("Streets_Bike_Bell",cast[0].position)
	if crossed(13):sound("Motors_Air_Brake",cast[2].position)
	if crossed(16):sound("Streets_Distant_Horn",Vector3(-38,0,2))
	if crossed(19) and data.mode:sound("Streets_Long_Horn",cast[2].position)
	if crossed(24):sound("Neighborhood_Sidewalk_Voices",riders[3].position)
	state="Walk" if walk else "Traffic flowing"

func wild() -> void:
	for i in 14:
		var a:=i+t*.37
		var n:Node3D=cast[i]
		if i<10:
			var lift:float=sin(clampf((t-16)/31,0,1)*PI) if not data.mode else 1.0
			n.position=Vector3(12+sin(a)*8*lift,.22+lift*(5+i*.54),i*1.16-8+cos(a)*11*lift)
		else:n.position=Vector3(sin(a)*1.5,.28,cos(a)*4+6)
		n.rotation.y=a-PI/2
	for i in fx.size():fx[i].position=Vector3((i%4)-1.5,6-fmod(t*6+i,5.9),-18.4)
	var night:bool=game.cinema.night
	wildlife.Owl.visible=night
	wildlife.Thrush.visible=not night
	wildlife.Coyote.visible=night
	wildlife.Crows.visible=not night
	for key in ["Crows","Raven"]:
		var angle:float=t*.34+(PI if key=="Raven" else 0.0)
		var bird:Node3D=wildlife[key]
		bird.position=Vector3(11*cos(angle),5+sin(angle*3),11*sin(angle))
		bird.rotation.y=PI-angle
		bird.get_node("Left").rotation.z=sin(t*12)*.64
		bird.get_node("Right").rotation.z=-sin(t*12)*.64
	wildlife.Coyote.position=Vector3(-17+cos(t*.25)*2,.06,8*sin(t*.25))
	wildlife.Coyote.rotation.y=atan2(sin(t*.25)*2,-8*cos(t*.25))
	for i in riders.size():riders[i].rotation.x=sin(t*8)*(.43 if i in [0,3] else -.43)
	if crossed(16):sound("Wildlife_Flock_Launch",cast[0].position)
	if crossed(6):sound("Wildlife_Owl" if night else "Wildlife_Pigeon",wildlife.Owl.position if night else cast[1].position)
	if crossed(32):sound("Wildlife_Coyote" if night else "Wildlife_Ducks",wildlife.Coyote.position if night else cast[11].position)
	if crossed(51) and not night:sound("Wildlife_Crows",wildlife.Crows.position)
	if crossed(62):sound("Wildlife_Raven",wildlife.Raven.position)
	state="Night watch" if night else "Bird trail"

func mix() -> String:
	var p:Vector3=game.soundscape.focus-global_position
	match kind:
		"River":
			if p.z< -20:return "Water_Cave_Drips"
			if p.z< -12:return "Water_Waterfall"
			if p.x>8:return "Districts_River_Trail"
			if p.z< -6:return "Water_Brook"
			if p.z<3:return "Water_Stream"
			return "Water_River"
		"Reserve":
			if p.length()<9:return "Water_Lake_Shore"
			if game.cinema.night:return "Wildlife_Close_Crickets"
			if game.cinema.hour<8:return "Wildlife_Dawn_Chorus"
			return "Wildlife_Wood_Thrush"
		"Arena":return "Districts_Sports_Concourse"
		"Commons":return "Neighborhood_Fountain" if p.length()<8 else "Neighborhood_Playground"
		"Boulevard":return "Streets_City_After_Dark" if game.cinema.night else ("Streets_Freeway" if p.x>23 else ("Streets_Downtown" if absf(p.z)<5 else "Streets_Roadside"))
	return "Interiors_Museum_Stairs" if p.z>9 else "Interiors_Museum_Lobby"

func action() -> void:
	data.mode=1-int(data.mode)
	if kind=="Arena" and data.mode:
		data.end=fmod(t+10,period)
		sound("Neighborhood_Fireworks_Display")
	if kind=="Reserve" or kind=="River":sound("Wildlife_Flock_Launch")
	if kind=="Museum":data.elapsed=(floor(data.elapsed/period)+1)*period+5
func control() -> String:
	return {"Arena":"Fireworks","River":"Flush flock","Reserve":"Flush flock","Commons":"Toggle mowing","Museum":"Next exhibit","Boulevard":"Pedestrian priority"}[kind]

