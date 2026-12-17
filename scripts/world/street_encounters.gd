extends Node3D
## Street life is independent of the campaign. Only social memories and the
## next meeting time belong in the world save. Actors and cues are temporary.
const Meeting = preload("res://scripts/world/street_scene.gd")
const VISITORS := ["Fern Liu","Sid Okafor","Rae Morgan","Vic Romero","Lotte Bellamy","Pip Patel","Gael Santos","Dee Lowe"]
const REACH := 3.2
const EARSHOT := 14.
var main
var cam
var life
var city := {}
var census := -1
var meeting:Meeting
var rng := RandomNumberGenerator.new()
var check_in := 0.
var scan_in := 0.
var candidate := {}
var chatting := {}
var chat_time := 0.
var reply := ""
var credit := ""
var caption := Label.new()

func setup(owner_main) -> void:
	main = owner_main
	cam = main.cinema
	life = main.life
	main.editor.add_child(self)
	process_priority = 14
	main.hud.add_child(caption)
	caption.name = "StreetCaption"
	caption.mouse_filter = Control.MOUSE_FILTER_IGNORE
	caption.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	caption.add_theme_font_size_override("font_size",17)
	caption.add_theme_color_override("font_color",Color("fff5db"))
	var panel := StyleBoxFlat.new()
	panel.bg_color = Color("0d2634ec")
	panel.border_color = Color("8be4c8")
	panel.border_width_left = 4
	panel.set_corner_radius_all(8)
	panel.set_content_margin_all(11)
	caption.add_theme_stylebox_override("normal",panel)
	caption.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
	caption.hide()

func _outside() -> bool:
	return city.get("avalon",false) and city.get("citizen",false) and cam.mode in ["Walk","Drive"] and not cam.room and main.hud.phone.tale.zone == ""

func _blocked() -> bool:
	var hud = main.hud
	if not life.running or cam.paused or cam.activity:return true
	if hud.phone.visible or hud.phone.movie or hud.neighborhood.visible or is_instance_valid(hud.start_screen):return true
	return (cam.trail and (cam.trail.album or cam.trail.gear)) or (cam.angling and cam.angling.active())

func _vintage() -> bool:
	var stage = main.hud.phone.tale.stage
	return stage and stage.vintage

func _process(dt:float) -> void:
	if not is_same(main.editor.world.city,city) or census != life.census_version:
		_clear()
		city = main.editor.world.city
		census = life.census_version
		check_in = 3.
	if not _outside():
		if meeting or chatting or candidate:_clear()
		return
	if meeting and meeting.kind == "van" and _vintage():_remove_meeting()
	if _blocked():
		_release()
		if meeting and meeting.on_route:_remove_meeting()
		if meeting and main.hud.phone.movie:meeting.hide()
		candidate = {}
		caption.hide()
		return
	if meeting:
		if meeting.on_route and (not _eligible(meeting.pair[0]) or not _eligible(meeting.pair[1])):
			_remove_meeting()
		elif cam.current.distance_to(meeting.position) > (18. if meeting.on_route else 58.) or meeting.phase == Meeting.Phase.DONE:
			_remove_meeting()
		else:
			meeting.show()
			meeting.tick(dt,cam.current)
	else:
		check_in -= dt
		if check_in <= 0.:
			check_in = rng.randf_range(4.,8.)
			_try_meeting()
	_update_greeting(dt)
	_show_caption()

func _clear() -> void:
	_release()
	_remove_meeting()
	candidate = {}
	caption.hide()

func _remove_meeting() -> void:
	if meeting:
		meeting.release()
		meeting.hide()
		meeting.queue_free()
		meeting = null
	credit = ""

func _exit_tree() -> void:
	_release()
	if meeting:meeting.release()

func _now() -> float:
	return city.get("day",0) * 24. + cam.hour

func _try_meeting() -> void:
	if life.residents.is_empty() or not is_same(city.get("neighborhood",{}),life.trade.ledger):return
	var record:Dictionary = life.trade.ledger.get_or_add("street",{})
	if _now() < record.get("next",0.):return
	var pair := _passing_pair()
	var site := {}
	var topics := Meeting.SCENES.keys()
	if pair:
		# Two existing pedestrians stop where they met. Never relocate them.
		topics = ["garden","picnic","parcel","noise"]
	else:
		site = _pavement()
		if not site:return
		pair = _neighbors(record)
		var wet:bool = life.trade.storm or cam.cloud > .65 or main.editor.world.water.setting("rain") > .05
		if wet:topics.append_array(["mud","mud","van","van","van"])
		if _vintage() or not _shoulder_clear(site):
			topics = topics.filter(func(k):return k != "van")
		else:topics.append("van")
	if cam.hour >= 20. or cam.hour < 8.:topics.append_array(["noise","parcel"])
	if pair[1].profile.trait == "Outgoing":topics.append("garden")
	topics = topics.filter(func(k):return k != record.get("last",""))
	var topic:String = topics[rng.randi_range(0,topics.size()-1)]
	record.last = topic
	record.next = _now() + rng.randf_range(.87,1.37)
	meeting = Meeting.new()
	add_child(meeting)
	meeting.setup(life,topic,pair,site)
	meeting.resolved.connect(_settle)

func _passing_pair() -> Array:
	var nearby := []
	for a in life.routing.values():
		if not _eligible(a) or a.get("street_chat",false) or a.node.position.distance_to(cam.current) > 12.:continue
		for b in nearby:
			var gap:float = a.node.position.distance_to(b.node.position)
			if gap < 1.1 or gap > 2.6:continue
			var familiar:bool = a.profile.get("friend",-1) == b.index or a.profile.get("last_neighbor","") == b.title or a.profile.get("neighbor_bonds",{}).has(str(b.index))
			var sociable:bool = a.profile.trait == "Outgoing" or b.profile.trait == "Outgoing" or a.profile.social < 35
			if familiar or sociable:return [a,b]
		nearby.append(a)
	return []

func _neighbors(record:Dictionary) -> Array:
	# Never clone a commuter, even one temporarily hidden inside a building.
	var options := []
	for person in life.residents:
		if person.child or life.routing.has(person.index):continue
		options.append(person)
	var chosen := []
	while chosen.size() < 2 and options:
		chosen.append(options.pop_at(rng.randi_range(0,options.size()-1)))
	var visitors:Dictionary = record.get_or_add("visitors",{})
	var available := range(VISITORS.size())
	while chosen.size() < 2:
		var i:int = available.pop_at(rng.randi_range(0,available.size()-1))
		var profile:Dictionary = visitors.get_or_add(str(i),{"social":40,"trait":["Thrifty","Outgoing","Curious","Ambitious"][i % 4]})
		chosen.append({"index":3000 + i,"title":VISITORS[i],"profile":profile})
	return chosen

func _pavement() -> Dictionary:
	# Project onto straight, at-grade pavement. Leave room for both approaches
	# and keep clear of junction returns, raised spans and the traffic lanes.
	var choices := []
	var heading:Vector3 = Vector3.FORWARD.rotated(Vector3.UP,cam.heading)
	var ahead := 28. if cam.mode == "Drive" else 16.
	for r in main.editor.avenues.routes:
		if not r.options.walks or int(r.options.kind) not in [0,1] or r.options.points.size() != 2 or r.line.size() < 2:continue
		var a:Vector3 = r.line[0]
		var b:Vector3 = r.line[-1]
		if a.distance_to(b) < 36.:continue
		var axis := (b - a).normalized()
		if absf(axis.y) > .025:continue
		var projected := Geometry3D.get_closest_point_to_segment(cam.current + heading * ahead, a + axis * 17., b - axis * 17.)
		if projected.distance_to(cam.current) > 42.:continue
		for offset in [0.,-15.,15.]:
			var center:Vector3 = projected + axis * offset
			if (center - a).dot(axis) < 17. or (b - center).dot(axis) < 17.:continue
			_offer(choices,center + Vector3.UP * .18,axis,r.width * .5 + .9,heading,ahead)
	# The old harbor streets use individual straight 12 m pavement tiles.
	for tile in life.ground_roads:
		if tile.extra.get("road_kit","") != "lpr_street12" or not tile.asset_id.ends_with("::Road1"):continue
		if tile.position.distance_to(cam.current) > 42.:continue
		_offer(choices,tile.position + Vector3.UP * .39,tile.basis.z.normalized(),5.05,heading,ahead)
	choices.sort_custom(func(a,b):return a.score < b.score)
	for site in choices:
		var from:Vector3 = site.at - site.axis * 5.35
		var to:Vector3 = site.at + site.axis * 5.35
		var box := AABB(from,Vector3.ZERO).expand(to).grow(.62).expand(site.at + Vector3.UP * 2.)
		var blocked := false
		for obj in main.editor.world.query_aabb(box):
			if obj.visible and obj.layer in ["structure","nature","prop","vehicle","furniture"]:
				blocked = true
				break
		if blocked:continue
		for p in [from,site.at,to]:
			var xy := Vector2(p.x,p.z)
			if not main.editor.world.world_rect().has_point(xy) or main.editor.world.water.has_water_cell(xy) or not main.ops.walkable(p) or absf(p.y - main.editor.world.terrain.height_at(xy) - .36) > .12:
				blocked = true
				break
			var stage = main.hud.phone.tale.stage
			if stage and not stage.street_clear(xy):
				blocked = true
				break
		if not blocked:return site
	return {}

func _offer(choices:Array,center:Vector3,axis:Vector3,width:float,heading:Vector3,ahead:float) -> void:
	for side in [-1.,1.]:
		var at:Vector3 = center + axis.cross(Vector3.UP) * width * side
		var diff:Vector3 = at - cam.current
		if diff.length() < 11. or diff.length() > 38.:continue
		var score := absf(diff.length() - ahead) - heading.dot(diff.normalized()) * 14. + rng.randf_range(0.,5.)
		choices.append({"at":at,"axis":axis,"score":score,"outward":axis.cross(Vector3.UP) * side})

func _shoulder_clear(site:Dictionary) -> bool:
	var w = main.editor.world
	var shoulder:Vector3 = site.at + site.outward * 3.15
	shoulder.y = w.terrain.height_at(Vector2(shoulder.x,shoulder.z))
	var a:Vector3 = shoulder - site.axis * 5.4
	var b:Vector3 = shoulder + site.axis * 2.35
	var area := AABB(a,Vector3.ZERO).expand(b).grow(1.28).expand(shoulder + Vector3.UP * 3.)
	for obj in w.query_aabb(area):
		if obj.visible:return false
	for spot in [a,shoulder,b]:
		for side in [-1.,0.,1.]:
			var pos:Vector3 = spot + site.outward * side
			var xy := Vector2(pos.x,pos.z)
			if not w.world_rect().has_point(xy) or w.water.has_water_cell(xy) or not main.ops.walkable(pos):return false
			if absf(w.terrain.height_at(xy) - pos.y) > .09:return false
			var stage = main.hud.phone.tale.stage
			if stage and not stage.street_clear(xy):return false
	site.shoulder = shoulder
	return true

func _settle() -> void:
	var description:Dictionary = Meeting.SCENES[meeting.kind]
	var earned := false
	for i in 2:
		var person:Dictionary = meeting.pair[i]
		var other:String = meeting.pair[1-i].title
		var p:Dictionary = person.profile
		var other_index: int=meeting.pair[1-i].index
		if person.index<3000 and other_index<3000:
			preload("res://scripts/meridian/resident_social.gd").neighbor(p,other_index,meeting.friendly or meeting.helped,int(city.day))
		p.last_neighbor = other
		p.social = minf(100.,p.social + (14. if meeting.friendly else 4.))
		if meeting.helped:
			if _trust(p,description.memory,true):earned = true
		else:
			life.trade.remember(p,"Caught up with " + other if meeting.friendly else "Spoke with " + other)
	if meeting.helped:
		life.trade.log_event(description.memory + " • " + meeting.pair[0].title)
		credit = _boost(8.,4.) if earned else "Already met today"
	main.editor.history.mark_dirty()

func _trust(p:Dictionary, memory:String, helped:=false) -> bool:
	var result:=preload("res://scripts/meridian/resident_social.gd").talk(p,"Help out" if helped else "Say hello",int(city.day))
	if result.is_empty():return false
	life.trade.remember(p,memory)
	if helped and city.get("avalon",false):
		preload("res://scripts/meridian/city_programs.gd").credit(preload("res://scripts/meridian/city_state.gd").state(city),"social:help",p.title,int(city.day))
	return true

func _boost(social:float, mood:float) -> String:
	var needs:Dictionary = life.trade.player().needs
	needs.Social = minf(100.,needs.Social + social)
	needs.Mood = minf(100.,needs.Mood + mood)
	return "Conversation recorded   •   Social and mood refreshed"

func _eligible(a:Dictionary) -> bool:
	if not a.get("ped",false) or not a.has("profile") or a.get("child",true) or a.get("dwell",0.) > 0.:return false
	if a.has("rail") or a.has("seat") or a.has("passenger") or not is_instance_valid(a.node):return false
	return a.node.is_inside_tree() and a.node.is_visible_in_tree() and not a.node.is_queued_for_deletion()

func _release() -> void:
	if chatting:
		chatting.erase("street_chat")
		chatting = {}
		reply = ""
		scan_in = 0.

func _update_greeting(dt:float) -> void:
	if cam.mode != "Walk":
		_release()
		candidate = {}
		return
	if chatting:
		chat_time -= dt
		if chat_time <= 0. or not _eligible(chatting) or cam.current.distance_to(chatting.node.position) > 5.:
			_release()
		else:
			var facing:Vector3 = cam.current - chatting.node.position
			chatting.node.rotation.y = lerp_angle(chatting.node.rotation.y,atan2(-facing.x,-facing.z),1. - exp(-dt * 9.))
			chatting.node.pose(0.,0.)
			chatting.node.perform("wave",clampf((3.5 - chat_time) / 2.,0.,1.),0.)
			return
	scan_in -= dt
	if scan_in > 0.:return
	scan_in = .15
	candidate = {}
	var nearest := REACH
	for a in life.routing.values():
		if not _eligible(a) or a.get("street_chat",false):continue
		var distance:float = cam.current.distance_to(a.node.position)
		if distance < nearest:
			candidate = a
			nearest = distance

func _near_meeting() -> bool:
	if not meeting or meeting.phase != Meeting.Phase.TALK:return false
	for body in meeting.bodies:
		if is_instance_valid(body) and cam.current.distance_to(body.global_position) <= REACH:return true
	return false

func can_interact() -> bool:
	if not main or not is_same(main.editor.world.city,city) or life.census_version != census:return false
	if cam.mode != "Walk" or not _outside() or _blocked() or chatting:return false
	if meeting and meeting.phase == Meeting.Phase.REPLY and cam.current.distance_to(meeting.position) <= EARSHOT:return false
	return _near_meeting() or (candidate and _eligible(candidate) and cam.current.distance_to(candidate.node.position) <= REACH)

func interact() -> bool:
	if not can_interact():return false
	cam.gesture = 1.
	if _near_meeting():
		cam.motion = "reach" if meeting.kind in ["mud","van"] else "wave"
		meeting.resolve(true)
	else:
		cam.motion = "wave"
		chatting = candidate
		candidate = {}
		chatting.street_chat = true
		chat_time = 3.5
		var p:Dictionary = chatting.profile
		reply = {"Outgoing":"Good to see you! How’s your day?","Thrifty":"Market’s cheaper just before closing.","Ambitious":"I’ve got a big day ahead.","Curious":"Have you been down to the harbor?"}.get(p.trait,"Hello there!")
		if p.get("trust",0) >= 2:reply = "There’s my friend! Come by for tea soon."
		elif p.get("trust",0) < 0:reply = "I’m still a bit sore about our argument."
		elif p.get("energy",100) < 20:reply = "Long day. I could sleep on that bench."
		if _trust(p,"You stopped to say hello"):
			p.social = minf(100.,p.social + 7.)
			_boost(4.,2.)
			main.editor.history.mark_dirty()
	_show_caption()
	return true

func _show_caption() -> void:
	var button := ("[→] " if cam.pad.get("modern") else "[←] ") if cam.pad.active else "[T] "
	var text := ""
	if chatting:
		text = chatting.title + "   •   " + reply
	elif can_interact() and not _near_meeting():
		text = button + "Say hello to " + candidate.title
	elif meeting and cam.current.distance_to(meeting.position) <= EARSHOT and meeting.line() != "":
		text = meeting.pair[meeting.speaker()].title + "   •   " + meeting.line()
		if cam.mode == "Walk" and _near_meeting():text += "\n" + button + Meeting.SCENES[meeting.kind].action
		elif meeting.phase == Meeting.Phase.REPLY and credit != "":text += "\n" + credit
	if caption.text != text:
		caption.text = text
		caption.reset_size()
		caption.offset_left = -caption.size.x * .5
		caption.offset_top = -46. - caption.size.y
		caption.offset_right = caption.offset_left + caption.get_combined_minimum_size().x
		caption.offset_bottom = -46.
	caption.visible = text != ""
