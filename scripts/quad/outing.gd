extends CanvasLayer
const Campus=preload("res://scripts/quad/campus/campus.gd")
const Golf=preload("res://scripts/quad/sports/golf.gd")
const Hoops=preload("res://scripts/quad/sports/hoops.gd")
const Sites=preload("res://scripts/quad/sites.gd")
var radar
var venue=""
var shared=false
var viewport
var avatar_shown=false
var phone
var game
var on_campus=false
var world_time=false
var camera
var sun
var indoor_env
var scene
var info
var panel
var previous
var left=Vector2.ZERO
var right=Vector2.ZERO
var held={}
var elapsed=0.
var flag
var focus
var frozen=false
static var meshes={}

static func page(p):
	p.note("FIELD TRIPS     /     New Avalon",true)
	p.action("Visit Fail University",start.bind(p,"campus",0,0))
	p.action("Kickturn   /   Skatepark & Deck Lab",start.bind(p,"skate",0,0))
	p.action("Dizzy World   /   Theme park",start.bind(p,"dizzy",0,0))
	p.action("Four Surcharges   /   Billa Billa Resort",start.bind(p,"billa",0,0))
	if p.cam.ed.world.city.get("avalon",false):
		p.note("OVERDUE ISLAND    /    Extinction Pending Safari",true)
		p.action("Overdue Island   /   Dinosaurs, safari & towers",start.bind(p,"isle",0,0))
		var overdue=p.main.life.trade.player().get("overdue",{})
		for row in load("res://scripts/quad/parks/isle.gd").EXPEDITIONS:
			var state="Done" if row[0] in overdue.get("done",[]) else "Under way" if overdue.get("active","")==row[0] else "$%d"%row[3]
			p.note("%s   •   %s   •   %s"%[row[1],row[2],state])
	if p.cam.ed.world.city.get("avalon",false):
		p.note("LITTLE ELSEWHERE    /    Resettlement Quarter",true)
		p.action("Little Elsewhere   /   Residents, shops & errands",start.bind(p,"elsewhere",0,0))
		var quarter=p.main.life.trade.player().get("elsewhere",{})
		for row in load("res://scripts/quad/parks/elsewhere.gd").ERRANDS:
			var state="Done" if row[0] in quarter.get("done",[]) else "Under way" if quarter.get("active","")==row[0] else "$%d"%row[3]
			p.note("%s   •   %s   •   %s"%[row[1],row[2],state])
		p.note("CHANNEL 3½    /    Public access television",true)
		p.action("Channel 3½   /   Host a show",start.bind(p,"tv",0,0))
		var channel=p.main.life.trade.player().get("channel",{})
		if channel.get("aired",0)>0:p.note("%d shows aired   •   best audience %d viewers"%[int(channel.aired),int(channel.get("best",0))])
		p.note("HAPPY RETURNS    /    Amusement park, closed 1963",true)
		p.action("Happy Returns   /   Ghosts, rides & investigations",start.bind(p,"haunt",0,0))
		var haunt=p.main.life.trade.player().get("haunt",{})
		for row in load("res://scripts/quad/parks/haunt.gd").CASES:
			p.note("%s   •   %s"%[row[1],"Closed" if row[0] in haunt.get("done",[]) else "$%d"%row[3]])
	if p.cam.ed.world.city.get("avalon",false):
		p.note("WILDLIFE    /    City trails",true)
		for key in Sites.WILD:p.action(Sites.TITLE[key],start.bind(p,key,0,0))
		var logbook=p.main.life.trade.player().get("wildlife_log",{})
		p.note("FIELD NOTES    /    %d species"%logbook.size(),true)
		for key in logbook:
			var entry=logbook[key]
			p.note("%s  •  %s  •  %02d:%02d  •  %s"%[str(key).capitalize(),entry[0],int(entry[1]),int(entry[1]*60)%60,Sites.TITLE.get(entry[2],entry[2])])
	load("res://scripts/combat/arena.gd").page(p)
	p.note("HARBOR PARK    /    Basketball",true)
	for n in [1,2,3]:
		var row=HBoxContainer.new()
		p.rows.add_child(row)
		for points in [11,21]:p.action("%dv%d  •  %d"%[n,n,points],start.bind(p,"hoops",n,points),row)
	p.action("H O R S E    /    Match shots",start.bind(p,"hoops",1,0))
	p.note("NINE BELLS    /    Coastal links",true)
	for n in [9,18]:p.action("%d holes"%n,start.bind(p,"golf",n,0))
	var player=p.main.life.trade.player()
	for key in ["Golf 9","Golf 18","Basketball","HORSE"]:
		if player.has(key):p.note(key+"   /   "+str(player[key]))

static func start(p,mode,n,goal):
	if mode=="skate" and n==-1 and (p.cam.swim.active or p.cam.tether.attached or not p.cam.parkour.grounded() or p.expeditions.cave):
		p.change("Stand on dry ground to skate.")
		return
	if p.trip or p.cam.mode!="Walk" or p.cam.activity or (mode!="comics" and p.cam.room):
		p.change("Start on foot.")
		return
	if mode in Sites.WILD or mode in Sites.VENUES:
		if not p.cam.ed.world.city.get("avalon",false) or p.expeditions.cave:return
		p.close()
		var gate=Sites.gate(mode)
		var ground=Sites.isle_ground(gate) if mode=="isle" else null
		p.cam.current=Vector3(gate.x,ground if ground!=null else .12,gate.y)
		p.cam.heading=PI/2 if mode in ["zoo","haunt"] else PI if mode in ["coast","isle","elsewhere"] else 0.
		p.cam.velocity=Vector3.ZERO
		p.cam.parkour.reset()
		p.cam.pad.reset()
		if p.cam.venues:p.cam.venues.sync(p.cam,0.)
		return
	p.close()
	var trip=load("res://scripts/quad/outing.gd").new()
	p.trip=trip
	trip.phone=p
	p.main.add_child(trip)
	trip.begin(mode,n,goal)

func begin(mode,n,goal):
	on_campus=mode=="campus"
	world_time=Sites.ORIGIN.has(mode)
	if world_time and phone.cam.ed.world.city.get("avalon",false):
		venue=mode
		shared=mode!="golf"
		if not phone.cam.venues:
			phone.cam.venues=load("res://scripts/quad/districts.gd").new()
			phone.cam.add_child(phone.cam.venues)
		if n!=-1:
			var dest=Sites.gate(mode)
			phone.cam.current=Vector3(dest.x,.08,dest.y)
		avatar_shown=phone.cam.avatar and phone.cam.avatar.visible
		if phone.cam.avatar:phone.cam.avatar.hide()
		phone.cam.venues.sync(phone.cam,0.,venue)
	layer=110
	var host=SubViewportContainer.new()
	add_child(host)
	host.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	host.stretch=true
	host.mouse_filter=Control.MOUSE_FILTER_IGNORE
	var view=SubViewport.new()
	viewport=view
	view.own_world_3d=not shared
	host.add_child(view)
	scene=Node3D.new()
	view.add_child(scene)
	if shared:scene.transform=Sites.pose(venue)
	camera=Camera3D.new()
	scene.add_child(camera)
	camera.current=true
	camera.far=1200
	camera.environment=Environment.new()
	var env=camera.environment
	env.background_mode=Environment.BG_COLOR
	env.background_color=Color("93cfe6")
	env.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color=Color("d3e0ff")
	env.ambient_light_energy=.68
	env.fog_enabled=true
	env.fog_density=.0011
	env.fog_light_color=Color("bcddea")
	indoor_env=env
	sun=DirectionalLight3D.new()
	scene.add_child(sun)
	sun.rotation_degrees=Vector3(-47,-34,0)
	sun.light_energy=1.28
	sun.shadow_enabled=true
	sun.directional_shadow_max_distance=115
	if shared:
		sun.hide()
		camera.environment=phone.cam.ed.env.environment
	info=Label.new()
	panel=Label.new()
	for ui in [info,panel]:
		add_child(ui)
		ui.set_anchors_and_offsets_preset(Control.PRESET_TOP_WIDE if ui==info else Control.PRESET_BOTTOM_WIDE)
		ui.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
		ui.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
		ui.add_theme_font_size_override("font_size",19 if ui==info else 16)
		ui.add_theme_stylebox_override("normal",UITheme.box(Color("0b1d2bef"),Color("387167"),8,11))
		ui.offset_left=24
		ui.offset_right=-24
		ui.offset_top=16 if ui==info else -96
		ui.offset_bottom=70 if ui==info else -16
	var dot=Label.new()
	dot.name="Reticle"
	add_child(dot)
	dot.text="+"
	dot.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
	dot.add_theme_constant_override("outline_size",3)
	previous=Input.mouse_mode
	Input.mouse_mode=Input.MOUSE_MODE_CAPTURED
	phone.cam.pad.reset()
	frozen=phone.cam.is_processing()
	phone.cam.set_process(false)
	if venue=="dizzy":
		# Keep the same moving cars, queues and performers when entering from the street.
		game=phone.cam.venues.midway
		game.reparent(scene,false)
		game.attach(self)
	else:
		game={"skate":preload("res://scripts/quad/skating/skate.gd"),"dizzy":preload("res://scripts/quad/parks/dizzy.gd"),"billa":preload("res://scripts/quad/parks/billa.gd"),"comics":preload("res://scripts/quad/campus/comics.gd"),"hoops":Hoops,"campus":Campus,"golf":Golf,"fight":preload("res://scripts/combat/arena.gd")}[mode].new()
		scene.add_child(game)
		game.setup(self,n,goal)
	if shared:part(venue+"Walk")
	if shared and n==-1:
		var local=scene.to_local(phone.cam.current)
		var q=Vector2(local.x,-local.z)
		if venue=="dizzy" and game.can_walk(q):
			game.at=q
			game.update_near()
		if venue=="campus" and game.clear(local):game.pos=Vector3(local.x,0,local.z)
		if venue=="billa" and game.level(q)>0 and not game.hit(q,"solid"):game.at=q
	if on_campus:campus_lighting()
	if venue=="skate":
		radar=phone.hud.atlas.mini
		radar.reparent(self,false)

func campus_lighting():
	var outside=game.here<0
	if shared and viewport.own_world_3d==outside:
		viewport.own_world_3d=not outside
		scene.transform=Sites.pose(venue) if outside else Transform3D.IDENTITY
		sun.visible=not outside
	var city=phone.main.editor
	camera.environment=city.env.environment if outside else indoor_env
	sun.rotation=city.sun.rotation if outside else Vector3(-.82,-.59,0)
	sun.light_color=city.sun.light_color if outside else Color.WHITE
	sun.light_energy=city.sun.light_energy if outside else 1.28

static func model(key):
	if meshes.is_empty():
		var all=load("res://data/locations/Quad.glb").instantiate()
		for m in all.find_children("*","MeshInstance3D",true,false):meshes[str(m.name)]=m.mesh
		all.free()
	return meshes[key]

func part(key,at=Vector3.ZERO,parent=null):
	var obj=MeshInstance3D.new()
	obj.mesh=model(key)
	(parent if parent else game).add_child(obj)
	obj.position=at
	return obj

func person(i,outfit={}):
	var body=phone.main.life._person(i,false,outfit)
	game.add_child(body)
	return body

func view(eye,at):
	camera.position=eye
	camera.look_at(scene.to_global(at))

func hud(title,help):
	info.text=title
	panel.text=help+"\nEsc / Menu   •   "+("Step off board" if venue=="skate" else "Leave activity")

func record(key,value):
	phone.main.life.trade.player()[key]=value
	phone.hud.ed.history.mark_dirty()
	if phone.tale.active():phone.tale.dirty()

func sync_position():
	var cam=phone.cam
	match venue:
		"skate":cam.current=scene.to_global(game.current())
		"dizzy":cam.current=scene.to_global(game.world(game.at))
		"campus":
			if game.here<0:cam.current=scene.to_global(game.pos)
		"billa":
			if not game.afloat and game.level(game.at)>0:cam.current=scene.to_global(Vector3(game.at.x,game.level(game.at),-game.at.y))

func finish():
	if radar:
		radar.reparent(phone.hud,false)
		radar=null
	if venue:
		sync_position()
		var cam=phone.cam
		if venue=="skate":
			cam.current.y=game.height(game.p)+scene.position.y
			cam.heading=game.yaw
		if venue=="dizzy":
			game.detach(cam.venues)
			game.reparent(cam.venues.loaded.dizzy,false)
		if venue=="billa":
			var gate=Sites.gate(venue)
			cam.current=Vector3(gate.x,.08,gate.y)
		cam.velocity=Vector3.ZERO
		cam.parkour.reset()
		if cam.avatar:cam.avatar.visible=avatar_shown
		scene.hide()
		cam.venues.sync(cam,0.)
	if game is Campus:game.school.remember()
	Input.mouse_mode=previous
	phone.cam.set_process(frozen)
	phone.cam.pad.reset()
	phone.trip=null
	queue_free()

func event(e):
	if game.has_method("controller") and game.controller(e):return
	if e is InputEventMouseMotion:
		game.look(e.relative*.0029)
		return
	if e is InputEventJoypadMotion:
		if e.axis in [0,1]:left[e.axis]=e.axis_value
		if e.axis in [2,3]:right[e.axis-2]=e.axis_value
		return
	var k=KEY_NONE
	if e is InputEventKey:
		if e.echo:return
		k=e.keycode
	elif e is InputEventMouseButton:k=KEY_SPACE if e.button_index==1 else KEY_F
	elif e is InputEventJoypadButton:
		k={JOY_BUTTON_A:KEY_SPACE,JOY_BUTTON_B:KEY_F,JOY_BUTTON_X:KEY_E,JOY_BUTTON_Y:KEY_R,JOY_BUTTON_START:KEY_ESCAPE,JOY_BUTTON_RIGHT_SHOULDER:KEY_SHIFT,JOY_BUTTON_LEFT_SHOULDER:KEY_Q,JOY_BUTTON_DPAD_UP:KEY_UP,JOY_BUTTON_DPAD_DOWN:KEY_DOWN,JOY_BUTTON_DPAD_LEFT:KEY_LEFT,JOY_BUTTON_DPAD_RIGHT:KEY_RIGHT}.get(e.button_index,KEY_NONE)
	if k==KEY_NONE:return
	if e.pressed and k==KEY_ESCAPE:
		finish()
		return
	held[k]=e.pressed
	game.button(k,e.pressed)

func down(k):return held.get(k,false)
func _input(e):
	if not is_queued_for_deletion():event(e)
	get_viewport().set_input_as_handled()

func _process(dt):
	if not game or is_queued_for_deletion():return
	var move=Vector2(int(down(KEY_D))-int(down(KEY_A)),int(down(KEY_S))-int(down(KEY_W)))
	if left.length()>.16:move+=left
	var tilt=Vector2(int(down(KEY_RIGHT))-int(down(KEY_LEFT)),int(down(KEY_DOWN))-int(down(KEY_UP)))
	if right.length()>.16:tilt+=right
	game.look(tilt*dt*1.7)
	if world_time:phone.cam.advance_clock(dt)
	if game is Campus:
		game.school.sync_clock()
		campus_lighting()
	elapsed+=dt
	if venue=="golf":
		var city=phone.cam.ed
		camera.environment=city.env.environment
		sun.rotation=city.sun.rotation
		sun.light_color=city.sun.light_color
		sun.light_energy=city.sun.light_energy
	game.step(minf(dt,.065),move.limit_length())
	if venue:
		sync_position()
		if radar:phone.cam.heading=game.yaw
		phone.cam.venues.sync(phone.cam,dt,venue)
