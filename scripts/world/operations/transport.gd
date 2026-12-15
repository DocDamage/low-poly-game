extends "res://scripts/world/operations/site.gd"
var jet:Node3D
var rotor:Node3D
var blades:Node3D
var shuttle:Node3D
var ferry:Node3D
var tug:Node3D
var barge:Node3D
var crane:Node3D
var cargo:Node3D
var passengers:Node3D

func construct() -> void:
	match kind:
		"Airfield":airport()
		"Port":port()

func airport() -> void:
	period=84
	yard(206,76,GRASS)
	box(Vector3(0,0.07,9),Vector3(200,0.08,19),ROAD)
	box(Vector3(-11,0.08,-17),Vector3(144,0.1,33),PAVE)
	for i in range(-9,10):
		box(Vector3(i*10,0.14,9),Vector3(5,0.04,0.32),CREAM)
		for s in [-1,1]:box(Vector3(i*10,0.24,9+s*9),Vector3(0.35,0.24,0.35),GOLD,null,true)
	for i in 8:
		for s in [-1,1]:box(Vector3(s*94,0.13,2+i*2),Vector3(6,0.05,1),CREAM)
	model(z(6,99),Vector3(0,0.14,-23),40,0,null,true)
	model(z(6,75),Vector3(-43,0.14,-24),19,0,null,true)
	model(z(6,76),Vector3(19,0.14,-8),12)
	jet=moving(build_node(),"Skylark 208","Interiors_Airliner",Vector3(0,4.2,-14))
	model(z(6,90),Vector3.ZERO,27,180,jet)
	shuttle=moving(build_node(),"Island hopper","Interiors_Airliner",Vector3(0,2,-6))
	model(z(10,123),Vector3.ZERO,15,180,shuttle)
	rotor=moving(build_node(),"Harbor rescue","",Vector3(0,1.6,-2.5))
	oval(Vector3(0,1.36,0),Vector3(2.5,2.34,5.1),RED,rotor)
	oval(Vector3(0,1.58,-1.22),Vector3(2.27,1.8,2.85),INK,rotor)
	box(Vector3(0,1.57,3.56),Vector3(0.44,0.55,4.6),CREAM,rotor)
	box(Vector3(0,2.18,5.8),Vector3(0.2,1.84,0.55),RED,rotor)
	box(Vector3(0,2.7,0),Vector3(0.23,1.54,0.23),INK,rotor)
	for s in [-1,1]:
		box(Vector3(s*0.89,0.12,0),Vector3(0.14,0.18,3.9),INK,rotor)
		box(Vector3(s*0.89,0.63,0),Vector3(0.12,1.11,0.16),INK,rotor)
	blades=build_node(Vector3(0,3.52,0),rotor)
	for i in 2:box(Vector3.ZERO,Vector3(11,0.08,0.21),INK,blades).rotation.y=i*PI/2
	box(Vector3(55,0.18,-23),Vector3(12,0.08,12),ROAD)
	for i in [-1,1]:box(Vector3(55+i*2,0.25,-23),Vector3(1,0.05,8),CREAM)
	box(Vector3(55,0.25,-23),Vector3(4,0.05,1),CREAM)
	passengers=build_node(Vector3(0,0.16,-10))
	for i in 8:person(Vector3(i*0.87,0,0),i,180,false,passengers)

func flight(dt:float) -> void:
	var old:=float(data.get("flight",0))
	var u:=old
	if (data.mode==0 and not game.life.trade.storm) or old>=13:
		u=fposmod(u+dt,period)
		data.flight=u
	var depart:=u>=13 and u<44
	var q:=clampf((u-13)/31.0,0,1)
	var inbound:=clampf((u-48)/30.0,0,1)
	var h:=smoothstep(0.26,0.88,q)*(1-smoothstep(0.1,0.78,inbound))
	var x:=lerpf(-76,280,q*q)
	if u>=44:x=lerpf(280,-76,1-pow(1-inbound,2))
	jet.position=Vector3(x,0.18+h*76,9+sin(clampf((u-40)/12.0,0,1)*PI)*50)
	jet.rotation.y=-PI/2-PI*smoothstep(40,52,u)-PI*smoothstep(78,84,u)
	jet.rotation.x=0.29*h*(1 if depart else -0.55)
	passengers.visible=u<12
	passengers.position.x=-8-u*4
	if old<12 and u>=12:data.riders=board(64,9)
	if old<14 and u>=14:sound("Aviation_Jet_Takeoff",jet.position)
	if old<63 and u>=63:sound("Aviation_Plane_Flyover",jet.position)
	state="Ground hold" if old==u and dt>0 else ("Boarding" if u<13 else ("Departing" if depart else "Returning"))
	var phase:=TAU*u/period
	shuttle.position=Vector3(-24+115*sin(phase),19+8*cos(phase),-28-65*cos(phase))
	shuttle.rotation.y=-PI/2-phase
	shuttle.rotation.z=-0.2
	var lift:=smoothstep(4,14,u)*(1-smoothstep(66,80,u))
	rotor.position=Vector3(55+64*sin(phase)*lift,0.27+lift*29,-23+lift*(34-47*cos(phase)))
	rotor.rotation.y=-PI/2-phase
	blades.rotation.y=u*23
	if data.mode==0 or u>=13:
		loop("prop","Aviation_Propeller",shuttle,0.42)
		if u<14 or u>=66:loop("rotor","Aviation_Rotor",rotor)
		elif u<33 or u>=50:loop("heli","Aviation_Helicopter",rotor,0.4)
		elif old<33 and u>=33:sound("Aviation_Helicopter_Flyover",rotor.position)

func port() -> void:
	period=66
	box(Vector3(0,0.48,-15),Vector3(85,1.24,12),PAVE)
	for i in range(-5,6):
		box(Vector3(i*8,0.4,-8.8),Vector3(0.8,3,0.8),INK)
		model(z(10,90+absi(i)%5),Vector3(i*7,1.12,-18),6.4,90)
	crane=model(z(6,264),Vector3(0,1.13,-11),18)
	cargo=model(z(10,91),Vector3.ZERO,5.4,90)
	ferry=moving(build_node(),"Island ferry","Interiors_Coach",Vector3(0,3.8,-6))
	box(Vector3(0,0.42,0),Vector3(5,1.5,17),TEAL,ferry)
	box(Vector3(0,1.9,0),Vector3(4.8,1.9,13),CREAM,ferry)
	for i in 8:box(Vector3(0,2.12,i*1.4-5),Vector3(4.84,0.8,1.16),INK,ferry)
	box(Vector3(0,3.26,-3),Vector3(4,1.1,5),RED,ferry)
	box(Vector3(0,3.42,-4.2),Vector3(4.1,0.55,2.72),INK,ferry)
	tug=moving(build_node(),"Breakwater tug","",Vector3(0,3.2,-5.2))
	model(z(10,49),Vector3.ZERO,10,180,tug)
	barge=moving(build_node(),"Freight barge","",Vector3(0,5,-13.6))
	model(z(10,12),Vector3.ZERO,27,180,barge)

func boats() -> void:
	var a:=TAU*t/period
	var rise:=sin(a*18)*0.1
	ferry.position=Vector3(39*sin(a),rise,11-15*cos(a))
	ferry.rotation.y=-PI/2-atan2(15*sin(a),39*cos(a))
	ferry.rotation.z=rise*0.21
	tug.position=Vector3(54-108*smoothstep(0,66,t),rise,31)
	tug.rotation.y=PI/2
	barge.position=Vector3(-55+55*smoothstep(0,19,t)+55*smoothstep(36,65,t),rise,-4)
	barge.rotation.y=-PI/2
	barge.visible=data.mode==0
	ferry.visible=data.mode==1
	cargo.visible=t>=20 and t<35 and barge.visible
	cargo.position=Vector3(0,3.4+sin((t-20)*PI/15)*6,-4-(t-20)*0.72)
	crane.rotation.y=sin(a)*0.45
	state="Ferry service" if ferry.visible else ("Unloading" if cargo.visible else "Cargo route")
	if crossed(8):sound("Harbor_Tugboat_Pass",tug.position)
	if barge.visible:
		if crossed(5):sound("Harbor_Barge_Pass",barge.position)
		if crossed(19):sound("Harbor_Steel_Chain",barge.position)
		if crossed(35):ops.deliver(self,16)
		if crossed(37):
			game.life.trade.export_surplus(self)
			sound("Harbor_Ship_Horn",barge.position)
	else:
		if crossed(1):
			data.riders=board(42,5)
			sound("Harbor_Ferry_Horn",ferry.position)
		if crossed(61):sound("Harbor_Rigging",ferry.position)
		loop("diesel","Harbor_Marine_Diesel",ferry)

func animate(dt:float) -> void:
	match kind:
		"Airfield":flight(dt)
		"Port":boats()

func mix() -> String:
	match kind:
		"Airfield":return "Aviation_Airport"
	return "Districts_Freight_Port"

func control() -> String:
	return {"Airfield":["Hold flights","Clear flights"],"Port":["Run ferry","Run cargo"]}[kind][int(data.mode)]

func action() -> void:
	data.mode=1-int(data.mode)
	match kind:
		"Port":sound("Harbor_Rigging",crane.position)
		_:game.soundscape.play("Interface_Confirm")


