extends Node3D
## The 120-tonne digger. A/D slew, W/S boom, Q/Z stick, Space scoops, C empties, arrow keys crawl.

const ROCK := 24.0
var world: Node3D
var asset := ""
var parts := {}
var rad := 7.0
var slew := 0.0
var boom := 0.0
var stick := 0.0
var curl := 0.0
var held := 0.0
var auto := false
var clock := 0.0
var goal := [0.0, 0.0, 0.0, 0.0]


func setup(w: Node3D, e: Dictionary) -> void:
	world = w
	asset = e.asset
	parts = e.rig.get_meta("parts")
	auto = e.role == "ai_dig"
	parts.load.visible = false
	w.sys.fleet.still(self, asset, true)


func enter() -> void:
	world.hud.warn("A/D slew   W/S boom   Q/Z stick   Space scoop   C empty   arrows crawl", 7)


func leave() -> void:
	pass


func gauge() -> String:
	return "Bucket %.0f t    Teeth %.1f m above ground    F gets out" % [held, clearance()]


func teeth() -> Vector3:
	return parts.bucket.global_transform * Vector3(0, -1.2, 0)


func clearance() -> float:
	var t := teeth()
	return t.y - world.ground(t, 6.0, 30.0).y


func scoop() -> bool:
	if held > 0 or clearance() > 1.6:
		return false
	held = ROCK
	parts.load.visible = true
	world.synth.play("rumble", -10)
	world.sys.uses.event("scooped", {"tonnes": held})
	return true


func empty() -> bool:
	if held <= 0:
		return false
	var t := teeth()
	for e in world.sys.fleet.all:
		if e.role == "drive" and e.node.ROOM.has(e.asset) and Vector2(e.node.global_position.x - t.x, e.node.global_position.z - t.z).length() < e.node.rad * .8:
			var n: float = e.node.fill(held, "ore")
			world.sys.uses.event("loaded", {"tonnes": n, "truck": e.node})
	held = 0.0
	parts.load.visible = false
	world.synth.play("boom", -12)
	return true


func pose() -> void:
	parts.house.rotation.y = slew
	parts.boom.rotation.x = boom
	parts.stick.rotation.x = stick
	parts.bucket.rotation.x = curl


func _physics_process(dt: float) -> void:
	var p: CharacterBody3D = world.player
	if auto:
		_work(dt)
		return
	if p.ride != self:
		return
	var s = p.stick()
	slew -= s.x * dt * .55
	boom = clampf(boom + s.y * dt * .32, -.62, .45)
	stick = clampf(stick + (float(p.key(KEY_Q)) - float(p.key(KEY_Z))) * dt * .45, -.7, .9)
	curl = move_toward(curl, .5 if held > 0 else -.25, dt)
	if p.key(KEY_SPACE):
		scoop()
	if p.key(KEY_C):
		empty()
	var go := float(p.key(KEY_UP)) - float(p.key(KEY_DOWN))
	rotation.y += (float(p.key(KEY_LEFT)) - float(p.key(KEY_RIGHT))) * dt * .3
	if go != 0:
		var to: Vector3 = global_position - global_basis.z * go * dt * 1.3
		to.y = lerpf(to.y, world.ground(to, 4, 12).y, dt * 3)
		global_position = to
	pose()
	if not world.photo:
		p.global_position = global_position + Vector3.UP * 2
		var b := Basis.from_euler(Vector3(clampf(p.pitch - .1, -1.1, .4), p.yaw, 0))
		world.cam.global_position = global_position + Vector3.UP * 5.5 + b.z * 13.0
		world.cam.basis = b


func _work(dt: float) -> void:
	if global_position.distance_squared_to(world.player.focus()) > 250000.0:
		return
	clock += dt
	var k := int(clock / 3.2) % 4
	goal = [[0.0, -.42, .2, -.2], [0.0, .22, .1, .5], [1.7, .25, -.1, .5], [1.7, .25, -.2, -.6]][k]
	var v := dt * .55
	slew = move_toward(slew, goal[0], v)
	boom = move_toward(boom, goal[1], v * .7)
	stick = move_toward(stick, goal[2], v)
	curl = move_toward(curl, goal[3], v * 1.4)
	parts.load.visible = k == 1 or k == 2
	pose()
