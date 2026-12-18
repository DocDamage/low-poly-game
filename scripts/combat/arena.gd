extends Node3D
## The Iron Rope Gym: a boxing ring and the first place to fight. Played as an
## outing (scripts/quad/outing.gd, mode "fight"): the ladder of five opponents,
## each with a cash prize, and trainer sessions that teach a style when their task
## is done (parries, grabs or counters). Losing wakes the player in the corner and
## costs the defeat fee. Progress: trade.player()["combat"].
##
## Controls: WASD move (camera-relative) • mouse look • LMB / J light • RMB / K heavy
## • F grab (after a sidestep: throw) • hold Shift guard (press just before a hit to
## parry, then attack to counter) • Space dodge • Q / E sidestep • 1-4 or Tab style •
## R special (sword styles: launcher, aerials, dash slash, energy wave, finisher).
## Gamepad: X light, Y heavy, B grab, R3 special, RB guard, A dodge, LB sidestep, D-pad style.
## Tuning: data/combat/combat_styles.json "arena". Design: docs/player-character-combat-decisions.md.

const Life = preload("res://scripts/world/citizen_life.gd")
const STYLE_ORDER := ["street", "wing_chun", "wrestling", "police", "katana", "dual"]
## Seconds of slow motion left after a finisher starts, and its speed.
var slow_left := 0.0

var tour
var player: Fighter
var foe: Fighter
var brain: CombatAI
var rung := 0
var trainer := ""
var task_done := 0
var cam_yaw := 0.0
var cam_pitch := -0.22
var message := ""
var message_left := 0.0
var over := false
var over_left := 0.0
var combo_shown := 0
var _guard_key := false
var _hud: Control
var _crowd: Array = []
var _time := 0.0


static func book(p: Dictionary) -> Dictionary:
	var b: Dictionary = p.get_or_add("combat", {})
	if not b.has("styles"):
		b["styles"] = CombatRules.data().starter_styles.duplicate()
	for k in ["rung", "wins", "losses"]:
		if not b.has(k):
			b[k] = 0
	if not b.has("trained"):
		b["trained"] = {}
	return b


## The phone page section listing the ladder and trainers.
static func page(p) -> void:
	var a: Dictionary = CombatRules.data().arena
	var b := book(p.main.life.trade.player())
	p.note("%s    /    Fighting & training" % String(a.name).to_upper(), true)
	var ladder: Array = a.ladder
	var next := mini(int(b.rung), ladder.size() - 1)
	var role: Dictionary = CombatRules.data().enemies[ladder[next][0]]
	p.action("Ladder bout %d / %d   •   %s   •   entry $%d, prize $%d" % [next + 1, ladder.size(), role.name, int(a.entry_fee), int(ladder[next][1])],
		load("res://scripts/quad/outing.gd").start.bind(p, "fight", next, 0))
	var i := 0
	for id in a.trainers:
		i += 1
		var t: Dictionary = a.trainers[id]
		var learned: bool = id in b.styles
		if learned:
			p.note("%s   •   %s learned" % [t.teacher, CombatRules.style(id).name])
		else:
			p.action("Train with %s   •   learn %s" % [t.teacher, CombatRules.style(id).name], load("res://scripts/quad/outing.gd").start.bind(p, "fight", 0, i))
	p.note("Styles: %s   •   %d wins, %d losses" % [", ".join(b.styles.map(func(s): return CombatRules.style(s).name)), int(b.wins), int(b.losses)])


func setup(host, n: int, goal: int) -> void:
	tour = host
	rung = n
	if goal > 0:
		trainer = String(CombatRules.data().arena.trainers.keys()[goal - 1])
	tour.get_node("Reticle").hide()
	_build_ring()
	var city: Dictionary = tour.phone.cam.ed.world.city
	var b := book(tour.phone.main.life.trade.player())
	player = Fighter.new()
	add_child(player)
	player.known_styles = b.styles.duplicate()
	player.setup(tour.person(37, city.get("player", {})), String(b.styles[0]), Vector3(0, 0, 2.2), 0.0, 3)
	player.display_name = String(city.get("player", {}).get("name", "You"))
	var a: Dictionary = CombatRules.data().arena
	var role_id: String = String(a.trainers[trainer].partner) if trainer != "" else String(a.ladder[rung][0])
	var role: Dictionary = CombatRules.data().enemies[role_id]
	var look: Dictionary = role.get("look", {}).duplicate()
	foe = Fighter.new()
	add_child(foe)
	foe.setup(tour.person(200 + rung * 7 + role_id.length(), look), String(role.style), Vector3(0, 0, -2.2), PI, 9)
	brain = CombatAI.new(foe, player, role_id, 17 + rung)
	if trainer != "" and CombatRules.style(trainer).has("weapon") and not trainer in player.known_styles:
		# sword lessons lend a practice blade for the session
		player.known_styles.append(trainer)
		player.switch_style(trainer)
	if trainer != "":
		foe.damage_scale = 0.5
		foe.display_name = String(a.trainers[trainer].teacher)
	for f in [player, foe]:
		f.bounds = float(a.ring_half_m)
	player.opponents = [foe]
	foe.opponents = [player]
	player.event.connect(_on_event)
	foe.event.connect(_on_event)
	cam_yaw = 0.0
	_hud = Control.new()
	tour.add_child(_hud)
	_hud.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_hud.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_hud.draw.connect(_draw_hud)
	if trainer != "":
		say(String(a.trainers[trainer].line), 6.0)
	else:
		_pay(-int(a.entry_fee), "entry fee")
		say("%s   vs   %s" % [player.display_name, foe.display_name], 3.0)
	_help()


func _build_ring() -> void:
	var half := float(CombatRules.data().arena.ring_half_m)
	var mat := func(c: Color) -> StandardMaterial3D:
		var m := StandardMaterial3D.new()
		m.albedo_color = c
		m.roughness = 0.8
		return m
	var floor := MeshInstance3D.new()
	var fm := BoxMesh.new()
	fm.size = Vector3(30, 0.2, 30)
	floor.mesh = fm
	floor.position.y = -0.7
	floor.material_override = mat.call(Color("3a3532"))
	add_child(floor)
	var canvas := MeshInstance3D.new()
	var cm := BoxMesh.new()
	cm.size = Vector3(half * 2 + 1.0, 0.6, half * 2 + 1.0)
	canvas.mesh = cm
	canvas.position.y = -0.3
	canvas.material_override = mat.call(Color("d9d2c2"))
	add_child(canvas)
	var apron := MeshInstance3D.new()
	var am := BoxMesh.new()
	am.size = Vector3(half * 2 + 1.1, 0.5, half * 2 + 1.1)
	apron.mesh = am
	apron.position.y = -0.36
	apron.material_override = mat.call(Color("8f1d24"))
	add_child(apron)
	var post_mesh := CylinderMesh.new()
	post_mesh.top_radius = 0.08
	post_mesh.bottom_radius = 0.08
	post_mesh.height = 1.5
	var corner := half + 0.45
	var colors := [Color("b52c2c"), Color("2c4fb5"), Color("e9e3d6"), Color("e9e3d6")]
	var i := 0
	for x in [-1.0, 1.0]:
		for z in [-1.0, 1.0]:
			var post := MeshInstance3D.new()
			post.mesh = post_mesh
			post.position = Vector3(x * corner, 0.75, z * corner)
			post.material_override = mat.call(colors[i])
			add_child(post)
			i += 1
	for h in [0.45, 0.8, 1.15]:
		for side in 4:
			var rope := MeshInstance3D.new()
			var rm := BoxMesh.new()
			rm.size = Vector3(corner * 2, 0.04, 0.04)
			rope.mesh = rm
			var a := side * PI / 2.0
			rope.rotation.y = a
			rope.position = Basis(Vector3.UP, a) * Vector3(0, h, corner)
			rope.material_override = mat.call(Color("efe9df"))
			add_child(rope)
	var lamp := OmniLight3D.new()
	lamp.position = Vector3(0, 6, 0)
	lamp.omni_range = 14
	lamp.light_energy = 1.6
	lamp.light_color = Color("ffe8c4")
	lamp.shadow_enabled = true
	add_child(lamp)
	for j in 14:
		var guest: Node3D = tour.person(300 + j)
		var side := j % 2
		guest.position = Vector3((j / 2 - 3) * 1.6, -0.6, (half + 3.2) * (1 if side == 0 else -1))
		guest.rotation.y = 0.0 if side == 0 else PI
		_crowd.append(guest)


func say(text: String, seconds := 2.0) -> void:
	message = text
	message_left = seconds


func _help() -> void:
	var s := CombatRules.style(player.style_id)
	var title := message if message_left > 0.0 else "%s   •   %s" % [CombatRules.data().arena.name, s.name]
	tour.hud(title, "LMB/J light   •   RMB/K heavy   •   R special (swords)   •   F grab   •   Shift guard (late = parry, then attack = counter)   •   Space dodge   •   Q/E sidestep   •   1-6 / Tab style")


func _on_event(kind: String, who: Fighter) -> void:
	var mine := who == player
	match kind:
		"parry":
			if mine:
				say("PARRY!   Attack now to counter", 1.2)
				if trainer != "" and String(CombatRules.data().arena.trainers[trainer].task) == "parry":
					_task_step()
		"counter":
			if mine:
				say("COUNTER!", 1.0)
				if trainer != "" and String(CombatRules.data().arena.trainers[trainer].task) == "counter":
					_task_step()
		"grab":
			if mine:
				say("THROW!", 1.0)
				if trainer != "" and String(CombatRules.data().arena.trainers[trainer].task) == "grab":
					_task_step()
		"special":
			if mine and trainer != "" and String(CombatRules.data().arena.trainers[trainer].task) == "special":
				_task_step()
		"air_hit":
			if mine:
				say("AIR COMBO!", 0.8)
				if trainer != "" and String(CombatRules.data().arena.trainers[trainer].task) == "aerial":
					_task_step()
		"finisher":
			say("FINISHER!", 2.0)
			slow_left = 1.6
		"knockdown":
			for g in _crowd:
				g.perform("wave", 0.0, 0.0)
		"defeated":
			_finish(not mine)
		"style":
			if mine:
				say(CombatRules.style(player.style_id).name, 1.0)


func _task_step() -> void:
	var t: Dictionary = CombatRules.data().arena.trainers[trainer]
	task_done += 1
	if task_done >= int(t.count) and not over:
		var b := book(tour.phone.main.life.trade.player())
		if not trainer in b.styles:
			b.styles.append(trainer)
		b.trained[trainer] = true
		player.known_styles = b.styles.duplicate()
		_dirty()
		say("%s teaches you %s!   Press %d to use it." % [t.teacher, CombatRules.style(trainer).name, STYLE_ORDER.find(trainer) + 1], 5.0)
		_end_in(5.0)
	else:
		say("%d / %d" % [task_done, int(t.count)], 1.2)


func _finish(won: bool) -> void:
	if over:
		return
	var a: Dictionary = CombatRules.data().arena
	var b := book(tour.phone.main.life.trade.player())
	if won:
		b.wins = int(b.wins) + 1
		if trainer == "":
			var prize := int(a.ladder[rung][1])
			_pay(prize, "prize, bout %d" % (rung + 1))
			if rung == int(b.rung):
				b.rung = mini(int(b.rung) + 1, a.ladder.size() - 1)
			say("YOU WIN   •   $%d" % prize, 5.0)
		else:
			say("You put %s down. Keep at the lesson." % foe.display_name, 4.0)
		player.motion.play(String(CombatRules.data().reactions.win), 0.2, 1.0, true)
	else:
		b.losses = int(b.losses) + 1
		_pay(-int(a.defeat_fee), "patched up in the corner")
		say("You wake up in the corner, $%d lighter." % int(a.defeat_fee), 5.0)
	_dirty()
	_end_in(5.0)


func _end_in(seconds: float) -> void:
	over = true
	over_left = seconds


func _pay(amount: int, label: String) -> void:
	var p: Dictionary = tour.phone.main.life.trade.player()
	if amount < 0 and float(p.get("cash", 0)) < -amount:
		amount = -int(p.get("cash", 0))
	if amount == 0:
		return
	Life.post(tour.phone.cam.ed.world.city, p, amount, "%s • %s" % [CombatRules.data().arena.name, label])
	_dirty()


func _dirty() -> void:
	tour.phone.hud.ed.history.mark_dirty()
	if tour.phone.tale.active():
		tour.phone.tale.dirty()


# --- input (scripts/quad/outing.gd calls these) -----------------------------------------

func controller(e: InputEvent) -> bool:
	if e is InputEventMouseButton and e.pressed:
		if e.button_index == MOUSE_BUTTON_LEFT:
			player.press("light")
			return true
		if e.button_index == MOUSE_BUTTON_RIGHT:
			player.press("heavy")
			return true
	if e is InputEventKey and not e.echo:
		var k: int = e.keycode
		if k == KEY_SHIFT:
			_guard_key = e.pressed
			player.guard(e.pressed)
			return true
		if not e.pressed:
			return false
		match k:
			KEY_J: player.press("light")
			KEY_K: player.press("heavy")
			KEY_F: player.press("grab")
			KEY_SPACE: player.dodge(_move_world())
			KEY_Q: player.sidestep(-1.0)
			KEY_E: player.sidestep(1.0)
			KEY_TAB: _cycle_style()
			KEY_R: player.press("special")
			KEY_1, KEY_2, KEY_3, KEY_4, KEY_5, KEY_6: player.switch_style(STYLE_ORDER[k - KEY_1])
			_: return false
		return true
	if e is InputEventJoypadButton:
		match e.button_index:
			JOY_BUTTON_RIGHT_SHOULDER:
				player.guard(e.pressed)
				return true
		if not e.pressed:
			return e.button_index in [JOY_BUTTON_X, JOY_BUTTON_Y, JOY_BUTTON_B, JOY_BUTTON_A, JOY_BUTTON_LEFT_SHOULDER, JOY_BUTTON_RIGHT_STICK]
		match e.button_index:
			JOY_BUTTON_X: player.press("light")
			JOY_BUTTON_Y: player.press("heavy")
			JOY_BUTTON_B: player.press("grab")
			JOY_BUTTON_RIGHT_STICK: player.press("special")
			JOY_BUTTON_A: player.dodge(_move_world())
			JOY_BUTTON_LEFT_SHOULDER: player.sidestep(-1.0 if tour.left.x < 0.0 else 1.0)
			JOY_BUTTON_DPAD_UP, JOY_BUTTON_DPAD_RIGHT: _cycle_style()
			JOY_BUTTON_DPAD_DOWN, JOY_BUTTON_DPAD_LEFT: _cycle_style(-1)
			_: return false
		return true
	return false


func button(_k, _pressed) -> void:
	pass


func look(v: Vector2) -> void:
	cam_yaw -= v.x
	cam_pitch = clampf(cam_pitch - v.y * 0.6, -0.7, 0.1)


func _cycle_style(dir := 1) -> void:
	var known: Array = player.known_styles
	if known.size() < 2:
		say("Learn more styles from the trainers.", 1.5)
		return
	var i := known.find(player.style_id)
	player.switch_style(String(known[posmod(i + dir, known.size())]))


var _move := Vector2.ZERO
func _move_world() -> Vector3:
	return Basis(Vector3.UP, cam_yaw) * Vector3(_move.x, 0, _move.y)


func step(dt: float, move: Vector2) -> void:
	if slow_left > 0.0:
		slow_left -= dt
		dt *= 0.35          # the finisher plays in slow motion
	_time += dt
	_move = move
	var target := foe.pos if foe.alive() and player.pos.distance_to(foe.pos) < float(CombatRules.data().movement.lock_range_m) else Vector3.INF
	player.walk(_move_world(), target)
	if _guard_key and player.state == "ready":
		player.guard(true)
	if not over:
		brain.tick(dt)
	else:
		foe.walk(Vector3.ZERO)
	player.step(dt)
	foe.step(dt)
	# soft lock: the camera drifts round to keep the opponent in view
	if target != Vector3.INF:
		var to := foe.pos - player.pos
		var want := atan2(-to.x, -to.z)
		cam_yaw = lerp_angle(cam_yaw, want, 1.0 - exp(-1.6 * dt))
	var basis := Basis(Vector3.UP, cam_yaw) * Basis(Vector3.RIGHT, cam_pitch)
	# over the shoulder, framing both fighters: aim between them, stand back and to the right
	var mid := player.pos.lerp(foe.pos, 0.4) if target != Vector3.INF else player.pos
	var focus := mid + Vector3.UP * 1.15
	var eye := player.pos + Vector3.UP * 1.45 + basis * Vector3(1.75, 1.05, 4.6)
	tour.view(to_global(eye), focus)
	for j in _crowd.size():
		if fmod(_time * 0.4 + j * 0.37, 3.0) < 0.6:
			_crowd[j].perform("wave", fmod(_time + j * 0.2, 1.0), 0.0)
	if message_left > 0.0:
		message_left -= dt
	if combo_shown != player._combo:
		combo_shown = player._combo
	_help()
	_hud.queue_redraw()
	if over:
		over_left -= dt
		if over_left <= 0.0:
			tour.finish()


func _draw_hud() -> void:
	var size := _hud.size
	var w := minf(420.0, size.x * 0.36)
	var font := ThemeDB.fallback_font
	for i in 2:
		var f: Fighter = player if i == 0 else foe
		var x := 32.0 if i == 0 else size.x - 32.0 - w
		var y := 92.0
		_hud.draw_rect(Rect2(x - 3, y - 3, w + 6, 24), Color(0, 0, 0, 0.55))
		var share := clampf(f.health / maxf(1.0, f.max_health), 0.0, 1.0)
		var bar := Rect2(x, y, w * share, 18) if i == 0 else Rect2(x + w * (1.0 - share), y, w * share, 18)
		_hud.draw_rect(bar, Color("e7c14b") if share > 0.3 else Color("e0473d"))
		var label := "%s   •   %s" % [f.display_name, CombatRules.style(f.style_id).name]
		_hud.draw_string_outline(font, Vector2(x, y + 44), label, HORIZONTAL_ALIGNMENT_LEFT if i == 0 else HORIZONTAL_ALIGNMENT_RIGHT, w, 18, 4, Color.BLACK)
		_hud.draw_string(font, Vector2(x, y + 44), label, HORIZONTAL_ALIGNMENT_LEFT if i == 0 else HORIZONTAL_ALIGNMENT_RIGHT, w, 18, Color.WHITE)
	if player._combo > 1 and player._combo_left > 0.0 or player.state == "attack" and player._combo > 1:
		var t := "%d HIT COMBO" % player._combo
		_hud.draw_string_outline(font, Vector2(32, 170), t, HORIZONTAL_ALIGNMENT_LEFT, -1, 26, 5, Color.BLACK)
		_hud.draw_string(font, Vector2(32, 170), t, HORIZONTAL_ALIGNMENT_LEFT, -1, 26, Color("ffd34d"))
	if player._counter_left > 0.0:
		_hud.draw_string_outline(font, Vector2(size.x * 0.5 - 80, size.y * 0.62), "COUNTER!", HORIZONTAL_ALIGNMENT_CENTER, 160, 30, 6, Color.BLACK)
		_hud.draw_string(font, Vector2(size.x * 0.5 - 80, size.y * 0.62), "COUNTER!", HORIZONTAL_ALIGNMENT_CENTER, 160, 30, Color("7fe0ff"))
