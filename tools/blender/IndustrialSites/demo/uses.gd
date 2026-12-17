extends Node
## Everything the player can press E on, and the event line other systems listen to.

signal happened(name: String, data: Dictionary)
const REACH := 2.8
var world: Node3D
var spots := []                                             # {at, text, call, reach}
var kinds := {}                                             # use name -> Callable(q) supplied by a system
var target := {}


func _ready() -> void:
	await get_tree().process_frame
	for q in world.lay.uses:
		q.pos = world.v3(q.at)
		if kinds.has(q.use):
			var made = kinds[q.use].call(q)
			if made:
				add(q.pos, made[0], made[1], q.get("r", REACH))
		else:
			_plain(q)


func add(at: Vector3, text: Variant, call: Callable, reach := REACH) -> Dictionary:
	var s := {"at": at, "text": text, "call": call, "reach": reach}
	spots.append(s)
	return s


func drop(s: Dictionary) -> void:
	spots.erase(s)


func event(n: String, data := {}) -> void:
	happened.emit(n, data)


## Fixtures with nothing to simulate still answer.
func _plain(q: Dictionary) -> void:
	var lines := {
		"snack": ["Buy a snack ($4)", func():
			if world.ledger.spend(4, "Snack"):
				world.say("", ["Hot soup. Suspiciously grey. Excellent.", "One cinnamon bun, still warm.", "Tea, strong enough to hold a spoon upright."].pick_random(), 4)],
		"model": ["Run the model", func(): world.say("", "Tiny trucks set off round a tiny pit. One stops for a tiny lunch.", 5)],
		"cutaway": ["Turn the wheel", func(): world.say("", "Water turns the runner, the runner turns the shaft, the shaft turns the magnet. Out comes breakfast.", 6)],
		"tank": ["Look in the tank", func(): world.say("", "A perch looks back. It has seen the village. It is not telling.", 5)],
		"music": ["Play a record", func(): tune()],
		"shop": ["Browse the shop", func(): world.sys.manager.shop()],
		"case_fossil": ["Look at the fossils", func(): world.say("", "Seabed creatures, 160 million years old. One shelf is empty and labelled YOURS?", 5)],
		"case_mineral": ["Look at the minerals", func(): world.say("", "Amethyst, emerald, citrine. A note says the best ones are still underground.", 5)],
		"assay": ["Use the microscope", func(): world.sys.finds.assay()],
		"estop": ["Press the emergency stop", func():
			world.motion.set_run("", 0.0)
			world.say("", "Everything on this side stops. Press a console to start again.", 4)],
		"deep_phone": ["Answer the phone", func(): world.say("A voice, very calm", "You are forty metres down. The line was cut in 1961. How are you getting on?", 7)],
		"holo": ["Wake the projector", func(): world.say("", "A ring of light maps the dam. There is a thirteenth level drawn below the twelfth, in red.", 7)],
		"air": ["Breathe from the bell", func():
			world.player.air = 100.0
			world.say("", "Dry air. Full lungs.", 3)]}
	var k: String = q.use
	if lines.has(k):
		add(q.pos, lines[k][0], func():
			lines[k][1].call()
			event(k, q))
	elif k in ["bench", "lift", "generator", "hoist"]:
		add(q.pos, {"bench": "Use the workshop", "lift": "Raise the vehicle lift", "generator": "Start the generator", "hoist": "Inspect the winding drum"}[k], func(): event(k, q))


func tune() -> void:
	for i in 24:
		world.synth.note("piano", [60, 64, 67, 72, 65, 69, 72, 77][i % 8] - (12 if i % 8 == 0 else 0), -14.0)
		await get_tree().create_timer(.2).timeout


func _process(_dt: float) -> void:
	var p: CharacterBody3D = world.player
	target = {}
	if p.ride or world.hud.busy() or world.photo:
		world.hud.prompt.text = ""
		return
	var best := 1e9
	var eye := p.global_position + Vector3.UP * 1.2
	var look: Vector3 = -world.cam.global_basis.z
	for s in spots:
		var d: float = eye.distance_to(s.at + Vector3.UP * .9)
		if d < s.reach + .6:
			var score: float = d - 1.4 * look.dot((s.at + Vector3.UP * .9 - eye).normalized())
			if score < best:
				best = score
				target = s
	if world.sys.has("fleet"):
		for e in world.sys.fleet.all:
			if e.role in ["drive", "boat", "fly", "excavator", "crane", "sub"] and e.node.has_method("enter"):
				var post: Vector3 = e.node.post() if e.node.has_method("post") else e.node.global_position
				var d := eye.distance_to(post + Vector3.UP)
				var near: float = 2.4 + (0.0 if e.node.has_method("post") else minf(e.node.rad if "rad" in e.node else 4.0, 8.0))
				if d < near and d - near * .6 < best:
					best = d - near * .6
					target = {"text": ("Operate " if e.node.has_method("post") else "Get in: ") + e.name, "call": board.bind(e.node)}
	world.hud.prompt.text = "E   " + (target.text.call() if target.text is Callable else target.text) if target else ""


func press() -> bool:
	if target.is_empty():
		return false
	world.synth.play("door", -16)
	target.call.call()
	return true


func _unhandled_key_input(e: InputEvent) -> void:
	if not e.pressed or e.echo or world.hud.busy():
		return
	var p: CharacterBody3D = world.player
	if e.physical_keycode == KEY_E:
		press()
	elif e.physical_keycode == KEY_F and p.ride:
		board(null)


## Get into a vehicle, or out with null.
func board(v: Node) -> void:
	var p: CharacterBody3D = world.player
	if p.ride:
		var old: Node3D = p.ride
		old.leave()
		p.ride = null
		p.mode = "walk"
		p.capsule.disabled = false
		if "remote" in old and old.remote:
			p.place(old.stand)
			v = null
			return
		var side: Vector3 = old.global_position + old.global_basis.x * -(minf(old.rad * .55, 4.5) + 1.0 if "rad" in old else 2.6)
		p.place(world.ground(side, 3.0, 12.0) + Vector3.UP * .1 if world.water.under(side).is_empty() else side + Vector3.UP * .8)
	if v:
		p.ride = v
		p.mode = "ride"
		p.capsule.disabled = true
		p.yaw = v.global_rotation.y
		p.pitch = 0.0
		v.enter()
		event("boarded", {"asset": v.asset if "asset" in v else "", "node": v})
