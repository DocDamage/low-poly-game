extends Node3D
## The Unhinged Candy Factory. Walk the floor, ride the belts, ride the line in a sweet tin,
## take the tour tram and eat things from the lab.
##
## Needs CandyFactory.glb, CandyFactory.layout.json and belt.gdshader next to it.

signal mode_changed(mode: int)
signal line_finished
signal ate(kind: String)
signal golden_found(count: int)

enum { WALK, LINE, TRAM }

@export var model: PackedScene = preload("res://CandyFactory.glb")
@export var layout: JSON = preload("res://CandyFactory.layout.json")
@export var walk_speed := 4.2
@export var run_speed := 7.2
@export var eye_height := 1.55
@export var effect_seconds := 22.0

const STAMP_CYCLE := 3.2

var mode := WALK
var parts := {}
var rest := {}
var data: Dictionary
var clock := 0.0
var override := {}                   # tests and cutscenes: {move, run, jump}
var message := ""
var message_left := 0.0
var place := ""

var body: CharacterBody3D
var capsule: CollisionShape3D
var body_was := Vector3.ZERO
var cam: Camera3D
var env: Environment
var yaw := 0.0
var pitch := 0.0
var chase := false
var roll := 0.0
var eye := 1.55
var size := 1.0                      # how big the visitor is right now
var flat_left := 0.0                 # seconds left as a pancake
var effect := ""
var effect_left := 0.0

var belts: Array[ShaderMaterial] = []
var goo_mat: ShaderMaterial
var goods: Array[float] = []
var ring: Dictionary
var line: Dictionary
var line_s := 0.0
var line_v := 0.0
var line_zone := -1
var parcels: Array[float] = []
var tram: Dictionary
var tram_s := 0.0
var tram_v := 0.0
var tram_wait := 4.0
var tram_next := 1
var tram_honk := 0.0
var look_basis := Basis.IDENTITY
var chase_up := 2.0
var jelly_kick: Array[float] = []
var found: Array[bool] = [false, false, false]
var shutter_open := false
var shutter_shape: CollisionShape3D
var shutter_y := 0.0
var button_down := 0.0
var sprinkles: Array[CPUParticles3D] = []
var puff: CPUParticles3D
var hud: Label
var prompt: Label
var big: Label
var tint: ColorRect


static func point(a: Array) -> Vector3:
	return Vector3(a[0], a[2] if a.size() > 2 else 0.0, -a[1])


func _ready() -> void:
	data = layout.data
	var scene: Node3D = model.instantiate()
	add_child(scene)
	for n: MeshInstance3D in scene.find_children("*", "MeshInstance3D", true, false):
		parts[String(n.name)] = n
		rest[String(n.name)] = n.transform
	var solid := StaticBody3D.new()
	var mesh_shape: ConcavePolygonShape3D = parts.COL_Factory.mesh.create_trimesh_shape()
	mesh_shape.backface_collision = true
	_shape(solid, mesh_shape, Vector3.ZERO)
	add_child(solid)
	parts.COL_Factory.queue_free()
	parts.erase("COL_Factory")
	parts.Glass.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parts.You_Sit.visible = false
	var goo_shader: Shader = load("res://goo.gdshader")
	goo_mat = ShaderMaterial.new()
	goo_mat.shader = goo_shader
	parts.Goo.material_override = goo_mat
	parts.Goo.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_light()
	line = _track(data.ride.pts, false)
	tram = _track(data.tram.pts, true)
	ring = _track([[-13.4, 27.6, .5], [10.4, 27.6, .5], [10.4, 21.9, .5], [-13.4, 21.9, .5]], true)
	_build_belts()
	_build_jelly()
	body = CharacterBody3D.new()
	capsule = _shape(body, CapsuleShape3D.new(), Vector3.ZERO)
	body.floor_max_angle = deg_to_rad(48)
	body.floor_snap_length = .35
	add_child(body)
	_resize(1.0)
	cam = Camera3D.new()
	cam.near = .04
	cam.far = 700
	add_child(cam)
	cam.make_current()
	for k in 8:
		parcels.append(line.length * k / 8.0)
	var curtain := StaticBody3D.new()
	var b := BoxShape3D.new()
	b.size = Vector3(.2, data.shutter.size[1], data.shutter.size[0])
	shutter_shape = _shape(curtain, b, point(data.shutter.at) + Vector3.UP * data.shutter.size[1] * .5)
	add_child(curtain)
	for spot: Array in [data.hopper, [-2.4, 33, 7.5], [-4.2, 33, 7.5]]:
		sprinkles.append(_sprinkler(point(spot)))
	for p in data.smoke:
		_smoke(point(p))
	puff = _particles(70, 1.0, 5.0, .16, true)
	_hud_setup()
	teleport(Vector3(0, .1, 20), 0.0)
	_process(0.0)


func _shape(owner_: CollisionObject3D, s: Shape3D, at: Vector3) -> CollisionShape3D:
	var c := CollisionShape3D.new()
	c.shape = s
	c.position = at
	owner_.add_child(c)
	return c


func teleport(at: Vector3, facing := 0.0) -> void:
	body.global_position = at
	body.velocity = Vector3.ZERO
	body_was = at
	yaw = facing
	pitch = 0.0


# ------------------------------------------------------------------ setting
func _light() -> void:
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-52, 28, 0)
	sun.light_energy = .95
	sun.light_color = Color("fff1dc")
	sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 90
	add_child(sun)
	var sky := ProceduralSkyMaterial.new()
	sky.sky_top_color = Color("6aa3cf")
	sky.sky_horizon_color = Color("f1d9e2")
	sky.ground_horizon_color = Color("f1d9e2")
	sky.ground_bottom_color = Color("9bbf7a")
	env = Environment.new()
	env.background_mode = Environment.BG_SKY
	env.sky = Sky.new()
	env.sky.sky_material = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color("e9e2ec")
	env.ambient_light_energy = .62
	env.adjustment_enabled = true
	var we := WorldEnvironment.new()
	we.environment = env
	add_child(we)
	for q in data.lights:
		var lamp := OmniLight3D.new()
		lamp.position = point(q.at)
		lamp.light_color = Color(q.color)
		lamp.light_energy = q.energy * .55
		lamp.omni_range = q.range
		lamp.omni_attenuation = .8
		add_child(lamp)
	var land := MeshInstance3D.new()
	land.mesh = PlaneMesh.new()
	land.mesh.size = Vector2(1400, 1400)
	land.position = Vector3(0, -.06, -16)
	land.material_override = _paint("9bbf7a")
	add_child(land)


func _paint(hex: String) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = Color(hex)
	m.roughness = .9
	return m


func _particles(amount: int, life: float, speed: float, size_: float, once: bool) -> CPUParticles3D:
	var c := CPUParticles3D.new()
	c.amount = amount
	c.lifetime = life
	c.one_shot = once
	c.emitting = not once
	c.explosiveness = .95 if once else 0.0
	c.direction = Vector3.UP
	c.spread = 60.0 if once else 10.0
	c.initial_velocity_min = speed * .6
	c.initial_velocity_max = speed
	var box := BoxMesh.new()
	box.size = Vector3(size_, size_ * .5, size_ * .5)
	var m := _paint("ffffff")
	m.vertex_color_use_as_albedo = true
	box.material = m
	c.mesh = box
	var g := Gradient.new()
	g.interpolation_mode = Gradient.GRADIENT_INTERPOLATE_CONSTANT
	g.offsets = PackedFloat32Array([0.0, .2, .4, .6, .8])
	g.colors = PackedColorArray([Color("d9483f"), Color("f2b93b"), Color("8fd0bb"), Color("a58cd0"), Color("6cc0dd")])
	c.color_initial_ramp = g
	c.angular_velocity_min = -300
	c.angular_velocity_max = 300
	add_child(c)
	return c


func _sprinkler(at: Vector3) -> CPUParticles3D:
	var c := _particles(46, 1.1, .8, .16, false)
	c.position = at
	c.direction = Vector3.DOWN
	c.spread = 24
	return c


func _smoke(at: Vector3) -> void:
	var c := _particles(16, 6.0, 1.8, 1.0, false)
	c.position = at
	c.gravity = Vector3(.5, .3, 0)
	var ball := SphereMesh.new()
	ball.radius = .9
	ball.height = 1.7
	ball.radial_segments = 8
	ball.rings = 4
	ball.material = _paint("f4c3d2")
	c.mesh = ball
	c.scale_amount_min = .6
	c.scale_amount_max = 1.5


func _build_belts() -> void:
	var code: Shader = load("res://belt.gdshader")
	for b in data.belts:
		var m := ShaderMaterial.new()
		m.shader = code
		m.set_shader_parameter("flow", Vector2(b.flow[0], -b.flow[1]))
		parts[b.node].material_override = m
		belts.append(m)
		var s := StaticBody3D.new()
		var box := BoxShape3D.new()
		box.size = Vector3(b.max[0] - b.min[0], b.top, b.max[1] - b.min[1])
		_shape(s, box, point([(b.min[0] + b.max[0]) * .5, (b.min[1] + b.max[1]) * .5, b.top * .5]))
		s.constant_linear_velocity = Vector3(b.flow[0], 0, -b.flow[1])
		add_child(s)
	for k in 9:
		goods.append(ring.length * k / 9.0)


func _build_jelly() -> void:
	var s := StaticBody3D.new()
	add_child(s)
	for j in data.jelly:
		var box := BoxShape3D.new()
		box.size = Vector3(j.half * 1.8, .78, j.half * 1.8)
		_shape(s, box, point([j.at[0], j.at[1], .39]))
		jelly_kick.append(0.0)


func say(text: String, seconds := 3.0) -> void:
	message = text
	message_left = seconds


# ------------------------------------------------------------------ tracks
func _track(pts: Array, closed: bool) -> Dictionary:
	var p := PackedVector3Array()
	var s := PackedFloat32Array()
	for q in pts:
		p.append(point(q))
	if closed:
		p.append(p[0])
	for i in p.size():
		s.append(0.0 if i == 0 else s[i - 1] + p[i].distance_to(p[i - 1]))
	return {p = p, s = s, length = s[-1], closed = closed}


func _spot(t: Dictionary, at: float) -> Dictionary:
	var d: float = fposmod(at, t.length) if t.closed else clampf(at, 0.0, t.length - .001)
	var i: int = clampi(t.s.bsearch(d) - 1, 0, t.p.size() - 2)
	var f: float = (d - t.s[i]) / maxf(.001, t.s[i + 1] - t.s[i])
	var way: Vector3 = (t.p[i + 1] - t.p[i]).normalized()
	return {p = t.p[i].lerp(t.p[i + 1], f), way = way}


func _on(t: Dictionary, at: float, half := .5) -> Transform3D:
	## Pose on a track, smoothed over a short wheelbase.
	var a: Vector3 = _spot(t, at - half).p
	var b: Vector3 = _spot(t, at + half).p
	var p: Vector3 = _spot(t, at).p
	var way := (b - a).normalized() if a.distance_to(b) > .01 else _spot(t, at).way as Vector3
	return Transform3D(Basis.looking_at(way, Vector3.UP), p)


# ------------------------------------------------------------------ input
func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.pressed:
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	elif event is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		yaw -= event.relative.x * .0028
		pitch = clampf(pitch - event.relative.y * .0028, -1.4, 1.4)
	elif event is InputEventKey and event.pressed and not event.echo:
		match event.physical_keycode:
			KEY_ESCAPE: Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
			KEY_E, KEY_F: interact()
			KEY_Q: leave()
			KEY_V:
				chase = not chase
				if mode != WALK:
					yaw = 0.0
					pitch = 0.0


func _axes() -> Dictionary:
	if not override.is_empty():
		return {move = override.get("move", Vector2.ZERO), run = override.get("run", false), jump = override.get("jump", false)}
	var key := func(k: Key) -> float: return 1.0 if Input.is_physical_key_pressed(k) else 0.0
	var move := Vector2(key.call(KEY_D) - key.call(KEY_A) + key.call(KEY_RIGHT) - key.call(KEY_LEFT), key.call(KEY_W) - key.call(KEY_S) + key.call(KEY_UP) - key.call(KEY_DOWN))
	return {move = move.limit_length(1.0), run = key.call(KEY_SHIFT) > 0, jump = key.call(KEY_SPACE) > 0}


## What E would do right now: {do, text, arg}, or empty.
func offer() -> Dictionary:
	var me := body.global_position
	if mode == TRAM:
		return {do = "off", text = "E  hop off"}
	if mode == LINE:
		return {}
	for i in data.sweets.size():
		var q: Dictionary = data.sweets[i]
		var p := point(q.at)
		if Vector2(me.x - p.x, me.z - p.z).length() < .9 + .5 * maxf(size, 1.0):
			return {do = "eat", arg = i, text = "E  eat the %s" % q.name.capitalize()}
	if me.distance_to(point(data.ride.start)) < 2.2:
		return {do = "line", text = "E  climb into a sweet tin"}
	if _in_mouse_room(me) and effect != "shrink":
		return {do = "spare", text = "E  eat the spare Shrinkle"}
	if me.distance_to(parts.Duck.global_position) < 2.4:
		return {do = "duck", text = "E  ask the duck"}
	if me.y < 1.0:
		for k in [2, 3, 4]:
			var car: Vector3 = parts["Tram_%d" % k].global_position
			if Vector2(me.x - car.x, me.z - car.z).length() < 2.3:
				return {do = "tram", text = "E  hop on the tour"}
	return {}


func interact() -> void:
	var what := offer()
	match what.get("do", ""):
		"eat": eat(data.sweets[what.arg].kind, data.sweets[what.arg].words)
		"spare": eat("shrink", "Always carry a spare.")
		"line": start_line()
		"tram": _set_mode(TRAM)
		"off": leave()
		"duck": say(["Quack.", "The duck is in charge of sugar.", "The duck says: grow big, push big.", "The duck says: float, then bounce.", "The duck says: small doors, small people."].pick_random(), 3.5)


func _set_mode(m: int) -> void:
	mode = m
	body.process_mode = Node.PROCESS_MODE_INHERIT if m == WALK else Node.PROCESS_MODE_DISABLED
	parts.You_Sit.visible = false
	if m != WALK:
		yaw = 0.0
		clear_effect()
		flat_left = 0.0
		_resize(1.0)
	pitch = 0.0
	mode_changed.emit(m)


## Get off a ride, or spit out the sweet.
func leave() -> void:
	match mode:
		TRAM:
			var car: Node3D = parts.Tram_2
			var at := car.global_position
			for side: float in [1.7, -1.7, 2.1, -2.1]:
				var p := at + car.global_basis.x * side + Vector3.UP * .1
				if _fits(p, 1.0):
					at = p
					break
			var face := car.global_rotation.y + yaw
			_set_mode(WALK)
			teleport(at, face)
		LINE: _end_line(false)
		WALK:
			if effect:
				clear_effect()
				say("Ptoo.", 1.2)


# ------------------------------------------------------------------ sweets
func eat(kind: String, words := "") -> void:
	clear_effect()
	effect = kind
	effect_left = effect_seconds
	say(words, 4.0)
	_burst(body.global_position + Vector3.UP * eye)
	ate.emit(kind)


func clear_effect() -> void:
	effect = ""
	effect_left = 0.0


func _target_size() -> float:
	return {"shrink": .3, "grow": 1.9}.get(effect, 1.0)


func _resize(k: float) -> void:
	size = k
	var squash := .34 if flat_left > 0.0 else 1.0
	var tall := 1.75 * k * squash
	capsule.shape.radius = minf(.3 * k, tall * .49)
	capsule.shape.height = tall
	capsule.position.y = tall * .5


func _fits(at: Vector3, k: float) -> bool:
	## Room for a visitor of size k standing at a spot?
	var q := PhysicsShapeQueryParameters3D.new()
	var s := CapsuleShape3D.new()
	s.radius = .28 * k
	s.height = 1.68 * k
	q.shape = s
	q.transform = Transform3D(Basis.IDENTITY, at + Vector3.UP * (.875 * k + .05))
	q.exclude = [body.get_rid()]
	return get_world_3d().direct_space_state.intersect_shape(q, 1).is_empty()


func _in_mouse_room(p: Vector3) -> bool:
	return p.x < -25.1 and p.z < -38.0 and p.z > -42.0 and p.y < 2.5


func _burst(at: Vector3) -> void:
	puff.global_position = at
	puff.restart()


# ------------------------------------------------------------------ walking
func _physics_process(dt: float) -> void:
	if mode != WALK:
		return
	body_was = body.global_position
	var axes := _axes()
	var me := body.global_position
	flat_left = maxf(0.0, flat_left - dt)
	var want_size := _target_size()
	if not is_equal_approx(size, want_size) or flat_left > 0.0 or capsule.shape.height < 1.74 * size:
		var next := move_toward(size, want_size, dt * 2.2)
		if next <= size or _fits(me, next):
			_resize(next)
	if effect == "back":
		axes.move = -axes.move
	var pace: float = (run_speed if axes.run else walk_speed) * (.45 + .55 * size)
	if effect == "zoom":
		pace *= 2.3
	var want := Basis(Vector3.UP, yaw) * Vector3(axes.move.x, 0, -axes.move.y) * pace
	var v := Vector3(body.velocity.x, 0, body.velocity.z).lerp(want, 1.0 - exp(-dt * (12.0 if body.is_on_floor() else 3.0)))
	var pull := 2.6 if effect == "float" else 12.0
	var up := body.velocity.y
	if body.is_on_floor():
		up = 0.0
		if axes.jump:
			up = 4.6 if size <= 1.0 else 6.0
		elif effect == "boing":
			up = 5.6
		for i in data.jelly.size():
			var j: Dictionary = data.jelly[i]
			if me.y < 1.0 and me.y > .6 and absf(me.x - j.at[0]) < j.half and absf(me.z + j.at[1]) < j.half:
				up = 6.6 if effect == "float" else (11.0 if effect == "boing" else 9.0)
				jelly_kick[i] = 1.0
	else:
		up = maxf(up - pull * dt, -4.0 if effect == "float" else -30.0)
	body.velocity = Vector3(v.x, up, v.z)
	body.move_and_slide()
	if body.global_position.y < -10.0:
		teleport(Vector3(0, .1, 20), 0.0)
	_stamps_hit(me)
	_golden(me)
	var b := point(data.button)
	if Vector2(me.x - b.x, me.z - b.z).length() < 1.2 and me.y < .5 and flat_left <= 0.0:
		button_down = move_toward(button_down, 1.0 if size > 1.6 else .25, dt * 4.0)
		if size > 1.6 and not shutter_open:
			shutter_open = true
			say("CLUNK.  Something opened.", 3.0)
		elif size <= 1.6 and not shutter_open and message == "":
			say("It barely notices you.  You are not heavy enough.", 2.0)
	else:
		button_down = move_toward(button_down, 0.0, dt * 2.0)
	place = ""
	for r in data.rooms:
		if me.x >= r.min[0] and me.x <= r.max[0] and -me.z >= r.min[1] and -me.z <= r.max[1]:
			place = r.name
			break


func stamp_height(k: int) -> float:
	var q: Dictionary = data.stamps[k]
	var t := fposmod(clock + q.phase, STAMP_CYCLE)
	if t < 1.8:
		return q.high
	if t < 2.0:
		return lerpf(q.high, q.low, (t - 1.8) / .2)
	return lerpf(q.low, q.high, smoothstep(2.3, 3.1, t))


func _stamps_hit(me: Vector3) -> void:
	for k in data.stamps.size():
		var q: Dictionary = data.stamps[k]
		if absf(me.x - q.at[0]) < .9 and absf(me.z + q.at[1]) < 1.0 and me.y > .3 and me.y < 1.2:
			if stamp_height(k) < me.y + 1.2 * size and flat_left < 2.0:
				if flat_left <= 0.0:
					say("SPLAT.  You are now a biscuit.", 2.5)
					_burst(me + Vector3.UP * .3)
				flat_left = 2.6
				_resize(size)


func _golden(me: Vector3) -> void:
	for i in 3:
		if found[i]:
			continue
		var p := point(data.golden[i].at)
		var mid := me + Vector3.UP * .9 * size
		if p.distance_to(mid) < .85 + .6 * size:
			found[i] = true
			parts[data.golden[i].node].visible = false
			_burst(p)
			var n := found.count(true)
			say("Golden sweet %d of 3" % n if n < 3 else "All three golden sweets!  You are Chief Taster.", 4.0 if n < 3 else 7.0)
			golden_found.emit(n)


# ------------------------------------------------------------------ the ride on the line
func _zone(s: float) -> int:
	var z := 0
	for i in data.zones.size():
		if s >= data.zones[i].s:
			z = i
	return z


func start_line() -> void:
	line_s = .7
	line_v = 0.0
	line_zone = -1
	for i in parcels.size():                                   # leave a gap for the visitor
		if parcels[i] < 4.0:
			parcels[i] = 4.0 + parcels[i] * .1
	_set_mode(LINE)
	look_basis = _on(line, .7).basis


func _ride_line(dt: float) -> void:
	var z := _zone(line_s)
	if z != line_zone:
		line_zone = z
		if data.zones[z].words:
			say(data.zones[z].words, 3.2)
		if data.zones[z].name == "stamp":
			_burst(_spot(line, line_s).p + Vector3.UP)
	line_v = move_toward(line_v, data.zones[z].speed, dt * (9.0 if data.zones[z].name == "chute" else 4.0))
	line_s += line_v * dt
	if line_s >= line.length - .1:
		_end_line(true)


func _end_line(finished: bool) -> void:
	var at := point(data.ride.end) if finished else point(data.ride.start)
	_burst(_spot(line, line_s).p + Vector3.UP * .4)
	_set_mode(WALK)
	teleport(at + Vector3.UP * .1, 0.0 if finished else PI)
	parts.Tin.transform = rest.Tin
	if finished:
		say("You have been rejected.  Well done.", 4.0)
		line_finished.emit()


func _parcels(dt: float) -> void:
	for i in parcels.size():
		var s: float = parcels[i] + data.zones[_zone(parcels[i])].speed * dt
		if s > line.length:
			var clear := mode != LINE or line_s > 5.0
			for q in parcels:
				if q < 3.0:
					clear = false
			s = .4 if clear else line.length + .01
		parcels[i] = s
		var n: Node3D = parts["Parcel_%d" % (i + 1)]
		n.visible = s > .9 and s < line.length - .3
		n.global_transform = _on(line, s)


# ------------------------------------------------------------------ the tour tram
func _drive_tram(dt: float) -> void:
	tram_wait = maxf(0.0, tram_wait - dt)
	tram_honk = maxf(0.0, tram_honk - dt)
	var top := 2.7 if tram_wait <= 0.0 else 0.0
	if mode == WALK:                                           # stop for anyone on the rails
		var nose := _on(tram, tram_s)
		var p := nose.affine_inverse() * body.global_position
		if absf(p.x) < 1.25 and p.z < 0.0 and p.z > -4.2 and p.y < 2.0:
			top = 0.0
			if tram_honk <= 0.0:
				tram_honk = 4.0
				say("HONK.  \"Off the rails, please.\"", 1.8)
	tram_v = move_toward(tram_v, top, dt * (6.0 if top == 0.0 else 1.5))
	var was := tram_s
	tram_s += tram_v * dt
	var t: Dictionary = data.tour[tram_next]
	if (was <= t.s and tram_s > t.s) or (tram_next == 0 and tram_s >= tram.length):
		if tram_next == 0:
			tram_s -= tram.length
		tram_wait = t.wait
		if mode == TRAM or (mode == WALK and body.global_position.distance_to(parts.Tram_1.global_position) < 13.0):
			say("\"%s\"" % t.words, 6.0)
		tram_next = (tram_next + 1) % data.tour.size()
	for k in range(1, 5):
		var pose := _on(tram, tram_s - data.tram.gap * (k - 1), .7)
		pose.origin.y = .03 + .012 * sin(clock * 14.0 + k) * tram_v / 2.7
		parts["Tram_%d" % k].global_transform = pose


# ------------------------------------------------------------------ picture
func _process(real: float) -> void:
	var dt := minf(real, .05)
	clock += dt
	message_left -= dt
	if message_left <= 0.0:
		message = ""
	if effect:
		effect_left -= dt
		if effect_left <= 0.0:
			clear_effect()
			say("It wore off.", 1.5)
	if mode == LINE:
		_ride_line(dt)
	_parcels(dt)
	_drive_tram(dt)
	_machines(dt)
	_camera(dt)
	_hud(dt)


func _machines(dt: float) -> void:
	for m in belts:
		m.set_shader_parameter("clock", clock)
	if goo_mat:
		goo_mat.set_shader_parameter("clock", clock)
	for k in data.stamps.size():
		parts[data.stamps[k].node].position.y = stamp_height(k)
	for k in 2:
		parts["LineStamp_%d" % (k + 1)].position.y = rest["LineStamp_%d" % (k + 1)].origin.y - .0 + .55 * maxf(0.0, sin(clock * 2.6 + k * 2.2))
	for k in goods.size():
		goods[k] = fposmod(goods[k] + 2.2 * dt, ring.length)
		var spot := _spot(ring, goods[k])
		var pressed: bool = goods[k] > 5.0 and goods[k] < 23.8 + 5.7 + 5.4    # flat from the first stamp to the sprinkle hopper
		var n: Node3D = parts["Goods_%d" % (k + 1)]
		n.position = spot.p
		n.scale.y = move_toward(n.scale.y, .3 if pressed else 1.0, dt * 6.0)
		n.scale.x = 1.0 + (1.0 - n.scale.y) * .4
		n.scale.z = n.scale.x
	parts.Stirrer.rotation.y += dt * 1.1
	parts.Goo.rotation.y += dt * .55
	parts.Globe.rotation.y += dt * .22
	parts.Wheel.rotation.z += dt * .5
	parts.Wrapper.rotation.x += dt * (7.0 if mode == LINE and data.zones[line_zone].name == "wrap" else 1.6)
	for g in data.gears:
		parts[g.node].rotation.z += dt * g.rate
	parts.Puller_1.rotation.z += dt * 2.0
	parts.Puller_2.rotation.z -= dt * 2.0
	for k in 2:
		var turn := sin(clock * .7 + k * 2.4) * 1.3 + (0.0 if k == 0 else PI)
		var lift := -.35 + .4 * sin(clock * 1.3 + k)
		var arm: Node3D = parts["Arm_%d" % (k + 1)]
		arm.rotation.y = turn
		parts["Forearm_%d" % (k + 1)].transform = Transform3D(Basis(Vector3.UP, turn) * Basis(Vector3.RIGHT, lift), arm.position + Basis(Vector3.UP, turn) * Vector3(0, 2.0, -.1))
	for e in data.eyes:
		var at := point(e.at)
		var to := (cam.global_position - at).normalized()
		parts[e.node].position = parts[e.node].position.lerp(at + to * e.r, 1.0 - exp(-dt * 6.0))
	for k in data.sweets.size():
		var n: Node3D = parts[data.sweets[k].node]
		n.rotation.y += dt * .9
		n.position.y = rest[String(n.name)].origin.y + .05 * sin(clock * 1.8 + k)
	for k in 3:
		var n: Node3D = parts[data.golden[k].node]
		n.rotation.y += dt * 1.6
		n.position.y = rest[String(n.name)].origin.y + .06 * sin(clock * 2.2 + k)
	for k in jelly_kick.size():
		jelly_kick[k] = move_toward(jelly_kick[k], 0.0, dt * .7)
		var w := sin(clock * 16.0) * .34 * jelly_kick[k] + .03 * sin(clock * 2.0 + k)
		parts[data.jelly[k].node].scale = Vector3(1.0 - w * .5, 1.0 + w, 1.0 - w * .5)
	shutter_y = move_toward(shutter_y, 3.45 if shutter_open else 0.0, dt * 2.8)
	parts.Shutter.position.y = shutter_y
	parts.Shutter.scale.y = maxf(0.05, 1.0 - shutter_y / 3.65)
	shutter_shape.disabled = shutter_y > 2.6
	parts.Button.position.y = rest.Button.origin.y - button_down * .13


func _camera(dt: float) -> void:
	roll = lerp_angle(roll, PI if effect == "flip" else 0.0, 1.0 - exp(-dt * 4.0))
	var look := Basis.from_euler(Vector3(pitch, yaw, 0))
	match mode:
		WALK:
			var tall := eye_height * size * (.24 if flat_left > 0.0 else 1.0)
			eye = lerpf(eye, tall, 1.0 - exp(-dt * 14.0)) if dt > 0.0 else tall
			var fov := 74.0
			if effect == "zoom":
				fov = 96.0
			elif effect == "shrink":
				fov = 82.0
			cam.fov = lerpf(cam.fov, fov, 1.0 - exp(-dt * 5.0))
			var at := body_was.lerp(body.global_position, Engine.get_physics_interpolation_fraction())
			cam.global_transform = Transform3D(look * Basis(Vector3.BACK, roll), at + Vector3.UP * eye)
		LINE:
			var pose := _on(line, line_s)
			look_basis = look_basis.slerp(pose.basis, 1.0 - exp(-dt * 6.0)).orthonormalized()
			parts.Tin.global_transform = pose
			parts.You_Sit.global_transform = pose
			parts.You_Sit.visible = chase
			cam.fov = lerpf(cam.fov, 76.0 + line_v * 1.6, 1.0 - exp(-dt * 3.0))
			var from := pose.origin + pose.basis.y * 1.15
			if chase:
				var low: bool = data.zones[_zone(line_s)].name in ["scan", "reject"]      # duck under the scanner
				chase_up = move_toward(chase_up, 1.5 if low else 2.0, dt * 1.5)
				from = pose.origin + look_basis.y * chase_up + look_basis.z * 3.0
			cam.global_transform = Transform3D(look_basis * look, from)
		TRAM:
			var car: Transform3D = parts.Tram_2.global_transform
			cam.fov = 76
			parts.You_Sit.global_transform = car * Transform3D(Basis.IDENTITY, Vector3(.1, .72, -.3))
			parts.You_Sit.visible = chase
			var base := Basis(Vector3.UP, car.basis.get_euler().y)
			cam.global_transform = Transform3D(base * look, car.origin + base * (Vector3(0, 1.95, -.35) if not chase else Vector3(0, 3.6, 3.0)))


func _hud_setup() -> void:
	var layer := CanvasLayer.new()
	add_child(layer)
	tint = ColorRect.new()
	tint.color = Color(1, 1, 1, 0)
	tint.set_anchors_preset(Control.PRESET_FULL_RECT)
	tint.mouse_filter = Control.MOUSE_FILTER_IGNORE
	layer.add_child(tint)
	hud = Label.new()
	hud.position = Vector2(28, 22)
	hud.add_theme_font_size_override("font_size", 20)
	prompt = Label.new()
	prompt.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
	prompt.grow_horizontal = Control.GROW_DIRECTION_BOTH
	prompt.position.y -= 70
	prompt.add_theme_font_size_override("font_size", 26)
	big = Label.new()
	big.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
	big.grow_horizontal = Control.GROW_DIRECTION_BOTH
	big.position.y += 110
	big.add_theme_font_size_override("font_size", 32)
	for l: Label in [hud, prompt, big]:
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT if l == hud else HORIZONTAL_ALIGNMENT_CENTER
		l.add_theme_color_override("font_outline_color", Color(.08, .1, .14))
		l.add_theme_constant_override("outline_size", 8)
		layer.add_child(l)


func _hud(dt: float) -> void:
	big.text = message
	prompt.text = offer().get("text", "")
	var want := Color(1, 1, 1, 0)
	var strong := 1.0
	if effect == "rainbow":
		want = Color.from_hsv(fposmod(clock * .25, 1.0), .7, 1.0, .2)
		strong = 1.7
	elif mode == LINE and line_zone >= 0:
		match data.zones[line_zone].name:
			"oven": want = Color(1, .45, .1, .28)
			"wrap": want = Color(.93, .6, .7, .16 + .12 * sin(clock * 14.0))
			"scan": want = Color(1, .1, .1, .22 if fmod(clock, .5) < .25 else 0.0)
			"vat": want = Color(1, .6, .72, .12)
	tint.color = tint.color.lerp(want, 1.0 - exp(-dt * 8.0))
	env.adjustment_saturation = lerpf(env.adjustment_saturation, strong, 1.0 - exp(-dt * 4.0))
	match mode:
		WALK:
			hud.text = "%s     Golden sweets %d of 3\nWASD walk   Shift run   Space jump   Mouse look" % [place if place else "Unhinged Candy Factory", found.count(true)]
			if effect:
				hud.text += "\n%s  %d s     Q spit it out" % [_sweet_name(effect), ceili(effect_left)]
		LINE:
			hud.text = "On the line   %d%%\nV view   Q climb out" % roundi(line_s / line.length * 100.0)
		TRAM:
			hud.text = "Factory tour\nMouse look   V view   E hop off"


func _sweet_name(kind: String) -> String:
	for q in data.sweets:
		if q.kind == kind:
			return q.name.capitalize()
	return kind
