extends Node3D
## Connects the real city and the subterranean survey. The current story lead
## and city simulation stay in place during an excursion.
const Letters = preload("res://scripts/expedition/dead_letters.gd")
const Scenery = preload("res://scripts/expedition/expedition_sites.gd")
const Secrets = preload("res://scripts/expedition/secrets.gd")
const Cave = preload("res://scripts/expedition/cave_world.gd")
const Chart = preload("res://scripts/expedition/cave_chart.gd")
const Life = preload("res://scripts/world/citizen_life.gd")
const App = preload("res://scripts/expedition/expedition_phone.gd")
const Wing = preload("res://scripts/expedition/dig_wing.gd")
const WING_REACH := 3.4   # metres from the Pump Room gate at which E opens the diggings
var phone
var tale
var cam
var city := {}
var record := {}
var lots:Scenery
var cave:Cave
var letters:=Letters.new()
var secrets:=Secrets.new()
var app:=App.new()
var look:=Vector2.ZERO
var use_rope:=false
var card:=Label.new()
var note:=""
var ttl:=0.
var selected:=""
var field_choice:={}
var secret_lead:={}
var surface_entry:=0
var wing:Wing
var closing:Array[Wing]=[]   # wings writing their dug rock before they are freed

func setup(owner_phone):
	phone=owner_phone
	tale=phone.tale
	cam=phone.cam
	cam.expedition=self
	phone.hud.ed.add_child(self)
	app.expedition=self
	process_priority=11
	phone.hud.add_child(card)
	card.set_anchors_preset(Control.PRESET_TOP_RIGHT)
	card.mouse_filter=Control.MOUSE_FILTER_IGNORE
	card.add_theme_font_size_override("font_size",16)
	card.add_theme_color_override("font_color",Color("e4fff5"))
	card.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
	var style:=StyleBoxFlat.new()
	style.bg_color=Color("0b202bf2")
	style.border_color=Color("55dfc1")
	style.border_width_left=4
	style.set_corner_radius_all(8)
	style.set_content_margin_all(12.)
	card.add_theme_stylebox_override("normal",style)
	card.hide()

func enabled()->bool:
	return is_instance_valid(lots) and is_same(cam.ed.world.city,city) and city.get("citizen",false)

func sync():
	var actual:Dictionary=cam.ed.world.city
	if is_same(actual,city) and (not actual.has("expedition_sites") or lots):return
	release()
	if lots:
		lots.hide()
		lots.queue_free()
		lots=null
	city=actual
	ttl=0.
	selected=""
	field_choice={}
	secret_lead={}
	record={}
	if not city.get("avalon",false) or not city.has("expedition_sites"):return
	record=city.get_or_add("expeditions",{})
	letters.setup(record.get_or_add("letters",{}),city.expedition_sites,cam.ed.world.water)
	secrets=Secrets.new()
	secrets.setup(record.get_or_add("secrets",{}),city.expedition_sites)
	lots=Scenery.new()
	add_child(lots)
	lots.build(letters,secrets)

func add_collisions(space,feet:Vector3):
	lots.add_collisions(space,feet)

func room()->String:
	if not cave:return ""
	return "__underground" if cave.landmark=="" else cave.landmark

func is_playing()->bool:
	return enabled() and cam.mode=="Walk" and not cam.room and not cam.activity and tale.zone=="" and not phone.movie and not (cam.trail and cam.trail.album)

func save():
	phone.hud.ed.history.mark_dirty()
	if tale.active():tale.dirty()

func tell(line:String):
	note=line
	ttl=8.

func focus(key:String):
	record.tracking=key
	selected=""
	secret_lead=secrets.lead() if key=="secret" else {}
	phone.target=""
	if key!="" and tale.active():
		tale.side=""
		tale.contact=""
	save()

func lead()->Dictionary:
	match record.get("tracking",""):
		"letters":return letters.objective()
		"secret":return secrets.live_lead(secret_lead)
		"dive":return letters.dive(clampi(int(record.get("dive",0)),0,3))
	return {}

func gate_near()->int:
	if cave or cam.swim.active or not cam.parkour.grounded():return -1
	for i in 3:
		if cam.current.distance_to(letters.gate(i)) < 5.7:return i
	return -1

func prompt()->String:
	if not is_playing():return ""
	var target:=letters.nearby(cam.current,room(),cam.swim.active,cam.swim.depth)
	if not target.is_empty():return target.hint
	if secrets.prompt()!="":return secrets.prompt()
	var gate:=gate_near()
	if gate>=0:return "Enter "+Letters.GATES[gate]
	return ""

func interact()->bool:
	if not is_playing() or phone.visible:return false
	# A phone trip can change blocks between two frame ticks.
	if secrets.feet!=cam.current or secrets.room!=room():
		secrets.tick(0.,cam.current,room(),cam.hour,tale.active() and tale.past(),cam.swim.depth)
	var target:=letters.nearby(cam.current,room(),cam.swim.active,cam.swim.depth)
	if not target.is_empty():
		if letters.options(target).size():
			field_choice=target
			phone.open("Expeditions")
		else:
			settle(letters.resolve(target),true)
		return true
	if secrets.prompt()!="":
		settle(secrets.interact(),false)
		return true
	var gate:=gate_near()
	if gate<0:return false
	if can_travel():enter(gate)
	return true

func answer(index:int):
	var target:=field_choice
	field_choice={}
	phone.close()
	if target!=letters.nearby(cam.current,room(),cam.swim.active,cam.swim.depth):return
	settle(letters.resolve(target,index),true)

func settle(result:Dictionary,main_case:bool):
	if result.is_empty():return
	if result.has("retry"):
		tell(result.retry)
		return
	var amount:=int(result.get("cash",0))
	var message:=str(result.get("message",""))
	var news:=str(result.get("news",""))
	if amount:Life.post(city, tale.player(), amount, "Dead Letters" if main_case else "B-Sides")
	if news!="":
		if tale.active():tale.news(news)
		else:tale.trade().log_event(news)
	if main_case:
		lots.refresh(letters)
		letters.apply_story(tale)
		if record.get("tracking","")=="" and letters.data.get("opened",false):focus("letters")
		if lead().is_empty():focus("")
	else:
		secret_lead=secrets.lead()
	tell(message+("   +$%d"%amount if amount else ""))
	selected=""
	save()

func can_travel()->bool:
	if not cam.shift.is_empty() or tale.player().get("on_duty",false) or tale.zone!="" or cam.activity or (tale.active() and not tale.activities.run().is_empty()):
		var why:="Finish your shift, activity or special scene before traveling."
		if phone.visible:phone.change(why)
		else:tell(why)
		return false
	return true

func travel(site:String):
	if not enabled() or not letters.sites.has(site) or cave or not can_travel():return
	if site in Letters.SHORE and phone.page=="Dive log" and not letters.done(Letters.SHORE.find(site)):
		record.dive=Letters.SHORE.find(site)
		focus("dive")
	elif phone.page=="B-Sides":
		focus("secret")
	elif phone.page=="Expeditions" and letters.objective().get("site","")==site:
		focus("letters")
	var at:=letters.place(site,0. if site in Letters.SHORE else 9.)
	var facing:=letters.place(site)
	if site in Letters.SHORE:facing=letters.stations[Letters.SHORE.find(site)]
	phone.close()
	tale.outside(at)
	var dir:=facing-at
	cam.heading=atan2(-dir.x,-dir.z)
	cam.pitch=-.11
	cam.foot_camera(0.,Basis(Vector3.UP,cam.heading),at,false,false)
	phone.target=""
	tell(site+"   /   "+str(Scenery.DISTRICTS[site][1]) if Scenery.DISTRICTS.has(site) else site)
	save()

func enter(index:int, snapshot:Dictionary={}):
	if cave or not enabled() or index not in [0,1,2]:return
	surface_entry=index
	cam.current=letters.gate(index)
	cam.velocity=Vector3.ZERO
	cam.pad.reset()
	cam.parkour.reset(cam.current)
	cam.avatar.hide()
	cam.door_uid=""
	look=Vector2.ZERO
	use_rope=false
	selected=""
	cave=Cave.new()
	cave.position=Vector3(0,-1400,0)
	add_child(cave)
	cave.setup(index,snapshot)
	if "main" in cam and cam.main and "life" in cam.main:
		cave.show_body(cam.main.life._person(37,false,cam.ed.world.city.get("player",{})))
	cave.camera.make_current()
	var gate:Dictionary=Wing.config()
	if not gate.is_empty():
		cave.stone.sign_at(Wing.v3(gate.gate)+Vector3.UP*2.6,"DIGGINGS  ↓" if Wing.available() else "DIGGINGS  (sealed)",.5,Color("e19768"))
	if snapshot.has("wing"):enter_wing(snapshot.wing)
	tell(Letters.GATES[index]+"   /   G or LB faces the next passage. P opens the survey.")
	save()

func release():
	if not cave:return
	leave_wing()
	cave.camera.clear_current(false)
	cave.hide()
	cave.queue_free()
	cave=null
	cam.ed.rig.camera.make_current()
	cam.pad.reset()
	field_choice={}
	selected=""
	look=Vector2.ZERO
	use_rope=false

func surface(index:=-1):
	if not cave:return
	if index<0 or index>2:index=surface_entry
	release()
	phone.close()
	cam.current=letters.place(Letters.GATES[index],9.)
	cam.heading=PI
	cam.pitch=-.08
	cam.parkour.reset(cam.current)
	cam.jump_y=0.
	cam.lift=0.
	cam.foot_camera(0.,Basis(Vector3.UP,cam.heading),cam.current,false,false)
	tell("Back outside   /   "+Letters.GATES[index])
	save()

func resume(r:Dictionary):
	sync()
	if enabled() and r.has("survey"):
		var snapshot:Dictionary=r.survey
		enter(int(snapshot.get("entry",0)),snapshot)
	elif r.has("swim"):cam.swim.restore(cam,r.swim)

func route_id()->String:
	if selected!="":return selected
	var next:=lead()
	if next.get("cave","")!="":return next.cave
	if not next.is_empty() and next.has("pos"):
		var best:=INF
		var id:="exit"
		for i in 3:
			var d:=letters.gate(i).distance_to(next.pos)
			if d<best:
				best=d
				id=Chart.GATES[i]
		return id
	return "exit"

func cave_input(e:InputEvent)->bool:
	if not cave or phone.visible or phone.movie:return false
	if e is InputEventMouseMotion:
		look+=e.relative*.0025
	elif e is InputEventJoypadMotion:
		cam.pad.receive(cam,e)
	elif e is InputEventJoypadButton:
		if not e.pressed:
			cam.pad.held.erase(e.button_index)
			return true
		if cam.pad.held.has(e.button_index):return true
		cam.pad.device=e.device
		cam.pad.active=true
		cam.pad.held[e.button_index]=true
		match e.button_index:
			JOY_BUTTON_LEFT_STICK:cam.pad.run=not cam.pad.run
			JOY_BUTTON_Y,JOY_BUTTON_DPAD_RIGHT:
				if not interact():use_rope=true
			JOY_BUTTON_START,JOY_BUTTON_B:surface()
			JOY_BUTTON_BACK:phone.open("Expeditions")
			JOY_BUTTON_LEFT_SHOULDER:cave.orient(route_id())
	elif e is InputEventKey and e.pressed and not e.echo:
		match e.keycode:
			KEY_E:
				if not interact():use_rope=true
			KEY_ESCAPE:surface()
			KEY_P,KEY_Y:phone.open("Expeditions")
			KEY_G:cave.orient(route_id())
			KEY_V:cave.third_person=not cave.third_person
	return e is InputEventMouseMotion or e is InputEventJoypadMotion or e is InputEventJoypadButton or e is InputEventKey

func wing_gate_near()->bool:
	if not cave or wing or cave.room!=Wing.config().get("joins","") or cave.passage!=-1:return false
	return cave.feet.distance_to(Wing.v3(Wing.config().gate))<WING_REACH

## Steps from the Pump Room into the diggings. False when the voxel add-on is missing.
func enter_wing(saved:Dictionary={})->bool:
	if not cave or wing or not Wing.available():return false
	wing=Wing.new()
	wing.position=cave.position
	add_child(wing)
	if not wing.setup():
		wing.queue_free()
		wing=null
		return false
	wing.restore(saved)
	wing.camera.make_current()
	cave.wing_state=wing.snapshot()
	tell("Pump Room diggings   /   E swings the pick. Walk back to the ladder and press E to leave.")
	save()
	return true

## Back to the Pump Room. The dug rock is written to disk before the wing is freed.
func leave_wing():
	if not wing:return
	if wing.save_started():closing.append(wing)
	else:wing.queue_free()
	wing.hide()
	wing.set_process(false)
	wing=null
	if cave:
		cave.wing_state={}
		cave.camera.make_current()
		var gate:=Wing.v3(Wing.config().gate)
		cave.feet=gate-(gate-Chart.center(cave.room)).normalized()*2.2
		cave.feet.y=Chart.center(cave.room).y
	save()

func _close_wings():
	for w in closing.duplicate():
		if w.save_state()!=0:
			closing.erase(w)
			w.queue_free()

func step(dt:float):
	var axis:=Vector2(float(Input.is_physical_key_pressed(KEY_D))-float(Input.is_physical_key_pressed(KEY_A)),float(Input.is_physical_key_pressed(KEY_S))-float(Input.is_physical_key_pressed(KEY_W)))
	axis+=cam.pad.stick(JOY_AXIS_LEFT_X)
	var jump:bool=Input.is_key_pressed(KEY_SPACE) or cam.pad.jump()
	var sprint:bool=Input.is_key_pressed(KEY_SHIFT) or cam.pad.sprint()
	look+=cam.pad.stick(JOY_AXIS_RIGHT_X)*Vector2(3.32,-2.48 if cam.pad.invert else 2.48)*cam.pad.sensitivity*dt
	if wing:
		wing.step(dt,axis.limit_length(),jump,sprint,use_rope,look)
		cave.wing_state=wing.snapshot()
		use_rope=false
		look=Vector2.ZERO
		if wing.exited:leave_wing()
		return
	if use_rope and wing_gate_near():
		use_rope=false
		if not enter_wing():tell("The diggings are sealed: this build has no Voxel Tools add-on.")
	cave.step(dt,axis.limit_length(),jump,sprint,use_rope,look)
	use_rope=false
	look=Vector2.ZERO
	if cave.exited:surface(cave.exit_index)

func _process(dt:float):
	sync()
	_close_wings()
	card.hide()
	if not enabled():
		if lots:lots.hide()
		if cave:release()
		return
	lots.visible=not cave and not phone.movie
	if tale.active() and tale.stage:letters.apply_story(tale)
	if phone.visible or phone.movie or is_instance_valid(phone.hud.start_screen):return
	if not is_playing() and cam.mode!="Drive":
		lots.active_marker.hide()
		return
	ttl=maxf(0.,ttl-dt)
	if is_playing():
		secrets.tick(dt,cam.current,room(),cam.hour,tale.active() and tale.past(),cam.swim.depth)
	if record.get("tracking","")=="secret" and secret_lead.is_empty():secret_lead=secrets.lead()
	var next:=lead()
	var direction:=""
	if cave:
		direction=cave.guide(route_id())
		if selected!="" and selected==room():selected=""
	elif not next.is_empty():
		var offset:Vector3=next.pos-cam.current
		var local:=Basis(Vector3.UP,-cam.heading)*offset
		var arrow:String=["↑","↗","→","↘","↓","↙","←","↖"][posmod(roundi(atan2(local.x,-local.z)*4/PI),8)]
		direction="%s  %s   •   %.0f m"%[arrow,next.site,offset.length()]
		if next.get("depth",0.)>0.:direction+="   •   %.1f m deep"%next.depth
	lots.active_marker.visible=not cave and not next.is_empty() and next.get("kind","")!="secret"
	if lots.active_marker.visible:lots.active_marker.position=next.pos+Vector3.UP*(.75 if cam.swim.active else 2.35)
	var lines:=PackedStringArray()
	if not next.is_empty():lines.append(str(next.title).to_upper()+"   /   "+next.hint)
	if direction!="":lines.append(direction)
	if wing:lines.append(wing.hint)
	elif cave:
		lines.append(cave.hint)
		if wing_gate_near():lines.append("E   /   D-pad →     "+("Climb down into the diggings" if Wing.available() else "The diggings are sealed"))
	if cam.swim.active:lines.append(cam.swim.hint)
	var cue:=prompt()
	if cue!="":lines.append("E   /   D-pad →     "+cue)
	if ttl>0.:lines.append(note)
	if lines.is_empty():return
	card.text="\n".join(lines)
	if cam.pad.active and cam.pad.get("modern"):card.text=cam.pad.prompt(card.text.replace("E   /   D-pad →","Y"))
	var width:=clampf(phone.hud.size.x*.32,275.,454.)
	card.size=Vector2(width,0.)
	card.position=Vector2(phone.hud.size.x-width-22.,111.)
	card.show()
