extends RefCounted
## Every control in the three layout files. use() starts one, update() keeps the running ones moving.

var s: Node3D                                               # site.gd
var list: Array = []
var live: Array = []                                        # callables taking dt, removed when they return true
var timers: Array = []
var party := false
var beat := 0.0
var step := 0
var arcs: Array = []
var glow: StandardMaterial3D
var mirror := {}
var band := {}
var tunes := {}
var visits := {}
var lifts: Array = []
var boat := {}


func _init(site: Node3D) -> void:
	s = site
	list = s.lay.things
	glow = StandardMaterial3D.new()
	glow.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	glow.albedo_color = Color(1.9, 1.8, 3.2)
	glow.cull_mode = BaseMaterial3D.CULL_DISABLED
	var count := 0
	for t in list:
		t.on = t.kind == "toggle" and t.has("show") and N(t.show[0]).visible   # some start switched on
		t.n = 0
		t.uid = count
		count += 1
		match t.kind:
			"slide": _solid(t.node)
			"lift":
				var b := AnimatableBody3D.new()
				var c := CollisionShape3D.new()
				var q := BoxShape3D.new()
				q.size = Vector3(t.size - .16, .2, t.size - .16)
				c.shape = q
				c.position.y = -.1
				b.add_child(c)
				b.sync_to_physics = false
				b.position = N(t.node).position
				s.add_child(b)
				t.body = b
				t.h = 0.0
				t.want = 0.0
				lifts.append(t)
			"boat": boat = {"t": t, "v": 0.0, "look": 0.0}


func N(name: String) -> Node3D:
	return s.nodes[name]


func R(name: String) -> Transform3D:
	return s.rest[name]


func _solid(name: String) -> void:
	for m in [N(name)] + N(name).find_children("*", "MeshInstance3D", true, false):
		if m is MeshInstance3D:
			m.create_trimesh_collision()


func later(sec: float, f: Callable) -> void:
	timers.append([sec, f])


func where(t: Dictionary) -> Vector3:
	match t.kind:
		"grab": return N(t.node).global_position
		"ride":                                             # nearest car of the train
			var best: Vector3 = N(t.node).global_position
			for c in s.info.train.nodes:
				if N(c).global_position.distance_to(s.body.global_position) < best.distance_to(s.body.global_position):
					best = N(c).global_position
			return best + Vector3(0, 1.0, 0)
		"lift":                                             # usable from either floor and from the cage
			var p: Vector3 = s.v3(t.at)
			p.y += clampf(s.body.global_position.y + 1.0 - p.y, 0.0, t.rise)
			return p
	return s.v3(t.at)


func label(t: Dictionary) -> String:
	if s.games.owns(t.kind):
		return s.games.label(t)
	match t.kind:
		"door": return ("Close the " if t.on else "Open the ") + t.text
		"lift": return ("Go down" if t.want > 0.0 else "Go up") if _aboard(t) else t.text
		"drop": return "Pump out the air and drop them again" if t.n % 2 else "Drop the ball and the feather"
		"crank": return t.text + "  %d%%" % int(t.get("charge", 0.0) * 100.0)
		"stamp":
			var k: int = visits.get(t.country, {}).size()
			return t.text if k >= 3 else "Passport desk: %d of 3 done in this pavilion" % k
	return t.off if t.on and t.has("off") else t.text


func use(t: Dictionary) -> void:
	if s.games.use(t):
		return
	var sound: String = t.get("sound", "click")
	var quiet := false
	match t.kind:
		"door":
			t.on = not t.on
			sound = "door"
			for i in t.nodes.size():
				var b := R(t.nodes[i]).basis
				var tw := s.create_tween().set_trans(Tween.TRANS_SINE)
				var from := N(t.nodes[i]).basis
				var to: Basis = b * Basis(Vector3.UP, deg_to_rad(t.swing[i])) if t.on else b
				tw.tween_method(func(k): N(t.nodes[i]).basis = from.slerp(to, k), 0.0, 1.0, .45)
		"seat":
			s.sit(s.v3(t.at), deg_to_rad(t.turn))
			sound = "cloth"
		"toggle": _toggle(t)
		"slide":
			t.on = not t.on
			var to = R(t.node).origin + (s.v3(t.by) if t.on else Vector3.ZERO)
			s.create_tween().tween_property(N(t.node), "position", to, 1.5).set_trans(Tween.TRANS_SINE)
			if t.on:
				_words(t)
			quiet = true
		"talk":
			var p: Dictionary = s.acts.of(t.node)
			s.say(t.title, t.lines[t.n % t.lines.size()])
			t.n += 1
			if p and p.pose == "stand":                     # turn towards the player
				var n: Node3D = p.root
				var d: Vector3 = s.body.global_position - n.global_position
				var yaw := atan2(-d.x, -d.z)
				var y0 := n.rotation.y
				if p.act in ["idle", "wave", "sip"]:
					s.create_tween().tween_method(func(k): n.rotation.y = lerp_angle(y0, yaw, k), 0.0, 1.0, .5)
			if t.has("star") and t.n >= t.lines.size():
				s.tick(t.star)
			quiet = true
		"say": _words(t)
		"taste":
			s.say("", "%s %s." % [t.get("verb", "You try"), t["items"][t.n % t["items"].size()]])
			t.n += 1
			sound = t.get("sound", "coin")
		"piano":
			s.sit(s.v3(t.at) + Vector3(0, -.65, 0), s.yaw, "piano")
			for i in 8:
				later(.1 + i * .17, func(): s.synth.note("piano", [60, 64, 67, 72, 71, 67, 64, 60][i]))
			quiet = true
		"scope":
			s.mode = "scope"
			s.yaw = deg_to_rad(t.turn)
			s.pitch = -.04
		"wardrobe":
			s.say("", "You change into %s. Somewhere a waiter stands straighter." % t.looks[t.n % t.looks.size()])
			t.n += 1
		"billiards": _break(t)
		"roulette": _roulette(t)
		"slots": _slots(t)
		"helm":
			s.create_tween().tween_property(N(t.node), "rotation:x", N(t.node).rotation.x + TAU * .75, 1.6).set_trans(Tween.TRANS_SINE)
			_words(t)
		"boat":
			s.mode = "boat"
			boat.look = 0.0
			s.body.visible = false
		"party": _party(t)
		"tesla":
			if t.on:
				return
			t.on = true
			for n in t.show:
				N(n).visible = true
			_words(t)
			_storm(t, 4.0)
		"ladder":
			t.on = not t.on
			if t.on:
				_ladder(t)
				_words(t)
		"plasma":
			t.on = not t.on
			if t.on:
				_plasma(t)
				_words(t)
		"crank": _crank(t)
		"switch":
			t.on = not t.on
			var b := R(t.node).basis * Basis(Vector3.BACK, deg_to_rad(-t.swing) if t.on else 0.0)
			s.create_tween().tween_property(N(t.node), "basis", b, .2)
			var g: Dictionary = s.info.groups[t.group]
			var closed := list.filter(func(q): return q.kind == "switch" and q.group == t.group and q.on).size()
			for n in g.show:
				N(n).visible = closed >= g.need
			if closed >= g.need:
				s.say("", g.words)
				s.tick(g.tick)
		"cradle":
			t.n = t.n % 3 + 1
			t.t0 = s.clock
			if not t.on:
				t.on = true
				live.append(func(_dt): return _cradle(t))
			_words(t)
		"pendulums":
			t.on = not t.on
			t.t0 = s.clock
			if t.on:
				live.append(func(_dt):
					var e: float = s.clock - t.t0
					for i in t.nodes.size():
						N(t.nodes[i]).basis = R(t.nodes[i]).basis * Basis(Vector3.RIGHT, .34 * cos(TAU * t.hz[i] * e) if t.on else 0.0)
					return not t.on)
				_words(t)
		"pegs":
			for r in s.runs:
				if r.kind == "foucault":
					r.down.clear()
			for n in t.nodes:
				s.create_tween().tween_property(N(n), "basis", R(n).basis, .4)
			_words(t)
		"drop": _drop(t)
		"well": _well(t)
		"race": _race(t)
		"spinner":
			s.sit(N(t.node).global_position + Vector3(0, .45, 0), s.yaw, "spinner")
			t.v = 5.0
			live.append(func(dt):
				var tight := Input.is_physical_key_pressed(KEY_SHIFT)
				t.v *= 1.0 - dt * .06
				var w: float = t.v * (2.2 if tight else 1.0) if s.mode == "spinner" else 0.0
				N(t.node).rotate_y(w * dt)
				if s.mode == "spinner":
					s.yaw += w * dt
				return s.mode != "spinner")
			_words(t)
		"lever":
			t.on = not t.on
			var b := R(t.node).basis * Basis(Vector3.BACK, deg_to_rad(-t.swing) if t.on else 0.0)
			s.create_tween().tween_property(N(t.node), "basis", b, .8).set_trans(Tween.TRANS_SINE)
			if t.on:
				_words(t)
		"arm":
			if t.on:
				return
			_arm(t)
			_words(t)
		"mirror":
			t.on = not t.on
			var p: Dictionary = s.acts.of(t.node)
			if t.on:
				p.held = true
				mirror = p
				_words(t)
			else:
				p.erase("held")
				mirror = {}
				for j in p.j:
					p.j[j].transform = p.rest[j]
				p.root.transform = R(t.node)
		"band":
			t.on = not t.on
			band = t if t.on else {}
			for n in t.nodes:
				var p: Dictionary = s.acts.of(n)
				p.act = "drum" if t.on else "still"
				if t.on:
					p.show = true
			if t.on:
				_tune(t, "samba", [60, 0, 63, 65, 0, 67, 0, 70, 72, 0, 70, 67, 0, 65, 63, 0], .19)
				_words(t)
			else:
				tunes.erase(t.uid)
		"pet":
			var n := N(t.node)
			var t0: float = s.clock
			live.append(func(_dt):
				var e: float = s.clock - t0
				n.position.y = R(t.node).origin.y + absf(sin(e * 7.0)) * .22 * (1.0 if e < 2.0 else 0.0)
				n.basis = R(t.node).basis * Basis(Vector3.UP, sin(e * 18.0) * .12 if e < 2.0 else 0.0)
				return e >= 2.0)
			_words(t)
		"lift":
			if _aboard(t) or s.body.global_position.y - R(t.node).origin.y < t.rise * .5:
				t.want = 0.0 if t.want > 0.0 and (_aboard(t) or t.h > t.rise * .5) else (t.rise if _aboard(t) else 0.0)
			else:
				t.want = t.rise
			sound = "servo"
		"show":
			t.on = not t.on
			for n in t.nodes:
				var p: Dictionary = s.acts.of(n)
				if p and t.on:
					p.show = true
				elif p:
					p.erase("show")
				else:
					live.append(func(dt):
						N(n).rotate_object_local(Vector3.RIGHT, dt * 5.0)
						return not t.on)
			if t.on:
				for q in tunes.values():                    # one stage at a time
					q.owner.on = false
					for n in q.owner.nodes:
						s.acts.of(n).erase("show")
				tunes.clear()
				_tune(t, t.inst, t.notes, t.beat)
				_words(t)
			else:
				tunes.erase(t.uid)
			quiet = true
		"stamp":
			if visits.get(t.country, {}).size() < 3:
				s.say("Passport desk", "Taste a dish, hear the show outside and try the invention. Then I can stamp you.")
				return
			s.say("Passport desk", "Thunk. %s, stamped and dated." % t.country)
			s.tick(t.tick)
			s.synth.play(sound)
			return
		"chess":
			if t.n < t.moves.size():
				var m: Array = t.moves[t.n]
				var p := N(t.nodes[int(m[0])])
				var to := p.position + p.basis.orthonormalized() * Vector3(m[1], 0, -m[2])
				var tw := s.create_tween()
				tw.tween_property(p, "position", p.position.lerp(to, .5) + Vector3(0, .16, 0), .22)
				tw.tween_property(p, "position", to, .22)
				if t.n == 0:
					_words(t)
				t.n += 1
			else:
				for n in t.nodes:
					s.create_tween().tween_property(N(n), "position", R(n).origin, .5)
				t.n = 0
				s.say("", "A draw, by agreement. The pieces go home.")
		"hour":
			var h: float = 6.5 if s.hour >= 17.0 or s.hour < 6.0 else s.hour + 1.5
			var from: float = s.hour
			s.create_tween().tween_method(s.set_hour, from if h > from else 6.0, h, 1.2)
			s.say("", "The shadow slides to about %d:%02d. " % [int(h), int(fmod(h, 1.0) * 60.0)] + t.words if t.has("words") else "The shadow moves on.")
		"bell":
			var t0: float = s.clock
			live.append(func(_dt):
				var e: float = s.clock - t0
				N(t.node).basis = R(t.node).basis * Basis(Vector3.RIGHT, .7 * exp(-e * .5) * sin(e * 4.2))
				return e > 7.0)
			later(1.5, func(): s.synth.play("bell"))
			_words(t)
		"fireworks":
			if not s.night:
				s.set_hour(21.0)
			for i in 12:
				later(.3 + i * .35, func(): s.firework(s.v3(t.at_sky) + Vector3(randf_range(-34, 34), randf_range(-6, 10), randf_range(-34, 34))))
		"ride":
			var car: Node3D = N(s.info.train.nodes[1])
			s.ride = {"node": car, "seat": s.v3(t.seat)}
			s.yaw = 0.0
			s.pitch = 0.0
			s.mode = "ride"
			s.say("", "All aboard. The Expo Express goes all the way round.")
	if not quiet or t.has("sound"):
		s.synth.play(sound)
	if t.has("tick") and t.kind != "drop":
		s.tick(t.tick)
	if t.has("visit"):
		if not visits.has(t.country):
			visits[t.country] = {}
		visits[t.country][t.visit] = true


func _words(t: Dictionary) -> void:
	if t.has("words"):
		var w = t.words
		s.say("", w[t.n % w.size()] if w is Array else w)
		if t.kind == "say":
			t.n += 1


func _toggle(t: Dictionary) -> void:
	t.on = not t.on
	var lit: bool = t.on
	for n in t.get("show", []):
		N(n).visible = lit
	for n in t.get("swap", []):
		N(n).visible = not lit
	if t.has("boost"):
		for r in s.named(t.boost[0]):
			r.speed = t.boost[1] if lit else 1.0
	for g in t.get("go", []):
		for r in s.named(g):
			r.want = 1.0 if lit else 0.0
	if lit and (t.has("spin") or t.has("rock") or t.has("move") or t.has("hover")):
		t.amt = t.get("amt", 0.0)
		if not t.get("busy", false):
			t.busy = true
			live.append(func(dt): return _motor(t, dt))
	if lit:
		_words(t)


func _motor(t: Dictionary, dt: float) -> bool:
	## Runs up and runs down smoothly, then parks the parts where the modeller left them.
	t.amt = move_toward(t.amt, 1.0 if t.on else 0.0, dt * .8)
	var k: float = smoothstep(0.0, 1.0, t.amt)
	t.phase = t.get("phase", 0.0) + dt * k
	for q in t.get("spin", []):
		N(q[0]).rotate_object_local(s.spin_axis(q[1]), q[2] * k * dt)
	for q in t.get("rock", []):
		N(q[0]).basis = R(q[0]).basis * Basis(s.spin_axis(q[1]), deg_to_rad(q[2]) * k * sin(TAU * q[3] * t.phase))
	for q in t.get("move", []):
		N(q[0]).position = R(q[0]).origin + R(q[0]).basis.orthonormalized() * s.v3(q[1]) * k * sin(TAU * q[2] * t.phase)
	if t.has("hover"):
		var n := N(t.hover[0])
		n.position = R(t.hover[0]).origin + Vector3(.04 * sin(t.phase * 5.1), t.hover[1] + .06 * sin(t.phase * 3.3), .04 * cos(t.phase * 4.3)) * k
		n.rotate_y(dt * 3.0 * k)
	t.busy = t.on or t.amt > 0.0
	return not t.busy


# ------------------------------------------------------------------ lightning
func _bolt(m: ImmediateMesh, a: Vector3, b: Vector3, width: float, jitter: float, n := 12) -> void:
	var side := (b - a).normalized().cross(Vector3.UP if absf((b - a).normalized().y) < .9 else Vector3.RIGHT).normalized()
	var up := side.cross((b - a).normalized())
	var p := a
	for i in range(1, n + 1):
		var k := float(i) / n
		var q := a.lerp(b, k) + (side * randf_range(-1, 1) + up * randf_range(-1, 1)) * jitter * sin(PI * k)
		for w in [side * width, up * width]:
			for v in [p - w, p + w, q + w, p - w, q + w, q - w]:
				m.surface_add_vertex(v)
		p = q


func _arc(paint: Callable, until: Callable) -> void:
	var mi := MeshInstance3D.new()
	var im := ImmediateMesh.new()
	mi.mesh = im
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	s.add_child(mi)
	var age := [0.0]
	live.append(func(dt):
		age[0] -= dt
		if age[0] <= 0.0:
			age[0] = .05
			im.clear_surfaces()
			im.surface_begin(Mesh.PRIMITIVE_TRIANGLES, glow)
			paint.call(im)
			im.surface_end()
		if until.call():
			mi.queue_free()
			return true
		return false)


func _storm(t: Dictionary, sec: float) -> void:
	var stop: float = s.clock + sec
	var ends: Array = t.ends.map(func(a): return s.v3(a))
	_arc(func(im):
		_bolt(im, s.v3(t.pts[0]), s.v3(t.pts[1]), .03, 1.1, 22)
		for c in t.pts:
			var a: Vector3 = s.v3(c)
			for i in 2:
				_bolt(im, a, ends.pick_random(), .018, .7, 16),
		func(): return s.clock > stop)
	later(1.1, func(): s.synth.play("zap"))
	later(2.2, func(): s.synth.play("zap"))
	later(sec, func():
		t.on = false
		for n in t.show:
			N(n).visible = false)


func _ladder(t: Dictionary) -> void:
	var a: Vector3 = s.v3(t.base)
	var b: Vector3 = s.v3(t.top)
	_arc(func(im):
		var k := fposmod(s.clock * .55, 1.0)
		var p := a.lerp(b, k)
		var g: float = lerpf(t.gap[0], t.gap[1], k)
		_bolt(im, p + Vector3(0, 0, g), p - Vector3(0, 0, g), .012, .05 + k * .16, 10),
		func(): return not t.on)


func _plasma(t: Dictionary) -> void:
	var c: Vector3 = s.v3(t.base)
	_arc(func(im):
		var hand: Vector3 = (s.cam.global_position - c).normalized()
		for i in 7:
			var d := hand if i < 2 else Vector3(sin(i * 2.4 + s.clock), sin(i * 1.7 + s.clock * .7), cos(i * 2.4 + s.clock * .9)).normalized()
			_bolt(im, c, c + d * t.radius, .007, .07, 9),
		func(): return not t.on)


# ------------------------------------------------------------------ museum
func _crank(t: Dictionary) -> void:
	t.charge = minf(1.0, t.get("charge", 0.0) + .19)
	if not t.on:
		t.on = true
		live.append(func(dt):
			t.charge = maxf(0.0, t.charge - dt * .07)
			N(t.node).rotate_object_local(Vector3.BACK, dt * 9.0 * t.charge)
			for i in t.nodes.size():
				N(t.nodes[i]).visible = t.charge > (i + .5) / t.nodes.size() * .9
			t.on = t.charge > 0.0
			return not t.on)
	if t.charge > .85:
		_words(t)


func _cradle(t: Dictionary) -> bool:
	var e: float = s.clock - t.t0
	var k := exp(-e * .035)
	var a := .75 * k * cos(TAU * e / t.period)
	for i in 5:
		var out: float = a if (a > 0.0 and i >= 5 - t.n) or (a < 0.0 and i < t.n) else 0.0
		N(t.nodes[i]).basis = R(t.nodes[i]).basis * Basis(Vector3.BACK, out)
	var sg := signf(a)
	if sg != t.get("sg", 1.0):
		t.sg = sg
		if s.body.global_position.distance_to(s.v3(t.at)) < 14.0:
			s.synth.play("click", -10.0 + linear_to_db(k))
	return e > 70.0 and not _rest_cradle(t)


func _rest_cradle(t: Dictionary) -> bool:
	t.on = false
	for n in t.nodes:
		N(n).basis = R(n).basis
	return false


func _drop(t: Dictionary) -> void:
	if t.on:
		return
	t.on = true
	var air: bool = t.n % 2 == 0
	var ball := N(t.nodes[0])
	var plume := N(t.nodes[1])
	var y0 := [R(t.nodes[0]).origin.y, R(t.nodes[1]).origin.y]
	var t0: float = s.clock
	live.append(func(_dt):
		var e: float = s.clock - t0
		if e < 1.2:
			ball.position.y = y0[0] + t.rise * smoothstep(0.0, 1.1, e)
			plume.position.y = y0[1] + t.rise * smoothstep(0.0, 1.1, e)
			return false
		e -= 1.6
		if e < 0.0:
			return false
		var fall := 4.9 * e * e
		ball.position.y = y0[0] + maxf(0.0, t.rise - fall)
		var slow: float = e * 1.15 if air else fall
		plume.position.y = y0[1] + maxf(0.0, t.rise - slow)
		plume.position.x = R(t.nodes[1]).origin.x + (sin(e * 4.0) * .16 if air and slow < t.rise else 0.0)
		if slow >= t.rise and fall >= t.rise:
			s.say("", t.words[0 if air else 1])
			s.synth.play("clunk")
			t.n += 1
			t.on = false
			if not air:
				s.tick(t.tick)
			return true
		return false)


func _well(t: Dictionary) -> void:
	var name: String = t.nodes[t.n % t.nodes.size()]
	t.n += 1
	var b := N(name)
	var c: Vector3 = s.v3(t.base)
	var st := {"r": t.radius * .97, "a": PI, "go": true}
	b.visible = true
	live.append(func(dt):
		st.r -= dt * (.05 + .05 / maxf(.15, st.r))
		st.a += dt * 1.7 * pow(st.r / t.radius, -1.5)
		var k: float = st.r / 1.7
		b.position = c + Vector3(cos(st.a) * st.r, .16 - .16 / maxf(.09, k) + .08, sin(st.a) * st.r)
		if st.r < .17:
			b.visible = false
			s.synth.play("clunk", -14.0)
			return true
		return false)
	_words(t)


func _race(t: Dictionary) -> void:
	if t.on:
		return
	t.on = true
	var t0: float = s.clock
	var tracks: Array = t.runs.map(func(n): return s.named(n)[0])
	live.append(func(_dt):
		var e: float = (s.clock - t0) * .55                  # slowed down so the eye can judge it
		var all := true
		for r in tracks:
			N(r.node).position = s.along(r, minf(e, r.time[-1]))[0]
			all = all and e >= r.time[-1]
		if all:
			var order := range(3)
			order.sort_custom(func(a, b): return tracks[a].time[-1] < tracks[b].time[-1])
			s.say("", "%s wins in %.2f s, then %s at %.2f s and %s at %.2f s. %s" % [t.names[order[0]], tracks[order[0]].time[-1], t.names[order[1]], tracks[order[1]].time[-1], t.names[order[2]], tracks[order[2]].time[-1], t.words], 9.0)
			later(3.0, func():
				for r in tracks:
					N(r.node).position = r.p[0]
				t.on = false)
		return all)


func _arm(t: Dictionary) -> void:
	## Two-bone reach: base turns, upper and fore arm solve the triangle, hand stays level.
	t.on = true
	var h := .24
	var pads: Array = t.pads.map(func(a): return s.v3(a))
	var jobs := []
	if t.n % 2 == 0:
		jobs = [[0, pads[0], pads[1] + Vector3(0, h, 0)], [2, pads[2], pads[1] + Vector3(0, h * 2, 0)]]
	else:
		jobs = [[2, pads[1] + Vector3(0, h * 2, 0), pads[2]], [0, pads[1] + Vector3(0, h, 0), pads[0]]]
	t.n += 1
	var home: Vector3 = pads[1] + Vector3(0, 1.35, 0)
	var at := {"p": t.get("hand", home)}
	var path := []
	for j in jobs:
		path += [[j[1] + Vector3(0, .5, 0), null, .9], [j[1], null, .5], [j[1] + Vector3(0, .6, 0), j[0], .5], [j[2] + Vector3(0, .6, 0), j[0], 1.0], [j[2], j[0], .6], [j[2] + Vector3(0, .5, 0), null, .5]]
	path.append([home, null, .8])
	var tw := s.create_tween()
	for q in path:
		_glide(tw, t, at, q, h)
	tw.tween_callback(func():
		t.hand = home
		t.on = false)


func _glide(tw: Tween, t: Dictionary, at: Dictionary, q: Array, h: float) -> void:
	var st := {}
	tw.tween_callback(func():
		st.from = at.p
		s.synth.play("servo", -18.0))
	tw.tween_method(func(k):
		var p: Vector3 = st.from.lerp(q[0], k)
		at.p = p
		_reach(t, p + Vector3(0, h + .2, 0))
		if q[1] != null:
			N(t.blocks[q[1]]).position = p, 0.0, 1.0, q[2]).set_trans(Tween.TRANS_SINE)


func _reach(t: Dictionary, to: Vector3) -> void:
	var base := N(t.nodes[0])
	var d := to - base.global_position - Vector3(0, .45, 0)
	base.rotation.y = atan2(-d.x, -d.z)
	var r := Vector2(d.x, d.z).length()
	var L := clampf(Vector2(r, d.y).length(), .15, 1.89)
	var bend := PI - acos(clampf((1.0 + .81 - L * L) / 1.8, -1.0, 1.0))
	var lift := atan2(r, d.y) - acos(clampf((1.0 + L * L - .81) / (2.0 * L), -1.0, 1.0))
	N(t.nodes[1]).rotation = Vector3(-lift, 0, 0)
	N(t.nodes[2]).rotation = Vector3(-bend, 0, 0)
	N(t.nodes[3]).rotation = Vector3(lift + bend, 0, 0)


func _copy(_dt: float) -> void:
	var p := mirror
	var root: Node3D = p.root
	var v := Vector2(s.body.velocity.x, s.body.velocity.z).length()
	var w: float = sin(s.clock * 9.0) * clampf(v / 4.0, 0.0, 1.0) * .7
	root.rotation.y = -s.yaw + PI                           # a mirror image of the player's heading
	root.position.y = s.rest[p.id].origin.y + clampf(s.body.global_position.y - .6, 0.0, .9)
	s.acts._turn(p, "Leg_L", w)
	s.acts._turn(p, "Leg_R", -w)
	s.acts._turn(p, "Arm_L", -w + maxf(0.0, s.pitch) * 2.4)
	s.acts._turn(p, "Arm_R", w + maxf(0.0, s.pitch) * 2.4)
	s.acts._turn(p, "Head", s.pitch)


# ------------------------------------------------------------------ island
func _party(t: Dictionary) -> void:
	t.on = not t.on
	party = t.on
	s.set_hour(21.0 if party else 10.5)
	for n in t.floor:
		N(n).visible = false
	if party:
		s.say("Juno Vale, DJ", "Halcyon Island! Shoes are optional!")
		for i in 8:
			later(1.5 + i * .8, func(): s.firework(Vector3(randf_range(-30, 40), randf_range(26, 38), randf_range(-70, -40))))


func _music(dt: float) -> void:
	beat -= dt
	if beat > 0.0:
		return
	beat += .13
	var far: float = s.body.global_position.distance_to(Vector3(17, 0, 8))
	var vol := -5.0 - far * .22
	for i in 4:
		N("Disco_%d" % i).visible = (step / 2 + i) % 4 < 2
	if vol > -32.0:
		if step % 4 == 0:
			s.synth.note("drum", 36, vol)
		if step % 8 == 4:
			s.synth.play("shake", vol - 8.0)
		var bass: int = [45, 45, 48, 43][step / 16 % 4]
		if step % 4 == 2:
			s.synth.note("organ", bass, vol - 6.0)
		if step % 16 in [0, 3, 6, 10, 12]:
			s.synth.note("pluck", bass + [24, 31, 36, 34, 27][step % 5], vol - 6.0)
	step += 1


func _tune(t: Dictionary, inst: String, notes: Array, sec: float) -> void:
	tunes[t.uid] = {"owner": t, "inst": inst, "notes": notes, "beat": sec, "t": 0.0, "i": 0}


func _tunes(dt: float) -> void:
	for q in tunes.values():
		q.t -= dt
		if q.t > 0.0:
			continue
		q.t += q.beat
		var n := int(q.notes[q.i % q.notes.size()])
		var vol: float = -4.0 - s.body.global_position.distance_to(s.v3(q.owner.at)) * .5
		if n > 0 and vol > -34.0:
			s.synth.note(q.inst, n, vol)
		if q.inst == "samba" and q.i % 2 == 0 and vol > -34.0:
			s.synth.note("drum", 43 if q.i % 4 == 0 else 50, vol - 3.0)
		q.i += 1


func _break(t: Dictionary) -> void:
	if t.on:
		return
	if t.n > 0:                                             # rack them again
		for n in t.nodes:
			N(n).transform = R(n)
		t.n = 0
		t.text = "Break"
		return
	t.on = true
	t.n = 1
	var c: Vector3 = s.v3(t.to)
	var P := []
	var V := []
	for n in t.nodes:
		P.append(Vector2(N(n).position.x - c.x, N(n).position.z - c.z))
		V.append(Vector2.ZERO)
	V[-1] = Vector2(7.5, randf_range(-.25, .25))
	var X: float = t.size[0] - .05
	var Z: float = t.size[1] - .05
	live.append(func(dt):
		var moving := false
		for _k in 6:
			var h: float = dt / 6.0
			for i in P.size():
				P[i] += V[i] * h
				if absf(P[i].x) > X:
					P[i].x = signf(P[i].x) * X
					V[i].x *= -.8
				if absf(P[i].y) > Z:
					P[i].y = signf(P[i].y) * Z
					V[i].y *= -.8
				for j in range(i):
					var d: Vector2 = P[i] - P[j]
					var L := d.length()
					if L < .1 and L > .0001:
						d /= L
						var push: float = (.1 - L) * .5
						P[i] += d * push
						P[j] -= d * push
						var rel: float = (V[i] - V[j]).dot(d)
						if rel < 0.0:
							V[i] -= d * rel * .97
							V[j] += d * rel * .97
							if rel < -.8:
								s.synth.play("click", -16.0)
		for i in P.size():
			V[i] = V[i].move_toward(Vector2.ZERO, dt * .9)
			moving = moving or V[i].length() > .01
			var n := N(t.nodes[i])
			n.position = Vector3(c.x + P[i].x, n.position.y, c.z + P[i].y)
			if V[i].length() > .01:
				n.rotate(Vector3(V[i].y, 0, -V[i].x).normalized(), V[i].length() * dt / .05)
		if not moving:
			t.on = false
			t.text = "Rack the balls"
		return not moving)


func _roulette(t: Dictionary) -> void:
	if t.on:
		return
	t.on = true
	var c: Vector3 = s.v3(t.to)
	var st := {"w": 5.0 + randf(), "b": -9.0 - randf() * 2.0, "a": randf() * TAU, "e": 0.0}
	live.append(func(dt):
		st.e += dt
		st.w = maxf(0.0, st.w - dt * .75)
		N(t.node).rotate_object_local(Vector3.UP, st.w * dt)
		if st.e < 4.5:
			st.b *= 1.0 - dt * .35
			st.a += st.b * dt
		else:
			st.a -= st.w * dt                               # settled in a pocket, so it turns with the wheel
		var r: float = lerpf(.47, .33, smoothstep(3.0, 4.5, st.e))
		N(t.ball).position = c + Vector3(cos(st.a) * r, 0, sin(st.a) * r)
		if st.w > 0.0 or st.e < 5.0:
			return false
		var local: Vector3 = N(t.node).global_transform.affine_inverse() * N(t.ball).global_position
		var k := int(fposmod(atan2(-local.z, local.x), TAU) / TAU * 24.0)
		s.say("Delphine, croupier", "Green. The house thanks you." if k == 0 else "%d, %s." % [k, "red" if k % 2 else "black"])
		t.on = false
		return true)


func _slots(t: Dictionary) -> void:
	if t.on:
		return
	t.on = true
	var lucky := randf() < .2
	var stop := []
	for i in 3:
		stop.append(randi() % 8)
	if lucky:
		stop = [stop[0], stop[0], stop[0]]
	var t0: float = s.clock
	live.append(func(_dt):
		var e: float = s.clock - t0
		for i in 3:
			var T := 1.4 + i * .5
			var a: float = float(stop[i]) / 8.0 * TAU
			var turn := a + maxf(0.0, T - e) * 14.0
			N(t.nodes[i]).basis = R(t.nodes[i]).basis * Basis(Vector3.BACK, turn)
		if e < 2.5:
			return false
		var win: bool = stop[0] % 4 == stop[1] % 4 and stop[1] % 4 == stop[2] % 4
		s.say("", "Three of a kind! The machine plays a tiny fanfare." if win else "Nothing. The lights wink, as if it was close.")
		s.synth.play("chime" if win else "clunk")
		t.on = false
		return true)


func drive(dt: float) -> void:
	var n := N(boat.t.node)
	var m: Vector2 = s.push if s.auto else s._move()
	boat.v = move_toward(boat.v, -m.y * (13.0 if m.y < 0.0 else 4.0), dt * (5.0 if m.y != 0.0 else 2.0))
	n.rotation.y -= m.x * dt * clampf(absf(boat.v) / 5.0, 0.0, 1.0) * 1.1 * (1.0 if boat.v >= 0.0 else -1.0)
	var go: Vector3 = n.global_basis.x.normalized() * boat.v * dt
	if _afloat(n.position + go):
		n.position += go
	else:
		boat.v *= -.35
	n.position.y = R(boat.t.node).origin.y + .04 * sin(s.clock * 2.1)
	var f := n.global_basis.x.normalized()
	var want := n.position - f * 6.4 + Vector3(0, 2.7, 0)
	s.cam.global_position = s.cam.global_position.lerp(want, minf(1.0, dt * 5.0)) if s.cam.global_position.distance_to(want) < 30.0 else want
	s.cam.look_at(n.position + f * 3.0 + Vector3(0, .9, 0))
	s.body.global_position = n.position


func _afloat(p: Vector3) -> bool:
	var q := Vector2(p.x, -p.z)
	if q.length() > 250.0:
		return false
	if not boat.has("land"):
		var pts := PackedVector2Array()
		for a in s.info.shore:
			pts.append(Vector2(a[0], a[1]) * 1.03)
		boat.land = pts
	if Geometry2D.is_point_in_polygon(q, boat.land):
		return false
	for b in s.info.blocks:
		if q.x > b[0] - 1.2 and q.x < b[1] + 1.2 and q.y > b[2] - 1.2 and q.y < b[3] + 1.2:
			return _inside_already(N(boat.t.node).position, b)
	return true


func _inside_already(p: Vector3, b: Array) -> bool:
	## The mooring itself touches the float, so a boat that starts there may leave.
	return p.x > b[0] - 1.2 and p.x < b[1] + 1.2 and -p.z > b[2] - 1.2 and -p.z < b[3] + 1.2


func dock() -> void:
	N(boat.t.node).transform = R(boat.t.node)
	boat.v = 0.0
	s.body.global_position = s.v3(boat.t.exit)
	s.body.velocity = Vector3.ZERO
	s.yaw = PI
	s.pitch = 0.0
	s.mode = "walk"


# ------------------------------------------------------------------ every frame
func _aboard(t: Dictionary) -> bool:
	var d: Vector3 = s.body.global_position - t.body.position
	return absf(d.x) < t.size * .5 and absf(d.z) < t.size * .5 and absf(d.y) < .8


func update(dt: float) -> void:
	for t in lifts:
		if absf(t.h - t.want) > .001:
			var was: float = t.h
			var on := _aboard(t)
			t.h = move_toward(t.h, t.want, dt * (3.2 if t.rise > 8.0 else 1.8))
			t.body.position.y = R(t.node).origin.y + t.h
			N(t.node).position.y = t.body.position.y
			if on:
				s.body.global_position.y += t.h - was
	for q in timers.duplicate():
		q[0] -= dt
		if q[0] <= 0.0:
			timers.erase(q)
			q[1].call()
	for f in live.duplicate():
		if f.call(dt):
			live.erase(f)
	if mirror:
		_copy(dt)
	if party:
		_music(dt)
	_tunes(dt)
