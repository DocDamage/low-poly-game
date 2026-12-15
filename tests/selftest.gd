extends Node
## In-app end-to-end test. Drives the real UI with synthesized mouse/keyboard
## events (real drag-and-drop from the drawer), checks results, and saves
## screenshots. Run:
##   Godot --path . -- --wb-selftest [--wb-out <dir>] [--settings <file>] [--asset-root <dir>] [--library <dir>]
## Results: <out>/selftest_report.txt and step screenshots.

var main: Node
var out_dir := "user://selftest"
var report: PackedStringArray = []
var fails := 0
var mode := "full"


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	for i in args.size():
		if args[i] == "--wb-out" and i + 1 < args.size():
			out_dir = args[i + 1]
		if args[i] == "--wb-mode" and i + 1 < args.size():
			mode = args[i + 1]
	WBUtil.ensure_dir(out_dir)
	_run.call_deferred()


func log_line(t: String) -> void:
	print("[selftest] ", t)
	report.append(t)


func check(cond: bool, what: String) -> bool:
	log_line(("PASS  " if cond else "FAIL  ") + what)
	if not cond:
		fails += 1
	return cond


func frames(n: int) -> void:
	for i in n:
		await get_tree().process_frame


func wait_until(cond: Callable, timeout: float) -> bool:
	var t := 0.0
	while not cond.call() and t < timeout:
		await get_tree().process_frame
		t += get_process_delta_time()
	return cond.call()


func shot(name: String) -> void:
	await frames(3)
	await RenderingServer.frame_post_draw
	var img := get_viewport().get_texture().get_image()
	img.save_png(out_dir.path_join(name + ".png"))
	log_line("screenshot %s.png" % name)


func finish() -> void:
	log_line("RESULT: %d failure(s)" % fails)
	var f := FileAccess.open(out_dir.path_join("selftest_report.txt"), FileAccess.WRITE)
	f.store_string("\n".join(report))
	f.close()
	await frames(2)
	DirAccess.remove_absolute("user://session.lock")
	get_tree().quit(1 if fails > 0 else 0)


# --- synthesized input -------------------------------------------------------------

var _last_mouse := Vector2.ZERO


func mouse_move(p: Vector2, buttons: int = 0) -> void:
	# Godot resolves drag-and-drop targets from the real cursor, so move it too.
	Input.warp_mouse(p)
	var e := InputEventMouseMotion.new()
	e.position = p
	e.global_position = p
	e.relative = p - _last_mouse
	e.screen_relative = e.relative
	_last_mouse = p
	e.button_mask = buttons
	Input.parse_input_event(e)
	await frames(1)


func mouse_button(p: Vector2, button: int, pressed: bool, dbl: bool = false, shift: bool = false, ctrl: bool = false) -> void:
	var e := InputEventMouseButton.new()
	e.position = p
	e.global_position = p
	e.button_index = button
	e.pressed = pressed
	e.double_click = dbl
	e.shift_pressed = shift
	e.ctrl_pressed = ctrl
	e.button_mask = (1 << (button - 1)) if pressed else 0
	Input.parse_input_event(e)
	await frames(1)


func key(code: int, shift: bool = false, ctrl: bool = false) -> void:
	for pressed in [true, false]:
		var e := InputEventKey.new()
		e.keycode = code
		e.physical_keycode = code
		e.pressed = pressed
		e.shift_pressed = shift
		e.ctrl_pressed = ctrl
		Input.parse_input_event(e)
		await frames(1)


## Real drag-and-drop: press on a drawer cell, move in steps, release at `to`.
func drag(from: Vector2, to: Vector2, during: Callable = Callable()) -> void:
	await mouse_move(from)
	await mouse_button(from, MOUSE_BUTTON_LEFT, true)
	var steps := 24
	for i in range(1, steps + 1):
		await mouse_move(from.lerp(to, float(i) / steps), MOUSE_BUTTON_MASK_LEFT)
	await frames(4)
	if during.is_valid():
		await during.call()
	await mouse_move(to, MOUSE_BUTTON_MASK_LEFT)
	await frames(2)
	await mouse_button(to, MOUSE_BUTTON_LEFT, false)
	await frames(3)


# --- helpers -------------------------------------------------------------------------

func show_asset_first(asset_id: String) -> Vector2:
	## Filters the drawer so the asset is the first cell; returns its screen centre.
	var drawer: AssetDrawer = main.drawer
	drawer._category = ""
	drawer._search.text = String(Catalog.get_asset(asset_id).get("name", ""))
	drawer.refresh()
	var ids: Array = drawer.grid.ids
	var idx := ids.find(asset_id)
	if idx < 0:
		drawer._search.text = ""
		drawer.refresh()
		idx = drawer.grid.ids.find(asset_id)
	drawer.grid.ensure_visible(idx)
	await frames(2)
	var cols := drawer.grid._cols()
	var c := drawer.grid._cell()
	var local := Vector2(AssetGrid.PAD + (idx % cols) * c.x + drawer.grid.thumb_size * 0.5,
		AssetGrid.PAD + (idx / cols) * c.y - drawer.grid._scroll.value + drawer.grid.thumb_size * 0.5)
	return drawer.grid.get_global_rect().position + local


func world_to_screen(p: Vector3) -> Vector2:
	var vp: ViewportPanel = main.viewport_panel
	return vp.get_global_rect().position + main.editor.rig.camera.unproject_position(p) * float(vp.container.stretch_shrink)


func find_asset(pred: Callable) -> String:
	var ids: Array = Catalog.assets.keys()
	ids.sort()
	for id in ids:
		if pred.call(Catalog.get_asset(id)):
			return id
	return ""


# --- the test sequence ---------------------------------------------------------------

func _run() -> void:
	await frames(10)
	log_line("Godot %s · renderer %s · GPU %s" % [Engine.get_version_info()["string"],
		"%s/%s" % [RenderingServer.get_current_rendering_method(), RenderingServer.get_current_rendering_driver_name()], RenderingServer.get_video_adapter_name()])
	log_line("asset root %s · library %s · %d assets in catalog" % [Settings.asset_root(), Settings.library_dir(), Catalog.assets.size()])
	for w in get_tree().root.find_children("*", "Window", true, false):
		if w is AcceptDialog and w.visible:
			w.hide()
	await frames(5)
	await wait_until(func(): return Thumbnails.pending_count() == 0, 60.0)
	await shot("01_start")
	if mode == "town":
		await _town()
		await finish()
		return
	if mode == "smoke":
		await finish()
		return
	if mode == "sheet":
		await _contact_sheet()
		await finish()
		return
	if mode == "pipeline":
		var pipe: Node = load("res://tests/selftest_pipeline.gd").new()
		pipe.t = self
		add_child(pipe)
		var args := OS.get_cmdline_user_args()
		var ai := args.find("--wb-assets")
		await pipe.run(args[ai + 1] if ai >= 0 and ai + 1 < args.size() else "")
		await finish()
		return
	var script := load("res://tests/selftest_steps.gd")
	var steps: Node = script.new()
	steps.t = self
	add_child(steps)
	await steps.run()
	await finish()


## Renders thumbnails for the ids listed in --wb-ids <file> (one per line) and
## writes them as one contact sheet (row-major, 8 per row) to <out>/sheet.png.
func _contact_sheet() -> void:
	var args := OS.get_cmdline_user_args()
	var ii := args.find("--wb-ids")
	var ids := FileAccess.get_file_as_string(args[ii + 1]).strip_edges().split("\n")
	main.drawer.set_collapsed(true)      # the drawer would trim off-screen requests
	await frames(3)
	for id in ids:
		Thumbnails.request(id.strip_edges(), false)
	await wait_until(func(): return Thumbnails.pending_count() == 0, 900.0)
	var cell := 160
	var cols := 8
	var sheet := Image.create(cols * cell, int(ceil(ids.size() / float(cols))) * cell, false, Image.FORMAT_RGBA8)
	sheet.fill(Color(0.2, 0.22, 0.25))
	for i in ids.size():
		var e := Catalog.get_asset(ids[i].strip_edges())
		var p := Catalog.thumb_path(e) if not e.is_empty() else ""
		if p == "" or not FileAccess.file_exists(p):
			log_line("no thumbnail: %s" % ids[i])
			continue
		var img := Image.load_from_file(p)
		img.convert(Image.FORMAT_RGBA8)
		img.resize(cell - 4, cell - 4)
		sheet.blend_rect(img, Rect2i(Vector2i.ZERO, img.get_size()), Vector2i((i % cols) * cell + 2, (i / cols) * cell + 2))
	sheet.save_png(out_dir.path_join("sheet.png"))
	log_line("sheet of %d written" % ids.size())

func _town() -> void:
	var ed: WorldEditor = main.editor
	var w := ed.world
	var named := 0
	var missing := 0
	for id in Catalog.building_names:
		var asset := Catalog.get_asset(id)
		if asset.is_empty() or asset.name == asset.get("source_name", ""):
			missing += 1
		else:
			named += 1
	check(named == 161 and missing == 0, "descriptive catalog names")
	check(w.objects.size() == 1217 and w.missing_objects().is_empty(), "Harbor loaded")
	ed.new_world()
	var id := "Casual Town Pack::Building_001"
	w.apply_records([{"uid":"test-house", "asset":{"id":id, "name":"Building 001"}, "layer":"structure"}])
	var legacy := out_dir.path_join("Named.world.json")
	ed.save_world(legacy)
	ed.new_world()
	ed.open_world(legacy)
	check(w.get_object("test-house").display_name == "Blue Corner Apartments", "resolved numbered building after reopen")
	ed.new_world()
	ed.set_tool("district")
	main.tool_options._row.get_child(0).pressed.emit()
	await frames(2)
	var dialog = main.tool_options.get_child(-1)
	check(dialog.visible, "generator is accessible")
	dialog.confirmed.emit()
	await frames(5)
	var loaded := await wait_until(func():return w.objects.values().all(func(o):return o.loaded or o.missing), 50.0)
	check(loaded and w.missing_objects().is_empty() and w.objects.size() > 100, "generated city loaded")
	check(ed.avenues.routes.size() >= 6, "avenues")
	ed.set_tool("select")
	main.drawer.set_collapsed(true)
	w.world_name = "Market Square"
	w.set_grid(1, Vector2.ZERO, true, false)
	w.set_ground({"color": [0.34, 0.52, 0.33]})
	main.cinema.preset(0)
	ed.rig.yaw = -26
	ed.rig.pitch = -33
	ed.rig.snap_to_target()
	main.cinema.bookmark()
	ed.rig.distance = 165
	ed.rig.pitch = -23
	ed.rig.yaw = 14
	main.cinema.bookmark()
	ed.rig.from_dict(w.city.views[0])
	main.toggle_play()
	await frames(24)
	check(main.life.journeys > 0, "commuter routes")
	check(main.life.bus_routes > 0, "residential bus route")
	check(main.life.deliveries > 0, "goods deliveries")
	check(ed.save_world(out_dir.path_join("MarketSquare.world.json")), "save town")
	await shot("02_town")
	main.inspector.current_tab = 2
	main.management.set_enabled(true)
	for i in 3:
		main.management.month()
	check(main.management.state().people > 0, "working utilities")
	main.management.lens.select(1)
	main.management.refresh()
	main.cinema.preset(3)
	await frames(10)
	await shot("03_city")
