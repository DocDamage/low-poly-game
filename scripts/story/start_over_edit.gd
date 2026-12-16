extends Node3D
## Absolute cue sheet for the 347.60-second vocal edit. Shots are sampled
## directly from the playhead, including after a delayed frame.
const Road=preload("res://scripts/story/start_over_road.gd")
const Hotel=preload("res://scripts/story/paradise_hotel.gd")
const Harbor=preload("res://scripts/story/start_over_harbor.gd")
const Air=preload("res://scripts/leisure/aviation_art.gd")
const LENGTH=347.60
const CUES=[
	[30.30,"wake","An hour earlier"],
	[33.75,"glass"],[37.35,"coat"],[39.00,"keys"],[40.92,"identity"],
	[44.55,"map"],[47.80,"hotel_pin"],[51.47,"handwriting"],[55.88,"note"],
	[59.30,"start"],[61.50,"lights"],[64.80,"bend"],[68.10,"palms"],
	[71.52,"wind"],[75.10,"sprint","Coast road"],[78.60,"mirror"],
	[82.12,"shift"],[85.40,"hands"],[89.06,"passing"],[92.45,"lift"],
	[95.90,"crosswind"],[99.20,"pylons"],[102.50,"approach"],[106.15,"sign"],
	[109.75,"hall","Paradise Hotel    /    Third floor"],[112.95,"wall"],
	[115.85,"ruth"],[119.50,"late"],[121.50,"pause"],[123.65,"stairs"],
	[127.20,"fruit","Harbor Street"],[130.50,"slide"],[134.20,"pedals"],[138.20,"launch"],
	[141.20,"sirens"],[144.48,"laugh"],[147.95,"dusk"],[151.47,"dial"],
	[154.90,"sweep"],[158.48,"faces"],[161.95,"wheels"],[165.20,"wheelhouse"],
	[168.58,"line"],[171.90,"wing"],[175.40,"dive"],[178.80,"canopy"],
	[182.05,"chase"],[185.65,"slow"],[189.60,"county","Avalon County    /    City limit"],
	[192.85,"quiet"],[196.42,"past"],[199.55,"offer"],[202.64,"choose"],
	[206.26,"run"],[209.75,"regret"],[213.25,"resolve"],[216.52,"answer"],
	[219.92,"breakaway"],[223.32,"roll"],[226.78,"guitar"],[230.18,"drop"],
	[233.52,"chute"],[236.95,"streak"],[240.42,"loop"],[243.83,"summit"],
	[247.85,"pulse"],[251.33,"profile"],[254.60,"hand"],[258.05,"turn"],
	[261.45,"ignite"],[264.85,"reprise"],[268.35,"twin"],[271.65,"choice"],
	[275.00,"dash"],[278.50,"sun"],[281.92,"dissolve"],[285.36,"rise"],
	[288.64,"open"],[292.15,"harbor"],[295.42,"race"],[298.85,"other"],
	[302.19,"jump"],[305.55,"rush"],[309.05,"return"],[312.43,"together"],
	[315.85,"loose"],[319.25,"paper_trail"],
	[322.40,"driver"],[325.10,"handoff"],[326.70,"denial"],[329.50,"again"],
	[332.90,"print"],[336.20,"exposure"],[338.80,"title"]
]
var movie
var road
var harbor=Harbor.new()
var hotel
var sky:Node3D
var plane:Node3D
var rotor:Node3D
var diver
var canopy:Node3D
var rings=[]
const FLIGHT=["lift","crosswind","wing","dive","canopy","roll","guitar","drop","chute","loop","summit"]
const AERIAL=["approach","return","dissolve"]

static func timeline(short:Array) -> Array:
	# The first eleven shots play over the guitar intro. The taxi dialogue is
	# recalled as a silent, subtitled exchange over the last vocal refrain.
	var result=short.slice(0,11)
	for i in CUES.size():
		var cue=CUES[i]
		var next=CUES[i+1][0] if i+1<CUES.size() else LENGTH
		var row={"id":cue[1],"at":cue[0],"seconds":next-cue[0],"feature":cue[0]<322.4}
		if cue.size()>2:row.place=cue[2]
		if not row.feature:
			for original in short:
				if original.id==row.id:row.merge(original)
		result.append(row)
	return result

func setup(director):
	movie=director
	road=Road.new()
	add_child(road)
	road.setup(movie)
	hotel=Hotel.new()
	add_child(hotel)
	hotel.setup(movie)
	add_child(harbor)
	harbor.setup(movie)
	sky=movie.story.stage.group(self)
	plane=movie.story.stage.group(sky)
	rotor=Air.plane(plane,movie.story.stage)
	diver=movie.lead(sky)
	canopy=Air.canopy(diver)
	for i in 3:
		var hoop=Air.ring(sky,11.,.4,Air.GOLD if i==0 else Air.MINT)
		hoop.rotation.x=PI/2.
		rings.append(hoop)
	hide()

func sample(row,phase:float):
	var now:float=row.at+phase
	var t:float=phase/row.seconds
	var id:String=row.id
	var is_hotel=now>=109.75 and now<141.20
	hotel.visible=is_hotel
	sky.visible=FLIGHT.has(id)
	harbor.visible=id in ["harbor","race","jump","rush"]
	road.visible=not harbor.visible and not is_hotel and not sky.visible and not AERIAL.has(id)
	movie.titles.animate("wheel" if id in ["lights","sirens","ignite"] else "curb",t,phase)
	movie.titles.grade.set_shader_parameter("memory",.92 if id in ["past","other"] else 0.)
	if id in ["regret","pulse","quiet","offer","profile"]:
		movie.titles.grade.set_shader_parameter("neon",.21)
	if id in ["wake","dissolve","paper_trail"]:
		movie.titles.grade.set_shader_parameter("exposure_burn",1.-smoothstep(0.,.18,t) if id=="wake" else smoothstep(.86,1.,t))
	if is_hotel:hotel.sample(now)
	elif harbor.visible:harbor.sample(id,t,now)
	elif sky.visible:airshot(id,t,now)
	elif road.visible:road.sample(id,t,now)
	else:
		var pos=Vector3(-28.,0,84.)
		if id=="approach":pos=Vector3(-1410,0,-461)
		if id=="return":pos=movie.CURB
		if id=="dissolve":pos=Vector3(-780,0,-306)
		var direction=Vector3(sin(t*.74-.3),.65,cos(t*.74-.3))
		movie.view(pos+direction*lerpf(153.,52.,t),pos+Vector3.UP*5,56.-9.*t,5.-6.*t)

func airshot(id:String,t:float,now:float):
	var jump=id in ["dive","canopy","drop","chute"]
	var open=id in ["canopy","chute"]
	diver.visible=jump
	plane.visible=not jump
	var center:=Vector3(-260.,235.,65.)
	if id in ["roll","guitar","drop","chute"]:center=Vector3(460.,313.,-374.)
	if id in ["loop","summit"]:center=Vector3(-916.,270.,-180.)
	for i in rings.size():
		rings[i].visible=not jump and id in ["crosswind","guitar","summit"]
		rings[i].position=center+Vector3(0,0,50-55*i)
	if jump:
		canopy.visible=open
		var y:=(-112.-22.*t) if open else (-20.*t-86.*t*t)
		diver.position=center+Vector3(t*9.,y,-45.-t*39.)
		diver.rotation=Vector3(-.06 if open else -1.25+.22*sin(t*TAU),-.2,.16*sin(t*TAU))
		diver.pose(now,0.)
		for i in 2:
			diver.arms[i].rotation.z=(-1 if i==0 else 1)*(2.48 if open else 1.4)
			diver.elbows[i].rotation.x=.58
			diver.thighs[i].rotation.x=.46 if open else .1
			diver.shins[i].rotation.x=-.74 if open else -1.
		var a:=t*1.73+(2.5 if open else -1.3)
		var dist:=11. if open else 4.+t*4.
		movie.view(diver.position+Vector3(sin(a)*dist,3.+3.*t,cos(a)*dist),diver.position+Vector3.UP*(2.8 if open else .8),56.,-7.+t*12.)
	else:
		plane.position=center+Vector3(3.*sin(t*PI),2.*sin(PI*t),95.-143.*t)
		plane.rotation=Vector3(.06*sin(t*TAU),-.07*cos(t*PI),TAU*t if id in ["roll","loop"] else .5*sin(t*PI))
		rotor.rotation.z=now*39.
		var eye=Vector3(-11,4,9) if id in ["lift","roll"] else Vector3(10,3,-12)
		if id in ["crosswind","guitar","summit"]:eye=Vector3(0,4,15)
		if id=="wing":eye=Vector3(6.6,2,1.5)
		movie.view(plane.position+eye+Vector3(2.*t,5.*t,4.*t),plane.position,54.,-7.*sin(t*PI))
