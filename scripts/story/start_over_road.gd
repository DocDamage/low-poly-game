extends Node3D
## A moving stretch of causeway, photographed in car space. Relative road,
## palm, wheel and skyline speeds all come from the same travelled distance.
const Props=preload("res://scripts/story/paradise_props.gd")
const Coupe=preload("res://scripts/story/paradise_coupe.gd")
const SKY=preload("res://scripts/story/start_over_sky.gdshader")
var movie
var stage
var car
var hero
var ruth
var chart
var flash
var sky=ShaderMaterial.new()
var trees=[]
var spans=[]
var skyline
var county
var hotel
var ghost
var other_car
var address
var warning

func setup(director):
	movie=director
	stage=movie.story.stage
	position=Vector3(0,1750,0)
	car=Coupe.new()
	add_child(car)
	car.setup(stage)
	hero=movie.lead(car)
	ruth=stage.actor("Ruth",car)
	for actor in [hero,ruth]:actor.set_process(false)
	car.sit(hero,-1)
	car.sit(ruth,1)
	flash=stage.glow(car,Vector3(1.05,1.9,-.75),5)
	other_car=stage.motor(self,true)
	ghost=stage.motor(self)
	ghost.rotation.y=PI
	var lamp=stage.glow(car,Vector3(-.85,1.55,-1.25),4.)
	lamp.light_color=Color("ffd5b3")
	lamp.light_energy=.78
	make_road()
	make_map()
	make_signs()

func make_road():
	var dome=preload("res://scripts/story/location_art.gd").place(self,"Horizon")
	sky.shader=SKY
	dome.material_override=sky
	dome.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	Props.mount(self,"roadroad0")
	for i in 12:
		var seg=stage.group(self)
		spans.append(seg)
		Props.mount(seg,"roadstrip0")
		var palm=stage.group(seg)
		palm.position=Vector3(-10 if i%2 else 10,0,6)
		palm.rotation.y=i*.93
		trees.append(palm)
		Props.mount(palm,"roadleaves"+str(i%4))
	skyline=stage.group(self)
	Props.mount(skyline,"roadcity0",false)
	Props.mount(skyline,"roadwindows0",false)

func make_map():
	chart=stage.group(car)
	Props.mount(chart,"roadpage0",false)
	address=stage.signpost(chart,"PARADISE  •  309",Vector3(.067,.012,-.035),.00051)
	warning=stage.signpost(chart,"BRING RUTH HOME",Vector3(.013,.014,.096),.00063)
	for label in [address,warning]:
		label.rotation.x=-PI/2.
		label.modulate=Color("8f1b37")
		label.outline_size=0
	Props.mount(car.ignition,"roadkey0")

func make_signs():
	for kind in ["county","hotel"]:
		var sign=stage.group(self)
		var lodge=kind=="hotel"
		if lodge:hotel=sign
		else:county=sign
		Props.mount(sign,"roadframe"+str(int(lodge)),false)
		var label=stage.signpost(sign,"P A R A D I S E" if lodge else "AVALON COUNTY",Vector3(0,5.34,.155),.019)
		label.modulate=Color("ff83bd" if lodge else "ecdcb2")
		stage.signpost(sign,"H O T E L    •    VACANCY" if lodge else "CITY LIMIT   /   ROUTE SIX",Vector3(0,4.48,.16),.010)

func distance_at(clock:float) -> float:
	# Integral of linear acceleration at launch, braking and a hill start.
	if clock<59.:return 0.
	if clock<64.:return pow(clock-59.,2.)*2.
	if clock<185.:return 50.+20.*(clock-64.)
	if clock<190.:return 2470.+20.*(clock-185.)-2.*pow(clock-185.,2.)
	if clock<206.:return 2520.
	if clock<211.:return 2520.+2.*pow(clock-206.,2.)
	return 2570.+20.*(clock-211.)

func sample(id:String,t:float,time:float):
	var distance=distance_at(time)
	var moving=distance_at(time+.1)-distance>.02
	var sunset=smoothstep(135.,155.,time)*(1.-smoothstep(245.,293.,time))
	sky.set_shader_parameter("dusk",sunset)
	sky.set_shader_parameter("sunrise",smoothstep(272.,304.,time))
	skyline.position.z=sin(time*.095)*57.
	skyline.visible=time<187. or time>260.
	for i in spans.size():
		spans[i].position.z=fposmod(distance+i*28.,336.)-168.
		trees[i].visible=time<180. or time>257.
	hotel.visible=id=="sign"
	hotel.position=Vector3(7.,0,-14.-(1.-t)*31.)
	county.visible=time>=185. and time<=206.
	county.position=Vector3(8.7,0,-6.+distance-2520.)
	county.rotation.y=-.5
	var both=time>=141.2
	car.position=Vector3(1.97+.68*sin(distance*.012),.017+.009*sin(distance*1.3),0)
	car.rotation=Vector3(.007*sin(distance*.6),-.008*cos(distance*.012),-.02*sin(distance*.022))
	car.drive(distance)
	car.steering.rotation.z=.18*sin(.017*distance)+.41*sin(.072*distance)
	car.ignition.rotation.z=.95*smoothstep(59.45,60.2,time)
	other_car.visible=moving and time>62
	other_car.position=Vector3(5.5,0,fposmod(distance*.31+14.,68.)-34.)
	ghost.visible=moving
	ghost.position=Vector3(-2.2,.02,fposmod(distance*2.,145.)-72.5)
	ruth.visible=both
	car.sit(hero,-1)
	car.sit(ruth,1)
	var talk=1. if time>=189. and time<206. else .0
	hero.head.rotation=Vector3(-.58*(1.-smoothstep(30.3,33.5,time)), -talk*.82-.13*sin(time*2.),.02*cos(time))
	ruth.head.rotation=Vector3(.12*sin(time*2.1),.42+.46*talk,.11*cos(time))
	hero.chest.rotation.x=-.1*smoothstep(30.3,33.8,time)+.025*sin(time*2.8)
	car.grip(hero)
	var alert=id in ["lights","sirens","passing","chase"]
	flash.light_energy=(1.4+.4*sin(time*5.)) if alert else .61
	flash.light_color=Color("ff465d" if sin(time*5.)>0. else "427eff") if alert else Color("ff9c7e")
	var slide=smoothstep(198.,201.1,time)
	chart.visible=(time<109.75 or (time>=190. and time<=206.) or time>=315.85)
	chart.position=Vector3(.27,.97,-.52)
	chart.rotation=Vector3(.25,0,0)
	if time>=190.:
		chart.position=Vector3(-.21,.89,-.039).lerp(Vector3(.325,.79,-.018),slide)
		chart.rotation=Vector3(.39,.12,.09)
	if id in ["hands","shift","keys","start"]:Coupe.reach(hero,1,car.ignition.global_position)
	if id in ["offer","choose"]:
		Coupe.reach(hero,1,chart.to_global(Vector3(-.189,0,0)))
		Coupe.reach(ruth,0,chart.to_global(Vector3(.176,0,0)))
	if id=="dial":Coupe.reach(ruth,0,car.to_global(Vector3(0,.82,-.39)))
	if id=="laugh":ruth.head.rotation.x+=.29*sin(PI*t)
	if id in ["loose","paper_trail"]:
		var fly=(time-315.85)/6.55
		chart.position+=Vector3(2.8*fly,2.6*fly,5.*fly*fly)
		chart.rotation+=Vector3(1.5*fly,5.*fly,2.*fly)
	frame(id,t,time)

func shot(from:Vector3,target:Vector3,fov:float,roll:=0.):
	movie.view(car.to_global(from),car.to_global(target),fov,roll)

func frame(id:String,t:float,time:float):
	var f:Vector3=car.to_local(movie.face(hero))
	var r:Vector3=car.to_local(movie.face(ruth))
	var e=smoothstep(0.,1.,t)
	var drive=Vector3(0,.88,0)
	car.roof.visible=true
	match id:
		"wake","identity","mirror","other","regret","profile":
			var side=1. if id in ["wake","mirror","profile"] else -1.
			shot(f+Vector3(side*(.8-.28*e),.02,-.61),f,39.,3.*(1.-e))
		"glass","palms","laugh","quiet","past","answer":
			var p=r if time>140. else f
			shot(p+Vector3(1.32-.45*e,.08,-.39),p+Vector3(0,-.07,-.07),36.,-2.*e)
		"coat":shot(f+Vector3(-.64,.045,-.39),f+Vector3(0,-.28+.24*e,0),36.)
		"map","hotel_pin","handwriting","note","offer","choose","loose","paper_trail":
			car.roof.hide()
			var center=chart.position
			if id=="hotel_pin":center+=Vector3(.071,0,-.04)
			if id=="handwriting" or id=="note":center+=Vector3(.034,0,.094)
			var h=.29 if id in ["note","hotel_pin","handwriting"] else .75
			if id=="paper_trail":h=1.+2.*t
			shot(center+Vector3(.04,h*(1.-.16*e),.14),center,48.,3.*cos(t*PI))
		"keys","start","shift","hands","dial","wheelhouse","hand","choice","ignite":
			var target=Vector3(-.39,.89,-.31) if id not in ["keys","start","dial","ignite"] else Vector3(-.2 if id!="dial" else .02,.78,-.36)
			shot(target+Vector3(.32,.23,.44-.16*e),target,38.,4.*sin(t*PI))
		"faces","resolve","twin","together":
			shot(Vector3(-.16+.32*t,1.35,-1.39+.21*t),(r+f)*.5-Vector3.UP*.08,47.)
		"wind","pylons","sun","rise","open","sprint","run":
			car.roof.hide()
			shot(Vector3(-.18,1.34,.12),Vector3(1.5,.95+1.8*t,-13.),59.+4.*t,-1.6*sin(time))
		"county","sign":
			var sign=hotel if id=="sign" else county
			movie.view(to_global(Vector3(1,2.1+2.*e,1.1)),sign.to_global(Vector3.UP*5.),49.-11.*t)
		"wheels","race","passing","streak":
			shot(Vector3(2.54,.24+.4*t,-2.9+3.6*t),Vector3(.78,.55,-1.31+2.72*t),58.,-4.)
		"chase","lights","dash","return","breakaway","rush":
			shot(Vector3(-.9+2.*e,1.3+2.*t,5.3+3.*e),Vector3(0,.75,-1.9),50.+7.*t,2.-4.*e)
		"line","slow","sweep","reprise","turn":
			shot(Vector3(-2.+3.*t,11.+8.*e,4.-3.*t),drive+Vector3.FORWARD*2.,50.,-12.+24.*e)
		_:
			shot(Vector3(5.*cos(PI*t),1.15+.88*sin(PI*t),-5.-1.1*e),drive,47.,-3.+6.*t)
