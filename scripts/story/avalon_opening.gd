extends Node3D
## The opening is one temporary set. All action is sampled from the edit clock,
## including the handoff across three cuts. Nothing is added to the saved world.
const Book = preload("res://scripts/story/avalon_book.gd")
const Titles = preload("res://scripts/story/opening_titles.gd")
const RADIO = "98.7 FM"
const CUTS = [
	{"id":"lens", "seconds":2.4},
	{"id":"skim", "seconds":2.2, "who":RADIO, "line":"Good morning, New Avalon!", "place":"The waterfront"},
	{"id":"shore", "seconds":3.0, "who":RADIO, "line":"Traffic’s backed up on the waterfront."},
	{"id":"brake", "seconds":2.9, "who":RADIO, "line":"Somebody’s lost a goat on Route Six.", "place":"Route Six"},
	{"id":"goat", "seconds":3.4, "who":RADIO, "line":"For once, the traffic report has a scapegoat."},
	{"id":"vote", "seconds":3.6, "who":RADIO, "line":"And apparently we’re voting on another parking garage.", "place":"The Green"},
	{"id":"rent", "seconds":3.2, "who":"June", "line":"Your rent is due in seven days. I take cash.", "place":"Fairhaven    /    07:00"},
	{"id":"cake", "seconds":1.9, "who":"June", "line":"And occasionally cake."},
	{"id":"lost", "seconds":3.5, "who":"{you}", "line":"Where am I? And why do I owe somebody money?"},
	{"id":"wheel", "seconds":1.8},
	{"id":"curb", "seconds":2.4},
	{"id":"driver", "seconds":2.7, "who":"Frankie", "line":"You left this in my cab last night."},
	{"id":"handoff", "seconds":1.6},
	{"id":"denial", "seconds":2.8, "who":"{you}", "line":"I’ve never been in your cab."},
	{"id":"again", "seconds":3.4, "who":"Frankie", "line":"Yeah, that’s what you said last time."},
	{"id":"print", "seconds":3.3, "who":"{you}", "line":"That’s me. On the pier."},
	{"id":"exposure", "seconds":2.6, "who":"{you}", "line":"In 1928.", "place":"Pier Seven    /    7 July 1928"},
	{"id":"title", "seconds":5.2}
]

# The two sidewalks sit above the cycle lanes and the street bed.
const CURB = Book.MAP.Fairhaven + Vector3(0,.34,-1.1)
const TAXI = Vector3(-1493.35,.16,-8.25)
const CROSSING = Vector3(-1421,.16,-8.25)
const PIER = Vector3(-18,.29,114)
var mix:=preload("res://scripts/story/opening_audio.gd").new()
const Edit=preload("res://scripts/story/start_over_edit.gd")
var cuts:Array=CUTS
var extended
var clock=0.
var saved_far
var shot := 0
var phase := 0.
var story
var titles
var camera:Camera3D
var room:Vector3
var saved_projection
var saved_near
var hero
var june
var frank
var ruth
var camera_box
var goat
var taxi
var hubs=[]
var paper
var plate
var protest
var petitioner
var key_light

func lead(parent):
	var person=story.stage.life._person(37,false,story.state().appearance)
	parent.add_child(person)
	person.set_process(false)
	return person

func start(owner_story, apartment:Vector3, overlay:Control, skip:Callable, short_cut:=false):
	story=owner_story
	room=apartment
	camera=story.hud.ed.rig.camera
	saved_projection=camera.projection
	saved_near=camera.near
	saved_far=camera.far
	titles=Titles.new()
	overlay.add_child(titles)
	titles.setup(skip)
	var stage=story.stage
	# The person caught in the opening must match the saved glass plate,
	# even after a haircut or outfit change later in the story.
	hero=lead(self)
	june=stage.actor("June",self)
	frank=stage.actor("Frankie",self)
	ruth=stage.actor("Ruth",self)
	for actor in [hero,june,frank,ruth]:
		actor.set_process(false)
	stage.clothe(ruth)
	camera_box=stage.group(ruth.chest)
	stage.block(camera_box,Vector3(.35,.23,.16),Vector3.ZERO,"422e29")
	for side in [-1,1]:
		stage.block(camera_box,Vector3(.025,.24,.17),Vector3(side*.15,0,0),"b98748")
	for i in 3:
		var ring=stage.cylinder(camera_box,[.094,.08,.055][i],.041,Vector3(0,0,-.09-.038*i),["291d20","d69d55","173342"][i])
		ring.rotation.x=PI*.5
	stage.block(camera_box,Vector3(.08,.045,.05),Vector3(-.09,.137,0),"ebc181")
	taxi=stage.motor(self,true)
	for side in [-1,1]:
		for i in 12:
			stage.block(taxi,Vector3(.025,.12,.135),Vector3(side*.89,.66,.135*i-.77),"29232d" if i%2 else "ffe4a8")
		stage.block(taxi,Vector3(.22,.18,.08),Vector3(side*.63,.74,2.05),"f44334",true)
		for z in [-1.32,1.35]:
			var hub=stage.group(taxi,Vector3(side*1.022,.48,z))
			hubs.append(hub)
			for i in 3:
				stage.block(hub,Vector3(.016,.045,.45),Vector3.ZERO,"58433c").rotation.x=i*PI/3.
			stage.cylinder(hub,.085,.042,Vector3.ZERO,"f4b536",true)
	goat=stage.goat.duplicate()
	add_child(goat)
	var walk=goat.find_child("AnimationPlayer",true,false)
	if walk and walk.has_animation("Walk"):walk.play("Walk")
	paper=stage.group(self)
	stage.block(paper,Vector3(.22,.153,.006),Vector3.ZERO,"ffebbf")
	stage.block(paper,Vector3(.19,.12,.002),Vector3(0,.004,.004),"c9a377")
	stage.signpost(paper,"7",Vector3(0,.006,.007),.0018).outline_size=0
	# A campaign placard on the vacant Green foreshadows the player's ballot.
	protest=stage.group(self,Book.MAP.Green)
	for side in [-1,1]:
		stage.block(protest,Vector3(.09,2,.1),Vector3(side*.95,1,0),"774328")
	stage.block(protest,Vector3(2.7,1.19,.11),Vector3(0,1.63,0),"143f43")
	stage.signpost(protest,"SAVE THE\nGREEN",Vector3(0,1.63,.064),.009)
	petitioner=stage.actor("Wren",protest,Vector3(-1.76,0,.3))
	petitioner.rotation.y=PI
	petitioner.set_process(false)
	key_light=stage.glow(self,Vector3.ZERO,4.)
	key_light.light_energy=1.05
	add_child(mix)
	var track=null if short_cut else mix.clip("start_over")
	if track and absf(track.get_length()-Edit.LENGTH)>.20:
		push_warning("This cut needs the 5:47.60 track. Playing the short intro.")
		track=null
	if track:
		cuts=Edit.timeline(CUTS)
		extended=Edit.new()
		add_child(extended)
		extended.setup(self)
		camera.far=maxf(saved_far,1100.)
	mix.start(story.main.soundscape.radio,cuts,track)
	begin_cut()
	frame()

func stop():
	mix.stop()
	camera.near=saved_near
	camera.far=saved_far
	camera.projection=saved_projection
	hide()
	titles.hide()

func advance(dt:float) -> bool:
	var next=mix.position(clock+dt)
	var delta=maxf(0.,next-clock)
	clock+=delta
	mix.advance(delta)
	phase+=delta
	var previous:=shot
	while phase>=cuts[shot].seconds:
		phase-=cuts[shot].seconds
		shot+=1
		if shot==cuts.size():return true
	if shot!=previous:begin_cut()
	frame()
	return false

func begin_cut():
	var row=cuts[shot]
	var id=row.id
	var kitchen=id in ["rent","cake","lost"]
	var outside=id in ["wheel","curb","driver","handoff","denial","again","print"]
	var traffic=id in ["brake","goat"]
	hero.visible=kitchen or (outside and id!="wheel") or id=="exposure"
	ruth.visible=id=="lens"
	june.visible=kitchen
	frank.visible=outside and id not in ["wheel","curb"]
	paper.visible=frank.visible
	taxi.visible=outside or traffic
	goat.visible=traffic
	protest.visible=id=="vote"
	key_light.visible=hero.visible or ruth.visible
	titles.caption(story.personalize(row.get("who","")),row.get("line",""),row.get("place",""))
	if extended:extended.visible=row.get("feature",false)
	if not extended or clock<26.1:mix.cue(id,phase)
	if id=="print":
		plate=story.ui.plate_card(titles)
	elif is_instance_valid(plate):
		plate.hide()
		plate.queue_free()
		plate=null
	# The audio listener follows the camera. Play location effects after the cut.
	match id:
		"goat":story.main.soundscape.play("Streets_Distant_Horn",CROSSING,"",.55)
		"curb":story.main.soundscape.play("Streets_Car_Pass",TAXI,"",.52)
		"driver":story.main.soundscape.play("Streets_Door_Shut",TAXI,"",.65)
		"handoff":story.main.soundscape.play("Interiors_Parcel",CURB,"",.4)

func view(eye:Vector3, target:Vector3, fov:float, bank:=0.):
	camera.projection=Camera3D.PROJECTION_PERSPECTIVE
	camera.near=.04
	camera.fov=fov
	camera.global_position=eye
	camera.look_at(target)
	camera.rotate_object_local(Vector3.FORWARD,deg_to_rad(bank))
	if key_light.visible:
		key_light.position=eye+camera.global_basis.x*.75+Vector3.UP*.6

func frame():
	var row=cuts[shot]
	var id=row.id
	var t:float=phase/row.seconds
	var ease:=smoothstep(0.,1.,t)
	if row.get("feature",false):
		extended.sample(row,phase)
		return
	titles.animate(id,t,phase)
	match id:
		"lens":
			pose(ruth,PIER,0.,-.14*(1.-ease))
			var lift:=smoothstep(.05,.68,t)
			for i in 2:
				ruth.arms[i].rotation.x=.64+.91*lift
				ruth.elbows[i].rotation.x=1.07
			camera_box.position=Vector3(0,.32+.39*lift,-.45)
			var lens:Vector3=camera_box.global_position
			view(lens+Vector3(.67*(1.-ease),.16*(1.-ease),-1.65+1.03*ease),lens+Vector3.UP*(1.-ease)*.24,39.-7.*ease)
		"skim":
			view(Vector3(1+2*t,.58+1.22*t,141-17.5*t),Vector3(7,1.7+1.9*t,117-11*t),57.,-3.+3.*ease)
		"shore":
			view(Vector3(-28-35*t,9+16*ease,136+8*t),Vector3(-64-16*t,4,78),49.-6.*ease,2.*(1.-ease))
		"brake","goat":route_six(id,t)
		"vote":
			petitioner.pose(phase,0.)
			petitioner.perform("wave",t,0.)
			var mark:Vector3=protest.position
			view(mark+Vector3(1.9-6*t,1.25+7*ease,3.8+8*t),mark+Vector3(-11*ease,1.63+2*ease,-6*ease),44.+13.*ease,-1.4*(1.-ease))
		"rent","cake","lost":apartment_scene(id,t,ease)
		"wheel","curb":arrival(id,t)
		"driver","handoff","denial","again","print":exchange(id,t,ease)
		"exposure":
			pose(hero,PIER-Vector3.BACK*2.8,PI+.55*(1.-ease),-.12+.13*ease)
			hero.head.rotation.y=-.3*(1.-ease)
			view(PIER+Vector3(.18*(1.-ease),1.36,-.46*ease),hero.position+Vector3.UP*(1.05+.24*ease),41.-7.*ease)
		"title":
			var pull:=t*(1.55-.55*t)
			view(Vector3(24,30,146).lerp(Vector3(62,68,207),pull),Vector3(-12,8,41).lerp(Vector3(-22,10,20),pull),45.+9.*ease)

func pose(actor, at:Vector3, yaw:float, pitch:=0., stride:=0.):
	actor.position=at
	actor.rotation.y=yaw
	actor.pose(phase*7.,stride)
	actor.head.rotation=Vector3(pitch+.02*sin(phase*4.),0,0)
	actor.chest.position.y=.005*sin(phase*3.)

# The cast mesh pivots at the chin, with eyes .16 m up and .18 m forward.
func face(actor) -> Vector3:
	return actor.head.to_global(Vector3(0,.19,-.08))

func route_six(id:String, t:float):
	var progress:=t if id=="brake" else 1.
	var remaining:=16.*pow(1.-progress,2)
	taxi.position=CROSSING+Vector3(-4.-remaining,0,0)
	for hub in hubs:hub.rotation.x=remaining/.46
	taxi.rotation=Vector3(-.034*sin(progress*PI),-PI*.5,0)
	goat.position=CROSSING+Vector3(0,0,lerpf(-3.65,-1.8,t) if id=="brake" else lerpf(-1.8,1.05,t))
	goat.rotation.y=PI-.4*smoothstep(.68,1.,t)
	if id=="brake":
		var bumper:Vector3=taxi.position+Vector3(2,.67,0)
		view(bumper+Vector3(1.55-.8*t,.12+.5*t,2.5),bumper+Vector3(-1.+2.1*t,.17,0),59.-7.*t,-4.+4.*t)
	else:
		var spot:Vector3=goat.position+Vector3.UP*.52
		view(spot+Vector3(2.8-.62*t,.22,1.54-.96*t),spot+Vector3(-.45,.1,0),36.-3.*t)

func apartment_scene(id:String, t:float, ease:float):
	var turn:=smoothstep(.1,.68,t) if id=="lost" else 0.
	pose(hero,room+Vector3(.18,0,4.12),.48-.23*turn,-.18+.19*turn)
	pose(june,room+Vector3(-.52,0,2.92),PI+.52,-.05)
	var june_face:Vector3=face(june)
	var player_face:Vector3=face(hero)
	match id:
		"rent":
			june.perform("wave",t,0.)
			view(room+Vector3(-.61+.32*t,1.46+.19*t,5.25-.62*t),june_face+Vector3(.25,-.1,0),46.-5.*ease)
		"cake":
			june.head.rotation.z=.13*sin(t*PI)
			june.head.rotation.x-=.09*sin(t*TAU)
			view(june_face+Vector3(.9-.23*t,.08,.73),june_face-Vector3(.08,-.02,0),40.)
		"lost":
			hero.perform("reach",.7*t,0.)
			hero.head.rotation.y=.34*sin(t*TAU)
			view(room+Vector3(.39+.28*t,1.58,2.12+.36*ease),player_face+Vector3(-.12,-.1,0),38.-4.*ease)

func arrival(id:String, t:float):
	var wheel:=id=="wheel"
	var remaining:float=6.+9.*(1.-t) if wheel else 6.*pow(1.-t,2)
	taxi.position=TAXI-Vector3.RIGHT*remaining
	for hub in hubs:hub.rotation.x=remaining/.46
	taxi.rotation=Vector3(0 if wheel else -.035*sin(PI*t),-PI*.5,0)
	if wheel:
		var rim:Vector3=taxi.position+Vector3(1.32,.48,.88)
		view(rim+Vector3(-1.66+2.9*t,-.21,1.35),rim+Vector3(.1,.26*t,0),54.,-3.*(1.-t))
	else:
		var step:=smoothstep(0.,.76,t)
		pose(hero,CURB+Vector3(.59,0,2.6*(1.-step)),.83*smoothstep(.48,.98,t),0.,sin(PI*step))
		view(CURB+Vector3(4.-t,2.1-.57*t,2.85-.65*t),CURB+Vector3(-1.,1.,-1.78),48.-5.*t)

func exchange(id:String, t:float, ease:float):
	taxi.position=TAXI
	for hub in hubs:hub.rotation.x=0.
	taxi.rotation=Vector3(0,-PI*.5,0)
	var walk:=1.-smoothstep(0.,.65,t) if id=="driver" else 0.
	var pass_time:=0. if id=="driver" else (t if id=="handoff" else 1.)
	var offer:=smoothstep(.35,1.,t) if id=="driver" else 1.-smoothstep(.65,1.,pass_time)
	var take:=smoothstep(.03,.45,pass_time)
	var inspect:=smoothstep(.18,.97,t) if id=="denial" else float(id in ["again","print"])
	pose(frank,CURB+Vector3(-.59-.68*walk,0,-1.86*walk),-PI*.5-1.08*walk,-.12*offer,sin(PI*walk))
	pose(hero,CURB+Vector3(.59,0,0),PI*.5-.74*walk,-.36*take+.32*inspect)
	# Opposing hands are both on the camera side of the axis.
	frank.arms[1].rotation.x+=.46+.9*offer
	frank.elbows[1].rotation.x+=.92-.6*offer
	hero.arms[0].rotation.x+=1.31*take-.74*inspect
	hero.elbows[0].rotation.x+=.32*take+.86*inspect
	var from:Vector3=frank.elbows[1].to_global(Vector3(0,-.29,0))
	var to:Vector3=hero.elbows[0].to_global(Vector3(0,-.29,0))
	paper.position=from.lerp(to,smoothstep(.43,.62,pass_time))+Vector3.UP*.05
	paper.rotation=Vector3(-.35-.24*inspect,.24,-.23+.32*take)
	var driver_face:Vector3=face(frank)
	var player_face:Vector3=face(hero)
	match id:
		"driver":
			view(CURB+Vector3(1.25-.35*t,1.64,1.64-.24*t),driver_face+Vector3(.22,-.15,.1),42.-4.*ease)
		"handoff":
			view(CURB+Vector3(.08-.29*t,1.36,.99),paper.position,36.,-2.+2.*t)
		"denial":
			hero.head.rotation.y=.12*sin(t*PI*3.)
			view(CURB+Vector3(-.94+.22*t,1.48,1.26-.16*t),player_face-Vector3(.13,.11,0),36.)
		"again":
			frank.head.rotation.z=.11*sin(PI*t)
			frank.head.rotation.x-=.1*sin(PI*2*t)
			view(driver_face+Vector3(1.-.16*t,.06,.77-.21*t),driver_face+Vector3(.08,.01,0),39.-3.*ease)
		"print":
			hero.head.rotation.x=-.48
			view(player_face+Vector3(.26,.11,.4),paper.position,44.)
			var lift:=smoothstep(0.,.26,t)
			if plate.size.x<=0 or plate.size.y<=0:plate.reset_size()
			plate.pivot_offset=plate.size*.5
			plate.scale=Vector2.ONE*minf(titles.size.y*.57/plate.size.y,titles.size.x*.73/plate.size.x)*(.46+.5*lift+.08*t)
			plate.position=titles.size*Vector2(.5,.46+.25*(1.-lift))-plate.pivot_offset
			plate.rotation=-.18+.14*lift
			plate.modulate.a=smoothstep(0.,.12,t)
