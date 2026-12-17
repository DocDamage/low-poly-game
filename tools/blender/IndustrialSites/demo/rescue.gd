extends Node3D
## People to bring home, the winch, the rising water in the deep mine, and the odd jobs that end a fault.

var world: Node3D
var flood: MeshInstance3D
var rise := 0.0
var winch := 0.0
var hikers := []


func _ready() -> void:
	var k: Dictionary = world.sys.uses.kinds
	k.rescue = func(q):
		var p: Dictionary = world.sys.people.spawn({"model": q.who, "at": q.at, "rz": 0.0, "name": "", "lines": [], "walk": []})
		return ["Help the " + q.label.to_lower(), help.bind(q, p)]
	k.clear = func(_q): return ["Clear the rockfall", func():
		world.synth.play("rumble", -8)
		world.say("", "The last prop gives. Behind the rubble, a passage nobody has mapped goes west.", 6)
		world.sys.uses.event("cleared", {})]
	k.discover = func(_q): return ["Look at the wall", func():
		world.say("", "Names, scratched in lamp soot: the crew of 1923. Forty-one of them. They all got out.", 8)
		world.sys.uses.event("discovery", {})]
	k.restore = func(_q): return ["Reset the line breakers", func(): world.sys.events.restore()]
	k.repair = func(q): return ["Repair: " + q.label if q.has("label") else "Fix the leak", func():
		world.synth.play("servo", -10)
		world.say("", "Tight. Dry. Somebody should write that down.", 4)
		world.sys.uses.event("repaired", {"what": "truck"})]
	k.reading = func(_q): return ["Take the reading", func():
		world.say("", "Crest movement %.1f mm. Seepage %.1f litres a minute. Both normal." % [randf_range(.2, 1.9), randf_range(3, 9)], 5)
		world.sys.uses.event("reading", {})]
	k.hatch = func(_q): return ["Try the hatch", func(): world.say("", "It opens, sighs, and closes again.", 3)]
	k.core = func(_q): return ["Press the button marked DO NOT", func():
		world.synth.play("zap", -8)
		world.say("", "The coil spins up. For nine seconds every clock in the valley runs backwards. The notes call it a success.", 9)
		world.sys.uses.event("core", {})]
	if world.site == "quarry":
		flood = MeshInstance3D.new()
		var m := PlaneMesh.new()
		m.size = Vector2(440, 420)
		flood.mesh = m
		flood.material_override = world.water.bodies[0].mat
		flood.position = Vector3(90, -152, -362)
		add_child(flood)
		world.sys.uses.happened.connect(func(n, _q):
			if n == "pumped" and world.sys.events.now.get("kind", "") == "flood":
				world.sys.events.finish("The deep level is draining", 300))


func help(q: Dictionary, p: Dictionary) -> void:
	if p.follow:
		return
	p.follow = true
	world.say(q.label, "I counted the drips. Four thousand and six. Please, show me the way out.", 6)
	world.sys.uses.event("rescued", {"who": q.who})


func _process(dt: float) -> void:
	if flood:
		rise = move_toward(rise, 1.15 if world.sys.events.now.get("kind", "") == "flood" else 0.0, dt * .03)
		flood.visible = rise > .01
		flood.position.y = -150.2 + rise
	else:
		_winch(dt)


func _winch(dt: float) -> void:
	var at: Vector3 = world.sys.events.HIKERS
	if hikers.is_empty() and Vector2(world.player.focus().x - at.x, world.player.focus().z - at.z).length() < 150.0:
		var y: float = world.ground(Vector3(at.x, 900, at.z), 0, 1200).y
		if y < 800:
			for k in 2:
				var p: Dictionary = world.sys.people.spawn({"model": ["visitor_c", "visitor_a"][k], "at": [at.x + k * 1.4, -at.z, y], "rz": k * 1.0, "name": "", "lines": [], "walk": []})
				hikers.append(p)
	var h: Node3D = world.player.ride
	if h == null or not "aboard" in h:
		return
	var flat := Vector2(h.global_position.x - at.x, h.global_position.z - at.z).length()
	if h.aboard == 0 and flat < 14.0 and hikers.size() and h.global_position.y - hikers[0].node.position.y < 26.0:
		winch += dt
		world.hud.warn("Winching: %d%%" % int(winch * 20), .4)
		if winch > 5.0:
			h.aboard = 2
			winch = 0.0
			for p in hikers:
				p.node.visible = false
			world.sys.uses.event("winched", {})
	elif h.aboard > 0 and h.global_position.distance_to(Vector3(330, 181, 100)) < 11.0:
		h.aboard = 0
		world.sys.uses.event("landed", {})
