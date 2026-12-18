extends Node
## Single source of narrative progress is world.city.story. Scene nodes never serialize.
const Book=preload("res://scripts/story/avalon_book.gd")
const FieldKit=preload("res://scripts/story/field_kit.gd")
var activities=preload("res://scripts/story/activities.gd").new()
const Life=preload("res://scripts/world/citizen_life.gd")
const AUTO="user://avalon/story.world.json"
const CHECK="user://avalon/chapter.world.json"
const PUZZLES={
 "lens":["Which light reveals erased ink?",["Red safelight","Ultraviolet","Sunlight"],1,"The university’s violet lamp makes old paper fluoresce."],
 "transcript":["Which paper mentions the railway?",["Morning edition","Evening edition"],0,"Only the first paper reported the missing train."],
 "signal":["The hotel rang twice quickly, then held. Repeat the request.",["Long • short • long","Short • short • long","Three long"],1,"The last note lingers."],
 "pump":["The gauge is full of air. What comes first?",["Start the motor","Shut the outlet","Open the bleed valve"],2,"Let the air escape first."],
 "fuse":["Power the platform without changing time.",["Clock circuit","Lamp circuit"],1,"Leave the clock alone."],
 "sealed":["Which token does the lock accept?",["The brass fare","A new dollar","The deed"],0,"Mrs Bell paid for a room with it."],
 "switch":["Where should the earth wire run?",["Hotel","Harbor","Green"],2,"Remember the roots under the survey stone."],
 "file":["Who signed the railway bond?",["Eddie’s grandmother","The night engineer","The mayor"],1,"Look for the V.V. initials on the rail joint."],
 "plate":["Which nail marks high water on the sleeve?",["Third","Seventh","Ninth"],1,"Count the chimes at the crossing."],
 "sign":["What consideration goes on the deed?",["One dollar","The bank balance","Sixty fares"],0,"Ada bought the last seat. Use what she gave you."],
 "name":["Whose line has no return time?",["Ruth","Vale","{you}"],2,"Only one person had to forget their home."],
 "rescue":["Which way is safe for the passengers?",["Across the bridge","Back along the platform"],1,"The bridge is underwater."],
 "lastbell":["Ask permission to enter one last time.",["Short • short • long","Long • short • long","One long"],0,"Use the call from the Bell Hotel."]
}
var phone
var hud
var main
var cam
var stage
var ui
var bound_city={}
var chapter=[]
var zone=""
var driving=false
var speed=0.
var stop=0
var checkpoint=false
var delay=-1.
var interval=0.
var side=""
var contact=""
var popup=""
var duration=0.
var last_error=""
var ready_for_calls=0.
var meridian=preload("res://scripts/meridian/pilot.gd").new()

func setup(owner_phone):
	phone=owner_phone
	meridian.setup(self)
	hud=phone.hud
	main=phone.main
	cam=phone.cam
	phone.add_child(self)
	process_priority=12
	ui=preload("res://scripts/story/story_view.gd").new()
	add_child(ui)
	ui.setup(self)
	add_child(activities)
	activities.setup(self)

func city():return hud.ed.world.city
func player():return main.life.trade.player()
func state():return city().get("story",{})
func active():return city().get("citizen",false) and city().get("avalon",false) and city().has("story") and city().get("story_enabled",true)
func trade():return main.life.trade
func past():return (meridian.main_story() and int(meridian.data().era)==1928) or state().get("era",0)==1928 or overlapping()
func overlapping():
	return state().get("dawn",-1)==city().get("day",0) and cam.hour>=7. and cam.hour<7.75

func begin():
	if not city().get("avalon",false):return
	if city().has("story"):
		bind_world()
		restore()
		return
	var p=player()
	if p.get("lease","")==p.Homes and hud.ed.world.get_object(Book.HOME):
		p.Homes=Book.HOME
		p.lease=p.Homes
	city().story={"chapter":0,"index":0,"era":0,"evidence":[],"notes":"","bonds":{},"choices":{},"favor":{},"mysteries":[],"bays":[],"buildings":[],"future":"","belong":"","end":false,"votes":0,"messages":[],"photos":[],"calls":[],"intro":false}
	city().story.story_revision="meridian"
	city().story.appearance=preload("res://scripts/world/resident.gd").appearance(p)
	cam.hour=7.
	city().hour=7.
	cam.lighting()
	bind_world()
	cam.interior(hud.ed.world.get_object(p.Homes))
	ui.opening()

func bind_world():
	if is_same(bound_city,city()) and stage:return
	unbind()
	bound_city=city()
	var d=state()
	if d.get("appearance",{}).is_empty():d.appearance=preload("res://scripts/world/resident.gd").appearance(player())
	d.chapter=int(d.chapter)
	d.index=int(d.index)
	d.era=int(d.era)
	if meridian.adopt():sync_meridian_chapter()
	else:
		chapter=Book.script_for(d.chapter)
		Book.Cases.restore_index(d,chapter)
	stage=preload("res://scripts/story/avalon_stage.gd").new()
	hud.ed.add_child(stage)
	stage.setup(self)
	# the animated cast (knights, ninjas, holiday characters, townsfolk) at their venues
	crowd=CastCrowd.new()
	crowd.name="CastCrowd"
	stage.add_child(crowd)
	crowd.build(stage.life)
	cue()
	interval=0.
	ready_for_calls=6.

var crowd:CastCrowd

func unbind():
	ui.clear()
	if stage:
		stage.restore_traffic()
		stage.queue_free()
		stage=null
		crowd=null
	zone=""
	driving=false
	checkpoint=false
	delay=-1.
	side=""
	contact=""
	duration=0.
	bound_city={}

func cue():
	var sound=main.soundscape
	if sound.music.stream:sound.music.seek(Book.SCORE[int(state().chapter)])

func sync_meridian_chapter():
	if not meridian.main_story():return
	var d=state()
	var objective=meridian.current()
	var new_index=clampi(int(objective.get("chapter",8))-1,0,7)
	var changed=int(d.chapter)!=new_index or chapter.is_empty()
	d.chapter=new_index
	d.index=0
	d.lead_id=objective.get("id","MERIDIAN_END")
	if changed:
		chapter=Book.script_for(new_index)
		if stage:cue()

func beat():
	if meridian.main_story():
		var objective=meridian.current()
		if objective.is_empty():return {"id":"","place":"*","task":"Afterword","who":"","line":"","options":[]}
		var scene=meridian.row()
		return {"id":objective.id,"place":meridian.place(),"task":objective.task,"who":meridian.subject(),"line":scene[2],"options":scene[3]}
	if not active() or chapter.is_empty() or state().end:return {"id":"","place":"*","task":"Free play","who":"","line":"","options":[]}
	return Book.Cases.resolve(chapter[state().index],state().choices)

func personalize(s):return s.replace("{you}",player().get("name","Alex"))

func outside(pos):
	zone=""
	driving=false
	phone.hide()
	cam.leave()
	hud.ed.rig.target=pos
	cam.enter("Walk")
	cam.current=pos
	cam.heading=0.
	cam.pitch=-.08
	cam.descent=0.
	cam.foot_camera(0.,Basis.IDENTITY,pos,false,false)

func enter_zone(which,at=Vector3.INF):
	var start=Book.MAP.Concourse if which=="tube" else Book.MAP["Bell lobby"]
	outside(at if at.is_finite() else start)
	zone=which
	cam.heading=0.

func exit_zone():
	outside(Book.MAP.Union if zone=="tube" else Book.MAP["Bell Street"])

func restore():
	var d=state()
	cam.hour=city().get("hour",7.)
	cam.lighting()
	var r=d.get("resume",{})
	if not d.intro:
		cam.interior(hud.ed.world.get_object(player().Homes))
		ui.opening()
		return
	if r.get("zone","")!="" and (r.zone=="tube" or past()):
		enter_zone(r.zone,WBUtil.arr_to_vec3(r.pos))
	elif hud.ed.world.get_object(r.get("room","")):
		cam.interior(hud.ed.world.get_object(r.room))
	elif r.has("pos") and r.get("zone","")=="":
		outside(WBUtil.arr_to_vec3(r.pos))
		cam.heading=r.get("yaw",0.)
		phone.expeditions.resume(r)
	else:outside(Book.MAP.Fairhaven)
	notify("Continue   /   "+Book.TITLES[d.chapter])

func reload_slot(path):
	var read=WorldIO.read(path)
	if not read.ok or not read.data.get("city",{}).has("story"):
		hud.messages=["Cannot read Story save. Try the chapter checkpoint.",6]
		return
	phone.hide()
	hud.dismiss()
	cam.leave()
	unbind()
	if hud.ed.open_world(path)==null:return
	hud.ed.current_path=""
	hud.set_simple(true)
	main.life.rebuild()
	await get_tree().process_frame
	await get_tree().process_frame
	await hud.start_role("Story")

func dirty(boundary=false):
	hud.ed.history.mark_dirty()
	delay=.45
	checkpoint=checkpoint or boundary

func save_slot():
	if not active() or not stage or not state().intro:return false
	var d=state()
	d.lead_id=meridian.current().get("id","MERIDIAN_END") if meridian.main_story() else chapter[d.index].id
	var pos=cam.current
	if driving:pos=Book.MAP.Union
	elif cam.mode not in ["Walk","Drive"]:pos=WBUtil.arr_to_vec3(d.get("resume",{}).get("pos",[-1492,0,-6]))
	if cam.mode=="Walk" and zone=="" and not cam.room:
		# Save a stable foothold, never an unfinished vault or a midair pose.
		if not cam.swim.active:pos=cam.parkour.resume_position(pos)
	elif pos.y>100 and zone=="" and not cam.room:pos=Book.MAP.Fairhaven
	d.resume={"room":cam.room_uid,"pos":[pos.x,pos.y,pos.z],"yaw":cam.heading,"zone":zone if not driving else ""}
	if phone.expeditions.cave:d.resume.survey=phone.expeditions.cave.snapshot()
	elif cam.swim.active:d.resume.swim=cam.swim.snapshot()
	city().hour=cam.hour
	var err=WorldIO.save(AUTO,hud.ed.world,hud.ed.rig)
	if err==OK and (checkpoint or not FileAccess.file_exists(CHECK)):
		err=WBUtil.write_json(CHECK,WorldIO.serialize(hud.ed.world,hud.ed.rig),false)
	if err!=OK:
		last_error="Autosave failed • "+error_string(err)
		notify(last_error)
		delay=15.
		return false
	checkpoint=false
	last_error=""
	delay=-1.
	interval=0.
	return true

func opening_done(replay):
	if replay:return
	outside(Book.MAP.Fairhaven+Vector3(0,0,-3.))
	cam.heading=PI
	cam.foot_camera(0.,Basis(Vector3.UP,PI),cam.current,false,false)
	var d=state()
	d.intro=true
	meridian.adopt()
	sync_meridian_chapter()
	d.photos=["Pier 7  /  July 1928"]
	var clue="An old print • That’s me at the pier in 1928. Frankie returned it on my instructions."
	if clue not in d.evidence:d.evidence.append(clue)
	d.opening_revision=preload("res://scripts/story/meridian_opening_cut.gd").VERSION
	d.first_pay=shifts()
	send("June","Keys are in your pocket. Come see me out front.")
	dirty(true)

func shifts():return player().rank_by_job.values().reduce(func(a,b):return a+b,0)
func notify(s):
	popup=s
	duration=6.
func send(who,s):
	state().messages.push_front("Day %d  /  %s\n%s"%[city().day+1,who,s])
	notify(who+"  •  "+s)
func bond(who):return int(state().bonds.get(who,0))
func adjust(who,amount):
	state().bonds[who]=clampi(bond(who)+amount,-4,10)
func news(text):
	state().get_or_add("press",[]).push_front({"day":city().day,"line":text})
	trade().log_event(text)

func crossed_seven(previous,elapsed):
	if not active() or not state().intro or elapsed<=0:return
	var d=state()
	var today=int(city().day)
	if floori((previous+elapsed-7.)/24.)<=floori((previous-7.)/24.):return
	if d.era==1928 or (meridian.main_story() and int(meridian.data().era)==1928) or d.get("dawn",-1)==today:return
	if today%3!=1 and beat().id not in ["radio","missing","bells","ledger"] and d.belong!="bridge":return
	if cam.hour>=7. and cam.hour<7.75:
		d.dawn=today
		d.heard=true
		main.soundscape.radio.story_report("echo")
		send("Union wireless","7 July 1928 • Number seven is running one hour late. Passengers, please remember your names.")
		main.soundscape.play("Neighborhood_Opening_Ceremony",Book.MAP.Crossing)
		dirty()

func wait_dawn():
	var wait=fposmod(7.-cam.hour,24.)
	Life.advance(main,24. if wait<.001 else wait)
	cam.hour=7.
	city().hour=7.
	if not overlapping():crossed_seven(6.,1.)
	cam.lighting()
	phone.close()

func wrong_era():
	if meridian.main_story():return false
	var d=state()
	if d.end:return false
	var required=1928 if d.chapter==5 or beat().id in ["rescue","engineer","now"] else 0
	return d.era!=required

func destination():
	if not active():return Vector3.INF
	if driving:return Vector3(0,650,-[103,176][stop])
	if meridian.foreground():
		var active_activity=activities.target_place()
		return Book.MAP[active_activity] if active_activity!="" else meridian.target()
	if contact!="":side=Book.address(contact,cam.hour)
	if side!="":return Book.MAP[side]
	var activity=activities.target_place()
	if activity!="":return Book.MAP[activity]
	var b=beat()
	var place=b.place
	if wrong_era():return Book.MAP.Union
	if b.id=="taxi" and cam.shift.is_empty() and not state().get("fare",false):place="Cab rank"
	if b.id=="case" and state().get("freight",false):place="Eddie’s"
	if b.id=="lease" and state().chapter==4 and state().get("petition",false) and state().get("signed",[]).size()<3:
		for loc in ["Record shop","Grocer","Exchange"]:
			if loc not in state().signed:return Book.MAP[loc]
	if place in ["Concourse","Platform 7","Relay","Sump"] and zone!="tube":place="Union"
	if place=="Bell lobby" and zone!="hotel":place="Bell Street"
	if zone=="tube" and place not in ["Concourse","Platform 7","Relay","Sump"]:place="Concourse"
	if zone=="hotel" and place!="Bell lobby":place="Bell lobby"
	return Book.MAP.get(place,Vector3.INF)

func near(place,r=9.):
	if place=="*":return true
	if cam.room:return cam.room_uid==Book.ROOMS.get(place,"#")
	if cam.mode not in ["Walk","Drive"]:return false
	return cam.current.distance_to(Book.MAP[place])<r and (cam.mode!="Drive" or absf(cam.speed)<1.5)

func event(id):
	if not active():return
	if meridian.foreground():
		meridian.event(id)
		return
	var d=state()
	match id:
		"catch":
			if beat().id!="case" or not near("Wharf",32.):return
			d.case_found=true
			player().inventory["Sealed railway case"]=1
			send("Nell","A dispatch case was tangled in your line. Come to the wharf.")
		"fish":
			if beat().id!="service":return
			d.fish=int(d.get("fish",0))+1
			if d.fish>=2:send("Eddie","Table seven asked for you. I kept her receipt.")
		"order":
			if beat().id!="service":return
			d.orders=int(d.get("orders",0))+1
			if d.orders==3:send("Ruth","You served me yesterday. I think that’s tomorrow for you.")
		"ride":
			if beat().id!="taxi":return
			d.fare=true
			send("Mrs Bell","Stop here. I can see my window now.")
		"freight":
			if beat().id!="case":return
			d.case_found=true
			d.freight=true
			player().inventory["Sealed railway case"]=1
			send("Eddie","There was a railway case under the ice. Come inside.")
	dirty()

func start_trip():
	if not cam.shift.is_empty():return phone.change("Finish or cancel the current job first.")
	phone.close()
	hud.neighborhood.start_shift("Taxi")
	if cam.shift.is_empty():
		phone.open("Story")
		return
	cam.current=Book.MAP["Cab rank"]+Vector3(0,.2,-5)
	cam.heading=0.
	cam.shift={"duty":"Taxi","cargo":"","index":0,"stops":["avalon_1619"],"story":true,"rider":" • Mrs Bell, 7 Bell Street"}
	player().fuel=maxf(player().get("fuel",100),20.)
	notify("Mrs Bell  /  Take me to 7 Bell Street. I left my key there in 1928.")

func begin_train():
	enter_zone("tube")
	driving=true
	stop=0
	speed=0.
	notify("W power   •   S reverse   •   Space brake   •   stop at both gold lines")

func move_special(dt):
	if zone=="":return false
	if phone.visible or phone.movie:return true
	var camera=hud.ed.rig.camera
	if driving:
		var axis=float(Input.is_physical_key_pressed(KEY_W))-float(Input.is_physical_key_pressed(KEY_S))
		axis=clampf(axis+cam.pad.trigger(JOY_AXIS_TRIGGER_RIGHT)-cam.pad.trigger(JOY_AXIS_TRIGGER_LEFT),-1.,1.)
		var brake=Input.is_key_pressed(KEY_SPACE) or cam.pad.handbrake()
		speed=move_toward(speed,0. if brake else 12.*axis,dt*(10. if brake else 4.))
		cam.current.z=clampf(cam.current.z-speed*dt,-201,0)
		stage.train.position.z=cam.current.z+4.5
		camera.global_position=cam.current+Vector3(0,2.05,-.12)
		camera.rotation.x=-.135
		camera.rotation.y=0.
		cam.avatar.hide()
		if absf(speed)<.35 and absf(cam.current.z+[103,176][stop])<3.:
			if stop==0:
				stop=1
				notify("Sump clear  •  Stop at Platform 7")
			else:
				driving=false
				state().rail=true
				exit_zone()
				if meridian.foreground():meridian.event("train")
				else:interact()
		return true
	cam.tick_look(dt)
	var old=cam.current
	var basis=Basis(Vector3.UP,cam.heading)
	var axis=Vector3(float(Input.is_physical_key_pressed(KEY_D))-float(Input.is_physical_key_pressed(KEY_A)),0,float(Input.is_physical_key_pressed(KEY_S))-float(Input.is_physical_key_pressed(KEY_W)))
	var stick=cam.pad.stick(JOY_AXIS_LEFT_X)
	axis+=Vector3(stick.x,0,stick.y)
	cam.current+=basis*axis.limit_length()*dt*(6. if Input.is_key_pressed(KEY_SHIFT) or cam.pad.sprint() else 3.8)
	cam.current.x=clampf(cam.current.x,-3.6,3.6)
	cam.current.z=clampf(cam.current.z,-2. if zone=="hotel" else -179.,4.)
	cam.foot_camera(dt,basis,old,false,false)
	return true


func interact():
	if not active() or phone.movie or driving:return
	if meridian.foreground():
		if activities.target_place()!="":activities.interact()
		else:meridian.interact()
		return
	if side=="" and activities.target_place()!="":
		activities.interact()
		return
	if side!="":
		if not near(side):return phone.open("Story")
		var loc=side
		side=""
		if contact!="":
			var met=contact
			contact=""
			phone.apps.person(met)
			return
		if loc in Book.SECRETS and loc not in state().mysteries:
			phone.open("Mysteries")
			phone.apps.discover(loc)
			return
		for who in Book.PEOPLE:
			if state().favor.get(who)==1 and Book.PEOPLE[who][5]==loc:
				phone.open("Cast")
				phone.apps.favor(who)
				return
	var b=beat()
	var d=state()
	if d.end:return phone.open("Story")
	if cam.mode=="":
		phone.open("Story")
		return
	if zone=="tube" and b.place not in ["Concourse","Platform 7","Sump","Relay"]:
		exit_zone()
		return
	if zone=="hotel" and b.place!="Bell lobby":
		exit_zone()
		return
	if b.place in ["Concourse","Platform 7","Sump","Relay"] and zone!="tube" and near("Union"):
		enter_zone("tube")
		return
	if b.place=="Bell lobby" and zone!="hotel" and near("Bell Street") and past():
		enter_zone("hotel")
		return
	if d.get("unlocked",false) and wrong_era():
		if near("Union"):travel()
		else:phone.open("Story")
		return
	if b.id=="taxi" and not d.get("fare",false) and near("Cab rank") and cam.shift.is_empty():
		start_trip()
		return
	if b.id=="lease" and d.chapter==4 and d.get("petition",false):
		for spot in ["Record shop","Grocer","Exchange"]:
			if spot not in d.signed and near(spot):
				d.signed.append(spot)
				notify("Tenant signature %d / 3"%d.signed.size())
				dirty()
				phone.close()
				return
	if not near(b.place) and not (b.id=="case" and d.get("freight",false) and near("Eddie’s")):
		return phone.open("Story")
	match b.id:
		"job":
			if shifts()<=d.first_pay:return phone.open("Jobs")
		"service":
			if d.get("orders",0)<3 and d.get("fish",0)<2:return phone.open("Story")
		"case":
			if not d.get("case_found",false):return phone.open("Story")
		"verify":
			if not d.get("searched",false):return phone.open("Archive")
		"radio":
			if not d.get("heard",false):return phone.open("Story")
		"taxi":
			if not d.get("fare",false):return phone.open("Story")
		"missing","bells":
			if not overlapping():return phone.open("Story")
		"train":
			if not d.get("rail",false):return begin_train()
		"lease":
			if d.chapter==4 and trade().book(Book.SHOP).get("owner","")!="player" and d.get("signed",[]).size()<3:return phone.open("Story")
		"build":
			if d.bays.size()<3:return phone.open("Build")
		"poll":
			if not d.has("ballot"):return phone.open("Election")
		"future":
			if d.ballot=="mayor" and d.buildings.size()<3:return phone.open("Build")
		"belong":return ui.dialogue(b.who,b.line,ending_options(),finish)
	if PUZZLES.has(b.id) and (b.id!="rescue" or d.chapter==6) and not d.get("solved",{}).has(b.id):
		return puzzle(b)
	if b.has("game") and not d.get("solved",{}).has(b.id):
		FieldKit.new().open(self,b)
		return
	var line=b.line+preload("res://scripts/expedition/dead_letters.gd").changed_line(b.id,d.get("letters_outcome",""))
	if b.id=="print":line+=(" The warning bought them ten minutes." if d.choices.paper==0 else " All sixty names are back in the register.")
	if b.id=="service" and d.get("orders",0)>=3:line="I ordered the same thing yesterday. You knew my name then. Meet me outside at the pier."
	if b.id=="future":line+="\n"+{"green":"Preserve the Green in trust.","mayor":"Take office and open your public works.","vale":"Transfer the site for housing."}[d.ballot]
	ui.dialogue("Ruth" if b.id=="service" and d.get("orders",0)>=3 else b.who,personalize(line),b.options if b.options.size() else ["Continue"],complete.bind(b.id,line))

func puzzle(b):
	var q=PUZZLES[b.id]
	ui.dialogue(b.who,q[0],q[1].map(personalize),func(choice):
		if choice==q[2]:
			state().get_or_add("solved",{})[b.id]=true
			interact()
		else:notify(q[3]))

func complete(choice,expected,line):
	var b=beat()
	if b.id!=expected:return
	var d=state()
	if b.options.size():
		d.choices[b.id]=choice
		d.evidence.push_front("My answer   /   "+b.options[choice])
		if b.has("lead"):Book.Cases.result(self,b,choice)
		else:
			adjust(b.who,1 if choice==0 or b.id in ["vote3","partner"] else -1)
			send(b.who,["I’ll remember what you said.","I can’t promise I agree. But I heard you."][int(choice==1 and b.id not in ["partner","vote3"])])
	d.evidence.push_front("%d  /  %s  •  %s\n%s"%[d.chapter+1,b.place,b.who,personalize(line)])
	match b.id:
		"partner":
			d.fish=0
			d.orders=0
			var book=trade().book("pier_sushi")
			book.closed=false
			book.reserve=maxi(book.reserve,60)
			book.fish=maxi(book.fish,4)
			book.produce=maxi(book.produce,4)
		"lock":
			news("Public deed challenges the pier sale" if choice==0 else "Harbor cook negotiates a private extension")
		"missing","hotel":enter_zone("hotel")
		"ledger","plate","engineer","clock":exit_zone()
		"descent":enter_zone("tube")
		"sealed":d.unsealed=true
		"lease":
			if d.chapter==4:
				d.saved_shop=true
				var shop=trade().book(Book.SHOP)
				shop.closed=false
				shop.reserve=maxi(500,shop.reserve)
				shop.staff=int(shop.get("staff",0))+1
				shop.goods+=12
				adjust("Kit",2)
				news("Fern saved by "+("a new owner" if shop.get("owner","")=="player" else "a tenants’ petition"))
		"departure","return","test","now":
			travel()
		"exposure":
			d.photos.append("Ruth’s negative  /  the day I stood for it")
			ui.photograph()
		"paper":news("FLOOD WARNING • Hold number seven" if choice==0 else "Sixty missing passengers named in the Record")
		"vote1","vote2","vote3":
			d.votes+=2 if choice==int(b.id=="vote3") else 1
		"future":ratify()
		"transcript","parts","visit","forum":d.calls.append(b.who)
	d.index+=1
	var transition=d.index>=chapter.size()
	if transition:
		d.index=0
		d.chapter+=1
		chapter=Book.script_for(d.chapter)
		if d.chapter==2:d.heard=false
		cue()
		ui.title(Book.TITLES[d.chapter])
		send(beat().who,beat().task+"  /  "+beat().place)
	d.lead_id=beat().id
	if beat().get("step",0)==1:ui.title(beat().title)
	dirty(transition)

func travel():
	var d=state()
	d.unlocked=true
	d.era=1928 if d.era==0 else 0
	d.dawn=-1
	outside(Book.MAP.Union)
	ui.title("UNION STATION    /    "+("1928" if d.era else "PRESENT DAY"))
	if d.era:main.soundscape.radio.story_report("echo")
	dirty()

# Build real, enterable municipal lots. Use the same records as the editor,
# so jobs, stock, doorways, the traffic simulation and saves see each change.
const PLANS={
	"Marigold Café":["high_2","Coffee"], "Clock repair":["high_7","Workshop"],
	"Print seller":["high_11","Art gallery"], "Bookbindery":["high_7","Bookshop"],
	"Grocer":["high_4","Market"], "Night market":["high_4","Market"],
	"Housing":[Book.HOME,"Homes"], "Workshop":["high_7","Workshop"],
	"Clinic":["high_11","Hospital"], "Library":["high_2","Bookshop"],
	"Fish market":["high_4","Market"], "Flower stall":["high_7","Florist"], "Bread stall":["high_11","Bakery"],
	"Vale Homes":["avalon_1654","Homes"]
}
func build_lot(plan,civic,index):
	var spec=PLANS[plan]
	var w=hud.ed.world
	var template=w.get_object(spec[0])
	if not template:return false
	var uid="story_"+("green_" if civic else "arcade_")+str(index)
	var pos=Vector3(-23,0,-559-index*13) if civic else Vector3(-1517+index*13,0,-495)
	var basis=Basis(Vector3.UP,PI*.5 if civic else 0.)
	var factor=minf(10.5/template.size.x,9.8/template.size.z)
	var scale=Vector3.ONE*factor
	if plan=="Vale Homes":scale.y*=1.6
	var rect=BuilderWorld.rest_rect(Vector2(pos.x,pos.z),Transform3D(basis.scaled_local(scale),pos),template.size)
	for o in w.query_aabb(AABB(pos-Vector3(8,1,8),Vector3(16,5,16))):
		if o.layer in ["structure","road"] and BuilderWorld.footprint_rect(o).intersects(rect):return false
	for route in hud.ed.avenues.routes:
		for v in route.line:
			if rect.grow(route.width*.5+1.8).has_point(Vector2(v.x,v.z)):return false
	var use=spec[1] if spec[1] in ["Homes","Hospital"] else "Business"
	var record={"uid":uid,"asset":template.to_record().asset,"layer":"structure","position":WBUtil.vec3_to_arr(pos),"rotation_deg":[0,90 if civic else 0,0],"scale":WBUtil.vec3_to_arr(scale),"district":"Downtown" if civic else "Old Town","use":use,"venue":spec[1],"placement":{"mode":"ground"}}
	w.apply_records([record])
	city().get_or_add("business_names",{})[uid]={"kind":spec[1],"title":plan}
	if use=="Business":
		var book=trade().book(uid)
		book.goods=16
		book.produce=16
		book.fish=8
		book.reserve=240
	return true

func undo_lot(civic):
	var lot=state().buildings if civic else state().bays
	if lot.is_empty():return
	lot.pop_back()
	var uid="story_"+("green_" if civic else "arcade_")+str(lot.size())
	hud.ed.world.apply_records([],[uid])
	city().business_names.erase(uid)
	trade().ledger.get("books",{}).erase(uid)
	dirty()

func ratify():
	var d=state()
	if d.future!="":return
	d.future=d.ballot
	if d.future!="mayor":
		for plan in (["Vale Homes","Vale Homes","Vale Homes"] if d.future=="vale" else ["Fish market","Bread stall","Flower stall"]):
			if build_lot(plan,true,d.buildings.size()):d.buildings.append(plan)
	var project={"green":"Historic Green placed in public trust","vale":"Vale homes replace the Green","mayor":"Mayor "+player().get("name","Alex")+" opens a new civic quarter"}[d.future]
	news(project)
	var district=trade().ledger.get_or_add("streets",{}).get_or_add("Downtown",{"value":50,"status":"Stable","rent":42,"safety":65})
	district.value=mini(100,int(district.value)+(20 if d.future=="green" else 12))
	var shop=trade().book(Book.SHOP)
	shop.staff+=2 if d.future=="vale" else 1
	trade().book("pier_sushi").reserve+=250 if d.future=="green" else 90
	if d.future=="mayor":player().mayor=true
	if d.future=="vale":main.management.state().cash+=3000
	for person in ["Vale","Eddie","Wren","Lena","Kit"]:
		var agrees=(person=="Vale")== (d.future=="vale") or d.future=="mayor"
		adjust(person,2 if agrees else -2)
		send(person,"I’ll help with the opening." if agrees else "I voted against this. Give me time.")
	main.soundscape.radio.story_report(d.future)

func ending_options():
	var choices=["Go home","Stay in Avalon","Live in 1928"]
	if state().mysteries.size()==Book.SECRETS.size() and bond("June")>=2 and bond("Ruth")>=2:choices.append("Reconnect both years")
	return choices

func finish(choice):
	var d=state()
	if d.end or d.future=="" or choice>=ending_options().size():return
	d.belong=["home","present","past","bridge"][choice]
	d.end=true
	d.era=1928 if choice==2 else 0
	d.dawn=-1
	var p=player()
	if choice==1 and p.has("lease"):
		if p.lease not in p.properties:p.properties.append(p.lease)
		p.erase("lease")
	var lines=["Your old bus stop. The driver knows your name. In your pocket, a return ticket to Avalon, good any day.","June gives you the other key. This time your name is on the mailbox.","Ruth passes you a fresh plate. The studio sign now has two names. The year is 1928.","Two platforms, one dawn. June and Ruth set the table together. The kettle finally boils."]
	p.ending=lines[choice]
	d.evidence.push_front(p.ending)
	news(["Missing passenger returns home","Fairhaven welcomes a permanent resident","A second photographer joins the Record","Union connects both years"][choice])
	dirty()
	ui.credits(p.ending)
	save_slot()

func complete_meridian(result: Dictionary, line: String):
	var d=state()
	if not meridian.main_story() or d.end:return
	d.end=true
	d.future=result.civic
	d.belong=result.personal
	d.dawn=-1
	player().ending=line
	news("New Avalon • "+preload("res://scripts/meridian/endings.gd").LABELS[result.civic])
	dirty(true)
	save_slot()
	ui.meridian_credits(line,preload("res://scripts/meridian/endings.gd").LABELS[result.civic])

func _process(dt):
	if not active():
		if stage:unbind()
		return
	if not is_same(bound_city,city()):
		bind_world()
	if not stage:return
	if zone!="" and (cam.room or cam.mode!="Walk"):
		zone=""
		driving=false
	if zone=="hotel" and not past():exit_zone()
	meridian.tick()
	stage.tick(dt)
	ui.tick(dt)
	if state().intro and not state().end and main.life.running and not cam.paused and not is_instance_valid(hud.start_screen) and ui.mode!="intro" and not (ui.session and ui.session.paused):
		state().play_seconds=float(state().get("play_seconds",0.))+dt
	if phone.movie or not state().intro:return
	duration-=dt
	interval+=dt
	ready_for_calls-=dt
	var d=state()
	if cam.mode=="Drive" and not phone.visible and ready_for_calls<=0 and not d.calls.is_empty() and not d.has("ring"):
		d.ring=d.calls.pop_front()
		notify("Incoming call  •  "+d.ring+"  /  P → Messages")
	if d.end and not meridian.main_story() and cam.mode=="Drive" and not overlapping() and d.get("news_day",-1)!=city().day:
		main.soundscape.radio.story_report("bridge" if d.belong=="bridge" else d.future)
		d.news_day=city().day
	if delay>=0:delay=maxf(0.,delay-dt)
	if (delay==0 or interval>100.) and not is_instance_valid(hud.start_screen):save_slot()

