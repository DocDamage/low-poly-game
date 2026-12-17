extends RefCounted
## Controls that take over for a while: courses, jousts, duels, shooting, quizzes, rhythm, staged scenes,
## and the rooms that bend the rules. While s.auto is set, a simple bot plays, so the checks can finish each one.

const LANES := ["A", "S", "W", "D"]
var s: Node3D                                               # site.gd
var cur := {}                                               # the game in progress
var layer: CanvasLayer
var big: Label
var small: Label
var board: Control
var marker: MeshInstance3D
var zone_in := {}
var sets := {}
var lean := Vector3.ZERO
var feeds := []
var snows := []


func _init(site: Node3D) -> void:
	s = site
	layer = CanvasLayer.new()
	s.add_child(layer)
	board = Control.new()
	board.set_anchors_preset(Control.PRESET_FULL_RECT)
	board.mouse_filter = Control.MOUSE_FILTER_IGNORE
	board.draw.connect(_paint)
	layer.add_child(board)
	big = _line(34, 108, Color("f7f1dc"))
	small = _line(21, 156, Color("ffd98a"))
	marker = MeshInstance3D.new()
	var cone := CylinderMesh.new()
	cone.top_radius = .55
	cone.bottom_radius = 0.0
	cone.height = 1.1
	cone.radial_segments = 5
	marker.mesh = cone
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.albedo_color = Color(1.3, .95, .25)
	marker.material_override = mat
	marker.visible = false
	s.add_child(marker)
	for t in s.lay.things:
		if t.kind == "feed":
			_make_feed(t)
		if t.has("snow"):
			_make_snow(t)
		if t.kind == "drum":
			for m in _meshes(N(t.node)):
				m.create_trimesh_collision()
		if t.kind in ["shoot", "joust", "duel"] and t.has("hold"):
			N(t.hold).visible = false
			for m in _meshes(N(t.hold)):
				m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if t.kind == "shoot":
			N(t.node).visible = false
		if t.kind in ["carve", "dress", "maybe"]:
			for i in t.nodes.size():
				N(t.nodes[i]).visible = i == 0


func _line(size: int, y: int, c: Color) -> Label:
	var l := Label.new()
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", c)
	l.add_theme_color_override("font_outline_color", Color("1a3958"))
	l.add_theme_constant_override("outline_size", 10)
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.set_anchors_preset(Control.PRESET_TOP_WIDE)
	l.offset_top = y
	layer.add_child(l)
	return l


func N(name: String) -> Node3D:
	return s.nodes[name]


func R(name: String) -> Transform3D:
	return s.rest[name]


func _meshes(n: Node) -> Array:
	return ([n] if n is MeshInstance3D else []) + n.find_children("*", "MeshInstance3D", true, false)


func label(t: Dictionary) -> String:
	return t.off if t.get("on", false) and t.has("off") else t.text


func prompt() -> String:
	return cur.get("help", "")


func _begin(t: Dictionary, help: String) -> void:
	cur = {"t": t, "kind": t.kind, "help": help, "time": 0.0, "back": s.body.global_position}
	s.mode = "game"
	s.body.velocity = Vector3.ZERO


func _stand(t: Dictionary) -> void:
	s.body.global_position = s.v3(t.at) - Vector3(0, 1.0, 0)
	s.yaw = deg_to_rad(t.get("turn", 0.0))
	s.pitch = 0.0


func _end(text: String, won: bool, at = null) -> void:
	if cur.is_empty():
		return
	var t: Dictionary = cur.t
	if t.has("hold"):
		N(t.hold).visible = false
	marker.visible = false
	if cur.kind == "course":
		for n in [t.node, t.get("rider", t.node)]:
			N(n).visible = not n in s.lay.hidden
	big.text = ""
	small.text = ""
	if cur.has("nodes"):
		for n in cur.nodes:
			N(n).transform = R(n)
	if at != null:
		s.body.global_position = at
	elif cur.has("back"):
		s.body.global_position = cur.back
	if cur.has("man"):
		cur.man.erase("held")
		for j in cur.man.j:
			cur.man.j[j].transform = cur.man.rest[j]
	s.body.velocity = Vector3.ZERO
	s.body.up_direction = Vector3.UP
	s.body.floor_snap_length = .4 * s.size
	cur = {}
	board.queue_redraw()
	s.mode = "walk"
	if text != "":
		s.say(t.get("title", ""), text, 6.0)
	elif t.kind == "quiz":
		s.say("", "")
	if won:
		s.synth.play("fanfare", -10.0)
		s.tick(t.get("tick", ""))


func press() -> void:
	## E or a click while a game is running.
	match cur.get("kind", ""):
		"shoot": _loose()
		"duel": cur.click = true
		"rhythm": _end("You bow out early. The band shrugs.", false)
		"course": _end("You call it a day.", false, s.v3(cur.t.exit))


func key(code: int) -> void:
	var kind: String = cur.get("kind", "")
	if kind == "quiz" and code >= KEY_1 and code <= KEY_4:
		_answer(code - KEY_1)
	elif kind == "rhythm":
		var k: int = [KEY_A, KEY_S, KEY_W, KEY_D].find(code)
		if k < 0:
			k = [KEY_LEFT, KEY_DOWN, KEY_UP, KEY_RIGHT].find(code)
		if k >= 0:
			_strum(k)
	elif code == KEY_Q and kind in ["shoot", "duel", "quiz"]:
		_end("", false)


func _eye(dt: float, high := 1.5) -> void:
	var eye: Vector3 = s.body.global_position + Vector3(0, high, 0)
	s.cam.global_position = eye if s.cam.global_position.distance_to(eye) > 3.0 else s.cam.global_position.lerp(eye, minf(1.0, dt * 20.0))
	s.cam.rotation = Vector3(s.pitch, s.yaw, 0)


func _carry(name: String, offset: Vector3, tilt := Vector3.ZERO) -> void:
	var n := N(name)
	n.visible = true
	n.global_transform = s.cam.global_transform * Transform3D(Basis.from_euler(tilt), offset)


# ------------------------------------------------------------------ every frame, whatever the mode
func update(dt: float) -> void:
	for q in s.info.get("attach", []):                      # riders sit on their horses
		N(q[0]).transform = N(q[1]).transform * (R(q[1]).affine_inverse() * R(q[0]))
	for r in s.runs:
		if r.kind == "watch":
			for name in r.nodes:
				var n := N(name)
				var d: Vector3 = s.cam.global_position - n.global_position
				if d.length() < 22.0:
					n.rotation.y = lerp_angle(n.rotation.y, atan2(-d.x, -d.z) + deg_to_rad(r.get("add", 0.0)), minf(1.0, dt * 4.0))
		elif r.kind == "shy":
			_shy(r, dt)
	var want := Vector3.ZERO
	var zones: Array = s.lay.get("zones", [])
	for i in zones.size():
		var z: Dictionary = zones[i]
		if not inside(z, s.body.global_position + Vector3(0, .2 * s.size, 0)):
			zone_in.erase(i)
			continue
		match z.kind:
			"lean": want = s.v3(z.by).normalized() * deg_to_rad(z.deg)
			"sway": want = s.v3(z.by).normalized() * deg_to_rad(z.deg) * sin(s.clock * 1.1)
			"shift":
				if s.mode == "walk":
					s.body.global_position += s.v3(z.by)
					s.cam.global_position += s.v3(z.by)
					z.n = z.get("n", 0) + 1
					if z.has("words") and z.n % int(z.get("every", 1)) == 0:
						s.say("", z.words[mini(z.n / int(z.get("every", 1)) - 1, z.words.size() - 1)])
					if z.n >= z.get("need", 1):
						s.tick(z.get("tick", ""))
					return
			"leap":
				if not zone_in.has(i) and s.body.velocity.y < -5.0:
					s.synth.play("whoosh")
					s.body.velocity.y = 4.5
					s.say(z.get("title", ""), z.words[z.get("n", 0) % z.words.size()])
					z.n = z.get("n", 0) + 1
					s.tick(z.get("tick", ""))
			"enter":
				if not zone_in.has(i):
					if z.has("words"):
						s.say("", z.words)
					s.tick(z.get("tick", ""))
		zone_in[i] = true
	for q in snows:
		q[1].emitting = q[0].on
	lean = lean.lerp(want, minf(1.0, dt * 3.0))
	for f in feeds:
		f.age += 1
		var near: bool = s.cam.global_position.distance_to(f.at) < 22.0
		f.view.render_target_update_mode = SubViewport.UPDATE_ONCE if near and f.age % 3 == 0 else SubViewport.UPDATE_DISABLED


func _make_snow(t: Dictionary) -> void:
	## t.snow is [x, y, z, half width, half depth] of the cloud, in Blender coordinates.
	var p := CPUParticles3D.new()
	var m := BoxMesh.new()
	m.size = Vector3(.09, .09, .09)
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.albedo_color = Color(1.1, 1.12, 1.15)
	m.material = mat
	p.mesh = m
	p.amount = 5000
	p.lifetime = 11.0
	p.preprocess = 8.0
	p.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	p.emission_box_extents = Vector3(t.snow[3], 7, t.snow[4])
	p.direction = Vector3.DOWN
	p.spread = 14.0
	p.gravity = Vector3.ZERO
	p.initial_velocity_min = 2.2
	p.initial_velocity_max = 3.4
	p.position = s.v3(t.snow)
	p.emitting = false
	s.add_child(p)
	snows.append([t, p])


func _shy(r: Dictionary, dt: float) -> void:
	## Furniture that would rather you did not.
	var n := N(r.node)
	var home: Vector3 = R(r.node).origin
	var d: Vector3 = n.position - s.body.global_position
	d.y = 0.0
	var go := Vector3.ZERO
	if d.length() < r.reach and absf(s.body.global_position.y - home.y) < 1.0:
		go = d.normalized() * 2.9 * dt
	elif n.position.distance_to(home) > .05:
		go = (home - n.position).limit_length(dt * .8)
	var p := n.position + go
	p.x = clampf(p.x, home.x - r.size[0], home.x + r.size[0])
	p.z = clampf(p.z, home.z - r.size[1], home.z + r.size[1])
	n.rotation.y += n.position.distance_to(p) * 1.6
	n.position = p


func inside(z: Dictionary, p: Vector3) -> bool:
	var f: Array = z.frame
	var d := Vector3(p.x - f[0][3], -p.z - f[1][3], p.y - f[2][3])
	var b: Array = z.box
	for k in 3:
		var q: float = f[0][k] * d.x + f[1][k] * d.y + f[2][k] * d.z
		if q < b[k * 2] or q > b[k * 2 + 1]:
			return false
	return true


func play(dt: float) -> void:
	## The running game. Called by site.gd while mode is "game".
	if cur.is_empty():
		s.mode = "walk"
		return
	cur.time += dt
	call("_play_" + cur.kind, dt)


# ------------------------------------------------------------------ bows, snowballs, pies
func _use_shoot(t: Dictionary) -> void:
	_begin(t, "Aim and click   Q to stop")
	_stand(t)
	cur.left = int(t.ammo)
	cur.score = 0
	cur.wait = .6
	cur.hit = {}
	cur.stuck = []
	for n in t.get("nodes", []):
		N(n).transform = R(n)
	s.say(t.get("title", ""), t.words)


func _play_shoot(dt: float) -> void:
	var t: Dictionary = cur.t
	if s.auto and not cur.has("fly") and cur.wait <= 0.0:
		for i in t.ends.size():
			if not cur.hit.has(i) or not t.has("nodes"):
				var c: Vector3 = s.v3(t.ends[i])
				var eye: Vector3 = s.body.global_position + Vector3(0, 1.5, 0)
				var T := eye.distance_to(c) / float(t.speed)
				var d := c + Vector3(0, .5 * t.drop * T * T, 0) - eye
				s.yaw = atan2(-d.x, -d.z)
				s.pitch = atan2(d.y, Vector2(d.x, d.z).length())
				break
	_eye(dt)
	if not s.auto:
		s.cam.rotation += Vector3(sin(cur.time * 1.3), cos(cur.time * .9), 0) * .004
	if t.has("hold"):
		_carry(t.hold, Vector3(.24, -.22, -.6))
	big.text = ("%d points" if t.get("rings", true) else "%d down") % cur.score
	small.text = "%d %s left" % [cur.left, t.get("what", "arrows")]
	cur.wait -= dt
	if s.auto and cur.wait < -.2 and not cur.has("fly"):
		_loose()
	if cur.has("fly"):
		_flight(dt)
	elif cur.left <= 0 and cur.wait <= 0.0:
		var won: bool = cur.score >= t.need
		for n in cur.stuck:
			s.things.later(6.0, n.queue_free)
		_end(t.cheer[0 if won else 1] % cur.score, won)


func _loose() -> void:
	if cur.has("fly") or cur.left <= 0 or cur.wait > 0.0:
		return
	cur.left -= 1
	var a: Node3D = N(cur.t.node).duplicate()
	a.visible = true
	s.add_child(a)
	a.global_transform = s.cam.global_transform * Transform3D(Basis(), Vector3(0, -.02, -.6))
	cur.fly = {"n": a, "v": -s.cam.global_basis.z * float(cur.t.speed), "age": 0.0}
	s.synth.play("whoosh", -14.0)


func _flight(dt: float) -> void:
	var f: Dictionary = cur.fly
	var t: Dictionary = cur.t
	var a: Vector3 = f.n.global_position
	f.v.y -= t.drop * dt
	var b: Vector3 = a + f.v * dt
	f.age += dt
	for i in t.ends.size():
		if t.has("nodes") and cur.hit.has(i):
			continue
		var c: Vector3 = s.v3(t.ends[i])
		var n: Vector3 = (c - s.body.global_position) * Vector3(1, 0, 1)
		n = n.normalized()
		var da := (a - c).dot(n)
		var db := (b - c).dot(n)
		if da < 0.0 and db >= 0.0:
			var p := a.lerp(b, da / (da - db))
			var off: float = p.distance_to(c)
			if off >= t.r:
				continue
			cur.hit[i] = true
			var pts := 10 - int(9.0 * off / t.r) if t.get("rings", true) else 1
			cur.score += pts
			s.synth.play("clunk", -6.0)
			if t.get("rings", true):
				s.say("", ["Dead centre! Ten.", "Nine. So close.", "Eight.", "Seven.", "Six.", "Five, and the crowd is polite.", "Four.", "Three.", "Two. It counts.", "One. The straw is grateful."][10 - pts])
				f.n.global_position = p - f.v.normalized() * .25
				cur.stuck.append(f.n)
			else:
				burst(p, t.get("splat", ["fff8ea", "cfe9ef"]), 24, .07, 6.0)
				f.n.queue_free()
			if t.has("nodes"):
				var k := N(t.nodes[i])
				s.create_tween().tween_property(k, "basis", R(t.nodes[i]).basis * Basis(Vector3.RIGHT, t.get("tip", 1.45)), .35).set_trans(Tween.TRANS_BACK)
			cur.erase("fly")
			cur.wait = .5
			return
	f.n.global_position = b
	if absf(f.v.normalized().y) < .99:
		f.n.look_at(b + f.v)
	if f.age > 3.0 or b.y < s.body.global_position.y - t.get("below", 1.0):
		f.n.queue_free()
		cur.erase("fly")
		cur.wait = .3


# ------------------------------------------------------------------ skis, boards, sleds
func _use_course(t: Dictionary) -> void:
	for n in [t.node, t.get("rider", t.node)]:
		N(n).visible = true
	_begin(t, {"ski": "A D carve   S brake   W push   E to stop", "board": "A D carve, or spin in the air   S brake   E to stop", "sled": "W throttle   S brake   A D steer   E to stop"}[t.ride])
	s.body.global_position = s.v3(t.base) + Vector3(0, .1, 0)
	s.pitch = 0.0
	cur.nodes = [t.node]
	cur.g = 0
	cur.lap = 0
	cur.v = 0.0
	cur.late = 0.0
	cur.spin = 0.0
	cur.air = 0.0
	cur.stuck = 0.0
	cur.note = ""
	cur.gates = t.pts.map(func(a): return s.v3(a))
	var d: Vector3 = cur.gates[0] - s.body.global_position
	cur.h = atan2(-d.x, -d.z)
	cur.up = Vector3.UP
	for r in t.get("rivals", []):
		for q in s.named(r):
			q.t = 0.0
			q.speed = 0.0
	s.say(t.get("title", ""), t.words)


func _play_course(dt: float) -> void:
	var t: Dictionary = cur.t
	var b: CharacterBody3D = s.body
	var go: bool = cur.time > 2.4
	var m: Vector2 = s._move()
	var gates: Array = cur.gates
	var g: Vector3 = gates[cur.g]
	if s.auto:
		var to := g - b.global_position
		var off := wrapf(atan2(-to.x, -to.z) - cur.h, -PI, PI)
		m = Vector2(clampf(-off * 3.0, -1, 1), -1.0 if absf(off) < .9 and cur.v < t.get("bot", 99.0) else .6)
	if go:
		for r in t.get("rivals", []):
			for q in s.named(r):
				q.speed = 1.0
	else:
		m = Vector2.ZERO
		big.text = str(3 - int(cur.time / .8))
	_glide(dt, t, b, m, go)
	# crossing a gate's line counts, and passing wide of the poles costs two seconds
	var prev: Vector3 = gates[cur.g - 1] if cur.g > 0 else (s.v3(t.base) if cur.lap == 0 else gates[-1])
	var dir := ((g - prev) * Vector3(1, 0, 1)).normalized()
	var rel: Vector3 = (b.global_position - g) * Vector3(1, 0, 1)
	if rel.dot(dir) > 0.0 and rel.length() < 22.0:
		if absf(rel.dot(dir.cross(Vector3.UP))) > t.width * .5:
			cur.late += 2.0
			s.synth.play("buzz", -14.0)
			cur.note = "Missed a gate, 2 seconds   "
		else:
			s.synth.play("click", -4.0)
			cur.note = ""
		cur.g += 1
		if cur.g >= gates.size():
			cur.g = 0
			cur.lap += 1
			if cur.lap >= t.get("laps", 1):
				return _finish_course()
	if cur.stuck > (4.0 if s.auto else 12.0) or b.global_position.y < s.info.get("bottom", -1.5):
		b.global_position = prev + Vector3(0, .5, 0)
		b.velocity = Vector3.ZERO
		cur.h = atan2(-dir.x, -dir.z)
		cur.v = 3.0
		cur.stuck = 0.0
	if go:
		big.text = "%.1f" % maxf(0.0, cur.time - 2.4 + cur.late)
		small.text = cur.note + ("Lap %d of %d   " % [cur.lap + 1, t.laps] if t.get("laps", 1) > 1 else "Gate %d of %d   " % [cur.g + 1, gates.size()]) + "%d km/h" % int(cur.v * 3.6)
	marker.visible = true
	marker.global_position = gates[cur.g] + Vector3(0, 3.4 + .25 * sin(s.clock * 4.0), 0)
	var up: Vector3 = cur.up
	var f := Vector3(-sin(cur.h + cur.spin), 0, -cos(cur.h + cur.spin)).slide(up).normalized()
	N(t.node).global_transform = Transform3D(Basis.looking_at(f, up) * Basis(Vector3.BACK, -m.x * clampf(cur.v / 14.0, 0.0, .5)) * Basis(Vector3.UP, deg_to_rad(t.get("side", 0.0))), b.global_position)
	var fwd := Vector3(-sin(cur.h), 0, -cos(cur.h))
	var at := b.global_position - fwd * (6.0 if t.ride == "sled" else 4.6) + Vector3(0, 2.5, 0)
	s.cam.global_position = at if s.cam.global_position.distance_to(at) > 14.0 else s.cam.global_position.lerp(at, minf(1.0, dt * 6.0))
	s.cam.look_at(b.global_position + fwd * 4.0 + Vector3(0, 1.0, 0))


func _glide(dt: float, t: Dictionary, b: CharacterBody3D, m: Vector2, go: bool) -> void:
	var sled: bool = t.ride == "sled"
	if b.is_on_floor():
		if absf(cur.spin) > 2.3:
			s.say("", "%d! The lift queue applauds. One second off." % (roundi(absf(cur.spin) / PI) * 180))
			s.synth.play("chime", -10.0)
			cur.late -= 1.0
		if cur.air > .35:
			burst(b.global_position, ["fff8ea", "e4f1f5"], 26, .09, 5.0)
		cur.spin = 0.0
		cur.air = 0.0
		var n := b.get_floor_normal()
		cur.up = cur.up.lerp(n, minf(1.0, dt * 9.0)).normalized()
		cur.h -= m.x * dt * (1.8 if sled else 2.3) * clampf(cur.v / 4.0, 0.0 if sled else .35, 1.0) / (1.0 + cur.v * (.02 if sled else .035))
		var along := Vector3(-sin(cur.h), 0, -cos(cur.h)).slide(n).normalized()
		if sled:
			cur.v += dt * (-m.y * (10.0 if m.y < 0.0 else 16.0) - along.y * 5.0 - cur.v * .42)
		else:
			cur.v += dt * (-along.y * 9.0 - cur.v * cur.v * .0075 - .35 - absf(m.x) * cur.v * .09 - maxf(0.0, m.y) * 11.0)
			if m.y < 0.0 and cur.v < 3.5:
				cur.v += dt * 5.0
		cur.v = clampf(cur.v, 0.0, 24.0) if go else 0.0
		b.velocity = along * cur.v
	else:
		cur.air += dt
		cur.up = cur.up.lerp(Vector3.UP, dt * 1.5).normalized()
		if t.ride == "board":
			cur.spin -= m.x * dt * 6.0
		b.velocity.y -= 11.0 * dt
	b.floor_snap_length = .25
	var was := b.global_position
	b.move_and_slide()
	if b.is_on_wall() and cur.v > 1.0:
		var real := Vector2(b.global_position.x - was.x, b.global_position.z - was.z).length() / dt
		if real < cur.v * .6:
			s.synth.play("clunk", -8.0)
			cur.v = maxf(1.0, real)
	cur.stuck = cur.stuck + dt if go and cur.v < 1.2 else 0.0


func _finish_course() -> void:
	var t: Dictionary = cur.t
	var time: float = cur.time - 2.4 + cur.late
	var text := "%.1f seconds. " % time
	var won: bool = time <= t.par[1]
	if t.has("rivals"):
		won = true
		for r in t.rivals:
			for q in s.named(r):
				won = won and time < q.time[-1] * t.laps
		text += "First across the line!" if won else "The other sleds are already drinking cocoa. Try again."
	else:
		text += "Gold medal!" if time <= t.par[0] else "Silver medal." if won else "The medals start at %d seconds. Once more?" % int(t.par[1])
	_end(text, won, s.v3(t.exit))


# ------------------------------------------------------------------ the lists
func _use_joust(t: Dictionary) -> void:
	_begin(t, "Keep the lance on the red shield")
	cur.nodes = [t.node, t.foe]
	cur.round = 0
	cur.mine = 0
	cur.his = 0
	_tilt(t)
	s.say(t.title, t.words)


func _tilt(t: Dictionary) -> void:
	cur.u = -1.6
	cur.v = 0.0
	cur.judged = false
	N(t.node).transform = R(t.node)
	N(t.foe).transform = R(t.foe)
	var d: Vector3 = s.v3(t.to) - s.v3(t.base)
	s.yaw = atan2(-d.x, -d.z)
	s.pitch = 0.0


func _play_joust(dt: float) -> void:
	var t: Dictionary = cur.t
	var d: Vector3 = s.v3(t.to) - s.v3(t.base)
	var L := d.length()
	d /= L
	if cur.u < 0.0:
		cur.u = minf(0.0, cur.u + dt)
		if cur.u == 0.0:
			s.synth.play("horn", -12.0)
	else:
		var run: bool = cur.u < L - 9.0
		cur.v = move_toward(cur.v, 10.5 if run else 2.0, dt * (4.5 if run else 14.0))
		var old := int(cur.u / 2.1)
		cur.u += cur.v * dt
		if int(cur.u / 2.1) != old:
			s.synth.play("hoof", -10.0)
	var far := maxf(0.0, cur.u)
	var pace := clampf(cur.v / 6.0, 0.0, 1.0) * .16
	var gait: float = absf(sin(far * 1.5)) * pace
	var me := N(t.node)
	var foe := N(t.foe)
	me.position = R(t.node).origin + d * far + Vector3(0, gait, 0)
	foe.position = R(t.foe).origin - d * far + Vector3(0, absf(sin(far * 1.5 + .6)) * pace, 0)
	for q in [[me, far], [foe, far + .4]]:                   # legs in diagonal pairs
		for k in 4:
			var leg: String = "%s_Leg%d" % [q[0].name, k]
			N(leg).basis = R(leg).basis * Basis(Vector3.RIGHT, .65 * sin(q[1] * 1.5 + (PI if k in [1, 2] else 0.0)) * clampf(cur.v / 5.0, 0.0, 1.0))
	s.body.global_position = me.global_position
	s.cam.global_position = me.global_position + Vector3(0, 2.55 - gait * .5, 0)
	var shield: Vector3 = foe.global_position + Vector3(0, 2.0, 0)
	var to: Vector3 = shield - s.cam.global_position
	if s.auto:
		s.yaw = atan2(-to.x, -to.z)
		s.pitch = atan2(to.y, Vector2(to.x, to.z).length())
	s.cam.rotation = Vector3(s.pitch + .012 * sin(cur.time * 3.1), s.yaw + .014 * sin(cur.time * 2.3), .02 * sin(far * 1.5))
	_carry(t.hold, Vector3(.32, -.34, -.35), Vector3(.05, .07, 0))
	big.text = "%d : %d" % [cur.mine, cur.his]
	small.text = "Tilt %d of 3" % (cur.round + 1)
	if not cur.judged and to.dot(d) < 5.0:
		cur.judged = true
		var miss := rad_to_deg((-s.cam.global_basis.z).angle_to(to))
		if miss < 4.0:
			cur.mine += 3
			s.say("Herald", ["Unhorsed! Straight off the back and into the hay.", "A perfect hit! His helmet is still facing the other way.", "Down he goes! Somebody fetch the good bandage."][cur.round])
			s.synth.play("boom", -8.0)
			burst(shield, ["b37a43", "f7f1dc", "bd3f2d"], 50, .1, 7.0)
			_tumble(t.rider)
		else:
			if miss < 10.0:
				cur.mine += 1
				s.say("Herald", "A glancing blow! One point and a dent.")
				s.synth.play("clunk")
				burst(shield, ["b37a43", "f7f1dc"], 20, .08, 5.0)
			else:
				s.say("Herald", "A clean miss. The air is badly wounded.")
			if randf() < .55:
				cur.his += 1
				s.synth.play("clunk")
	if cur.u >= L - .5:
		cur.round += 1
		if cur.round < 3:
			return _tilt(t)
		var won: bool = cur.mine > cur.his
		_end(t.cheer[0 if won else 1] % [cur.mine, cur.his], won, s.v3(t.exit))


func _tumble(name: String) -> void:
	## The rider is attached to the horse, so only the hips fall.
	var h := N(name + "_Hips")
	var r := R(name + "_Hips")
	var w := s.create_tween()
	w.tween_method(func(k):
		h.position = r.origin + Vector3(1.1 * k, .9 * sin(PI * k) - 1.5 * k * k, .9 * k)
		h.basis = r.basis * Basis(Vector3.RIGHT, 4.6 * k), 0.0, 1.0, .8)
	w.tween_interval(1.4)
	w.tween_callback(func(): h.transform = r)


# ------------------------------------------------------------------ swords
func _use_duel(t: Dictionary) -> void:
	_begin(t, "Parry with A, W or D, then click to strike   Q to yield")
	_stand(t)
	cur.mine = 0
	cur.his = 0
	cur.phase = "wait"
	cur.left = 2.2
	cur.click = false
	cur.swing = 0.0
	cur.arm = Vector2.ZERO
	cur.man = s.acts.of(t.foe)
	cur.man.held = true
	s.say(t.title, t.words)


func _play_duel(dt: float) -> void:
	var t: Dictionary = cur.t
	var p: Dictionary = cur.man
	_eye(dt)
	var m: Vector2 = s._move()
	cur.left -= dt
	cur.swing = move_toward(cur.swing, 0.0, dt * 3.5)
	var tilt := Vector3(-.3, 0, 0)
	var arm := Vector2(.3, 0)
	match cur.phase:
		"wait":
			big.text = "%d : %d" % [cur.mine, cur.his]
			small.text = ""
			cur.click = false
			if cur.left <= 0.0:
				cur.dir = randi() % 3
				cur.phase = "cue"
				cur.left = t.get("quick", 1.0)
				cur.from = m
				s.synth.play("cloth", -4.0)
		"cue":
			big.text = ["A   left", "W   high", "D   right"][cur.dir]
			small.text = "Parry!"
			arm = [Vector2(1.5, -.9), Vector2(2.9, 0), Vector2(1.5, .9)][cur.dir]
			var want: Vector2 = [Vector2(-1, 0), Vector2(0, -1), Vector2(1, 0)][cur.dir]
			if s.auto and cur.left < .6:
				m = want
			if m.dot(want) > .8:
				s.synth.play("clang", -6.0)
				cur.phase = "open"
				cur.left = .9
				cur.click = false
			elif cur.left <= 0.0 or (m.length() > .6 and m != cur.from):
				cur.his += 1
				s.synth.play("clunk")
				s.say(t.title, t.jeers[cur.his % t.jeers.size()])
				_next_bout()
		"open":
			big.text = "Strike!"
			small.text = "Click"
			arm = Vector2(.9, .5)
			tilt.z = [.8, 0.0, -.8][cur.dir]
			if s.auto and cur.left < .6:
				cur.click = true
			if cur.click:
				cur.mine += 1
				cur.swing = 1.0
				s.synth.play("clang", -3.0)
				burst(N(t.foe).global_position + Vector3(0, 1.2, 0), ["ffd98a", "fff8ea"], 18, .05, 5.0)
				s.say(t.title, t.yelps[cur.mine % t.yelps.size()])
				_next_bout()
			elif cur.left <= 0.0:
				_next_bout()
	cur.arm = cur.arm.lerp(arm, minf(1.0, dt * 9.0))
	s.acts._turn(p, "Arm_R", cur.arm.x, 0.0, cur.arm.y)
	s.acts._turn(p, "Leg_L", .18 + .05 * sin(s.clock * 5.0))
	s.acts._turn(p, "Leg_R", -.22 - .05 * sin(s.clock * 5.0))
	_carry(t.hold, Vector3(.42, -.46 + .012 * sin(s.clock * 3.0), -.75), tilt + Vector3(-1.3 * cur.swing, 0, .6 * cur.swing))
	if cur.mine >= 3 or cur.his >= 3:
		_end(t.cheer[0 if cur.mine >= 3 else 1], cur.mine >= 3)


func _next_bout() -> void:
	cur.phase = "wait"
	cur.left = randf_range(.7, 1.5)


# ------------------------------------------------------------------ questions and choices
func _use_quiz(t: Dictionary) -> void:
	_begin(t, "Keys 1 to %d answer   Q to leave" % t.asks[0][1].size())
	if t.has("turn"):
		_stand(t)
	cur.i = 0
	cur.right = 0
	cur.hold = 2.6 if not s.auto else .2
	cur.age = 0.0
	s.say(t.title, t.words, 99.0)


func _play_quiz(dt: float) -> void:
	_eye(dt)
	cur.hold -= dt
	if cur.hold > 0.0:
		return
	if cur.i >= cur.t.asks.size():
		var t: Dictionary = cur.t
		var won: bool = cur.right >= t.need
		return _end(t.cheer[0 if won else 1], won)
	if not cur.get("shown", false):
		cur.shown = true
		var q: Array = cur.t.asks[cur.i]
		var text: String = q[0]
		for k in q[1].size():
			text += "\n%d   %s" % [k + 1, q[1][k]]
		s.say(cur.t.title, text, 999.0)
	cur.age += dt
	if s.auto and cur.age > .3:
		_answer(maxi(0, int(cur.t.asks[cur.i][2])))


func _answer(k: int) -> void:
	## Each question is [text, options, right option or -1 when any will do, replies].
	if cur.hold > 0.0 or not cur.get("shown", false):
		return
	var q: Array = cur.t.asks[cur.i]
	if k >= q[1].size():
		return
	var ok: bool = q[2] < 0 or k == q[2]
	cur.right += int(ok)
	s.synth.play("chime" if ok else "buzz", -8.0)
	if cur.t.has("save"):
		s.vars[cur.t.save] = q[1][k]
	if ok:
		for n in cur.t.get("show", []):
			N(n).visible = true
			s.things.later(1.6, func(): N(n).visible = false)
	s.say(cur.t.title, q[3][k if q[3].size() > 1 else 0], 99.0)
	cur.i += 1
	cur.hold = 2.8 if not s.auto else .2
	cur.shown = false
	cur.age = 0.0


# ------------------------------------------------------------------ rhythm
func _use_rhythm(t: Dictionary) -> void:
	_begin(t, "Play each note as it reaches the ring   E to bow out")
	_stand(t)
	cur.notes = []
	var at := 2.6
	for n in t.notes:
		if n > 0:
			cur.notes.append({"t": at, "n": int(n), "lane": (int(n) * 7 / 3) % 4, "hit": false, "gone": false})
		at += t.beat
	cur.last = at + .8
	cur.score = 0
	s.say(t.title, t.words)


func _strum(k: int) -> void:
	for q in cur.notes:
		if not q.hit and not q.gone and absf(q.t - cur.time) < .19 and q.lane == k:
			q.hit = true
			cur.score += 1
			s.synth.note(cur.t.inst, q.n, -3.0)
			return
	s.synth.play("clunk", -18.0)


func _play_rhythm(dt: float) -> void:
	_eye(dt)
	for q in cur.notes:
		if s.auto and not q.hit and q.t <= cur.time:
			_strum(q.lane)
		if not q.hit and q.t < cur.time - .19:
			q.gone = true
	board.queue_redraw()
	if cur.time < cur.last:
		return
	var t: Dictionary = cur.t
	var good: float = float(cur.score) / cur.notes.size()
	if good >= .6:
		for n in t.get("crowd", []):
			var p: Dictionary = s.acts.of(n)
			var was: String = p.act
			p.act = "cheer"
			s.things.later(6.0, func(): p.act = was)
		burst(s.v3(t.at) + Vector3(0, 3, 0), ["bd3f2d", "eba952", "447873", "fff8ea"], 120, .07, 4.0)
	_end(t.cheer[0 if good > .9 else 1 if good >= .6 else 2] % [cur.score, cur.notes.size()], good >= .6)


func _paint() -> void:
	if cur.get("kind", "") != "rhythm":
		return
	var w := board.size.x * .5
	var y := board.size.y * .62
	var font := ThemeDB.fallback_font
	board.draw_rect(Rect2(w - 150, 90, 300, y - 50), Color("1a3958d8"))
	for k in 4:
		var x := w - 112.0 + k * 75.0
		board.draw_circle(Vector2(x, y), 27, Color("f7f1dc"), false, 4.0)
		board.draw_string(font, Vector2(x - 9, y + 9), LANES[k], HORIZONTAL_ALIGNMENT_LEFT, -1, 26, Color("f7f1dc"))
	for q in cur.notes:
		var yy: float = y - (q.t - cur.time) * 230.0
		if q.hit or yy < 115.0 or yy > y + 30.0:
			continue
		board.draw_circle(Vector2(w - 112.0 + q.lane * 75.0, yy), 22, [Color("bd3f2d"), Color("eba952"), Color("5fa08f"), Color("c46a6a")][q.lane] if not q.gone else Color("5a6472"))


# ------------------------------------------------------------------ staged scenes
func _use_scene(t: Dictionary) -> void:
	## steps are [second, verb, ...] in order. Everybody goes back to their place at the end.
	if t.get("on", false):
		return
	t.on = true
	var t0: float = s.clock
	var todo: Array = t.steps.duplicate()
	var was := {}
	s.things.live.append(func(_dt):
		while todo and s.clock - t0 >= todo[0][0]:
			_step(t, todo.pop_front(), was)
		if todo or s.clock - t0 < t.length:
			return false
		for n in was:
			match was[n][0]:
				"act": s.acts.of(n).act = was[n][1]
				"see": N(n).visible = was[n][1]
				"move": N(n.trim_prefix("@")).transform = R(n.trim_prefix("@"))
		t.on = false
		s.tick(t.get("tick", ""))
		return true)


func _step(t: Dictionary, q: Array, was: Dictionary) -> void:
	match q[1]:
		"say": s.say(q[2], q[3])
		"act":
			var p: Dictionary = s.acts.of(q[2])
			if not was.has(q[2]):
				was[q[2]] = ["act", p.act]
			p.act = q[3]
		"show", "hide":
			if not was.has(q[2]):
				was[q[2]] = ["see", N(q[2]).visible]
			N(q[2]).visible = q[1] == "show"
		"move", "drop":                                     # metres from where it stands now
			was["@" + q[2]] = ["move"]
			var n := N(q[2])
			var w := s.create_tween().tween_property(n, "position", n.position + s.v3(q[3]), q[4])
			if q[1] == "drop":
				w.set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
			else:
				w.set_trans(Tween.TRANS_SINE)
		"turn":
			was["@" + q[2]] = ["move"]
			var n := N(q[2])
			var b0 := n.basis
			s.create_tween().tween_method(func(k): n.basis = b0 * Basis(s.spin_axis(q[3]), deg_to_rad(q[4]) * k), 0.0, 1.0, q[5]).set_trans(Tween.TRANS_SINE)
		"sound": s.synth.play(q[2], -5.0)
		"tune":
			for i in q[3].size():
				if q[3][i] > 0:
					s.things.later(i * q[4], func(): s.synth.note(q[2], int(q[3][i]), -5.0))
		"fx":
			var at: Vector3 = s.v3(t.spots[q[3]])
			match q[2]:
				"confetti": burst(at, ["bd3f2d", "eba952", "447873", "fff8ea", "c46a6a"], 150, .07, 5.0)
				"sparks": burst(at, ["ffd98a", "ffae5c", "fff8ea"], 70, .05, 8.0)
				"foam": burst(at, ["fff8ea", "f7f1dc", "f2c9d0"], 90, .13, 6.0)
				"snow": burst(at, ["fff8ea", "e4f1f5"], 120, .1, 5.0)
				"splash": burst(at, ["9fd6dc", "cfe9ef", "fff8ea"], 120, .1, 7.0)
				"blast":
					burst(at, ["ff9a3c", "ffd24a", "bd3f2d", "393f49"], 160, .34, 12.0)
					s.synth.play("boom", 0.0)


func burst(at: Vector3, cols: Array, count: int, size: float, speed: float) -> void:
	for c in cols:
		var p := CPUParticles3D.new()
		var m := BoxMesh.new()
		m.size = Vector3(size, size * .5, size)
		var mat := StandardMaterial3D.new()
		mat.albedo_color = Color(c)
		mat.emission_enabled = true
		mat.emission = Color(c)
		mat.emission_energy_multiplier = .35
		m.material = mat
		p.mesh = m
		p.amount = maxi(4, count / cols.size())
		p.one_shot = true
		p.explosiveness = .95
		p.lifetime = 2.0
		p.direction = Vector3.UP
		p.spread = 85.0
		p.gravity = Vector3(0, -7.0, 0)
		p.initial_velocity_min = speed * .4
		p.initial_velocity_max = speed
		p.damping_max = 2.0
		var curve := Curve.new()
		curve.add_point(Vector2(0, 1))
		curve.add_point(Vector2(.7, 1))
		curve.add_point(Vector2(1, 0))
		p.scale_amount_curve = curve
		p.position = at
		s.add_child(p)
		p.emitting = true
		s.things.later(2.6, p.queue_free)


# ------------------------------------------------------------------ one press at a time
func _pick(t: Dictionary, k: int) -> void:
	for i in t.nodes.size():
		N(t.nodes[i]).visible = i == k


func _use_carve(t: Dictionary) -> void:
	## Each press chips the block to its next stage.
	t.n = int(t.n + 1) % t.nodes.size()
	_pick(t, t.n)
	burst(N(t.nodes[t.n]).global_position + Vector3(0, 1.0, 0), ["fff8ea", "cfe9ef", "9fd6dc"], 60, .07, 5.0)
	s.synth.play("saw" if t.n else "cloth", -12.0)
	s.say(t.get("title", ""), t.stages[t.n])
	if t.n == t.nodes.size() - 1:
		s.tick(t.get("tick", ""))


func _use_dress(t: Dictionary) -> void:
	t.n = int(t.n + 1) % t.nodes.size()
	_pick(t, t.n)
	s.vars[t.get("into", "look")] = t.looks[t.n]
	s.synth.play("cloth")
	s.say(t.get("title", ""), t.lines[t.n])
	s.tick(t.get("tick", ""))


func _use_maybe(t: Dictionary) -> void:
	## The result is not decided until somebody looks.
	var k: int = randi() % t.nodes.size()
	_pick(t, k)
	s.synth.play("door")
	s.say(t.get("title", ""), t.words[k])
	s.tick(t.get("tick", ""))


func _use_grab(t: Dictionary) -> void:
	if t.get("on", false):
		return
	t.on = true
	N(t.node).visible = false
	var g: Array = sets.get_or_add(t.group, [])
	g.append(t.node)
	s.synth.play("chime", -10.0)
	s.say("", t.words[mini(g.size() - 1, t.words.size() - 1)])
	if g.size() >= t.need:
		s.tick(t.get("tick", ""))


func _use_drum(t: Dictionary) -> void:
	## Gravity lets go, the room turns a quarter, and whatever was a wall is the floor.
	_begin(t, "Hold on")
	cur.from = N(t.node).basis
	cur.p = s.body.global_position
	s.synth.play("rumble")


func _play_drum(dt: float) -> void:
	var t: Dictionary = cur.t
	var mid: Vector3 = s.v3(t.to) - Vector3(0, .85, 0)
	N(t.node).basis = Basis(s.v3(t.by).normalized(), PI * .5 * smoothstep(.7, 2.9, cur.time)) * cur.from
	s.body.global_position = cur.p.lerp(Vector3(mid.x, mid.y, cur.p.z), smoothstep(0.0, .7, cur.time))
	if cur.time < 1.0:                                     # away from the button, to see it happen
		s.yaw = lerp_angle(s.yaw, deg_to_rad(t.get("turn", rad_to_deg(s.yaw))), minf(1.0, dt * 6.0))
		s.pitch = lerpf(s.pitch, 0.0, minf(1.0, dt * 6.0))
	_eye(dt)
	if cur.time >= 3.0:
		t.n += 1
		N(t.node).basis = N(t.node).basis.orthonormalized()
		_end(t.words[int(t.n) % t.words.size()], true, s.body.global_position)


func _use_shrink(t: Dictionary) -> void:
	_begin(t, "")
	cur.from = s.size
	cur.want = t.scale if s.size > .6 else 1.0
	s.synth.play("servo")


func _play_shrink(dt: float) -> void:
	var t: Dictionary = cur.t
	s.set_size(lerpf(cur.from, cur.want, smoothstep(0.0, 1.8, cur.time)))
	s.body.velocity.y = -2.0
	s.body.move_and_slide()
	_eye(dt, s.EYE * s.size)
	if cur.time > 1.9:
		t.on = s.size < .6
		_end(t.words[0 if t.on else 1], t.on, s.body.global_position)


func _use_chair(t: Dictionary) -> void:
	_begin(t, "Wait for a chair")
	s.yaw = deg_to_rad(t.get("turn", 0.0))
	s.pitch = 0.0


func _play_chair(dt: float) -> void:
	var t: Dictionary = cur.t
	if not cur.has("seat"):
		_eye(dt)
		for n in t.nodes:
			if N(n).global_position.distance_to(s.v3(t.base)) < .7:
				cur.seat = n
				cur.help = "Look around. It stops at the top"
				s.yaw = 0.0
				s.say("", t.words)
		return
	var c := N(cur.seat)
	s.body.global_position = c.global_transform * s.v3(t.seat)
	s.cam.global_position = s.body.global_position + Vector3(0, .75, 0)
	var f := -c.global_basis.z
	s.cam.rotation = Vector3(s.pitch, atan2(-f.x, -f.z) + s.yaw, 0)
	if c.global_position.distance_to(s.v3(t.to)) < .9:
		s.yaw = deg_to_rad(t.face)
		_end("", true, s.v3(t.exit))


func _use_trade(t: Dictionary) -> void:
	## Two people change places without changing size. Or so they say.
	if t.get("on", false):
		return
	t.on = true
	var a := N(t.nodes[0])
	var b := N(t.nodes[1])
	var pa := a.position
	var pb := b.position
	var w := s.create_tween().set_parallel()
	w.tween_method(func(k): a.position = pa.lerp(pb, k) + Vector3(0, 0, .45 * sin(PI * k)), 0.0, 1.0, 4.0)
	w.tween_method(func(k): b.position = pb.lerp(pa, k) - Vector3(0, 0, .45 * sin(PI * k)), 0.0, 1.0, 4.0)
	s.synth.play("cloth")
	s.things.later(4.2, func(): t.on = false)
	s.say(t.get("title", ""), t.words)
	s.tick(t.get("tick", ""))


# ------------------------------------------------------------------ live monitors
func _make_feed(t: Dictionary) -> void:
	var v := SubViewport.new()
	v.size = Vector2i(512, 288)
	v.render_target_update_mode = SubViewport.UPDATE_DISABLED
	s.add_child(v)
	var c := Camera3D.new()
	c.fov = 50
	c.far = 150
	v.add_child(c)
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.albedo_texture = v.get_texture()
	for i in t.nodes.size():
		var q := MeshInstance3D.new()
		var k := QuadMesh.new()
		k.size = Vector2(1, .5625) * t.sizes[i]
		q.mesh = k
		q.material_override = m
		q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		N(t.nodes[i]).add_child(q)
	t.cam = c
	t.k = int(t.get("first", 0))
	feeds.append({"view": v, "at": N(t.nodes[0]).global_position, "age": feeds.size()})
	_cut(t)


func _cut(t: Dictionary) -> void:
	t.cam.look_at_from_position(s.v3(t.pts[t.k * 2]), s.v3(t.pts[t.k * 2 + 1]))


func _use_feed(t: Dictionary) -> void:
	t.k = (int(t.k) + 1) % (t.pts.size() / 2)
	_cut(t)
	s.synth.play("click")
	s.say(t.get("title", ""), t.names[t.k])
	s.tick(t.get("tick", ""))
