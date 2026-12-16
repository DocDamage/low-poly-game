extends Node3D
## Two-door coupe. Local -Z is forward, axle centres are 3 m apart.
const Props=preload("res://scripts/story/paradise_props.gd")
const BLUE="80c9e9"
const DEEP="347597"
const TRIM="d5e4e1"
const CREAM="ffefd2"
const NAVY="17273a"
const TIRE_RADIUS=.375
var roof:Node3D
var steering:Node3D
var ignition:Node3D
var throttle:Node3D
var hubs:=[]
var hinges:={}

func setup(stage):
	roof=stage.group(self)
	steering=stage.group(self,Vector3(-.42,.886,-.314))
	ignition=stage.group(self,Vector3(-.228,.748,-.43))
	throttle=stage.group(self,Vector3(-.302,.357,-.493))
	var body=Props.new()
	var lamps=Props.new()
	var side_axis:=Basis(Vector3.BACK,PI*.5)
	var lamp_axis:=Basis(Vector3.RIGHT,PI*.5)
	body.panel(Vector3(0,.103,0),Vector3(1.55,.084,4.49),NAVY,.22)
	body.panel(Vector3(0,.398,-.63),Vector3(1.71,.542,.053),NAVY)
	body.panel(Vector3(0,.357,1.358),Vector3(1.636,.324,1.78),NAVY,.079)
	body.panel(Vector3(0,.357,-1.363),Vector3(1.636,.324,1.78),NAVY,.079)
	body.panel(Vector3(0,.68,-1.49),Vector3(1.96,.51,1.67),BLUE,.185)
	body.panel(Vector3(0,.68,1.455),Vector3(1.96,.51,1.70),BLUE,.185)
	body.panel(Vector3(0,.942,-1.5),Vector3(1.74,.095,1.55),"9cd8ec",.175)
	body.panel(Vector3(0,.941,1.59),Vector3(1.74,.08,1.33),"9cd8ec",.175)
	body.panel(Vector3(0,.514,-2.34),Vector3(1.96,.127,.13),TRIM,.056)
	body.panel(Vector3(0,.474,2.34),Vector3(1.96,.122,.13),TRIM,.056)
	body.panel(Vector3(0,.73,-2.328),Vector3(1.67,.305,.043),NAVY)
	for row in 6:
		body.panel(Vector3(0,.609+row*.046,-2.357),Vector3(.938,.012,.022),TRIM)
	for s in [-1,1]:
		body.panel(Vector3(.822*s,.226,0),Vector3(.119,.198,3.978),NAVY)
		body.panel(Vector3(.865*s,.354,0),Vector3(.175,.126,4.35),DEEP,.045)
		body.panel(Vector3(.944*s,.389,0),Vector3(.045,.04,4.21),TRIM)
		body.panel(Vector3(.885*s,.666,-.731),Vector3(.177,.553,.234),BLUE)
		body.panel(Vector3(.881*s,.969,1.544),Vector3(.146,.138,1.504),BLUE,.061,Basis(Vector3.RIGHT,-.082))
		body.panel(Vector3(.883*s,1.04,1.54),Vector3(.093,.029,1.528),TRIM,.04,Basis(Vector3.RIGHT,-.082))
		for z in [-1.49,1.49]:
			for i in 12:
				var a:=PI*i/12.
				var b:=PI*(i+1)/12.
				var rim:=Vector3(.986*s,.381,z)
				body.beam(rim+Vector3(0,sin(a),cos(a))*.41,rim+Vector3(0,sin(b),cos(b))*.41,.021,TRIM)
			body.panel(Vector3(.977*s,.855,z),Vector3(.022,.027,1.381),TRIM)
			var hub=stage.group(self,Vector3(s*.888,TIRE_RADIUS,z))
			hubs.append(hub)
			var wheel=Props.new()
			for spec in [[.375,.242,"161625"],[.303,.252,CREAM],[.215,.264,"394f65"],[.186,.273,TRIM],[.116,.286,DEEP],[.063,.303,TRIM]]:
				wheel.drum(Vector3.ZERO,spec[0],spec[1],spec[2],side_axis,24)
			for i in 6:
				var angle:=TAU*i/6
				wheel.drum(Vector3(.138*s,.15*cos(angle),.15*sin(angle)),.02,.01,"47526b",side_axis,8)
			wheel.bake(hub)
		for x in [.562,.758]:
			body.drum(Vector3(s*x,.742,-2.349),.104,.063,TRIM,lamp_axis)
			lamps.drum(Vector3(s*x,.742,-2.388),.086,.022,"fff2b4",lamp_axis)
		for j in 3:
			var rear:=Vector3(s*(.47+.137*j),.727,2.322)
			body.panel(rear,Vector3(.129,.227,.06),NAVY)
			lamps.panel(rear+Vector3.BACK*.04,Vector3(.091,.18,.036),"ff3a4c")
		# The hinges turn around the front edge of each door.
		var hinge=stage.group(self,Vector3(.916*s,0,-.617))
		hinges[s]=hinge
		var door=Props.new()
		door.panel(Vector3(0,.658,.611),Vector3(.127,.531,1.216),BLUE,.025)
		door.panel(Vector3(.064*s,.855,.611),Vector3(.017,.027,1.205),TRIM)
		door.panel(Vector3(.076*s,.792,1.016),Vector3(.037,.041,.19),TRIM,.014)
		door.panel(Vector3(-.066*s,.663,.622),Vector3(.027,.44,1.134),NAVY)
		door.beam(Vector3(0,.921,.16),Vector3(.158*s,1.022,.115),.032,TRIM)
		door.drum(Vector3(.167*s,1.043,.115),.075,.055,TRIM,lamp_axis)
		door.bake(hinge)
		body.panel(Vector3(.42*s,.342,.128),Vector3(.676,.126,.63),"3a4b60",.08)
		body.panel(Vector3(.42*s,.724,.433),Vector3(.689,.74,.16),"334662",.063,Basis(Vector3.RIGHT,.112))
		for k in 6:
			body.panel(Vector3(.42*s+.083*k-.211,.753,.353),Vector3(.066,.552,.038),"516a79",.013,Basis(Vector3.RIGHT,.112))
		body.panel(Vector3(.42*s,1.1,.504),Vector3(.43,.203,.166),NAVY,.06)
	body.panel(Vector3(0,.707,2.328),Vector3(.506,.18,.041),CREAM)
	var plate=stage.signpost(self,"AV  •  309",Vector3(0,.707,2.353),.0022)
	plate.modulate=Color(NAVY)
	plate.outline_size=0
	body.panel(Vector3(0,.78,-.548),Vector3(1.746,.277,.235),NAVY,.042)
	body.panel(Vector3(0,.773,-.424),Vector3(1.63,.021,.018),TRIM)
	for x in [-.52,-.351]:
		body.drum(Vector3(x,.822,-.429),.079,.012,TRIM,lamp_axis)
		body.drum(Vector3(x,.822,-.414),.067,.024,"132435",lamp_axis)
		lamps.beam(Vector3(x,.822,-.398),Vector3(x-.028,.854,-.398),.007,"ff8b5d")
	lamps.panel(Vector3(0,.832,-.423),Vector3(.211,.062,.028),"76ead9")
	body.beam(Vector3(-.42,.705,-.511),steering.position,.054,NAVY)
	body.drum(ignition.position,.035,.031,TRIM,lamp_axis)
	var pedal=Props.new()
	pedal.panel(Vector3(0,-.082,0),Vector3(.089,.164,.025),"9cb2c1")
	pedal.panel(Vector3(0,-.082,.013),Vector3(.077,.153,.014),"394458")
	for i in 5:pedal.panel(Vector3(0,-.026-.029*i,.021),Vector3(.064,.009,.008),TRIM)
	pedal.bake(throttle)
	body.panel(Vector3(-.483,.289,-.491),Vector3(.123,.114,.031),"4d6172")
	for i in 4:body.panel(Vector3(-.483,.255+.023*i,-.473),Vector3(.112,.012,.013),NAVY)
	body.bake(self)
	lamps.bake(self,false)
	var top=Props.new()
	top.panel(Vector3(0,1.624,.231),Vector3(1.763,.112,1.784),CREAM,.167)
	top.panel(Vector3(0,1.568,.229),Vector3(1.78,.029,1.797),TRIM,.174)
	for s in [-1,1]:
		top.beam(Vector3(.87*s,.92,-.698),Vector3(.777*s,1.59,-.59),.065,TRIM)
		top.beam(Vector3(.854*s,.926,1.375),Vector3(.772*s,1.581,.95),.153,CREAM)
		top.beam(Vector3(.897*s,.92,.683),Vector3(.812*s,1.594,.669),.055,TRIM)
	top.bake(roof)
	var rim=Props.new()
	for i in 24:
		var a:=i*TAU/24
		var b:=(i+1)*TAU/24
		rim.beam(Vector3(cos(a),sin(a),0)*.184,Vector3(cos(b),sin(b),0)*.184,.026,"542d29")
	rim.panel(Vector3.ZERO,Vector3(.366,.034,.024),TRIM)
	rim.drum(Vector3.ZERO,.052,.065,DEEP,lamp_axis)
	rim.bake(steering)
	steering.rotation.x=-.37
	stage.block(ignition,Vector3(.041,.019,.062),Vector3(0,0,.042),TRIM)
	stage.block(ignition,Vector3(.058,.036,.027),Vector3(0,0,.081),NAVY)

func drive(distance_m:float):
	for wheel in hubs:wheel.rotation.x=-distance_m/TIRE_RADIUS

func doors(side:int,amount:float):
	hinges[side].rotation.y=side*clampf(amount,0.,1.)*1.19

func seat(side:int)->Vector3:
	return Vector3(.42*side,-.11,.18)

# Solve the two links in the shoulder's own space so the grip survives a
# different player height, clothing width, lean or steering angle.
static func reach(actor,index:int,point:Vector3):
	var rel:Vector3=actor.chest.to_local(point)-actor.arms[index].position
	var d:=clampf(rel.length(),.02,.55)
	var pitch:=atan2(Vector2(rel.x,rel.z).length(),-rel.y)
	var upper:=.27
	var lower:=.281
	pitch-=acos(clampf((upper*upper+d*d-lower*lower)/(2.*upper*d),-1.,1.))
	actor.arms[index].rotation=Vector3(pitch,atan2(-rel.x,-rel.z),0)
	actor.elbows[index].rotation=Vector3(PI-acos(clampf((upper*upper+lower*lower-d*d)/(2.*upper*lower),-1.,1.)),0,0)

func grip(actor):
	for i in 2:reach(actor,i,steering.to_global(Vector3(.177*(2*i-1),.048,0)))

func sit(actor,side:int):
	actor.position=seat(side)
	actor.rotation=Vector3.ZERO
	actor.seated=true
	actor.pose(0.,0.)
	for i in 2:
		actor.thighs[i].rotation.x=1.779
		actor.shins[i].rotation.x=-1.42
		actor.arms[i].rotation=Vector3(.19,0,.08*(2*i-1))
		actor.elbows[i].rotation=Vector3(1.18,0,0)
	if side<0:grip(actor)
