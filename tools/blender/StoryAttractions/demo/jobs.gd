extends "res://games.gd"
## Working sites: flying, cranes, fire hoses, dials, timed trips, and a salvage trade with a purse.
## games.gd runs the turn, the bot and the goals. While s.auto is set the same simple bot plays these too.

const DOLLAR := "$%d"
var cash := 0
var bag := []                                               # [name, value] of parts not yet sold
var owned := {}
var tally := {}
var sunk := false
var rain: CPUParticles3D


func owns(kind: String) -> bool:
	return has_method("_use_" + kind)


func use(t: Dictionary) -> bool:
	if not owns(t.kind):
		return false
	if t.has("lock") and tally.get(t.lock[0], 0) < t.lock[1]:
		s.say(t.get("title", ""), t.lock[2])
	elif cur.is_empty():
		call("_use_" + t.kind, t)
	return true


func label(t: Dictionary) -> String:
	match t.kind:
		"buy": return t.text if t.on else "%s  (%s)" % [t.text, DOLLAR % t.cost]
		"sell": return t.text if bag.is_empty() else "%s  (%s)" % [t.text, DOLLAR % _worth()]
	return super(t)


func purse() -> String:
	return "\nPurse  %s%s" % [DOLLAR % cash, "" if bag.is_empty() else "    Bag  %d" % bag.size()]


func press() -> void:
	match cur.get("kind", ""):
		"crane", "auction": cur.click = true
		_: super()


func key(code: int) -> void:
	if code == KEY_Q and cur.get("kind", "") in ["fly", "crane", "hose", "gauge", "auction"]:
		_end("", false)
	else:
		super(code)


func _end(text: String, won: bool, at = null) -> void:
	for n in cur.get("temp", []):
		n.queue_free()
	if cur.has("fat"):
		s.set_size(s.size)
	for q in cur.get("hid", []):
		N(q[0]).visible = q[1]
	if cur.get("kind", "") == "trip":
		_undo(cur.was)
	if cur.get("kind", "") == "crane" and cur.load != "":
		N(cur.load).transform = R(cur.load)
	super(text, won, at)


func _undo(was: Dictionary) -> void:
	for n in was:
		match was[n][0]:
			"act": s.acts.of(n).act = was[n][1]
			"see": N(n).visible = was[n][1]
			"move": N(n.trim_prefix("@")).transform = R(n.trim_prefix("@"))


func _hide(name: String, show := false) -> void:
	cur.get_or_add("hid", []).append([name, N(name).visible])
	N(name).visible = show


func _temp(mesh: Mesh, colour: Color, lit := true) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	mi.mesh = mesh
	var m := StandardMaterial3D.new()
	m.albedo_color = colour
	if lit:
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mi.material_override = m
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	s.add_child(mi)
	cur.get_or_add("temp", []).append(mi)
	return mi


func _hoop(r: float, t: float, colour: Color) -> MeshInstance3D:
	var m := TorusMesh.new()
	m.inner_radius = r - t
	m.outer_radius = r + t
	m.rings = 28
	m.ring_segments = 6
	return _temp(m, colour)


func _cable() -> MeshInstance3D:
	var m := CylinderMesh.new()
	m.top_radius = .035
	m.bottom_radius = .035
	m.height = 1.0
	m.radial_segments = 5
	return _temp(m, Color("221d28"), false)


func _span(c: MeshInstance3D, a: Vector3, b: Vector3) -> void:
	var d := b - a
	if d.length() > .01:
		var x := d.cross(Vector3.RIGHT if absf(d.normalized().y) > .9 else Vector3.UP).normalized()
		c.global_transform = Transform3D(Basis(x, d, x.cross(d).normalized()), (a + b) * .5)


static func ahead(h: float) -> Vector3:
	return Vector3(-sin(h), 0, -cos(h))


static func _flat(a: Vector3, b: Vector3) -> float:
	return Vector2(a.x - b.x, a.z - b.z).length()


# ------------------------------------------------------------------ every frame
func update(dt: float) -> void:
	super(dt)
	if s.info.has("sea"):
		var under: bool = s.cam.global_position.y < s.info.sea - .1
		if under != sunk:
			sunk = under
			if under:
				s.env.fog_density = .03
				s.env.fog_light_color = Color("1d6f86")
				s.env.fog_light_energy = .55
				s.env.fog_sky_affect = 1.0
			else:
				s.env.fog_density = .0006
				s.env.fog_sky_affect = .1
				s.set_hour(s.hour)
	if rain and rain.visible:
		var eye: Vector3 = s.cam.global_position
		rain.global_position = eye + Vector3(0, 9, 0)
		var q := PhysicsRayQueryParameters3D.create(eye, eye + Vector3(0, 30, 0))
		q.exclude = [s.body.get_rid()]
		rain.emitting = not sunk and s.get_world_3d().direct_space_state.intersect_ray(q).is_empty()


func _use_storm(t: Dictionary) -> void:
	## Rain, a dark sky and a heavier sea, or the lot of it back in its box.
	t.on = not t.on
	if rain == null:
		rain = CPUParticles3D.new()
		var m := BoxMesh.new()
		m.size = Vector3(.015, .55, .015)
		var mat := StandardMaterial3D.new()
		mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		mat.albedo_color = Color("b9d3de")
		m.material = mat
		rain.mesh = m
		rain.amount = 1400
		rain.lifetime = .9
		rain.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
		rain.emission_box_extents = Vector3(13, 1, 13)
		rain.direction = Vector3(.12, -1, 0)
		rain.spread = 2.0
		rain.gravity = Vector3.ZERO
		rain.initial_velocity_min = 17.0
		rain.initial_velocity_max = 21.0
		s.add_child(rain)
	rain.visible = t.on
	s.set_hour(12.0)
	if t.on:
		s.sun.light_energy *= .22
		s.sky.sky_top_color = Color("3b4a58")
		s.sky.sky_horizon_color = Color("7f929b")
		s.env.fog_density = .0035
		s.env.fog_light_color = Color("7f929b")
		for i in 4:
			s.things.later(1.0 + i * 2.6, _flash)
	else:
		s.env.fog_density = .0006
	if s.nodes.has("Sea"):
		var from := .05 if t.on else .5
		s.create_tween().tween_method(func(k): N("Sea").material_override.set_shader_parameter("swell", k), from, .55 - from, 3.0)
	s.synth.play("rumble")
	s.say(t.get("title", ""), t.words if t.on else t.calm)
	s.tick(t.get("tick", ""))


func _flash() -> void:
	var was: float = s.sun.light_energy
	s.sun.light_energy = 3.0
	s.synth.play("boom", -8.0)
	s.things.later(.12, func(): s.sun.light_energy = was)


# ------------------------------------------------------------------ helicopter, submarine, aeroplane
func _use_fly(t: Dictionary) -> void:
	## tasks are [x, y, z, kind, words, node]: ring, lift (hover and winch), fix (stay close), land, touch (runway).
	_begin(t, {"heli": "W S fly   A D turn   Space up   Shift down   Q to stop", "rov": "W S thrust   A D turn   Space up   Shift down   Q to stop", "plane": "A D bank   S climb   W dive   Q to stop"}[t.ride])
	cur.nodes = [t.node]
	for q in t.tasks:
		if q.size() > 5 and q[5] != "":
			cur.nodes.append(q[5])
			_hide(q[5], true)
	for n in t.get("show", []):
		_hide(n, true)
	for n in t.get("away", []):
		_hide(n)
	cur.fat = t.get("fat", [1.3, 2.8])
	s.capsule.radius = cur.fat[0]
	s.capsule.height = cur.fat[1]
	s.body.get_child(0).position.y = cur.fat[1] * .5
	s.body.floor_snap_length = 0.0
	s.body.global_position = s.v3(t.base) + Vector3(0, .05, 0)
	cur.i = 0
	cur.h = deg_to_rad(t.turn)
	cur.v = Vector3.ZERO
	cur.sp = 0.0
	cur.tip = 0.0
	cur.bank = 0.0
	cur.hold = 0.0
	cur.miss = 0
	cur.stuck = 0.0
	cur.note = ""
	cur.far = INF
	s.yaw = 0.0
	s.pitch = 0.0
	cur.hoops = {}
	for i in t.tasks.size():
		var q: Array = t.tasks[i]
		if q[3] == "ring":
			var hoop := _hoop(t.r, .28, Color("5fa08f"))
			var from: Vector3 = s.v3(t.tasks[i - 1]) if i else s.v3(t.base)
			hoop.global_transform = Transform3D(Basis(Quaternion(Vector3.UP, (s.v3(q) - from).normalized())), s.v3(q))
			cur.hoops[i] = hoop
	if t.ride == "rov":
		var l := SpotLight3D.new()
		l.spot_range = 26.0
		l.spot_angle = 38.0
		l.light_energy = 6.0
		l.light_color = Color("fff0c8")
		s.add_child(l)
		cur.lamp = l
		cur.get_or_add("temp", []).append(l)
	else:
		s.synth.play("propeller", -6.0)
	s.say(t.title, t.words)


func _play_fly(dt: float) -> void:
	var t: Dictionary = cur.t
	var b: CharacterBody3D = s.body
	var q: Array = t.tasks[cur.i]
	var goal: Vector3 = s.v3(q)
	var to := goal - b.global_position
	var flat := Vector2(to.x, to.z).length()
	for n in t.get("spin", []):
		N(n[0]).rotate_object_local(s.spin_axis(n[1]), n[2] * dt * clampf(cur.time, 0.0, 1.0))
	if t.ride == "plane":
		_wing(dt, t, b, q, goal, to, flat)
	else:
		_hover(dt, t, b, q, goal, to, flat)
	if cur.is_empty():
		return
	q = t.tasks[cur.i]
	var pos := b.global_position
	var f := ahead(cur.h)
	var x := Basis(Vector3.UP, cur.h)
	if t.ride == "plane":
		x = x * Basis(Vector3.RIGHT, cur.tip) * Basis(Vector3.BACK, -cur.bank)
	else:
		x = x * Basis(Vector3.RIGHT, clampf(-cur.v.dot(f) * .016, -.3, .3)) * Basis(Vector3.BACK, -cur.bank * .25)
	N(t.node).global_transform = Transform3D(x, pos)
	if cur.has("lamp"):
		cur.lamp.global_transform = Transform3D(x * Basis(Vector3.RIGHT, -.18), pos + x * Vector3(0, .8, -1.0))
	marker.visible = q[3] != "ring"
	marker.global_position = s.v3(q) + Vector3(0, 3.2 + .3 * sin(s.clock * 4.0), 0)
	for i in cur.hoops:
		cur.hoops[i].visible = i >= cur.i and i < cur.i + 3
		cur.hoops[i].material_override.albedo_color = Color(1.3, .95, .25) if i == cur.i else Color("5fa08f")
	big.text = q[4]
	small.text = cur.note + "%d of %d   " % [cur.i + 1, t.tasks.size()] + "%d knots   %d m" % [int(cur.v.length() * 1.94), int(absf(pos.y))]
	var back: float = t.get("back", 14.0)
	var look := ahead(cur.h + s.yaw)
	var eye := pos - look * back * cos(s.pitch) + Vector3(0, back * (.34 - sin(s.pitch)), 0)
	if t.ride == "rov":
		eye.y = minf(eye.y, s.info.sea - .6)
	s.cam.global_position = eye if s.cam.global_position.distance_to(eye) > 45.0 else s.cam.global_position.lerp(eye, minf(1.0, dt * 5.0))
	s.cam.look_at(pos + look * back * .4 + Vector3(0, 1.6, 0))


func _up() -> float:
	return 0.0 if s.auto else float(Input.is_physical_key_pressed(KEY_SPACE)) - float(Input.is_physical_key_pressed(KEY_SHIFT) or Input.is_physical_key_pressed(KEY_C))


func _hover(dt: float, t: Dictionary, b: CharacterBody3D, q: Array, goal: Vector3, to: Vector3, flat: float) -> void:
	var kind: String = q[3]
	var rov: bool = t.ride == "rov"
	var m: Vector2 = s._move()
	var up := _up()
	var pos := b.global_position
	if s.auto:                                              # climb, cross over, come down
		var y: float = goal.y + {"lift": 8.0, "fix": .4, "land": -.2}.get(kind, 0.0)
		var high: float = maxf(t.get("cruise", y), y) if flat > 7.0 else y
		up = clampf((high - pos.y) * .5, -1, 1)
		var off := wrapf(atan2(-to.x, -to.z) - cur.h, -PI, PI)
		if flat > 1.2:
			m.x = clampf(-off * 2.5, -1, 1)
			if absf(off) < .5 and (flat < 7.0 or pos.y > high - 5.0):
				m.y = -clampf(flat * .05, .1, 1.0)
	cur.h -= m.x * dt * 1.5
	cur.bank = lerpf(cur.bank, m.x, dt * 3.0)
	var want := ahead(cur.h) * -m.y * (5.5 if rov else 19.0) + Vector3(0, up * (3.0 if rov else 8.0), 0)
	if cur.time < 1.0:
		want = Vector3.ZERO
	cur.v = cur.v.lerp(want, minf(1.0, dt * (1.8 if rov else 1.5)))
	b.velocity = cur.v
	b.move_and_slide()
	cur.v = b.velocity
	var out: Vector3 = (b.global_position - s.v3(t.base)) * Vector3(1, 0, 1)
	b.global_position -= out - out.limit_length(t.get("limit", 220.0))
	if rov:
		b.global_position.y = minf(b.global_position.y, s.info.sea - 1.6)
	cur.note = ""
	var done := false
	match kind:
		"lift":
			var h := pos.y - goal.y
			if flat < 5.0 and h > 2.5 and h < 18.0 and cur.v.length() < 5.0:
				cur.hold += dt / 3.0
				cur.note = "Winching  %d%%   " % int(cur.hold * 100.0)
			else:
				cur.hold = maxf(0.0, cur.hold - dt * .3)
				cur.note = "Hover above the marker   " if flat < 12.0 else ""
			if not cur.has("rope"):
				cur.rope = _cable()
			cur.rope.visible = cur.hold > 0.0
			var who := N(q[5])
			who.global_position = R(q[5]).origin.lerp(b.global_position + Vector3(0, -.8, 0), smoothstep(0.0, 1.0, cur.hold))
			_span(cur.rope, b.global_position + Vector3(0, .4, 0), who.global_position + Vector3(0, 1.4, 0))
			done = cur.hold >= 1.0
			if done:
				cur.rope.visible = false
				who.visible = false
		"fix":
			if to.length() < 4.2:
				cur.hold += dt / 2.4
				cur.note = "Working  %d%%   " % int(cur.hold * 100.0)
			done = cur.hold >= 1.0
			if done and q.size() > 5 and q[5] != "":
				N(q[5]).visible = false
		"land":
			done = flat < 5.0 and absf(to.y) < .9 and cur.v.length() < 3.0
		"ring":
			done = to.length() < t.r
	if done:
		_next_task()


func _wing(dt: float, t: Dictionary, b: CharacterBody3D, q: Array, goal: Vector3, to: Vector3, flat: float) -> void:
	var m: Vector2 = s._move()
	var ground := b.is_on_floor()
	var last: bool = q[3] == "touch"
	if s.auto:
		var off := wrapf(atan2(-to.x, -to.z) - cur.h, -PI, PI)
		m = Vector2(clampf(-off * 2.4, -1, 1), clampf((atan2(to.y, flat) - cur.tip) * 5.0, -1, 1))
		if last and ground:
			m = Vector2.ZERO
	var p := b.global_position
	var strip: Array = t.strip
	var on_strip: bool = p.x > strip[0] and p.x < strip[1] and -p.z > strip[2] and -p.z < strip[3]
	if ground:
		cur.bank = lerpf(cur.bank, 0.0, dt * 4.0)
		if last:
			cur.sp = move_toward(cur.sp, 0.0, dt * 13.0)
			cur.tip = 0.0
			cur.h -= m.x * dt * .3
			if cur.sp < .5:
				if on_strip:
					_next_task()
					return
				cur.sp = 24.0
				cur.tip = .2
				s.say(t.title, "That was a field. A nice one. The runway is the long grey thing.")
		else:
			cur.sp = minf(cur.sp + dt * 8.5, 34.0)
			cur.h -= m.x * dt * .4
			cur.tip = maxf(0.0, cur.tip + m.y * dt * .8) if cur.sp > 21.0 else 0.0
			if cur.sp > 30.0:                               # she leaves when she is ready
				cur.tip = maxf(cur.tip, .12)
	else:
		cur.bank = lerpf(cur.bank, m.x * .9, minf(1.0, dt * 2.6))
		cur.h -= cur.bank * dt * .85
		cur.tip = clampf(cur.tip + m.y * dt * .75, -.6, .55)
		if m.y == 0.0:
			cur.tip = lerpf(cur.tip, 0.0, dt * .8)
		cur.sp = clampf(move_toward(cur.sp, 33.0 - cur.tip * 16.0, dt * 6.0), 20.0, 44.0)
	var dir := Basis(Vector3.UP, cur.h) * Basis(Vector3.RIGHT, cur.tip) * Vector3.FORWARD
	b.velocity = dir * cur.sp + (Vector3(0, -2.0, 0) if ground and cur.tip <= 0.0 else Vector3.ZERO)
	b.move_and_slide()
	cur.v = (b.global_position - p) / dt
	cur.stuck = cur.stuck + dt if cur.sp > 12.0 and cur.v.length() < cur.sp * .55 else 0.0
	if b.is_on_floor() and not ground and not last:
		cur.tip = .12
		s.synth.play("clunk")
	var home: Vector3 = s.v3(t.base)
	if _flat(b.global_position, home) > t.limit or cur.stuck > .25:   # back on course, pointing the right way
		var at: Vector3 = (s.v3(t.tasks[cur.i - 1]) if cur.i else home) + Vector3(0, 3, 0)
		b.global_position = at
		cur.h = atan2(-(goal - at).x, -(goal - at).z)
		cur.tip = 0.0
		cur.sp = 30.0
		cur.stuck = 0.0
		cur.far = INF
		s.say(t.title, t.oops)
		return
	if q[3] == "ring":                                      # crossing the ring's plane counts, hit or miss
		var d: Vector3 = cur.hoops[cur.i].global_basis.y
		var side := b.global_position + Vector3(0, 1, 0) - goal
		if side.dot(d) > 0.0 and cur.far <= 0.0 and side.length() < 60.0:
			if side.length() > t.r:
				cur.miss += 1
				s.synth.play("buzz", -14.0)
			_next_task()
			return
		cur.far = side.dot(d)


func _next_task() -> void:
	var t: Dictionary = cur.t
	cur.i += 1
	cur.hold = 0.0
	cur.far = INF
	if cur.i < t.tasks.size():
		s.synth.play("chime", -10.0)
		return
	var rings: int = cur.hoops.size()
	var won: bool = rings == 0 or cur.miss * 5 <= rings * 2
	_end(t.cheer[0 if won else 1].replace("%time", str(int(cur.time))).replace("%hit", str(rings - cur.miss)), won, s.v3(t.exit))


# ------------------------------------------------------------------ cranes
func _use_crane(t: Dictionary) -> void:
	## Slew, reach, drop the hook. loads go to spots in any order. tops are the heights of their lifting eyes.
	_begin(t, "A D swing   W S reach   E hook or release   Q to stop")
	for n in t.loads:
		N(n).transform = R(n)
		N(n).visible = true
	cur.a = deg_to_rad(t.get("turn", 0.0))
	cur.r = (t.span[0] + t.span[1]) * .5
	cur.y = t.carry
	cur.state = "free"
	cur.gone = []
	cur.load = ""
	cur.click = false
	cur.wait = 1.0
	cur.pos = s.v3(t.base) + ahead(cur.a) * cur.r
	cur.rope = _cable()
	cur.ring = _hoop(1.5, .09, Color(1.3, .95, .25))
	s.pitch = 0.0
	s.say(t.title, t.words)


func _play_crane(dt: float) -> void:
	var t: Dictionary = cur.t
	var m: Vector2 = s._move()
	var base: Vector3 = s.v3(t.base)
	var near := ""
	var best := INF
	for n in t.loads:
		if not n in cur.gone and n != cur.load:
			var d := _flat(N(n).global_position, cur.pos)
			if d < best:
				best = d
				near = n
	var spot: Vector3 = s.v3(t.spots[cur.gone.size()])
	var aim: Vector3 = spot if cur.load != "" else N(near).global_position
	cur.wait -= dt
	if s.auto and cur.wait < 0.0:
		var d := (aim - base) * Vector3(1, 0, 1)
		var off := wrapf(atan2(-d.x, -d.z) - cur.a, -PI, PI)
		m = Vector2(clampf(-off * 6.0, -1, 1), -clampf((d.length() - cur.r) * .6, -1, 1))
		if cur.state in ["free", "carry"] and _flat(aim, cur.pos) < .7:
			cur.click = true
			cur.wait = .8
	if cur.state in ["free", "carry"]:
		cur.a -= m.x * dt * .55
		cur.r = clampf(cur.r - m.y * dt * 7.0, t.span[0], t.span[1])
	var tip: Vector3 = base + ahead(cur.a) * cur.r
	if cur.state != "down":
		cur.pos = cur.pos.lerp(tip, minf(1.0, dt * 3.2))     # the hook swings behind the jib
	match cur.state:
		"free", "carry":
			cur.y = move_toward(cur.y, t.carry, dt * 8.0)
			if cur.click:
				if _flat(aim, cur.pos) < 2.6:
					cur.state = "down"
					s.synth.play("servo", -10.0)
				else:
					s.say(t.title, "Not over it yet. Line the ring up with the marker.", 1.6)
		"down":
			var i: int = t.loads.find(cur.load if cur.load != "" else near)
			var floor_y: float = aim.y + t.tops[i]
			cur.pos = cur.pos.lerp(aim, minf(1.0, dt * 3.0))
			cur.y = move_toward(cur.y, floor_y, dt * 8.0)
			if absf(cur.y - floor_y) < .05:
				s.synth.play("clunk")
				if cur.load == "":
					cur.load = near
					cur.state = "carry"
				else:
					N(cur.load).global_position = spot
					cur.gone.append(cur.load)
					cur.load = ""
					cur.state = "free"
					if cur.gone.size() >= t.loads.size():
						_end(t.cheer, true)
						return
	cur.click = false
	var hook := Vector3(cur.pos.x, cur.y, cur.pos.z)
	if cur.load != "":
		N(cur.load).global_position = hook - Vector3(0, t.tops[t.loads.find(cur.load)], 0)
	var lift := acos(clampf(cur.r / t.jib, 0.0, 1.0))
	N(t.node).rotation.y = cur.a
	N(t.boom).rotation.x = lift
	N(t.hook).global_position = hook
	_span(cur.rope, tip + Vector3(0, t.jib * sin(lift), 0), hook)
	cur.ring.global_position = Vector3(cur.pos.x, aim.y + .35, cur.pos.z)
	marker.visible = true
	marker.global_position = aim + Vector3(0, 4.2 + .3 * sin(s.clock * 4.0), 0)
	big.text = "%d of %d" % [cur.gone.size(), t.loads.size()]
	small.text = "Take it to the marker" if cur.load != "" else "Pick up the next one"
	var eye := base + Vector3(0, t.get("eye", 7.0), 0) + ahead(cur.a) * 3.4 + ahead(cur.a - PI * .5) * 3.6
	s.cam.global_position = eye if s.cam.global_position.distance_to(eye) > 12.0 else s.cam.global_position.lerp(eye, minf(1.0, dt * 6.0))
	s.cam.look_at(Vector3(cur.pos.x, lerpf(aim.y, cur.y, .25), cur.pos.z))


# ------------------------------------------------------------------ fire
func _use_hose(t: Dictionary) -> void:
	_begin(t, "Aim the water at the base of each fire   Q to stop")
	_stand(t)
	cur.life = []
	for n in t.nodes:
		_hide(n, true)
		cur.life.append(1.0)
	var p := CPUParticles3D.new()
	var m := SphereMesh.new()
	m.radius = .075
	m.height = .15
	m.radial_segments = 5
	m.rings = 3
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.albedo_color = Color("d5ecf2")
	m.material = mat
	p.mesh = m
	p.amount = 420
	p.lifetime = 1.8
	p.local_coords = false
	p.direction = Vector3.FORWARD
	p.spread = 2.2
	p.gravity = Vector3(0, -9.8, 0)
	p.initial_velocity_min = 23.0
	p.initial_velocity_max = 25.0
	p.scale_amount_min = .7
	p.scale_amount_max = 1.5
	var grow := Curve.new()                                 # a tight jet that opens out
	grow.add_point(Vector2(0, .12))
	grow.add_point(Vector2(.25, .6))
	grow.add_point(Vector2(1, 1))
	p.scale_amount_curve = grow
	s.add_child(p)
	cur.water = p
	cur.temp = [p]
	cur.sound = 0.0
	s.say(t.title, t.words)
	s.synth.play("bell", -10.0)


func _play_hose(dt: float) -> void:
	var t: Dictionary = cur.t
	var left := 0
	if s.auto:
		for i in t.nodes.size():
			if cur.life[i] > 0.0:
				var d: Vector3 = s.v3(t.ends[i]) - (s.body.global_position + Vector3(0, 1.4, 0))
				var T := d.length() / 24.0
				d.y += 4.9 * T * T
				s.yaw = lerp_angle(s.yaw, atan2(-d.x, -d.z), dt * 5.0)
				s.pitch = lerpf(s.pitch, atan2(d.y, Vector2(d.x, d.z).length()), dt * 5.0)
				break
	_eye(dt)
	if t.has("hold"):
		_carry(t.hold, Vector3(.22, -.3, -.5))
	var x: Transform3D = s.cam.global_transform
	cur.water.global_transform = x * Transform3D(Basis(), Vector3(.2, -.25, -1.1))
	cur.sound -= dt
	if cur.sound <= 0.0:
		cur.sound = 1.4
		s.synth.play("water", -12.0)
	var p := x * Vector3(0, -.1, -1.0)
	var v := -x.basis.z * 24.0
	var hit := {}
	for k in 36:
		p += v * .05
		v.y -= .49
		for i in t.nodes.size():
			if cur.life[i] > 0.0 and p.distance_to(s.v3(t.ends[i])) < t.get("r", 1.7):
				hit[i] = true
	for i in t.nodes.size():
		if cur.life[i] <= 0.0:
			continue
		cur.life[i] += -dt / 1.9 if hit.has(i) else (dt * .05 if cur.life[i] < 1.0 else 0.0)
		var n := N(t.nodes[i])
		if cur.life[i] <= 0.0:
			n.visible = false
			burst(s.v3(t.ends[i]), ["cfe9ef", "b6b1a8"], 50, .16, 4.0)
			s.synth.play("whoosh")
		else:
			left += 1
			var k: float = .3 + .7 * cur.life[i]
			n.scale = Vector3(k, k * (1.0 + .12 * sin(s.clock * 11.0 + i)), k)
	big.text = "%d burning" % left
	small.text = "%d seconds" % int(cur.time)
	if left == 0:
		_end(t.cheer % int(cur.time), true)


# ------------------------------------------------------------------ keep the needle in the green
func _use_gauge(t: Dictionary) -> void:
	_begin(t, "W up   S down   keep the needle in the green   Q to stop")
	cur.v_at = .35
	cur.push = 0.0
	cur.good = 0.0
	s.yaw = deg_to_rad(t.get("turn", rad_to_deg(s.yaw)))
	s.say(t.title, t.words)


func _play_gauge(dt: float) -> void:
	var t: Dictionary = cur.t
	var m: Vector2 = s._move()
	var mid := .5 + .26 * sin(cur.time * .55) * minf(1.0, cur.time * .2)
	if s.auto:
		m.y = -clampf((mid - cur.v_at) * 9.0 - cur.push * 2.0, -1, 1)
	cur.mid = mid
	cur.push += dt * (-m.y * 1.5 + .7 * sin(cur.time * 2.3) * sin(cur.time * .9) - cur.push * 1.1)
	cur.v_at = clampf(cur.v_at + cur.push * dt, 0.0, 1.0)
	var ok: bool = absf(cur.v_at - mid) < t.get("width", .11)
	cur.good = clampf(cur.good + (dt if ok else -dt * .5), 0.0, t.need)
	for q in t.get("spin", []):
		N(q[0]).rotate_object_local(s.spin_axis(q[1]), q[2] * dt * (.3 + cur.good / t.need))
	for q in t.get("sink", []):                             # drill pipe going down, a little at a time
		N(q[0]).position = R(q[0]).origin + s.v3(q[1]) * (cur.good / t.need)
	_eye(dt)
	big.text = t.dial
	small.text = "%d%%" % int(100.0 * cur.good / t.need)
	board.queue_redraw()
	if cur.good >= t.need:
		for q in t.get("fx", []):
			_step(t, [0, "fx", q[0], q[1]], {})
		for n in t.get("show", []):
			N(n).visible = true
			s.things.later(9.0, func(): N(n).visible = false)
		for q in t.get("sink", []):
			s.things.later(6.0, func(): N(q[0]).transform = R(q[0]))
		if t.has("tally"):
			tally[t.tally] = 1
		_end(t.cheer, true)


func _paint() -> void:
	super()
	if cur.get("kind", "") != "gauge" or not cur.has("mid"):
		return
	var w := board.size.x * .5
	var y := board.size.y * .66
	var H := 260.0
	var at := func(v): return y - H * v
	board.draw_rect(Rect2(w - 190, y - H - 14, 84, H + 28), Color("1a3958e0"))
	var wide: float = cur.t.get("width", .11)
	board.draw_rect(Rect2(w - 180, y - H, 34, H), Color("536663"))
	board.draw_rect(Rect2(w - 180, at.call(cur.mid + wide), 34, H * wide * 2.0), Color("7fb05a"))
	board.draw_rect(Rect2(w - 186, at.call(cur.v_at) - 3, 46, 6), Color("f7f1dc"))
	board.draw_rect(Rect2(w - 134, y - H, 16, H), Color("141b24"))
	var k: float = cur.good / cur.t.need
	board.draw_rect(Rect2(w - 134, y - H * k, 16, H * k), Color("eba952"))


# ------------------------------------------------------------------ going for a ride
func _use_trip(t: Dictionary) -> void:
	## node follows pts by time. steps are the same cues a staged scene uses.
	_begin(t, "Look around")
	cur.nodes = [t.node]
	cur.was = {}
	cur.todo = t.get("steps", []).duplicate()
	cur.way = {"p": PackedVector3Array(t.pts.map(func(a): return s.v3(a))), "time": t.time}
	for n in t.get("show", []):
		_hide(n, true)
	for n in t.get("away", []):
		_hide(n)
	s.yaw = 0.0
	s.pitch = t.get("tilt", 0.0)
	s.synth.play(t.get("sound", "whoosh"))
	if t.has("words"):
		s.say(t.get("title", ""), t.words)


func _play_trip(dt: float) -> void:
	var t: Dictionary = cur.t
	var n := N(t.node)
	var a: Array = s.along(cur.way, minf(cur.time, t.time[-1]))
	var x := n.global_basis.orthonormalized() if t.get("face", false) else R(t.node).basis.orthonormalized()
	if t.get("face", false):
		var d: Vector3 = a[1] * (Vector3(1, 0, 1) if t.get("level", false) else Vector3.ONE)
		if d.length() > .01 and absf(d.normalized().y) < .98:
			x = x.slerp(Basis.looking_at(d.normalized(), Vector3.UP), minf(1.0, dt * 3.5))
	n.global_transform = Transform3D(x, a[0])
	for q in t.get("spin", []):
		N(q[0]).rotate_object_local(s.spin_axis(q[1]), q[2] * dt)
	while cur.todo and cur.time >= cur.todo[0][0]:
		_step(t, cur.todo.pop_front(), cur.was)
	s.body.global_position = a[0]
	var out: Array = t.get("out", [])
	if out:
		var eye: Vector3 = n.global_transform * s.v3(out)
		s.cam.global_position = eye if s.cam.global_position.distance_to(eye) > 25.0 else s.cam.global_position.lerp(eye, minf(1.0, dt * 4.0))
		s.cam.look_at(n.global_position + Vector3(0, 1, 0))
	else:
		s.cam.global_position = n.global_transform * s.v3(t.seat)
		var f := -n.global_basis.z
		s.cam.rotation = Vector3(s.pitch, atan2(-f.x, -f.z) + s.yaw, 0)
	if cur.time >= t.time[-1]:
		s.yaw = deg_to_rad(t.get("face_after", 0.0))
		_end(t.cheer, true, s.v3(t.exit))


# ------------------------------------------------------------------ the salvage trade
func _worth() -> int:
	return bag.reduce(func(a, q): return a + int(q[1]), 0)


func _add(name: String, t: Dictionary) -> void:
	tally[name] = tally.get(name, 0) + 1
	if tally[name] >= t.get("need", 1):
		s.tick(t.get("tick", ""))


func _use_strip(t: Dictionary) -> void:
	if t.on:
		s.say("", "Picked clean. Give it a minute and something else will come loose.")
		return
	t.on = true
	s.synth.play("rattle")
	var n := N(t.node)
	var r := R(t.node)
	s.create_tween().tween_method(func(k):
		n.transform = Transform3D(r.basis.scaled(Vector3.ONE * (1.0 - .9 * smoothstep(.7, 1.0, k))), r.origin + Vector3(.03 * sin(k * 60.0), k * k * .5, 0)), 0.0, 1.0, 1.1)
	s.things.later(1.15, func():
		n.visible = false
		n.transform = r
		bag.append([t.part, t.value])
		s.synth.play("chime", -12.0)
		s.say("", "%s. %s Worth %s at the counter." % [t.part, t.get("words", ""), DOLLAR % t.value])
		_add("strip", t)
		s._count())
	s.things.later(90.0, func():
		n.visible = true
		t.on = false)


func _use_sell(t: Dictionary) -> void:
	if bag.is_empty():
		s.say(t.title, t.empty)
		return
	var sum := _worth()
	cash += sum
	s.say(t.title, t.words % [bag.size(), DOLLAR % sum])
	bag.clear()
	s.synth.play("coin")
	s._count()
	s.tick(t.get("tick", ""))


func _use_buy(t: Dictionary) -> void:
	if t.on:
		s.say(t.title, "Sold. To you, as it happens.")
		return
	if cash < t.cost:
		s.synth.play("buzz", -14.0)
		s.say(t.title, "That is %s and you have %s. Unbolt something in the yard and sell it at the counter." % [DOLLAR % t.cost, DOLLAR % cash])
		return
	t.on = true
	cash -= int(t.cost)
	owned[t.item] = true
	if t.has("node"):
		N(t.node).visible = false
	s.synth.play("coin")
	s.say(t.title, t.words)
	s._count()
	s.tick(t.get("tick", ""))


func _use_find(t: Dictionary) -> void:
	## Lying about, free to whoever spots it. "set" groups several into one goal.
	if t.on:
		s.say("", "You have already had a good rummage here.")
		return
	t.on = true
	var g: String = t.get("set", t.item)
	owned[t.item] = true
	N(t.node).visible = false
	s.synth.play("chime")
	s.say(t.get("title", ""), t.words)
	_add(g, t)


func _use_fit(t: Dictionary) -> void:
	if t.on:
		s.say("", "Already on, and tight.")
		return
	if not owned.has(t.item):
		s.say(t.get("title", ""), t.hint)
		return
	t.on = true
	N(t.node).visible = true
	s.synth.play("rattle")
	s.things.later(.6, func(): s.synth.play("clunk"))
	burst(s.v3(t.at) + Vector3(0, .4, 0), ["ffd98a", "ffae5c"], 30, .04, 4.0)
	s.say(t.get("title", ""), t.words)
	_add("fit", t)


func _use_auction(t: Dictionary) -> void:
	if t.on:
		s.say(t.title, "Nothing else under the hammer today. You cleaned us out.")
		return
	_begin(t, "E to bid   Q to leave")
	cur.price = int(t.start)
	cur.mine = false
	cur.click = false
	cur.quiet = 0.0
	cur.top = t.value * randf_range(.45, .8)
	s.say(t.title, t.words)


func _play_auction(dt: float) -> void:
	var t: Dictionary = cur.t
	_eye(dt)
	cur.quiet += dt
	big.text = DOLLAR % cur.price + ("   yours" if cur.mine else "   theirs")
	small.text = ["", "Going once", "Going twice"][clampi(int(cur.quiet / 1.3), 0, 2)]
	if s.auto and not cur.mine and cur.quiet > .5:
		cur.click = true
	if cur.click and not cur.mine and cur.time > 1.0:
		var p: int = cur.price + int(t.step)
		if p > cash:
			s.synth.play("buzz", -14.0)
			s.say(t.title, "You have %s. The room looks at its shoes on your behalf." % (DOLLAR % cash), 2.0)
		else:
			cur.price = p
			cur.mine = true
			cur.quiet = 0.0
			s.synth.play("clunk", -8.0)
	elif cur.mine and cur.quiet > 1.1 and cur.quiet < 1.3 and cur.price + t.step <= cur.top:
		cur.price += int(t.step)
		cur.mine = false
		cur.quiet = 0.0
		s.synth.play("coin", -14.0)
		s.say(t.rival, t.taunts[int(cur.price / t.step) % t.taunts.size()], 2.0)
	cur.click = false
	if cur.quiet < 3.9:
		return
	s.synth.play("stamp", 0.0)
	if not cur.mine:
		_end("Sold to the gentleman in the hat. The lot comes up again in a moment, as it always does.", false)
		return
	cash -= cur.price
	owned[t.item] = true
	t.on = true
	s._count()
	N(t.node).visible = false
	_end(t.cheer % (DOLLAR % cur.price), true)
