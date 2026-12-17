extends Node3D
## The Mega Waterpark. Walk, swim, take the lift, ride four slides, surf and race jet boats.
##
## Needs MegaWaterpark.glb, MegaWaterpark.layout.json and water.gdshader next to it.
## Riding follows the track points in the layout, so nobody can fall out of a slide.

signal mode_changed(mode: int)
signal ride_finished(title: String, seconds: float)
signal surf_finished(score: int)
signal race_finished(place: int, seconds: float)

enum { WALK, SLIDE, SURF, RACE }

@export var model: PackedScene = preload("res://MegaWaterpark.glb")
@export var layout: JSON = preload("res://MegaWaterpark.layout.json")
@export var walk_speed := 4.4
@export var run_speed := 8.0
@export var eye_height := 1.55

const WAVE_ON := 42.0                # seconds of waves, then a rest
const WAVE_OFF := 16.0

var mode := WALK
var parts := {}
var rest := {}
var data: Dictionary
var still := 0.0                     # height of calm water
var clock := 0.0
var swell_power := 0.0
var override := {}                   # tests and cutscenes: {move, run, jump}
var message := ""
var message_left := 0.0
var place := ""

var body: CharacterBody3D
var body_was := Vector3.ZERO
var cam: Camera3D
var yaw := 0.0
var pitch := 0.0
var chase := false
var swimming := false
var waters: Array[ShaderMaterial] = []
var pools: Array[Dictionary] = []

var tracks: Array[Dictionary] = []
var ride := {}                       # current slide ride
var mats: Array[Dictionary] = []     # the three rivals in the mat race
var look_basis := Basis.IDENTITY

var lift: AnimatableBody3D
var lift_was := 0.0
var lift_to := 0
var lift_gates: Array[CollisionShape3D] = []

var surf := {}
var best_surf := 0

var circuit := {}
var boats: Array[Dictionary] = []
var race := {}
var best_lap := 0.0
var lap_label: Label3D

var bucket_at := 9.0
var spouts := {}
var hud: Label
var prompt: Label
var big: Label
var wet: ColorRect


static func point(a: Array) -> Vector3:
	return Vector3(a[0], a[2] if a.size() > 2 else 0.0, -a[1])


func _ready() -> void:
	data = layout.data
	still = data.water
	var scene: Node3D = model.instantiate()
	add_child(scene)
	for n: MeshInstance3D in scene.find_children("*", "MeshInstance3D", true, false):
		parts[String(n.name)] = n
		rest[String(n.name)] = n.transform
	var solid := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var mesh_shape: ConcavePolygonShape3D = parts.COL_Park.mesh.create_trimesh_shape()
	mesh_shape.backface_collision = true
	shape.shape = mesh_shape
	solid.add_child(shape)
	add_child(solid)
	parts.COL_Park.queue_free()
	parts.erase("COL_Park")
	_sky()
	_water()
	for t in data.slides:
		tracks.append(_track(t.pts, t.ups, false, t))
	var flat := []
	for p in data.race.mid:
		flat.append([0, 0, 1])
	circuit = _track(data.race.mid, flat, true, {})
	body = CharacterBody3D.new()
	var capsule := CollisionShape3D.new()
	capsule.shape = CapsuleShape3D.new()
	capsule.shape.radius = .3
	capsule.shape.height = 1.75
	capsule.position.y = .875
	body.add_child(capsule)
	body.floor_max_angle = deg_to_rad(48)
	body.floor_snap_length = .4
	add_child(body)
	cam = Camera3D.new()
	cam.near = .06
	cam.far = 900
	add_child(cam)
	cam.make_current()
	_lift_setup()
	_spouts()
	for k in 6:
		boats.append({node = parts["Boat_%d" % (k + 1)], k = k, pos = Vector2.ZERO, head = 0.0, speed = 0.0, s = 0.0, gone = 0.0, boost = 0.0, side = 0.0, skill = [0.0, 1.1, .5, -.4, .8, 0.0][k]})
	_grid()
	for n in ["You_Mat", "You_Sit", "You_Drive", "You_Surf"]:
		parts[n].visible = false
	lap_label = Label3D.new()
	lap_label.position = point(data.board)
	lap_label.font_size = 130
	lap_label.pixel_size = .006
	lap_label.modulate = Color("f7f4ea")
	lap_label.text = "--.--"
	add_child(lap_label)
	_hud_setup()
	teleport(Vector3(0, .1, 52), 0.0)
	_process(0.0)


func teleport(at: Vector3, facing := 0.0) -> void:
	body.global_position = at
	body.velocity = Vector3.ZERO
	body.reset_physics_interpolation()
	body_was = at
	yaw = facing
	pitch = 0.0


# ------------------------------------------------------------------ setting
func _sky() -> void:
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-48, 35, 0)
	sun.light_energy = .95
	sun.light_color = Color("fff1dc")
	sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 130
	add_child(sun)
	var sky := ProceduralSkyMaterial.new()
	sky.sky_top_color = Color("3f86bd")
	sky.sky_horizon_color = Color("b9d9e6")
	sky.ground_horizon_color = Color("d3e6ea")
	sky.ground_bottom_color = Color("8aa564")
	var env := Environment.new()
	env.background_mode = Environment.BG_SKY
	env.sky = Sky.new()
	env.sky.sky_material = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.ambient_light_energy = .55
	env.fog_enabled = true
	env.fog_light_color = Color("d3e6ea")
	env.fog_density = .0006
	env.fog_sky_affect = .1
	var we := WorldEnvironment.new()
	we.environment = env
	add_child(we)
	var land := MeshInstance3D.new()                  # meadow outside the fence, four strips round the park
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	tool.set_normal(Vector3.UP)
	for r: Rect2 in [Rect2(-700, -700, 1400, 624), Rect2(-700, 62, 1400, 638), Rect2(-700, -76, 616, 138), Rect2(84, -76, 616, 138)]:
		var a := Vector3(r.position.x, -.02, r.position.y)
		var b := a + Vector3(r.size.x, 0, 0)
		var c := b + Vector3(0, 0, r.size.y)
		var d := a + Vector3(0, 0, r.size.y)
		for v: Vector3 in [a, b, c, a, c, d]:
			tool.add_vertex(v)
	land.mesh = tool.commit()
	var m := StandardMaterial3D.new()
	m.albedo_color = Color("8aa564")
	m.roughness = 1.0
	land.material_override = m
	add_child(land)


func _water() -> void:
	var code: Shader = load("res://water.gdshader")
	for p in data.pools:
		var m := ShaderMaterial.new()
		m.shader = code
		m.set_shader_parameter("kind", {"still": 0, "wave": 1, "race": 2, "sheet": 3}[p.kind])
		if p.kind == "sheet":
			m.set_shader_parameter("tint", Color("7fd6e6"))
			m.set_shader_parameter("alpha", .55)
		parts[p.name].material_override = m
		parts[p.name].cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		parts[p.name].extra_cull_margin = 3.0
		waters.append(m)
		if p.poly.size() > 2:
			var poly := PackedVector2Array()
			for q in p.poly:
				poly.append(Vector2(q[0], -q[1]))
			pools.append({poly = poly, kind = p.kind})


## Height of the wave pool above calm water. Same sum as the shader.
func swell(x: float, z: float) -> float:
	var shape := pow(.5 + .5 * sin((x + 76.0) * .483 - clock * 2.4), 2.6)
	var side := smoothstep(0.0, 4.0, 18.0 + 9.0 * (x + 76.0) / 46.0 - absf(z))
	var shore := lerpf(1.0, .22, smoothstep(-46.0, -32.0, x))
	return (shape * 1.75 - .42) * swell_power * lerpf(.2, 1.0, side) * shore


## Water surface at a spot, or -INF on dry land.
func water_at(p: Vector3) -> float:
	var q := Vector2(p.x, p.z)
	for w in pools:
		if Geometry2D.is_point_in_polygon(q, w.poly):
			return still + (swell(p.x, p.z) if w.kind == "wave" else 0.0)
	if p.x > 20.0 and _nearest(q).d < data.race.half:
		return still
	return -INF


func _particles(amount: int, life: float, speed: float, size := .12, once := false) -> CPUParticles3D:
	var c := CPUParticles3D.new()
	c.amount = amount
	c.lifetime = life
	c.one_shot = once
	c.explosiveness = .9 if once else 0.0
	c.emitting = not once
	c.direction = Vector3.UP
	c.spread = 14
	c.initial_velocity_min = speed * .8
	c.initial_velocity_max = speed
	var m := BoxMesh.new()
	m.size = Vector3.ONE * size
	c.mesh = m
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color("d6f4fa")
	mat.roughness = .4
	m.material = mat
	c.scale_amount_min = .5
	add_child(c)
	return c


func _spouts() -> void:
	for p in data.jets:
		var c := _particles(22, 1.0, 5.0, .1)
		c.position = point(p)
	spouts.splash = _particles(60, 1.1, 6.5, .16, true)
	spouts.splash.spread = 50
	spouts.bucket = _particles(160, 1.5, 1.2, .24, true)
	spouts.bucket.position = point(data.bucket.at) + Vector3(0, 6.3, .9)
	spouts.bucket.direction = Vector3(0, -.2, 1)
	spouts.bucket.spread = 40
	spouts.bucket.explosiveness = .55
	spouts.spray = _particles(40, .7, 3.6, .12)
	spouts.spray.spread = 38
	spouts.spray.emitting = false
	spouts.drop = _particles(50, 1.2, .6, .13)
	spouts.drop.position = Vector3(22, 7.0, -58)


func splash(at: Vector3) -> void:
	spouts.splash.global_position = at
	spouts.splash.restart()
	if mode != RACE:
		wet.color.a = .5


func say(text: String, seconds := 3.0) -> void:
	message = text
	message_left = seconds


# ------------------------------------------------------------------ tracks
func _track(pts: Array, ups: Array, closed: bool, info: Dictionary) -> Dictionary:
	var p := PackedVector3Array()
	var u := PackedVector3Array()
	var s := PackedFloat32Array()
	for i in pts.size():
		p.append(point(pts[i]))
		u.append(Vector3(ups[i][0], ups[i][2], -ups[i][1]))
		s.append(0.0 if i == 0 else s[i - 1] + p[i].distance_to(p[i - 1]))
	if closed:
		p.append(p[0])
		u.append(u[0])
		s.append(s[-1] + p[-1].distance_to(p[-2]))
	return {p = p, u = u, s = s, length = s[-1], closed = closed, info = info}


func _spot(t: Dictionary, at: float) -> Dictionary:
	var d: float = fposmod(at, t.length) if t.closed else clampf(at, 0.0, t.length - .001)
	var i: int = clampi(t.s.bsearch(d) - 1, 0, t.p.size() - 2)
	var f: float = (d - t.s[i]) / maxf(.001, t.s[i + 1] - t.s[i])
	var way: Vector3 = (t.p[i + 1] - t.p[i]).normalized()
	return {p = t.p[i].lerp(t.p[i + 1], f), way = way, up = t.u[i].lerp(t.u[i + 1], f).normalized()}


func _facing(way: Vector3, up: Vector3) -> Basis:
	if absf(way.dot(up)) > .98:
		up = -look_basis.z if absf(look_basis.z.dot(way)) < .9 else look_basis.x
	return Basis.looking_at(way, up)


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
			KEY_SPACE: trick()
			KEY_V:
				chase = not chase
				yaw = 0.0 if mode != WALK else yaw
				pitch = 0.0


func _axes() -> Dictionary:
	if not override.is_empty():
		return {move = override.get("move", Vector2.ZERO), run = override.get("run", false), jump = override.get("jump", false)}
	var key := func(k: Key) -> float: return 1.0 if Input.is_physical_key_pressed(k) else 0.0
	var move := Vector2(key.call(KEY_D) - key.call(KEY_A) + key.call(KEY_RIGHT) - key.call(KEY_LEFT), key.call(KEY_W) - key.call(KEY_S) + key.call(KEY_UP) - key.call(KEY_DOWN))
	return {move = move.limit_length(1.0), run = key.call(KEY_SHIFT) > 0, jump = key.call(KEY_SPACE) > 0}


## What E would do right now: {do, text, arg}, or empty.
func offer() -> Dictionary:
	if mode != WALK:
		return {}
	var me := body.global_position
	for i in tracks.size():
		var start: Vector3 = tracks[i].p[0]
		if absf(me.y - start.y) < 1.2 and me.distance_to(start) < 2.3:
			var kind: String = tracks[i].info.kind
			return {do = "mats" if kind == "mat" else "slide", arg = i, text = "E  race the mats" if kind == "mat" else "E  ride %s" % tracks[i].info.title}
	for i in data.surf.size():
		if me.distance_to(point(data.surf[i].start)) < 2.6:
			return {do = "surf", arg = i, text = "E  surf"}
	if me.distance_to(point(data.race.dock)) < 5.0:
		return {do = "race", text = "E  race the jet boats"}
	if _in_lift():
		return {do = "lift", text = "E  lift to %s" % _stop_name((lift_to + 1) % 4)} if _lift_home() else {}
	var gate := point([data.lift.gate[0] - .6, data.lift.gate[1], 0])
	for i in 4:
		if Vector2(me.x - gate.x, me.z - gate.z).length() < 1.8 and absf(me.y - data.lift.stops[i]) < 1.0:
			if _lift_home() and lift_to == i:
				return {}
			return {do = "call", arg = i, text = "E  call the lift"}
	return {}


func interact() -> void:
	var what := offer()
	match what.get("do", ""):
		"slide": start_slide(what.arg)
		"mats": start_mats()
		"surf": start_surf(what.arg)
		"race": start_race()
		"lift": lift_to = (lift_to + 1) % 4
		"call": lift_to = what.arg


func _set_mode(m: int) -> void:
	mode = m
	var on := m == WALK
	body.process_mode = Node.PROCESS_MODE_INHERIT if on else Node.PROCESS_MODE_DISABLED
	for n in ["You_Mat", "You_Sit", "You_Drive", "You_Surf"]:
		parts[n].visible = false
	yaw = yaw if on else 0.0
	pitch = 0.0
	mode_changed.emit(m)


## Step out of whatever is going on.
func leave() -> void:
	match mode:
		SLIDE: _end_slide()
		SURF: _end_surf("")
		RACE: _end_race()


# ------------------------------------------------------------------ walking, swimming, lift
func _physics_process(dt: float) -> void:
	_move_lift(dt)
	if mode != WALK:
		return
	body_was = body.global_position
	var axes := _axes()
	var me := body.global_position
	var top := water_at(me)
	var deep := top - me.y if top > -INF else 0.0
	var was_swimming := swimming
	swimming = deep > (1.0 if swimming else 1.2)
	var pace: float = run_speed if axes.run else walk_speed
	if swimming:
		pace = 4.2 if axes.run else 3.0
	elif deep > .3:
		pace *= .7
	var want: Vector3 = Basis(Vector3.UP, yaw) * Vector3(axes.move.x, 0, -axes.move.y) * pace
	var flat := Vector3(body.velocity.x, 0, body.velocity.z).lerp(want, 1.0 - exp(-dt * (3.0 if swimming else 12.0)))
	var up := body.velocity.y
	if swimming:
		if not was_swimming and up < -4.0:
			splash(Vector3(me.x, top, me.z))
		up = lerpf(up, (top - 1.22 - me.y) * 9.0, 1.0 - exp(-dt * 12.0))
		if me.x < -30.0 and swell_power > .1:                 # the swell carries you towards the beach
			flat.x += maxf(0.0, swell(me.x, me.z)) * 5.0 * dt
		if body.is_on_wall() and axes.move.length() > .2 or axes.jump:
			up = 4.6                                           # climb out at the edge
	elif body.is_on_floor():
		up = 4.6 if axes.jump else 0.0
	else:
		up -= 12.0 * dt
		if deep > .2 and body.is_on_wall() and axes.move.length() > .2:
			up = maxf(up, 3.2)
	body.velocity = Vector3(flat.x, up, flat.z)
	body.move_and_slide()
	if body.global_position.y < -20.0:
		teleport(Vector3(0, .1, 52), 0.0)
	for i in tracks.size():                                    # stepping over the edge starts the ride too
		var t := tracks[i]
		if absf(me.y - t.p[0].y) < 1.6 and me.distance_to(_spot(t, 2.6).p) < 1.1:
			if t.info.kind == "mat":
				start_mats()
			else:
				start_slide(i)
			return
	place = ""
	var best := INF
	for q in data.places:
		var d := Vector2(me.x - q.at[0], me.z + q.at[1]).length()
		if d < q.r and d / q.r < best:
			best = d / q.r
			place = q.name


func _stop_name(i: int) -> String:
	return ["the ground", "level 1, mat race", "level 2, Cyclone and Plughole", "level 3, the Drop"][i]


func _lift_setup() -> void:
	lift = AnimatableBody3D.new()
	lift.position = parts.Lift.position
	for q in [[Vector3(2.4, .16, 2.4), Vector3(0, -.08, 0)], [Vector3(.06, 2.2, 2.4), Vector3(1.15, 1.1, 0)], [Vector3(2.4, 2.2, .06), Vector3(0, 1.1, 1.15)], [Vector3(2.4, 2.2, .06), Vector3(0, 1.1, -1.15)]]:
		var c := CollisionShape3D.new()
		c.shape = BoxShape3D.new()
		c.shape.size = q[0]
		c.position = q[1]
		lift.add_child(c)
	add_child(lift)
	lift_was = lift.position.y
	var fence := StaticBody3D.new()
	add_child(fence)
	for z in data.lift.stops:
		var c := CollisionShape3D.new()
		c.shape = BoxShape3D.new()
		c.shape.size = Vector3(.12, 2.4, 2.6)
		c.position = point([data.lift.gate[0] + .02, data.lift.gate[1], z + 1.2])
		fence.add_child(c)
		lift_gates.append(c)


func _lift_home() -> bool:
	return absf(lift.position.y - data.lift.stops[lift_to] - .02) < .03


func _in_lift() -> bool:
	var p := body.global_position - lift.position
	return absf(p.x) < 1.25 and absf(p.z) < 1.25 and p.y > -.4 and p.y < 2.0


func _move_lift(dt: float) -> void:
	lift_was = lift.position.y
	lift.position.y = move_toward(lift.position.y, data.lift.stops[lift_to] + .02, dt * 5.0)
	for i in 4:
		lift_gates[i].disabled = _lift_home() and lift_to == i


# ------------------------------------------------------------------ slides
func start_slide(i: int) -> void:
	var kind: String = tracks[i].info.kind
	ride = {track = tracks[i], kind = kind, s = .3, v = 1.5, time = 0.0, wait = 0.0, top = 0.0, wobble = 0.0, spin = 0.0}
	_set_mode(SLIDE)
	look_basis = _facing(_spot(ride.track, .3).way, Vector3.UP)


func start_mats() -> void:
	var lanes := tracks.filter(func(t): return t.info.kind == "mat")
	ride = {track = lanes[0], kind = "mat", s = .3, v = 0.0, time = 0.0, wait = 3.0, top = 0.0, wobble = 0.0, spin = 0.0, place = 0}
	mats.clear()
	for k in range(1, 4):
		mats.append({track = lanes[k], s = .3, v = 0.0, node = parts["Mat_%d" % (k + 1)], skill = randf_range(.8, 1.12), time = 0.0})
	_set_mode(SLIDE)
	look_basis = _facing(_spot(ride.track, .3).way, Vector3.UP)


func _glide(r: Dictionary, drag: float, dt: float) -> void:
	var way: Vector3 = _spot(r.track, r.s).way
	r.v += (7.2 * -way.y - drag * r.v * r.v - .25) * dt
	r.v = maxf(r.v, 3.4)
	r.s += r.v * dt


func _slide(dt: float) -> void:
	if ride.wait > 0.0:
		var before := ceili(ride.wait)
		ride.wait -= dt
		if ceili(ride.wait) != before or message == "":
			say(str(maxi(1, ceili(ride.wait))) if ride.wait > 0.0 else "GO!", .9)
	else:
		ride.time += dt
		var drag: float = ride.track.info.friction
		if ride.kind == "mat":                                  # hold W to tuck: faster, until you wobble
			if ride.spin > 0.0:
				ride.spin -= dt
				drag *= 3.0
			elif _axes().move.y > .3:
				drag *= .55
				ride.wobble += dt * .42
				if ride.wobble >= 1.0:
					ride.spin = 1.3
					ride.wobble = .25
					say("Spin out!", 1.2)
			else:
				ride.wobble = maxf(0.0, ride.wobble - dt * .7)
		elif _axes().move.y > .3:
			drag *= .8
		_glide(ride, drag, dt)
		ride.top = maxf(ride.top, ride.v)
		for m in mats:
			if m.s < m.track.length:
				_glide(m, m.track.info.friction * m.skill, dt)
				m.time = ride.time
	for m in mats:
		_seat(m.node, _spot(m.track, m.s))
	if ride.s >= ride.track.length - .1:
		_end_slide(true)


func _seat(node: Node3D, spot: Dictionary) -> void:
	node.global_transform = Transform3D(_facing(spot.way, spot.up), spot.p)


func _end_slide(finished := false) -> void:
	var end := _spot(ride.track, ride.track.length)
	var way := Vector3(end.way.x, 0, end.way.z)
	teleport(Vector3(end.p.x, still - .9, end.p.z) + way * 1.2, atan2(-way.x, -way.z) if way.length() > .1 else yaw)
	body.velocity = way * minf(ride.v, 8.0)
	_set_mode(WALK)
	splash(Vector3(end.p.x, still, end.p.z) + way * 1.5)
	if finished and ride.kind == "mat":
		var spot := 1
		for m in mats:
			if m.s > ride.s:
				spot += 1
		ride.place = spot
		say("%s in the mat race   %.2f s" % [["First", "Second", "Third", "Fourth"][spot - 1], ride.time], 5.0)
	elif finished:
		say("%s   %.1f s   top speed %d km/h" % [ride.track.info.title, ride.time, roundi(ride.top * 3.6)], 5.0)
	ride_finished.emit(ride.track.info.title, ride.time)
	for m in mats:
		m.node.transform = rest[String(m.node.name)]
	mats.clear()
	parts.Mat_1.transform = rest.Mat_1
	parts.Mat_1.visible = true
	parts.Raft.transform = rest.Raft


# ------------------------------------------------------------------ surf simulator
func start_surf(i: int) -> void:
	surf = {lane = i, u = 0.0, v = 5.0, du = 0.0, dv = 0.0, time = 0.0, score = 0.0, gust = 0.0, next = 2.0, spin = 0.0, tricks = 0}
	_set_mode(SURF)
	parts.You_Surf.visible = true
	say("Hold the middle of the wave.  Space for a spin.", 3.5)


func ramp_height(v: float) -> float:
	var q: Array = data.surf[0].profile
	for i in q.size() - 1:
		if v <= q[i + 1][0]:
			return lerpf(q[i][1], q[i + 1][1], clampf((v - q[i][0]) / (q[i + 1][0] - q[i][0]), 0.0, 1.0))
	return q[-1][1]


func trick() -> void:
	if mode == SURF and surf.spin <= 0.0:
		surf.spin = .8


func _surf(dt: float) -> void:
	var move: Vector2 = _axes().move
	surf.time += dt
	var hard := minf(surf.time / 45.0, 1.0)
	surf.next -= dt
	if surf.next <= 0.0:
		surf.gust = randf_range(-1.0, 1.0) * lerpf(2.2, 6.5, hard)
		surf.next = lerpf(1.8, .8, hard)
	var grip := .35 if surf.spin > 0.0 else 1.0
	var slope := (ramp_height(surf.v + .2) - ramp_height(surf.v - .2)) / .4
	surf.du += (move.x * 9.0 * grip + surf.gust) * dt
	surf.dv += (move.y * 6.5 * grip + lerpf(2.2, 3.4, hard) - slope * 9.8 + sin(surf.time * 1.7) * lerpf(.6, 2.4, hard)) * dt
	surf.du *= exp(-dt * 1.5)
	surf.dv *= exp(-dt * 1.7)
	surf.u += surf.du * dt
	surf.v += surf.dv * dt
	surf.score += dt * 10.0
	if surf.spin > 0.0:
		surf.spin -= dt
		if surf.spin <= 0.0:
			surf.tricks += 1
			surf.score += 25.0 * surf.tricks
			say("Spin!  +%d" % (25 * surf.tricks), 1.0)
	if absf(surf.u) > data.surf[0].half - .25 or surf.v > 12.3 or surf.v < .5:
		_end_surf("Wipeout!  ")


func _surf_point(lane: int, u: float, v: float) -> Vector3:
	var q: Dictionary = data.surf[lane]
	return point([q.center + u, q.y0 + v, ramp_height(v) + .12])


func _board(node: Node3D, lane: int, u: float, v: float, du: float, spin: float) -> void:
	var slope := atan((ramp_height(v + .2) - ramp_height(v - .2)) / .4)
	var b := Basis(Vector3.RIGHT, slope) * Basis(Vector3.UP, PI - clampf(du * .22, -.8, .8) + spin) * Basis(Vector3.BACK, clampf(du * .1, -.4, .4))
	node.global_transform = Transform3D(b, _surf_point(lane, u, v))


func _end_surf(words: String) -> void:
	var score := roundi(surf.score)
	var record := score > best_surf
	best_surf = maxi(best_surf, score)
	var at := _surf_point(surf.lane, surf.u, surf.v)
	_set_mode(WALK)
	splash(at)
	teleport(point(data.surf[surf.lane].start) + Vector3(0, .1, .6), 0.0)
	say("%s%d points%s" % [words, score, "   best yet" if record else "   best %d" % best_surf], 5.0)
	surf_finished.emit(score)


# ------------------------------------------------------------------ jet boat race
func _nearest(q: Vector2) -> Dictionary:
	var best := {d = INF, s = 0.0, side = 0.0, way = Vector2.RIGHT}
	for i in circuit.p.size() - 1:
		var a := Vector2(circuit.p[i].x, circuit.p[i].z)
		var b := Vector2(circuit.p[i + 1].x, circuit.p[i + 1].z)
		var f := clampf((q - a).dot(b - a) / (b - a).length_squared(), 0.0, 1.0)
		var c := a.lerp(b, f)
		var d := q.distance_to(c)
		if d < best.d:
			var way := (b - a).normalized()
			best = {d = d, s = lerpf(circuit.s[i], circuit.s[i + 1], f), side = (q - c).dot(Vector2(-way.y, way.x)), way = way}
	return best


func _grid() -> void:
	for b in boats:
		var g: Array = data.race.grid[b.k]
		b.pos = Vector2(g[0], -g[1])
		var n := _nearest(b.pos)
		b.s = n.s
		b.gone = n.s - circuit.length
		b.head = atan2(-n.way.x, -n.way.y)
		b.speed = 0.0
		b.boost = 0.0
		b.side = n.side
		b.hit = 0.0


func start_race() -> void:
	_grid()
	race = {wait = 3.6, time = 0.0, lap = 0.0, laps = 0, done = false, place = 0, over = 0.0}
	_set_mode(RACE)
	chase = true
	parts.You_Drive.visible = true


func standings() -> Array:
	var order := boats.duplicate()
	order.sort_custom(func(a, b): return a.gone > b.gone)
	return order


func _drive(b: Dictionary, throttle: float, steer: float, top: float, dt: float) -> void:
	b.boost = maxf(0.0, b.boost - dt)
	var want := throttle * (top if throttle > 0.0 else 4.0) + (7.0 if b.boost > 0.0 else 0.0)
	b.speed = move_toward(b.speed, want, dt * (16.0 if b.boost > 0.0 else 7.5))
	b.head -= steer * dt * 2.1 * clampf(absf(b.speed) / 5.0, 0.0, 1.0) * signf(b.speed if b.speed else 1.0)
	b.pos += Vector2(-sin(b.head), -cos(b.head)) * b.speed * dt
	var n := _nearest(b.pos)
	var room: float = data.race.half - 1.05
	if n.d > room:                                             # bounce along the wall
		var out := Vector2(-n.way.y, n.way.x) * signf(n.side)
		b.pos -= out * (n.d - room)
		var dir := Vector2(-sin(b.head), -cos(b.head))
		var into := dir.dot(out)
		if into > 0.0:
			dir = (dir - out * into * 1.25).normalized()
			b.head = lerp_angle(b.head, atan2(-dir.x, -dir.y), .5)
			b.speed *= 1.0 - clampf(into, 0.0, .5) * .5
	var step: float = wrapf(n.s - b.s, -circuit.length * .5, circuit.length * .5)
	b.gone += step
	b.s = n.s
	for q in data.race.boosts:
		if b.pos.distance_to(Vector2(q[0], -q[1])) < 1.9 and b.boost < .6:
			b.boost = 1.3
	for q in data.race.buoys:
		var away: Vector2 = b.pos - Vector2(q[0], -q[1])
		if away.length() < 1.45 and away.length() > .01:
			b.pos += away.normalized() * (1.45 - away.length())
			b.speed *= exp(-dt * 5.0)


func _pilot(b: Dictionary, pace: float, dt: float) -> void:
	var line := _spot(circuit, b.s + 5.5 + absf(b.speed) * .25)
	var off: float = sin(b.s * .05 + b.k * 1.9) * 2.2
	var side := Vector2(-line.way.z, line.way.x)
	var goal := Vector2(line.p.x, line.p.z) + side * off
	for q in data.race.buoys:                                  # steer round buoys
		var c := Vector2(q[0], -q[1])
		if goal.distance_to(c) < 2.2:
			goal += side * (2.4 if (goal - c).dot(side) >= 0.0 else -2.4)
	var to: Vector2 = goal - b.pos
	var turn := angle_difference(b.head, atan2(-to.x, -to.y))
	_drive(b, 1.0, clampf(-turn * 2.2, -1.0, 1.0), pace, dt)


func _boats(dt: float) -> void:
	if mode != RACE:
		for b in boats:
			if b.k < 5:
				_pilot(b, 6.5 + b.skill, dt)                   # gentle laps while nobody races
	elif race.wait > 0.0:
		var before := ceili(race.wait)
		race.wait -= dt
		if ceili(race.wait) != before and race.wait < 3.0:
			say(str(ceili(race.wait)) if race.wait > 0.0 else "GO!", .9)
	else:
		var axes := _axes()
		var me := boats[5]
		if not race.done:
			race.time += dt
			race.lap += dt
			_drive(me, axes.move.y, axes.move.x, 13.6, dt)
			var laps := floori(me.gone / circuit.length)
			if laps > race.laps:
				race.laps = laps
				if best_lap == 0.0 or race.lap < best_lap:
					best_lap = race.lap
					lap_label.text = "%.2f" % best_lap
				say("Lap %.2f" % race.lap, 2.0)
				race.lap = 0.0
			if race.laps >= int(data.race.laps):
				race.done = true
				race.place = standings().find(me) + 1
				say("%s place   %.2f s" % [["First", "Second", "Third", "Fourth", "Fifth", "Last"][race.place - 1], race.time], 6.0)
				race_finished.emit(race.place, race.time)
		else:
			_pilot(me, 8.0, dt)
			race.over += dt
			if race.over > 7.0:
				_end_race()
		for b in boats:
			if b.k < 5:
				var gap: float = clampf((me.gone - b.gone) * .05, -1.0, 1.4)    # keeps the pack together
				_pilot(b, 11.4 + b.skill + gap, dt)
	for i in 6:
		for j in range(i + 1, 6):
			if mode != RACE and j == 5:
				continue
			var a := boats[i]
			var b := boats[j]
			var d: Vector2 = a.pos - b.pos
			if d.length() < 1.9 and d.length() > .01:
				a.pos += d.normalized() * (1.9 - d.length()) * .5
				b.pos -= d.normalized() * (1.9 - d.length()) * .5
	for b in boats:
		var p := Vector3(b.pos.x, still + .05 * sin(clock * 2.2 + b.k * 2.0), b.pos.y)
		var nose := clampf(b.speed * .012, 0.0, .22)
		b.node.global_transform = Transform3D(Basis(Vector3.UP, b.head) * Basis(Vector3.RIGHT, nose + .03 * sin(clock * 3.0 + b.k)), p)
	parts.You_Drive.global_transform = boats[5].node.global_transform


func _end_race() -> void:
	_set_mode(WALK)
	_grid()
	teleport(point(data.race.dock) + Vector3(0, .1, 0), 0.0)


# ------------------------------------------------------------------ picture
func _process(real: float) -> void:
	var dt := minf(real, .05)
	clock += dt
	message_left -= dt
	if message_left <= 0.0:
		message = ""
	var cycle := fposmod(clock, WAVE_ON + WAVE_OFF)
	swell_power = move_toward(swell_power, 1.0 if cycle < WAVE_ON else 0.0, dt * .25)
	for m in waters:
		m.set_shader_parameter("clock", clock)
		m.set_shader_parameter("power", swell_power)
	match mode:
		SLIDE: _slide(dt)
		SURF: _surf(dt)
	_boats(dt)
	_scenery(dt)
	_camera(dt)
	_hud()


func _scenery(dt: float) -> void:
	for k in range(1, 8):
		var n := "Float_%d" % k
		var p: Vector3 = rest[n].origin
		p.x += 1.6 * sin(clock * .21 + k * 2.0)
		p.z += 1.3 * cos(clock * .17 + k)
		var h := swell(p.x, p.z)
		var tip := (swell(p.x + .7, p.z) - h) / .7
		parts[n].transform = Transform3D(Basis(Vector3.BACK, atan(tip)) * rest[n].basis.rotated(Vector3.UP, sin(clock * .15 + k) * .8), Vector3(p.x, still + h + .04, p.z))
	for k in range(1, 7):
		var n := "WaveGate_%d" % k
		parts[n].position.y = rest[n].origin.y + .45 * swell_power * sin(clock * 2.4)
	var f := Engine.get_physics_interpolation_fraction()
	parts.Lift.position.y = lerpf(lift_was, lift.position.y, f)
	parts.Flag.rotation.y = .25 * sin(clock * 2.1) + .12 * sin(clock * 5.3)
	var lane: int = 1 if mode == SURF and surf.lane == 0 else 0    # the resident surfer makes room
	_board(parts.Surfer_1, lane, 2.3 * sin(clock * .8), 6.6 + 1.5 * sin(clock * 1.13), 2.3 * cos(clock * .8), 0.0)
	bucket_at -= dt
	var tilt := 0.0
	if bucket_at < 0.0:
		var q := -bucket_at
		tilt = smoothstep(0.0, .7, q) * (1.0 - smoothstep(1.8, 3.2, q)) * 2.2
		if q > .45 and not spouts.bucket.emitting and q < .6:
			spouts.bucket.restart()
		if q > 1.0 and q < 1.3 and mode == WALK and Vector2(body.global_position.x - data.bucket.at[0], body.global_position.z + data.bucket.at[1]).length() < 3.2:
			wet.color.a = .7
		if q > 3.4:
			bucket_at = 11.0
	else:
		tilt = .06 * sin(clock * 3.0) * clampf(1.0 - bucket_at / 4.0, 0.0, 1.0)
	parts.Bucket.rotation.x = tilt
	wet.color.a = move_toward(wet.color.a, 0.0, dt * .6)


func _camera(dt: float) -> void:
	var look := Basis.from_euler(Vector3(pitch, yaw, 0))
	spouts.spray.emitting = false
	match mode:
		WALK:
			cam.fov = 74
			var f := Engine.get_physics_interpolation_fraction()
			var eye := body_was.lerp(body.global_position, f) + Vector3.UP * eye_height
			if swimming:
				eye.y = maxf(eye.y, water_at(eye) + .22)     # keep the eyes out of the swell
			cam.global_transform = Transform3D(look, eye)
		SLIDE:
			var spot := _spot(ride.track, ride.s)
			var ahead := _spot(ride.track, ride.s + 1.6)
			look_basis = look_basis.slerp(_facing(((spot.way + ahead.way) * .5).normalized(), spot.up), 1.0 - exp(-dt * 9.0)).orthonormalized()
			var who: Node3D = parts.You_Mat if ride.kind == "mat" else parts.You_Sit
			var b := _facing(spot.way, spot.up)
			if ride.kind == "mat":
				parts.Mat_1.global_transform = Transform3D(b.rotated(spot.up, ride.spin * 4.8), spot.p)
				who.global_transform = parts.Mat_1.global_transform
			else:
				var turn: float = clock * .7 if ride.kind == "raft" else 0.0
				who.global_transform = Transform3D(b.rotated(spot.up, sin(turn) * .9), spot.p + spot.up * (.2 if ride.kind == "raft" else .02))
				if ride.kind == "raft":
					parts.Raft.global_transform = Transform3D(b.rotated(spot.up, turn), spot.p)
			who.visible = chase
			cam.fov = lerpf(cam.fov, 78.0 + ride.v * .8, 1.0 - exp(-dt * 3.0))
			var high := .62 if ride.kind == "mat" else .95
			var eye: Vector3 = spot.p + spot.up * high
			if chase:
				var inside: bool = ride.kind == "tube"
				eye = spot.p + look_basis.y * (1.7 if inside else (2.0 if ride.kind == "raft" else 2.4)) + look_basis.z * (2.6 if inside else 4.6)
			cam.global_transform = Transform3D(look_basis * look, eye)
			if ride.v > 6.0:
				spouts.spray.global_position = spot.p + spot.way * 1.1
				spouts.spray.emitting = true
		SURF:
			_board(parts.You_Surf, surf.lane, surf.u, surf.v, surf.du, surf.spin / .8 * TAU)
			var at := _surf_point(surf.lane, surf.u, surf.v)
			var from := _surf_point(surf.lane, surf.u * .5, 0.0) + Vector3(0, 2.6, 4.2)
			cam.fov = 62
			cam.global_transform = Transform3D(Basis.looking_at(at + Vector3.UP * .7 - from), from)
			spouts.spray.global_position = at
			spouts.spray.emitting = true
		RACE:
			var b := boats[5]
			look_basis = look_basis.slerp(Basis(Vector3.UP, b.head), 1.0 - exp(-dt * 5.0)).orthonormalized()
			var base := Vector3(b.pos.x, still, b.pos.y)
			cam.fov = lerpf(cam.fov, 68.0 + b.speed * .8, 1.0 - exp(-dt * 3.0))
			if chase:
				cam.global_transform = Transform3D(look_basis * Basis.from_euler(Vector3(pitch - .24, yaw, 0)), base + look_basis * Basis(Vector3.UP, yaw) * Vector3(0, 3.1, 6.0))
			else:
				cam.global_transform = Transform3D(look_basis * look, base + Vector3(0, 1.75, 0) + look_basis.z * .42)
			parts.You_Drive.visible = chase
			if b.speed > 4.0:
				spouts.spray.global_position = base + look_basis.z * 1.7
				spouts.spray.emitting = true


func _hud_setup() -> void:
	var layer := CanvasLayer.new()
	add_child(layer)
	wet = ColorRect.new()
	wet.color = Color(.75, .93, 1.0, 0.0)
	wet.set_anchors_preset(Control.PRESET_FULL_RECT)
	wet.mouse_filter = Control.MOUSE_FILTER_IGNORE
	layer.add_child(wet)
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
	big.position.y += 120
	big.add_theme_font_size_override("font_size", 40)
	for l: Label in [hud, prompt, big]:
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT if l == hud else HORIZONTAL_ALIGNMENT_CENTER
		l.add_theme_color_override("font_outline_color", Color(.08, .1, .14))
		l.add_theme_constant_override("outline_size", 8)
		layer.add_child(l)


func _hud() -> void:
	big.text = message
	prompt.text = offer().get("text", "")
	match mode:
		WALK:
			hud.text = "%s\nWASD %s   Shift faster   Space %s   Mouse look" % [place if place else "Mega Waterpark", "swim" if swimming else "walk", "climb out" if swimming else "jump"]
		SLIDE:
			hud.text = "%s   %d km/h   %.1f s\n%sV view   Q get off" % [ride.track.info.title, roundi(ride.v * 3.6), ride.time, "Hold W to tuck, let go before you spin   " if ride.kind == "mat" else "W lean back   "]
			if ride.kind == "mat":
				prompt.text = "Wobble  " + "|".repeat(roundi(ride.wobble * 20.0))
		SURF:
			hud.text = "%d points   %.0f s   best %d\nWASD ride the wave   Space spin   Q get off" % [roundi(surf.score), surf.time, best_surf]
		RACE:
			hud.text = "Place %d of 6   Lap %d of %d   %.2f s\nW go   S brake   A/D steer   Arrows on the water boost   V view   Q leave" % [
				standings().find(boats[5]) + 1, clampi(race.laps + 1, 1, int(data.race.laps)), int(data.race.laps), race.time]
