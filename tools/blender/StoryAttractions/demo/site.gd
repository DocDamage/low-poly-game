extends Node3D
## One attraction: loads the pack next door, then runs the player, lights, residents and moving parts.
## What each control does lives in things.gd.

const Main := preload("res://main.gd")
const EYE := 1.5
var id := ""
var main: Node
var lay := {}
var nodes := {}
var rest := {}
var info := {}
var runs := []
var lamps := []
var acts: RefCounted
var things: RefCounted
var games: RefCounted
var vars := {"look": "your travelling clothes", "title": "Guest"}   # filled into spoken lines
var size := 1.0                                             # the shrinking chamber changes this
var capsule: CapsuleShape3D
var synth: Node
var body: CharacterBody3D
var cam: Camera3D
var sun: DirectionalLight3D
var env: Environment
var sky: ProceduralSkyMaterial
var mode := "walk"
var ride := {}
var yaw := 0.0
var pitch := 0.0
var night := false
var hour := 10.5
var clock := 0.0
var goals: Array = []
var done := {}
var target := {}
var auto := false                                           # set by the automated check
var finished := false
var l_title: Label
var l_room: Label
var l_goal: Label
var l_prompt: Label
var l_who: Label
var l_words: Label
var talk_box: PanelContainer
var prompt_box: PanelContainer
var talk_left := 0.0


static func v3(a: Array) -> Vector3:
	return Vector3(a[0], a[2], -a[1])


func _ready() -> void:
	var dir: String = Main.folder(id)
	lay = JSON.parse_string(FileAccess.get_file_as_string(dir.path_join(id + ".layout.json")))
	info = lay.info
	var doc := GLTFDocument.new()
	var st := GLTFState.new()
	var err := doc.append_from_file(dir.path_join(id + ".glb"), st)
	assert(err == OK, "Missing %s.glb: run the pack's build script first" % id)
	for m in st.materials:                                  # the importer can miss a shared material
		if m is BaseMaterial3D and m.resource_name.begins_with("Story_"):
			m.vertex_color_use_as_albedo = true
	var world := doc.generate_scene(st)
	add_child(world)
	_index(world)
	synth = preload("res://synth.gd").new()
	add_child(synth)
	_world()
	_player()
	_hud()
	acts = preload("res://acts.gd").new()
	for p in lay.people:
		acts.add(p, nodes)
		var far := 95.0
		for m in nodes[p.node].find_children("*", "MeshInstance3D", true, false):
			m.visibility_range_end = far
	for r in lay.runs:
		runs.append(_run(r))
	things = preload("res://things.gd").new(self)
	games = preload("res://jobs.gd").new(self)
	goals = info.get("stars", info.get("goals", []))
	_count()
	set_hour(hour)
	say("", info.title + ". " + (info.intro if info.has("intro") else {"autographs": "Six celebrities are here. Collect every autograph.", "exhibits": "Try all %d exhibits to light up your badge." % goals.size(), "stamps": "Collect a stamp in each of the eight pavilions."}[info.goal]), 7.0)


func _index(n: Node) -> void:
	if n is Node3D:
		nodes[String(n.name)] = n
		rest[String(n.name)] = n.transform
	for c in n.get_children():
		_index(c)


func _world() -> void:
	var col: MeshInstance3D = nodes.COL
	var body3 := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var tri := col.mesh.create_trimesh_shape()
	tri.backface_collision = true
	shape.shape = tri
	body3.add_child(shape)
	add_child(body3)
	col.visible = false
	for h in lay.hidden:
		nodes[h].visible = false
	for h in info.get("airy", []):                          # glazed roofs let the sun in
		nodes[h].cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for n in ["Sea", "PoolWater"]:
		if nodes.has(n):
			var m := ShaderMaterial.new()
			m.shader = preload("res://water.gdshader")
			m.set_shader_parameter("swell", .05 if n == "Sea" else .008)
			if n == "PoolWater":
				m.set_shader_parameter("deep", Color("2fa7b5"))
			nodes[n].material_override = m
			nodes[n].cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	sun = DirectionalLight3D.new()
	sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 130.0
	sun.light_angular_distance = .6
	add_child(sun)
	env = Environment.new()
	sky = ProceduralSkyMaterial.new()
	var s := Sky.new()
	s.sky_material = sky
	env.sky = s
	env.background_mode = Environment.BG_SKY
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.tonemap_white = 2.2
	env.ssao_enabled = true
	env.ssao_intensity = 1.3
	env.glow_enabled = true
	env.glow_intensity = .5
	env.glow_hdr_threshold = 1.1
	env.fog_enabled = true
	env.fog_density = .0006
	env.fog_sky_affect = .1
	var we := WorldEnvironment.new()
	we.environment = env
	add_child(we)
	for q in lay.lights:
		var l := OmniLight3D.new()
		l.position = v3(q.at)
		l.omni_range = q.range
		l.light_color = Color(q.color)
		l.light_energy = q.energy * (2.4 if q.get("night", false) else .8)
		l.omni_attenuation = 1.2
		l.light_specular = .3
		l.distance_fade_enabled = true
		l.distance_fade_begin = 45.0
		l.distance_fade_length = 15.0
		add_child(l)
		lamps.append({"light": l, "node": nodes.get(q.get("node", "")), "night": q.get("night", false), "energy": l.light_energy})


func set_hour(h: float) -> void:
	hour = fposmod(h, 24.0)
	var up := sin((hour - 6.0) / 12.0 * PI)
	night = up < .02
	var day := clampf(up * 2.2, 0.0, 1.0)
	var low := clampf(1.0 - up * 2.0, 0.0, 1.0) * day
	if night:
		sun.rotation = Vector3(deg_to_rad(-52), deg_to_rad(30), 0)
		sun.light_energy = .22
		sun.light_color = Color("9db8ea")
	else:
		sun.rotation = Vector3(-maxf(.16, asin(clampf(up, 0.0, 1.0)) * .82), deg_to_rad(90.0 - (hour - 6.0) * 15.0), 0)
		sun.light_energy = lerpf(.45, .95, day)
		sun.light_color = Color("fff1d8").lerp(Color("ffb873"), low)
	sky.sky_top_color = Color("101a38").lerp(Color("4f97c9"), day)
	sky.sky_horizon_color = Color("26345c").lerp(Color("bfdbe3"), day).lerp(Color("ffc59a"), low * .6)
	sky.ground_horizon_color = sky.sky_horizon_color
	sky.ground_bottom_color = Color("10202c").lerp(Color("5f8f95"), day)
	sky.sun_angle_max = 6.0
	env.ambient_light_color = Color("7f8fc4").lerp(Color("dfe9ee"), day)
	env.ambient_light_energy = lerpf(.34, .46, day)
	env.fog_light_color = sky.sky_horizon_color
	env.fog_light_energy = lerpf(.3, .9, day)


func _player() -> void:
	body = CharacterBody3D.new()
	var c := CollisionShape3D.new()
	var cap := CapsuleShape3D.new()
	cap.radius = .28
	cap.height = 1.65
	c.shape = cap
	capsule = cap
	c.position.y = .825
	body.add_child(c)
	body.floor_max_angle = deg_to_rad(50)
	body.floor_snap_length = .4
	body.safe_margin = .02
	add_child(body)
	cam = Camera3D.new()
	cam.fov = 72
	cam.near = .06
	cam.far = 2500
	add_child(cam)
	cam.make_current()
	body.position = v3(info.spawn)
	yaw = deg_to_rad(info.turn)
	if not main.menu and DisplayServer.get_name() == "headless":
		return
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED


func set_size(k: float) -> void:
	size = k
	capsule.radius = .28 * k
	capsule.height = 1.65 * k
	body.get_child(0).position.y = .825 * k
	body.safe_margin = .02 * k
	body.floor_snap_length = .4 * k
	cam.near = maxf(.012, .06 * k)


# ------------------------------------------------------------------ words on screen
func _hud() -> void:
	var layer := CanvasLayer.new()
	add_child(layer)
	var root := Control.new()
	root.set_anchors_preset(Control.PRESET_FULL_RECT)
	root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	layer.add_child(root)
	var fill := Color("1a3958e6")
	var place := PanelContainer.new()
	place.add_theme_stylebox_override("panel", Main.box(fill, Main.AMBER, 2, 10))
	place.position = Vector2(20, 18)
	root.add_child(place)
	var v := VBoxContainer.new()
	place.add_child(v)
	l_title = Main.words(info.title, 14, Main.AMBER)
	l_room = Main.words("", 22)
	v.add_child(l_title)
	v.add_child(l_room)
	var g := PanelContainer.new()
	g.add_theme_stylebox_override("panel", Main.box(fill, Main.AMBER, 2, 10))
	g.set_anchors_preset(Control.PRESET_TOP_RIGHT)
	g.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	g.offset_right = -20
	g.offset_top = 18
	root.add_child(g)
	l_goal = Main.words("", 18)
	l_goal.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	g.add_child(l_goal)
	var dot := ColorRect.new()
	dot.color = Color(1, 1, 1, .75)
	dot.size = Vector2(4, 4)
	dot.set_anchors_preset(Control.PRESET_CENTER)
	dot.position -= Vector2(2, 2)
	dot.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.add_child(dot)
	prompt_box = PanelContainer.new()
	prompt_box.add_theme_stylebox_override("panel", Main.box(fill, Main.AMBER, 2, 9))
	prompt_box.set_anchors_preset(Control.PRESET_CENTER_BOTTOM)
	prompt_box.grow_horizontal = Control.GROW_DIRECTION_BOTH
	prompt_box.grow_vertical = Control.GROW_DIRECTION_BEGIN
	prompt_box.offset_bottom = -150
	prompt_box.offset_top = -150
	root.add_child(prompt_box)
	l_prompt = Main.words("", 19)
	prompt_box.add_child(l_prompt)
	talk_box = PanelContainer.new()
	talk_box.add_theme_stylebox_override("panel", Main.box(Color("f7f1dcf2"), Color("1a3958"), 3, 16))
	talk_box.set_anchors_preset(Control.PRESET_CENTER_BOTTOM)
	talk_box.grow_horizontal = Control.GROW_DIRECTION_BOTH
	talk_box.grow_vertical = Control.GROW_DIRECTION_BEGIN
	talk_box.offset_bottom = -28
	talk_box.offset_top = -28
	talk_box.custom_minimum_size.x = 640
	root.add_child(talk_box)
	var w := VBoxContainer.new()
	talk_box.add_child(w)
	l_who = Main.words("", 15, Color("a5402c"))
	l_words = Main.words("", 20, Color("221d28"))
	l_words.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l_words.custom_minimum_size.x = 620
	w.add_child(l_who)
	w.add_child(l_words)
	talk_box.visible = false


func say(who: String, text: String, hold := 0.0) -> void:
	l_who.text = who
	l_who.visible = who != ""
	l_words.text = text.format(vars)
	talk_box.visible = text != ""
	talk_left = hold if hold > 0.0 else 2.6 + text.length() * .05
	talk_box.reset_size()


func tick(name: String) -> void:
	if name == "" or done.has(name) or not goals.has(name):
		return
	done[name] = true
	synth.play("chime")
	_count()
	if done.size() == goals.size() and not finished:
		finished = true
		say("", info.get("goal_done", "Six autographs. Nobody on Halcyon Island can say you were not here."), 12.0)
		for i in 14:
			things.later(1.0 + i * .5, func(): firework(body.global_position + Vector3(randf_range(-26, 26), randf_range(22, 34), randf_range(-30, 12))))


func _count() -> void:
	l_goal.text = "%s  %d / %d" % [{"autographs": "Autographs", "exhibits": "Exhibits", "stamps": "Passport stamps"}.get(info.goal, info.goal), done.size(), goals.size()] + (games.purse() if info.has("purse") else "")


# ------------------------------------------------------------------ motion that never stops
func _run(r: Dictionary) -> Dictionary:
	var q := r.duplicate()
	q.speed = 1.0
	q.t = 0.0
	q.blend = 0.0 if r.get("rate", 1.0) == 0.0 and r.kind == "path" else 1.0
	q.want = q.blend
	if r.has("pts"):
		q.p = PackedVector3Array(r.pts.map(func(a): return v3(a)))
	if r.kind == "foucault":
		q.down = {}
	return q


func named(name: String) -> Array:
	return runs.filter(func(r): return r.get("name", "") == name)


static func along(r: Dictionary, t: float) -> Array:
	## Position and heading at time t on a timed track.
	var T: Array = r.time
	var n := T.size()
	var lo := 0
	var hi := n - 1
	while hi - lo > 1:
		var m := (lo + hi) / 2
		if T[m] <= t:
			lo = m
		else:
			hi = m
	var k := clampf((t - T[lo]) / maxf(.0001, T[hi] - T[lo]), 0.0, 1.0)
	return [r.p[lo].lerp(r.p[hi], k), r.p[hi] - r.p[lo]]


func spin_axis(axis: String) -> Vector3:
	return {"x": Vector3.RIGHT, "y": Vector3.UP, "z": Vector3.BACK}[axis]


func _runs(dt: float) -> void:
	for r in runs:
		r.t += dt * r.speed
		match r.kind:
			"spin":
				nodes[r.node].rotate_object_local(spin_axis(r.axis), r.rate * dt * r.speed)
			"wave":
				for k in r.nodes.size():
					var n: Node3D = nodes[r.nodes[k]]
					n.position.y = rest[r.nodes[k]].origin.y + r.amp * sin(TAU * r.hz * r.t - r.kx * (k / 6) - r.ky * (k % 6)) * (.5 + .5 / r.speed)
			"path":
				r.blend = move_toward(r.blend, r.want, dt * .5)
				if r.blend <= 0.0:
					continue
				var L: float = r.time[-1]
				var gap: float = r.get("gap", L / r.nodes.size())
				var b: float = smoothstep(0.0, 1.0, r.blend)
				for k in r.nodes.size():
					var name: String = r.nodes[k]
					var a := along(r, fposmod(r.t - k * gap + L, L))
					var x := Transform3D(Basis(), a[0])
					if r.get("level", false):                # chairs hang straight
						a[1].y = 0.0
					if r.get("face", false) and a[1].length() > .0001:
						x.basis = Basis.looking_at(a[1].normalized(), Vector3.UP) * Basis(Vector3.BACK, deg_to_rad(r.get("bank", 0.0)))
					nodes[name].transform = x if b >= 1.0 else Transform3D(rest[name].basis.orthonormalized().slerp(x.basis, b), rest[name].origin.lerp(x.origin, b))
			"foucault":
				var swing := deg_to_rad(r.deg) * sin(TAU * r.hz * r.t)
				var plane: float = r.t * .035
				nodes[r.node].basis = Basis(Vector3(cos(plane), 0, sin(plane)), swing)
				if absf(swing) > deg_to_rad(r.deg) * .96:
					var tip: Vector3 = nodes[r.node].global_transform * Vector3(0, -11.3, 0)
					for p in r.nodes:
						var g: Node3D = nodes[p]
						if not r.down.has(p) and Vector2(g.global_position.x - tip.x, g.global_position.z - tip.z).length() < .26:
							r.down[p] = true
							var out := (g.global_position - Vector3(nodes[r.node].global_position.x, g.global_position.y, nodes[r.node].global_position.z)).normalized()
							create_tween().tween_property(g, "basis", Basis(Vector3.UP.cross(out).normalized(), 1.45) * rest[p].basis, .3)
							if body.global_position.distance_to(g.global_position) < 12.0:
								synth.play("click", -16.0)


# ------------------------------------------------------------------ every frame
func _physics_process(dt: float) -> void:
	dt = minf(dt, .05)
	clock += dt
	_runs(dt)
	things.update(dt)
	acts.update(dt, cam.global_position, things.party)
	games.update(dt)
	for q in lamps:
		var on: bool = (q.node == null or q.node.is_visible_in_tree()) and (not q.night or night)
		q.light.visible = on
	match mode:
		"walk": _walk(dt)
		"boat": things.drive(dt)
		"ride": _ride()
		"game": games.play(dt)
		_:
			if not auto and _move() != Vector2.ZERO and mode in ["seat", "piano", "spinner"]:
				stand()
	_camera(dt)
	_aim()
	if talk_left > 0.0:
		talk_left -= dt
		if talk_left <= 0.0:
			talk_box.visible = false
	_where()


func _move() -> Vector2:
	if auto:
		return Vector2.ZERO
	var v := Vector2(float(Input.is_physical_key_pressed(KEY_D)) - float(Input.is_physical_key_pressed(KEY_A)), float(Input.is_physical_key_pressed(KEY_S)) - float(Input.is_physical_key_pressed(KEY_W)))
	v += Vector2(float(Input.is_physical_key_pressed(KEY_RIGHT)) - float(Input.is_physical_key_pressed(KEY_LEFT)), float(Input.is_physical_key_pressed(KEY_DOWN)) - float(Input.is_physical_key_pressed(KEY_UP)))
	v += Vector2(Input.get_joy_axis(0, JOY_AXIS_LEFT_X), Input.get_joy_axis(0, JOY_AXIS_LEFT_Y)) if Input.get_connected_joypads() else Vector2.ZERO
	return v.limit_length() if v.length() > .2 else Vector2.ZERO


var push := Vector2.ZERO                                    # the check walks with this


func _walk(dt: float) -> void:
	var m := push if auto else _move()
	var fast := (6.6 if Input.is_physical_key_pressed(KEY_SHIFT) else 3.6) * sqrt(size) * lerpf(size, 1.0, .35)
	var want := Basis(Vector3.UP, yaw) * Vector3(m.x, 0, m.y) * fast
	var v := body.velocity
	v.x = lerpf(v.x, want.x, minf(1.0, dt * 12.0))
	v.z = lerpf(v.z, want.z, minf(1.0, dt * 12.0))
	v.y = v.y - 14.0 * dt if not body.is_on_floor() else 0.0
	if not auto and body.is_on_floor() and Input.is_physical_key_pressed(KEY_SPACE):
		v.y = 4.9 * sqrt(size)
	body.velocity = v
	var was := body.global_position
	body.move_and_slide()
	if body.is_on_wall() and body.is_on_floor() and want.length() > .5:   # low steps
		var lift := Vector3(0, .34, 0) * size
		var go := want.normalized() * .12 * size
		if not body.test_move(body.global_transform, lift) and not body.test_move(body.global_transform.translated(lift), go):
			body.global_position += lift + go
			body.apply_floor_snap()
	if body.global_position.y < -1.75 or body.global_position.y < info.get("sea", -50.0) - .75 and not _in_pool():
		synth.play("water")
		body.global_position = v3(info.get("rescue", info.spawn))
		body.velocity = Vector3.ZERO
		say("", "You are fished out, wrapped in a towel and politely returned.")


func _home() -> void:
	set_size(1.0)
	body.global_position = v3(info.spawn)
	body.velocity = Vector3.ZERO


func _in_pool() -> bool:
	if not nodes.has("PoolWater"):
		return false
	var p := body.global_position
	return absf(p.x) < 10.4 and p.z > .6 and p.z < 10.4


func _camera(dt: float) -> void:
	if mode == "walk" or mode == "seat" or mode == "piano" or mode == "spinner" or mode == "scope":
		var eye := body.global_position + Vector3(0, EYE * size if mode in ["walk", "scope"] else .72, 0)
		cam.global_position = eye if cam.global_position.distance_to(eye) > 3.0 else cam.global_position.lerp(eye, minf(1.0, dt * 22.0))
		cam.rotation = Vector3(pitch, yaw, 0)
		if games.lean.length() > .001:
			cam.basis = Basis(games.lean.normalized(), games.lean.length()) * cam.basis
	cam.fov = lerpf(cam.fov, 13.0 if mode == "scope" else 72.0, minf(1.0, dt * 8.0))


func _ride() -> void:
	var n: Node3D = ride.node
	body.global_position = n.global_transform * ride.seat
	cam.global_position = body.global_position + Vector3(0, .75, 0)
	var f := -n.global_basis.z
	cam.rotation = Vector3(pitch, atan2(-f.x, -f.z) + yaw, 0)
	if not auto and _move().length() > .5:
		stand()


func sit(at: Vector3, facing: float, kind := "seat") -> void:
	ride = {"back": body.global_position}
	body.velocity = Vector3.ZERO
	body.global_position = at
	yaw = facing
	pitch = -.06
	mode = kind


func stand() -> void:
	if mode == "ride":                                       # step off on the side away from the rails
		var n: Node3D = ride.node
		var p := n.global_position
		body.global_position = p - Vector3(p.x, 0, p.z).normalized() * 2.2 + Vector3(0, .3, 0)
		yaw = cam.rotation.y
	elif ride.has("back"):
		body.global_position = ride.back
	body.velocity = Vector3.ZERO
	mode = "walk"


func _where() -> void:
	var p := body.global_position + Vector3(0, .9, 0)
	var name := ""
	var best := INF
	for r in lay.rooms:
		var f: Array = r.frame
		var rel := Vector2(p.x - f[0][3], -p.z - f[1][3])
		var q := Vector2(f[0][0] * rel.x + f[1][0] * rel.y, f[0][1] * rel.x + f[1][1] * rel.y)
		var z: float = p.y - f[2][3]
		var b: Array = r.box
		if q.x >= b[0] and q.x <= b[1] and q.y >= b[2] and q.y <= b[3] and z >= b[4] and z <= b[5]:
			var size: float = (b[1] - b[0]) * (b[3] - b[2])
			if size < best:
				best = size
				name = r.name
	l_room.text = name if name != "" else info.title


func _aim() -> void:
	target = {}
	if mode == "walk":
		var best := .62
		var eye := cam.global_position
		var look := -cam.global_basis.z
		for t in things.list:
			var at: Vector3 = things.where(t)
			if t.get("tiny", false) and size > .6:              # mice only
				continue
			if t.kind == "grab" and t.on:
				continue
			var d := at - eye
			var flat := Vector2(at.x - body.global_position.x, at.z - body.global_position.z).length()
			if flat > t.reach + .35 or absf(at.y - eye.y) > 2.0:
				continue
			var s := look.dot(d.normalized()) - flat * .06
			if flat < .9 * size:
				s = maxf(s, .64 - flat * .02)
			if s > best and _clear(eye, at):
				best = s
				target = t
	var text := ""
	match mode:
		"walk":
			if target:
				text = things.label(target)
		"seat": text = "Move to stand up"
		"piano": text = "Keys 1 to 8 play   Move to stand up"
		"spinner": text = "Hold Shift to pull your arms in   Move to get off"
		"scope": text = "Look around   E to step back"
		"boat": text = "W A S D steer   E to return to the dock"
		"ride": text = "Look around   E to step off"
		"game": text = games.prompt()
	if not text.contains("   ") and mode == "walk" and text != "":
		text = "E   " + text
	prompt_box.visible = text != ""
	if l_prompt.text != text:
		l_prompt.text = text
		prompt_box.reset_size()
		prompt_box.position.x = (get_viewport().get_visible_rect().size.x - prompt_box.size.x) * .5
	if talk_box.visible:                                    # words wrap a frame late: settle the box, keep the keys above it
		talk_box.reset_size()
		talk_box.position.y = get_viewport().get_visible_rect().size.y - 28 - talk_box.size.y
	prompt_box.position.y = get_viewport().get_visible_rect().size.y - maxf(150, talk_box.size.y + 40 if talk_box.visible else 0.0) - prompt_box.size.y


func _clear(a: Vector3, b: Vector3) -> bool:
	var q := PhysicsRayQueryParameters3D.create(a, b)
	q.exclude = [body.get_rid()]
	var hit := get_world_3d().direct_space_state.intersect_ray(q)
	return hit.is_empty() or hit.position.distance_to(b) < .95


func use() -> void:
	if mode == "walk":
		if target:
			things.use(target)
	elif mode == "boat":
		things.dock()
	elif mode == "game":
		games.press()
	elif mode == "scope":
		mode = "walk"
	else:
		stand()


func _unhandled_input(e: InputEvent) -> void:
	if e is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		var k := .0022 * (cam.fov / 72.0)
		yaw -= e.relative.x * k
		pitch = clampf(pitch - e.relative.y * k, -1.35, 1.35)
	elif e is InputEventMouseButton and e.pressed:
		if Input.mouse_mode != Input.MOUSE_MODE_CAPTURED:
			Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
		elif e.button_index == MOUSE_BUTTON_LEFT:
			use()
	elif e is InputEventJoypadButton and e.pressed and e.button_index == JOY_BUTTON_A:
		use()
	elif e is InputEventKey and e.pressed and not e.echo:
		if mode == "game":
			games.key(e.physical_keycode)
		match e.physical_keycode:
			KEY_E, KEY_ENTER: use()
			KEY_N: set_hour(21.0 if not night else 10.5)
			KEY_M: main.leave()
			KEY_R: if mode == "walk": _home()
			KEY_ESCAPE: Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
			_:
				if mode == "piano" and e.physical_keycode >= KEY_1 and e.physical_keycode <= KEY_8:
					synth.note("piano", [60, 62, 64, 65, 67, 69, 71, 72][e.physical_keycode - KEY_1], -6.0)


func firework(at: Vector3) -> void:
	var p := CPUParticles3D.new()
	var m := SphereMesh.new()
	m.radius = .13
	m.height = .26
	m.radial_segments = 6
	m.rings = 3
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.albedo_color = [Color(2.6, .9, .6), Color(2.4, 1.9, .7), Color(.7, 1.9, 2.4), Color(2.3, .9, 1.9), Color(1.2, 2.3, .9)].pick_random()
	m.material = mat
	p.mesh = m
	p.amount = 110
	p.one_shot = true
	p.explosiveness = 1.0
	p.lifetime = 2.2
	p.spread = 180.0
	p.gravity = Vector3(0, -3.2, 0)
	p.initial_velocity_min = 7.0
	p.initial_velocity_max = 10.0
	p.damping_min = 2.0
	p.damping_max = 3.0
	var c := Curve.new()
	c.add_point(Vector2(0, 1))
	c.add_point(Vector2(1, 0))
	p.scale_amount_curve = c
	p.position = at
	add_child(p)
	p.emitting = true
	var l := OmniLight3D.new()
	l.position = at
	l.light_color = mat.albedo_color.clamp()
	l.omni_range = 60.0
	l.light_energy = 5.0
	add_child(l)
	var t := create_tween()
	t.tween_property(l, "light_energy", 0.0, 1.0)
	t.tween_callback(l.queue_free)
	things.later(2.6, p.queue_free)
	synth.play("boom", -12.0)
