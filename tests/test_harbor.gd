extends SceneTree
## Reproducible mixed-use city, isolated from normal settings and recovery files.
var out: String
var ed
var w
var m
var fails := 0


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	out = args[args.find("--out") + 1].replace("\\", "/")
	if not OS.get_user_data_dir().replace("\\", "/").begins_with(out + "/user/"):
		quit(2)
		return
	change_scene_to_file("res://scenes/main.tscn")
	run.call_deferred()
	create_timer(180).timeout.connect(func(): quit(2))


func check(ok: bool, label: String) -> void:
	if not ok:
		fails += 1
	print("PASS " if ok else "FAIL ", label)


func frames(n: int) -> void:
	for i in n:
		await process_frame


func screen(p: Vector2) -> Vector2:
	return ed.rig.camera.unproject_position(Vector3(p.x, 0, p.y))


func street(a: Vector2, b: Vector2) -> void:
	ed.roads.begin(screen(a), false, false)
	ed.roads.update(screen(b), false)
	print(ed.roads.finish())


func block(style: int, area: Rect2) -> void:
	var d = ed.district
	d.style = style
	d.stroking = true
	d.density = 100
	d.greenery = 85
	d.seed_value = 87 + style
	d.plan(area)
	check(d.lots.size() > 0, "style " + d.STYLES[style])
	print(d.finish())


func run() -> void:
	await frames(12)
	m = current_scene
	ed = m.editor
	w = ed.world
	m.help.hide()
	w.set_grid(1, Vector2.ZERO, true, false)
	w.set_ground({"color": [0.37, 0.53, 0.31]})
	ed.rig.distance = 380
	ed.rig.yaw = 26
	ed.rig.pitch = -38
	ed.rig.snap_to_target()
	await frames(6)
	for x in range(-500, 501, 8):
		w.water.paint(Vector2(x, 228 + sin(float(x) * 0.018) * 6), 111, true, w.world_rect(), 0.0)
	for z in range(-280, 160, 5):
		w.water.paint(Vector2(172 + 16 * sin(z * 0.022), z), 19, true, w.world_rect(), 0.0)
	w.water.rebuild()
	for i in 8:
		w.terrain.sculpt(Vector2(-196 + i * 50, -215 + sin(i * 2) * 13), 75, "raise", 30 + 18 * sin(i * 2))
	w.terrain.rebuild()
	ed.set_tool("road")
	ed.roads.set_kit("lpr_street12")
	ed.roads.set_decorate(true)
	for z in [-102, -42, 18, 78]:
		street(Vector2(-150, z), Vector2(138, z))
	for x in [-150, -78, -6, 66, 138]:
		street(Vector2(x, -102), Vector2(x, 78))
	await frames(5)
	ed.set_tool("district")
	block(0, Rect2(-141, -94, 55, 43))
	block(0, Rect2(-69, -94, 55, 43))
	block(3, Rect2(3, -94, 55, 43))
	block(5, Rect2(75, -94, 55, 43))
	block(0, Rect2(-141, -34, 55, 43))
	block(1, Rect2(-69, -34, 55, 43))
	block(1, Rect2(3, -34, 55, 43))
	block(2, Rect2(75, -34, 55, 43))
	block(2, Rect2(-141, 26, 55, 43))
	block(2, Rect2(-69, 26, 55, 43))
	block(0, Rect2(3, 26, 55, 43))
	block(0, Rect2(75, 26, 55, 43))
	block(4, Rect2(-143, 86, 274, 22))
	var a = ed.avenues
	var connector = a.options()
	connector.points = [[138, -42], [185, -42], [235, -25], [251, -44]]
	connector.bike = true
	var ring = a.options()
	ring.kind = 3
	ring.points = [[271, -44], [291, -44]]
	a.commit([connector, ring])
	ed.landscape.forest(Vector2(-195, -85), 46, 19)
	ed.landscape.forest(Vector2(-84, -158), 43, 57)
	ed.landscape.forest(Vector2(240, 52), 48, 115)
	ed.set_tool("select")
	await frames(20)
	for i in 550:
		if w.objects.values().all(func(o): return o.loaded or o.missing):
			break
		await process_frame
	check(w.missing_objects().is_empty() and w.objects.values().all(func(o): return o.loaded), "complete load")
	check(a.bridge_count > 0, "harbor bridge")
	check(w.objects.values().any(func(o): return o.asset_id == "@site/Dock"), "coastal piers")
	print("OBJECTS ", w.objects.size())
	ed.rig.target = Vector3(15, 2, 2)
	ed.rig.distance = 300
	ed.rig.yaw = -28
	ed.rig.pitch = -36
	ed.rig.snap_to_target()
	m.cinema.bookmark()
	ed.rig.target = Vector3(-40, 5, 12)
	ed.rig.distance = 146
	ed.rig.yaw = -45
	ed.rig.pitch = -27
	m.cinema.bookmark()
	ed.rig.target = Vector3(55, 0, 55)
	ed.rig.distance = 154
	ed.rig.yaw = 12
	ed.rig.pitch = -32
	m.cinema.bookmark()
	ed.rig.from_dict(w.city.views[0])
	check(ed.save_world(out + "/Harbor.world.json"), "save harbor")
	m.toggle_play()
	m.cinema.preset(1)
	m.cinema.lens(false, false, true)
	await frames(40)
	print(
		"GRAPH ",
		m.life.graph.get_point_count(),
		" CARS ",
		m.life.cars.size(),
		" SIGNALS ",
		m.life.lights.size(),
		" BATCH ",
		m.batching.stats
	)
	check(m.life.lights.size() > 5 and m.life.vessels.size() > 0, "signals and shipping")
	check(m.life.trees.size() > 10, "trees")
	var tree = m.life.trees.front()
	var angle: float = tree._model.rotation.z
	var bird: Vector3 = m.life.birds[0].position
	var boat: Vector3 = m.life.vessels[0].node.position
	var walker = m.life.agents.filter(func(agent): return agent.ped).front()
	var walker_pos: Vector3 = walker.node.position
	await frames(30)
	check(absf(angle - tree._model.rotation.z) > 0.00001, "tree sway")
	check(m.life.birds[0].position.distance_to(bird) > 0.1, "flying birds")
	check(m.life.vessels[0].node.position.distance_to(boat) > 0.1, "boat motion")
	check(walker.node.position.distance_to(walker_pos) > 0.1, "pedestrian motion")
	check(await m.cinema.photo(out + "/Harbor.png") == OK, "photo")
	m.cinema.preset(3)
	await frames(12)
	check(
		m.life.lamps.size() > 0 and m.life.lamps.front().visible and m.life.windows.front().city_glow != null,
		"windows and lamps"
	)
	await m.cinema.photo(out + "/Night.png")
	print("HARBOR FAILURES ", fails)
	quit(int(fails > 0))
