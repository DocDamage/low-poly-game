extends SceneTree
var fails := 0
var m
var ed
var w
var out: String


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	out = args[args.find("--out") + 1].replace("\\", "/")
	if not OS.get_user_data_dir().replace("\\", "/").begins_with(out + "/user/"):
		quit(2)
		return
	change_scene_to_file("res://scenes/main.tscn")
	run.call_deferred()
	create_timer(160).timeout.connect(func(): quit(2))


func check(ok: bool, label: String) -> void:
	if not ok:
		fails += 1
	print("PASS " if ok else "FAIL ", label)


func frames(n: int) -> void:
	for i in n:
		await process_frame


func screen(x: float, z: float) -> Vector2:
	return ed.rig.camera.unproject_position(Vector3(x, 0, z))


func run() -> void:
	await frames(12)
	m = current_scene
	ed = m.editor
	w = ed.world
	m.help.hide()
	ed.set_tool("district")
	var generate = m.tool_options._row.get_child(0)
	generate.pressed.emit()
	await frames(2)
	check(m.tool_options.get_child(-1) is ConfirmationDialog, "city dialog opens")
	m.tool_options.get_child(-1).canceled.emit()
	ed.set_tool("select")
	var gen = load("res://scripts/world/city_generator.gd").new()
	for theme in 4:
		var result = gen.generate(ed, 400, theme, 142)
		print(result)
		var total = w.objects.size()
		check(total > 50 and ed.avenues.routes.size() >= 8, "generated streets and parcels")
		var roles = w.objects.values().map(func(o): return o.extra.get("use", ""))
		check("Homes" in roles and "Business" in roles and "Power" in roles, "mixed use")
		var original = w.all_records().map(func(r):return r.asset.id)
		ed.undo()
		check(w.objects.is_empty() and ed.avenues.routes.is_empty(), "undo town")
		gen.generate(ed, 400, theme, 142)
		check(w.all_records().map(func(r):return r.asset.id) == original, "seed repeatable")
		ed.undo()
	print(gen.generate(ed, 900, 0, 22))
	await frames(80)
	check(w.missing_objects().is_empty(), "models present")
	ed.rig.snap_to_target()
	m.toggle_play()
	await frames(20)
	check(m.life.cars.size() > 0, "traffic")
	check(m.life.journeys > 5, "citizen trips")
	var citizen = m.life.agents.filter(func(agent): return not agent.route.is_empty() and agent.ped).front()
	var home = citizen.a
	var work = citizen.route[-1]
	for i in 8000:
		m.life._advance(citizen, 0.05)
		if citizen.dwell > 0:
			break
	check(citizen.a == work and citizen.route[-1] == home and not citizen.node.visible, "arrive at job then return home")
	ed.save_world(out + "/Town.world.json")
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(out + "/town.png")
	m.toggle_play()
	ed.open_world(ProjectSettings.globalize_path("res://build/Examples/Harbor.world.json"))
	await frames(35)
	check(w.objects.size() == 1217 and w.missing_objects().is_empty(), "load original Harbor")
	m.inspector.current_tab = 2
	var city = m.management
	city.set_enabled(true)
	city.month()
	city.month()
	check(city.state().people == 0 and city.state().income == 0, "no utility-free profit")
	var shops = w.objects.values().filter(func(o): return city.role(o) == "Business")
	for i in 7:
		ed.edit_records([shops[i].uid], {"use":city.CAPACITY.keys()[i]}, "Service")
	city.month()
	city.month()
	check(city.state().people > 0 and city.state().income > 0, "utilities unlock growth")
	city.lens.select(1)
	city.refresh()
	m.drawer.set_collapsed(true)
	m.cinema.preset(3)
	m.toggle_play()
	await frames(12)
	check(m.life.lamps.any(func(light):return light.visible and light.get_parent() != m.life.detail), "vehicle lighting")
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(out + "/dashboard.png")
	print("FAILURES ",fails)
	quit(int(fails>0))
