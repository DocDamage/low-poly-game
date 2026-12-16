extends SceneTree
## Asset-independent simulation. Idle residents, roadside movement and live
## commuters exercise the same director and scene scripts as New Avalon.
const Director = preload("res://scripts/world/street_encounters.gd")
const Scene = preload("res://scripts/world/street_scene.gd")
var failed := 0

class Actor extends Node3D:
	var stride := 0.
	var gesture := ""
	func pose(_time, amount):stride = amount
	func perform(action, _time, _power):gesture = action

class Hud extends Control:
	var phone := {"movie":null,"visible":false,"tale":{"zone":"","stage":null}}
	var neighborhood := {"visible":false}
	var start_screen

class World:
	var city := {"avalon":true,"citizen":true,"day":3,"story":{"chapter":5},"neighborhood":{}}
	var blocked := false
	var flooded := false
	func query_aabb(_bounds):return [{"layer":"structure","visible":true}] if blocked else []
	func world_rect():return Rect2(-500,-500,1000,1000)
	func height_at(_xy):return 0.
	func has_water_cell(_xy):return flooded
	func setting(_key):return 0.
	func _get(key):return self if key in ["water","terrain"] else null

class Editor extends Node3D:
	var world := World.new()
	var avenues := {"routes":[{"options":{"walks":true,"kind":0.,"points":[[0,-80],[0,80]]},"line":PackedVector3Array([Vector3(0,.16,-80),Vector3(0,.16,80)]),"width":10.}]}
	var changes := 0
	func _get(key):return self if key == "history" else null
	func mark_dirty():changes += 1
	func walkable(_pos):return true

class Traffic:
	var running := true
	var census_version := 1
	var residents := []
	var routing := {}
	var ground_roads := []
	var ledger := {}
	var storm := false
	var p := {"needs":{"Mood":98,"Social":50}}
	func _get(key):return self if key == "trade" else null
	func player():return p
	func log_event(message):ledger.get_or_add("news",[]).append(message)
	func remember(profile,message):profile.get_or_add("history",[]).append(message)
	func _person(_index):return Actor.new()
	func _model(_kind,_length):return Node3D.new()

func check(ok:bool, label:String) -> void:
	if not ok:
		printerr("FAIL ",label)
		failed += 1

func _initialize() -> void:
	run.call_deferred()

func run() -> void:
	var hud := Hud.new()
	var editor := Editor.new()
	var life := Traffic.new()
	var cam := {"mode":"Walk","current":Vector3.ZERO,"heading":0.,"room":null,"hour":10.,"cloud":0.,"paused":false,"activity":null,"angling":null,"trail":null,"pad":{"active":false}}
	var street := Director.new()
	var w = editor.world
	life.ledger = w.city.neighborhood
	root.add_child(hud)
	root.add_child(editor)
	street.setup({"hud":hud,"editor":editor,"life":life,"cinema":cam,"ops":editor})
	street.rng.seed = 13
	for i in 3:
		life.residents.append({"title":"Local " + str(i),"index":i,"child":false,"profile":{"trait":"Outgoing","social":40}})
	var walker:Dictionary = life.residents[0].duplicate()
	walker.merge({"ped":true,"node":Actor.new(),"dwell":0.})
	life.routing[0] = walker
	editor.add_child(walker.node)
	walker.node.position.z = -40.
	street._process(0.)
	var site := street._pavement()
	check(absf(site.at.x) > 5. and site.at.z < 0.,"meeting on pavement ahead")
	check(street._shoulder_clear(site),"clear recovery area")
	w.blocked = true
	check(not street._pavement() and not street._shoulder_clear(site),"building blocks street and van")
	w.blocked = false
	w.flooded = true
	check(not street._pavement() and not street._shoulder_clear(site),"avoid water")
	w.flooded = false
	street._process(4.)
	check(street.meeting != null and not street.can_interact(),"approach from outside earshot")
	var first = street.meeting
	check(first.pair.all(func(person):return person.index != 0),"no commuter clones")
	cam.current = first.position if not first.van else first.bodies[0].global_position
	street._process(4.)
	var speaker:int = first.speaker()
	check(street.caption.visible and street.can_interact(),"nearby prompt")
	street._process(3.7)
	check(speaker != first.speaker(),"neighbors take turns")
	hud.phone.movie = Control.new()
	street._process(5.)
	check(not street.caption.visible and not first.visible and not street.interact() and first.elapsed < 4.,"no interruptions during a movie")
	hud.phone.movie.free()
	hud.phone.movie = null
	street._process(16.)
	check(not first.helped and first.phase == Scene.Phase.REPLY and first.friendly,"NPCs resolve a scene unassisted")
	check(not life.ledger.has("news") and life.p.needs.Social == 50 and first.pair[0].profile.social > 40,"observation changes neighbors only")
	street._process(5.)
	street._process(5.)
	street._process(1.)
	street._process(9.)
	check(not street.meeting,"cooldown")
	cam.current = Vector3.ZERO
	for topic in Scene.SCENES:
		# Test every topic without depending on the random selection order.
		var scene := Scene.new()
		street.add_child(scene)
		street.meeting = scene
		scene.setup(life,topic,street._neighbors(life.ledger.street),site)
		scene.resolved.connect(street._settle)
		street._process(4.)
		check(not street.interact(),"distance gate " + topic)
		cam.current = scene.bodies[0].global_position
		cam.mode = "Drive"
		check(not street.interact(),"no driving interaction " + topic)
		cam.mode = "Walk"
		check(street.interact() and not street.interact(),"single intervention " + topic)
		street._process(2.)
		if topic == "mud":check(scene.cart.position.z < -.8 and scene.cart.rotation.z == 0.,"cart rolls free")
		if topic == "van":
			check(scene.van.position.z < -3. and scene.van.rotation.z == 0.,"van clears ruts")
			hud.phone.tale.stage = {"vintage":true}
			street._process(.1)
			check(not street.meeting,"modern van leaves when the past arrives")
			hud.phone.tale.stage = null
		cam.current = Vector3(300.,0.,0.)
		street._process(.1)
		check(not street.meeting,"leave area")
		cam.current = Vector3.ZERO
	check(life.p.needs.Mood == 100 and life.p.needs.Social == 58,"clamped benefits once per neighbor per day")
	check(life.residents[1].profile.trust == 1 and life.ledger.news.size() == Scene.SCENES.size(),"daily trust and single entries")
	check(w.city.story == {"chapter":5},"no story changes")
	walker.node.position.z = -1.
	walker.rail = {}
	street._process(.2)
	check(not street.can_interact(),"rail passengers excluded")
	walker.erase("rail")
	street._process(.2)
	check(street.interact() and walker.street_chat and walker.profile.trust == 1,"stop a passing commuter")
	street._process(.3)
	check(walker.node.gesture == "wave","acknowledge player")
	life.running = false
	street._process(.1)
	check(not walker.has("street_chat") and not street.can_interact(),"pause releases commuter")
	life.running = true
	street._process(1.)
	check(street.interact() and walker.profile.trust == 1,"repeated greeting")
	life.census_version += 1
	street._process(.1)
	check(not walker.has("street_chat"),"census rebuild releases commuter")
	var friend:Dictionary = life.residents[1].duplicate()
	friend.merge({"ped":true,"node":Actor.new(),"dwell":0.})
	life.routing[1] = friend
	editor.add_child(friend.node)
	friend.node.position.z = 1.
	life.ledger.street.next = 0.
	street._process(3.)
	check(street.meeting.on_route and walker.street_chat and friend.street_chat,"sociable commuters stop to talk")
	check(walker.node in street.meeting.bodies and friend.node in street.meeting.bodies,"commuter bodies reused")
	street._process(19.)
	check(not street.meeting.helped and walker.profile.last_neighbor == friend.title,"commuters remember each other")
	hud.phone.visible = true
	street._process(.1)
	check(not walker.has("street_chat") and not friend.has("street_chat"),"interruptions release both walkers")
	hud.phone.visible = false
	for i in [1,2]:life.routing[i] = life.residents[i]
	var guests := street._neighbors(life.ledger.street)
	check(guests[0].index != guests[1].index and guests[0].index >= 3000,"visitors fill in if all residents are busy")
	var saved:Dictionary = JSON.parse_string(JSON.stringify(life.ledger))
	check(saved.street.next > street._now() and saved.street.visitors.size() == 2,"cooldown and visitor profiles serialize")
	cam.room = true
	street._process(10.)
	check(not street.can_interact() and not street.caption.visible,"indoors suppressed")
	editor.free()
	hud.free()
	print("Street encounter failures ",failed)
	quit(failed)
