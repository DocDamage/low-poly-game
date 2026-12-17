extends Node
## Brings one tank to life: the creature drifts, its limbs sway, bubbles rise, and it wakes,
## opens its eyes and turns to look when somebody comes close. Call tap() to startle it.

signal woke
signal slept

var tank: Node3D
var beast: Node3D
var watcher: Node3D                    # usually the camera or the player
var info: Dictionary
var wake_distance := 4.2
var awake := false
var light_sleeper := false             # the hatchling never sleeps

var limbs: Array[Dictionary] = []
var lids: Array[Node3D] = []
var home: Transform3D
var lamp: OmniLight3D
var clock := 0.0
var fright := 0.0
var blink := 3.0
var alert := 0.0


static func attach(to: Node3D, data: Dictionary, who: Node3D) -> Node:
	var t = load("res://alien_tank.gd").new()
	t.tank = to
	t.info = data
	t.watcher = who
	to.add_child(t)
	return t


func _ready() -> void:
	var tag := String(tank.name).trim_prefix("Tank_")
	beast = tank.get_node("Alien_" + tag)
	home = beast.transform
	clock = hash(tag) % 100
	for n in beast.find_children("*", "Node3D", true, false):
		if "_Lid_" in n.name:
			lids.append(n)
		elif "_Limb_" in n.name:
			limbs.append({node = n, rest = n.transform, phase = limbs.size() * 1.3})
	var liquid := tank.get_node("Tank_%s_Liquid" % tag) as MeshInstance3D
	var glass := tank.get_node("Tank_%s_Glass" % tag) as MeshInstance3D
	_order(liquid, 1)
	_order(glass, 2)
	tank.get_node("Tank_%s_Bubbles" % tag).hide()
	_bubbles()
	lamp = OmniLight3D.new()
	lamp.position = Vector3(0, info.top - .1, minf(-.5, .25 - info.radius * .9))
	lamp.light_color = Color(info.liquid).lerp(Color.WHITE, .45)
	lamp.omni_range = 4.5
	lamp.light_energy = 1.6
	tank.add_child(lamp)


func _order(m: MeshInstance3D, n: int) -> void:
	## Draw the fluid before the pane, so the two see-through layers never swap.
	for i in m.mesh.get_surface_count():
		var mat: Material = m.get_active_material(i).duplicate()
		mat.render_priority = n
		m.set_surface_override_material(i, mat)


func _bubbles() -> void:
	var p := CPUParticles3D.new()
	var ball := SphereMesh.new()
	ball.radius = .022
	ball.height = .044
	ball.radial_segments = 6
	ball.rings = 3
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color(.93, .98, 1)
	mat.emission_enabled = true
	mat.emission = Color(.5, .6, .65)
	ball.material = mat
	p.mesh = ball
	var rise: float = info.top - info.bottom - .1
	p.amount = 18
	p.lifetime = rise / .32
	p.preprocess = p.lifetime
	p.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	p.emission_box_extents = Vector3(info.radius * .55, .02, info.radius * .55)
	p.direction = Vector3.UP
	p.spread = 2
	p.gravity = Vector3.ZERO
	p.initial_velocity_min = .26
	p.initial_velocity_max = .32
	p.scale_amount_min = .4
	p.scale_amount_max = 1.2
	p.position = Vector3(0, info.bottom + .06, 0)
	tank.add_child(p)


func tap() -> void:
	fright = 1.0
	_wake(true)


func _wake(on: bool) -> void:
	if awake == on:
		return
	awake = on
	(woke if on else slept).emit()


func _process(dt: float) -> void:
	clock += dt
	fright = move_toward(fright, 0.0, dt * .7)
	var eye := tank.to_local(watcher.global_position) if watcher else Vector3(0, 0, -50)
	var away := Vector2(eye.x, eye.z).length()
	_wake(light_sleeper or fright > 0.0 or away < wake_distance + (.8 if awake else 0.0))
	alert = move_toward(alert, 1.0 if awake else 0.0, dt * .8)
	# blink now and then; stay shut when asleep
	blink -= dt
	if blink < 0.0:
		blink = randf_range(2.0, 6.0)
	for l in lids:
		l.visible = not awake or alert < .35 or blink < .13
	# drift, and turn towards whoever is near
	var turn := 0.0
	if away < 7.0:
		turn = clampf(wrapf(atan2(-eye.x, -eye.z), -PI, PI), -1.1, 1.1) * alert
	var t := home
	t.origin += Vector3(sin(clock * .41) * .03, sin(clock * .8) * .05 - fright * .08, sin(clock * .33) * .03)
	t.origin += Vector3(sin(clock * 47.0), 0, 0) * fright * .012
	var want := Basis(Vector3.UP, turn) * Basis.from_euler(Vector3(sin(clock * .5) * .04 + (1.0 - alert) * .06, sin(clock * .27) * .09, sin(clock * .37) * .04))
	beast.position = t.origin
	beast.basis = beast.basis.slerp(want, 1.0 - exp(-dt * (2.0 + fright * 6.0)))
	var pace := 1.1 + alert * .5 + fright * 6.0
	for q in limbs:
		var a: float = sin(clock * pace + q.phase)
		var b: float = cos(clock * pace * .7 + q.phase * 1.7)
		var r: Transform3D = q.rest
		q.node.basis = r.basis * Basis.from_euler(Vector3(a, b * .5, b) * (.07 + alert * .05 + fright * .12))
	lamp.light_energy = 1.4 + .15 * sin(clock * 1.3) + alert * .6 - (fright * .9 if int(clock * 18.0) % 2 == 0 else 0.0)
