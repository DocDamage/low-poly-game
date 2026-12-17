extends Node3D
## One train on a closed loop. W and S work the regulator, Space is the brake.

var world: Node3D
var asset := ""
var line: RefCounted
var cars := []                                              # [node, offset, half bogie spacing]
var s := 0.0
var v := 0.0
var top := 16.0
var rad := 6.0
var pull := .55
var drift := 0.0
var cruise := 0.0                                           # speed held when nobody drives
var laps := 0.0
var cargo := {}
var label := ""
var spin := 0.0


func make(w: Node3D, route: Array, list: Array, at: float, gap: float, slack: float) -> void:
	world = w
	line = load("res://path.gd").new(route)
	asset = list[0]
	s = at
	var off := 0.0
	var prev := 0.0
	for a in list:
		var i: Dictionary = w.lib.info[a]
		var half: float = i.hi[1]
		off -= prev + half + (gap if prev > 0 else 0.0)
		prev = half
		var n: Node3D = w.lib.rig(a)
		add_child(n)
		w.sys.fleet.still(n, a, true)
		if n.get_meta("parts").has("load"):
			n.get_meta("parts").load.visible = false
		cars.append([n, off, half * slack])
	rad = w.lib.info[asset].rad
	place()


func post() -> Vector3:
	return cars[0][0].global_position + cars[0][0].global_basis.x * -2.2


func place() -> void:
	for c in cars:
		c[0].transform = line.pose(s + c[1], c[2])
		for p in c[0].get_meta("parts"):
			if p.length() == 2 and p[0] == "w":
				c[0].get_meta("parts")[p].rotation.x = -spin
	position = Vector3.ZERO


func enter() -> void:
	world.synth.play("horn", -12)


func leave() -> void:
	pass


func gauge() -> String:
	var t := 0.0
	for g in cargo:
		t += cargo[g]
	return "%.0f km/h    Cargo %.0f t    W and S drive, Space brakes, F gets out" % [absf(v) * 3.6, t]


func show_load(on: bool) -> void:
	for c in cars:
		if c[0].get_meta("parts").has("load"):
			c[0].get_meta("parts").load.visible = on


func _physics_process(dt: float) -> void:
	var p: CharacterBody3D = world.player
	var me = p.ride == self
	var a := 0.0
	if me:
		a = p.stick().y * pull
		if p.key(KEY_SPACE):
			a = -signf(v) * 2.0 if absf(v) > .1 else -v / dt
	elif cruise > 0:
		a = clampf(cruise - v, -pull, pull)
	else:
		a = clampf(-v, -1.2, 1.2)
	v = clampf(v + a * dt - v * .01 * dt, -5.0, top)
	if absf(v) < .002:
		if me:
			_view(p)
		return
	s += v * dt
	spin += v * dt / .46
	laps += v * dt / line.length
	place()
	if laps >= 1.0:
		laps -= 1.0
		world.sys.uses.event("lap", {"train": self, "label": label})
	if me:
		_view(p)


func _view(p: CharacterBody3D) -> void:
	p.global_position = cars[0][0].global_position + Vector3.UP * 2.0
	if world.photo:
		return
	var h: float = world.lib.info[asset].hi[2]
	var b := Basis.from_euler(Vector3(p.pitch, p.yaw, 0))
	var tight: bool = world.underground(p.global_position)
	world.cam.global_position = cars[0][0].global_position + Vector3.UP * (h + (.35 if tight else 2.5)) + b.z * (.6 if tight else 12.0)
	world.cam.basis = b
	p.yaw = lerp_angle(p.yaw, cars[0][0].global_rotation.y, .03 * clampf(absf(v), 0, 1))
