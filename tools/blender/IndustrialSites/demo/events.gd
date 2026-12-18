extends Node3D
## Starts and settles the things that go wrong. The answers to them are small prompts placed at the fault.

const KINDS := {"quarry": ["slide", "breakdown", "flood", "outage", "dust", "discovery"], "dam": ["outage", "leak", "jam", "inflow"]}
const HIKERS := Vector3(-628, 0, 322)                       # height is read from the ground
var world: Node3D
var now := {}
var wait := 150.0
var spot := Vector3.INF
var keep := []                                              # nodes and prompts that belong to the current event
var rocks := []
var enabled := true


func start(kind: String) -> void:
	end()
	now = {"kind": kind, "t": 0.0}
	match kind:
		"slide":
			spot = world.v3(world.lay.routes.haul[60])
			world.sys.pitwork.blocked = spot
			for i in 9:
				rocks.append(world.sys.pitwork.throw(["boulder_ironstone_2", "boulder_granite_3", "boulder_limestone_2"][i % 3], spot + Vector3(randf_range(-5, 5), 5 + i * 1.4, randf_range(-5, 5))))
			prompt(spot, "Radio the dozer to clear the road", func(): finish("The road is open", 260))
			tell("Rockslide on the haul road", "Ore trucks have stopped.")
		"breakdown":
			world.sys.plant.fault = "jammed crusher jaw"
			spot = world.v3([-233, -427, 0])
			prompt(spot, "Free the crusher jaw", func():
				world.sys.plant.repair()
				finish("The crusher is turning again", 240))
			tell("Crusher jammed", "Nothing moves until someone frees the jaw.")
		"flood":
			spot = world.v3([30, 465, -150])
			tell("Water in the deep level", "Start the pump before the workings go under.")
		"dust": tell("Dust storm", "Keep your lights on. It will pass in a minute or two.")
		"discovery":
			spot = world.v3([-20, 565, -90.4])
			tell("Voices in the rock", "A wall has opened at the north-west end of the upper mine.")
		"outage":
			if world.site == "dam":
				world.sys.hydro.line_up = false
				spot = world.v3([119, -297, 15])
				tell("Power outage", "The line breakers have tripped. New Avalon is dark.")
			else:
				spot = world.v3([-184, -404, 0])
				prompt(spot, "Start the standby generator", restore)
				tell("Power outage", "Start the standby generator by the crusher.")
		"leak":
			var a := deg_to_rad(-5 * 2.2645)
			spot = Vector3(253.0 * sin(a), 36.0, 260.0 - 253.0 * cos(a))
			var n: Node3D = world.sys.fleet.add("burst_pipe", spot + Vector3.UP * 1.3)
			n.rotation.y = -a + PI / 2
			keep.append(n)
			prompt(spot, "Clamp the burst pipe", func():
				world.sys.uses.event("patched", {})
				finish("Gallery three is dry", 220))
			tell("Burst pipe on level 3", "Take a lift. Bring a clamp. Wear boots.")
		"jam":
			var g: Dictionary = world.sys.hydro.gates[randi() % 8]
			g.jam = true
			var e: Dictionary = world.sys.fleet.role("gate")[g.n - 1]
			spot = e.node.global_position + e.node.global_basis * Vector3(0, 21.3, 9)
			prompt(spot, "Free gate %d by hand" % g.n, func():
				g.jam = false
				finish("Gate %d moves again" % g.n, 260))
			tell("Gate %d has jammed" % g.n, "Reach it from the crest road.")
		"inflow":
			world.sys.hydro.inflow = 1900.0
			tell("Storm in the mountains", "The lake is rising fast. Open the spillway.")


func prompt(at: Vector3, text: String, call: Callable) -> void:
	keep.append(world.sys.uses.add(at, text, call, 4.5))


func tell(head: String, text: String) -> void:
	world.hud.warn(head, 6)
	world.say("Control", text, 7)
	world.synth.play("buzz", -14)


func finish(text: String, pay: float) -> void:
	var kind: String = now.get("kind", "")
	world.ledger.pay(pay, text)
	world.hud.warn(text + "    +$%d" % pay, 4)
	world.synth.play("chime", -12)
	end()
	world.sys.uses.event("event_over", {"kind": kind})


func end() -> void:
	for k in keep:
		if k is Node:
			k.queue_free()
		else:
			world.sys.uses.drop(k)
	keep = []
	for r in rocks:
		if is_instance_valid(r):
			r.queue_free()
	rocks = []
	if world.sys.has("pitwork"):
		world.sys.pitwork.blocked = Vector3.INF
	if world.sys.has("hydro"):
		world.sys.hydro.inflow = 520.0
		world.sys.hydro.line_up = true
	now = {}
	wait = randf_range(120, 240) * (2.0 if world.ledger.own("breaker") else 1.0)


func restore() -> void:
	if now.get("kind", "") == "outage":
		world.synth.play("clunk", -4)
		world.sys.uses.event("restored", {})
		finish("The lights are back on", 320)
	else:
		world.say("", "All closed, all green. Leave it exactly like that.", 4)


func _process(dt: float) -> void:
	var kind: String = now.get("kind", "")
	if now:
		now.t += dt
	elif enabled and not world.photo:
		wait -= dt
		if wait < 0:
			start(KINDS[world.site].pick_random())
	world.sky.power = move_toward(world.sky.power, .12 if kind == "outage" else 1.0, dt * .8)
	world.sky.dust = move_toward(world.sky.dust, 1.0 if kind == "dust" and now.t < 70 else 0.0, dt * .12)
	if kind == "dust" and now.t > 80:
		finish("The dust has settled", 120)
	elif kind == "discovery" and world.player.global_position.distance_to(spot) < 9:
		finish("You found the old workings", 160)
	elif kind == "inflow" and (world.sys.hydro.spill() > 1200 or now.t > 150):
		finish("The flood is passing safely", 420)
