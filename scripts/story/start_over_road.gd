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
	var dome=MeshInstance3D.new()
	var globe=SphereMesh.new()
	globe.radius=590
	globe.height=1180
	dome.mesh=globe
	sky.shader=SKY
	dome.material_override=sky
	dome.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(dome)
	var road=Props.new()
	road.panel(Vector3(0,-.29,0),Vector3(17.,.56,530.),"273143")
	for side in [-1,1]:
		road.panel(Vector3(7.83*side,.15,0),Vector3(.34,.3,530),"6e6170")
		road.panel(Vector3(7.83*side,.85,0),Vector3(.13,.16,530),"b9b4a5")
		road.panel(Vector3(7.3*side,.002,0),Vector3(.12,.01,530),"e0dece")
		road.panel(Vector3(.13*side,.002,0),Vector3(.13,.01,530),"ffba27")
	road.bake(self)
	for i in 12:
		var seg=stage.group(self)
		spans.append(seg)
		var strip=Props.new()
		for side in [-1,1]:
			for j in 4:
				strip.panel(Vector3(side*3.65,0,j*7),Vector3(.114,.02,3.5),"f6ddd7")
				strip.panel(Vector3(side*7.83,.56,j*7),Vector3(.16,.68,.15),"624858")
				strip.panel(Vector3(side*7.65,.31,j*7),Vector3(.08,.14,.14),"ffc164")
			strip.beam(Vector3(7.6*side,.2,0),Vector3(7.6*side,8,0),.155,"212437")
			strip.beam(Vector3(7.6*side,8,0),Vector3(5.32*side,8.82,0),.125,"25273a")
			strip.panel(Vector3(5.2*side,8.74,0),Vector3(.91,.14,.41),"ffbf76")
		strip.bake(seg)
		var palm=stage.group(seg)
		palm.position=Vector3(-10 if i%2 else 10,0,6)
		palm.rotation.y=i*.93
		trees.append(palm)
		var leaves=Props.new()
		var crown=Vector3(.56,6.5+i%4,0)
		leaves.beam(Vector3.DOWN*2,crown,.34,"523d43")
		for j in 10:
			var direction=Vector3.RIGHT.rotated(Vector3.UP,j*TAU/10.)
			var mid=crown+direction*2.+Vector3.UP*(.67+j%3*.23)
			var tip=crown+direction*3.58+Vector3.DOWN*(.18+j%3*.46)
			var w=direction.cross(Vector3.UP)*.52
			var c=Color("185663" if j%2 else "286969")
			for points in [[crown,mid-w,tip,mid+w],[crown,mid+w,tip,mid-w]]:
				leaves.face(points[0],points[1],points[2],points[3],c)
		leaves.bake(palm)
	skyline=stage.group(self)
	var city=Props.new()
	var windows=Props.new()
	var rng=RandomNumberGenerator.new()
	rng.seed=309
	for i in 82:
		var side=1 if i%2 else -1
		var pos=Vector3(side*rng.randf_range(40,165),-6.,(i%41)*13.-265.)
		var h=rng.randf_range(12.,78.)
		city.panel(pos+Vector3.UP*h*.5,Vector3(13,h,13),["243658","292c52","3a3567"][i%3],.86)
		city.panel(pos+Vector3.UP*(h+1.),Vector3(7,2,6),"222743")
		for j in range(9,int(h)-2,4):
			windows.panel(pos+Vector3(-6.53*side,j,0),Vector3(.08,.55,9),["fc9476","6bcbde","b778c6"][i%3])
	city.bake(skyline,false)
	windows.bake(skyline,false)

func make_map():
	chart=stage.group(car)
	var page=Props.new()
	page.panel(Vector3.ZERO,Vector3(.46,.005,.295),"ffebbc")
	for j in 10:
		page.panel(Vector3(j*.042-.191,.004,.0),Vector3(.004,.002,.265),"bcb497")
	for j in 6:
		page.panel(Vector3(.0,.004,j*.046-.114),Vector3(.425,.002,.004),"d6b986")
	for i in range(24):
		for radius in [.047,.054]:
			var a=i*TAU/24
			var b=(i+1)*TAU/24
			var mark=Vector3(-.124,.008,.01)
			page.beam(mark+Vector3(sin(a),0,cos(a))*radius,mark+Vector3(sin(b),0,cos(b))*radius,.004,"c63530")
	page.panel(Vector3(.067,.006,-.035),Vector3(.22,.004,.066),"ffe9ba")
	page.panel(Vector3(.013,.008,.096),Vector3(.37,.004,.05),"f7ddb1")
	page.bake(chart,false)
	address=stage.signpost(chart,"PARADISE  •  309",Vector3(.067,.012,-.035),.00051)
	warning=stage.signpost(chart,"BRING RUTH HOME",Vector3(.013,.014,.096),.00063)
	for label in [address,warning]:
		label.rotation.x=-PI/2.
		label.modulate=Color("8f1b37")
		label.outline_size=0
	var key=Props.new()
	key.drum(Vector3(.144,-.04,.076),.022,.006,"f2ba59",Basis(Vector3.RIGHT,PI/2.))
	key.beam(Vector3(.144,-.04,.076),Vector3(.16,-.127,.063),.011,"f2ba59")
	key.bake(car.ignition)

func make_signs():
	for kind in ["county","hotel"]:
		var sign=stage.group(self)
		var lodge=kind=="hotel"
		if lodge:hotel=sign
		else:county=sign
		var frame=Props.new()
		for x in [-2,2]:frame.panel(Vector3(x,2.8,0),Vector3(.14,5.6,.14),"38485a")
		frame.panel(Vector3.UP*5.,Vector3(7.6,2.74,.25),"ff6d84" if lodge else "f5ecae",.06)
		frame.panel(Vector3.UP*5.,Vector3(7.4,2.54,.27),"251543" if lodge else "08515b")
		frame.bake(sign,false)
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
