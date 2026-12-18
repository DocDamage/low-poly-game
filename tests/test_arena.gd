extends SceneTree
## The Iron Rope Gym in the real game (scripts/combat/arena.gd): it is listed on
## the phone, the ladder bout opens from Story mode and charges the entry fee,
## the player fights with real inputs (mouse, keys), the opponent fights back,
## a won bout pays the prize and moves the ladder on, a lost one wakes the player
## in the corner for the fee, and a trainer session teaches a style.
## Needs a sandboxed APPDATA: tools/run_headless_tests.py gives it one (--out).
var errors := 0
var shots := ""

func _initialize():
	change_scene_to_file("res://scenes/main.tscn")
	run.call_deferred()

func check(value, label):
	if not value: errors += 1
	print("PASS " if value else "FAIL ", label)

func shot(name: String):
	if shots == "" or DisplayServer.get_name() == "headless":
		return
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(shots.path_join("arena_%s.png" % name))

func key(g, k: int, pressed := true):
	var e := InputEventKey.new()
	e.keycode = k
	e.pressed = pressed
	return g.controller(e)

func frames(trip, n: int, move := Vector2.ZERO):
	for i in n:
		if not is_instance_valid(trip): return
		trip.game.step(1.0 / 30.0, move)
		await process_frame

func run():
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--shots="): shots = a.trim_prefix("--shots=")
	for i in 12: await process_frame
	var m = current_scene
	var phone = m.hud.phone
	await m.hud.start_role("Story")
	phone.tale.ui.cancel()
	for i in 8: await process_frame
	var cam = m.cinema
	cam.leave()
	cam.enter("Walk")
	var p: Dictionary = m.life.trade.player()
	p.cash = 500
	phone.open("Field trips")
	var listed := false
	for row in phone.rows.get_children():
		if row is Button and "Ladder bout" in row.text: listed = true
	check(listed, "the gym is on the phone's outings page")
	var Outing = preload("res://scripts/quad/outing.gd")
	Outing.start(phone, "fight", 0, 0)
	var trip = phone.trip
	check(trip != null and trip.game.has_method("controller"), "a ladder bout opens")
	var g = trip.game
	check(int(p.cash) == 480, "entry fee paid (%d)" % int(p.cash))
	g.brain.role = g.brain.role.duplicate()
	g.brain.role.aggression = 0.0     # hold still and stay open while the player is checked
	g.brain.role.block = 0.0; g.brain.role.parry = 0.0; g.brain.role.dodge = 0.0
	await frames(trip, 30, Vector2(0, -1))
	check(g.player.pos.z < 2.0, "W walks the player in")
	g.player.pos = g.foe.pos + Vector3(0, 0, 1.0)
	var before: float = g.foe.health
	var click := InputEventMouseButton.new()
	click.button_index = MOUSE_BUTTON_LEFT
	click.pressed = true
	g.controller(click)
	await frames(trip, 6)
	g.controller(click)
	await frames(trip, 20)
	await shot("punch")
	check(g.foe.health < before, "left clicks punch (%.0f -> %.0f)" % [before, g.foe.health])
	check(key(g, KEY_K), "K is heavy")
	await frames(trip, 40)
	await shot("heavy")
	check(not key(g, KEY_W), "movement keys stay with the outing")
	# let the opponent fight
	g.brain.role = CombatRules.data().enemies.brawler.duplicate()
	g.player.max_health = 1000.0    # the test player does not defend; keep it standing
	g.player.health = 1000.0
	var start_hp: float = g.player.health
	await frames(trip, 150)
	await shot("exchange")
	check(g.player.health < start_hp or g.player.state != "ready", "the opponent fights back")
	# finish it: a beaten opponent pays out
	g.player.max_health = 100.0
	if g.player.state in ["down", "defeated"]: g.player.get_up()
	await frames(trip, 50)
	g.foe.health = 1.0
	if g.foe.state in ["down", "defeated"]: g.foe.get_up()
	await frames(trip, 50)
	g.player.health = 100.0
	g.player.pos = g.foe.pos + Vector3(0, 0, 1.0)
	g.player.yaw = 0.0
	g.brain.role.aggression = 0.0
	g.brain.role.block = 0.0; g.brain.role.parry = 0.0; g.brain.role.dodge = 0.0
	for i in 120:
		if g.player.state == "ready" and g.foe.state == "ready": break
		await frames(trip, 1)
	g.player.pos = g.foe.pos + Vector3(0, 0, 1.0)
	g.player.yaw = 0.0
	g.foe.health = 1.0
	key(g, KEY_J)
	await frames(trip, 80)
	await shot("win")
	check(g.over and int(p.cash) == 480 + 60, "the win pays the prize (%d)" % int(p.cash))
	check(int(p.combat.rung) == 1 and int(p.combat.wins) == 1, "the ladder moves on")
	await frames(trip, 120)
	check(phone.trip == null, "the bout ends back on foot")
	# a loss
	phone.open("Field trips")
	Outing.start(phone, "fight", 1, 0)
	trip = phone.trip
	g = trip.game
	var cash: int = int(p.cash)
	g.player.health = 1.0
	g.foe.pos = g.player.pos + Vector3(0, 0, -1.0)
	g.foe.yaw = PI
	g.foe.press("heavy")
	await frames(trip, 90)
	await shot("loss")
	check(g.over and int(p.cash) == cash - 15 and int(p.combat.losses) == 1, "losing wakes you in the corner for the fee (%d -> %d)" % [cash, int(p.cash)])
	await frames(trip, 160)
	# a trainer session teaches Wing Chun
	phone.open("Field trips")
	Outing.start(phone, "fight", 0, 1)
	trip = phone.trip
	g = trip.game
	check(g.trainer == "wing_chun" and int(p.cash) == cash - 15, "a trainer session is free")
	for i in 4: g._on_event("parry", g.player)
	check("wing_chun" in p.combat.styles, "four parries learn Wing Chun")
	check(key(g, KEY_2) and g.player.style_id == "wing_chun", "2 switches to it at once")
	await frames(trip, 20)
	await shot("wing_chun")
	await frames(trip, 200)
	print("ERRORS ", errors)
	quit(1 if errors else 0)
