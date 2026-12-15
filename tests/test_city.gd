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
	create_timer(120).timeout.connect(func(): quit(2))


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
	ed.rig.distance = 125
	ed.rig.snap_to_target()
	await frames(5)
	ed.set_tool("road")
	ed.roads.begin(screen(-65, 6), false, false)
	ed.roads.update(screen(66, 6), false)
	print(ed.roads.finish())
	var n: int = w.objects.size()
	check(n > 8, "street")
	ed.set_tool("district")
	var d = ed.district
	d.density = 100
	d.greenery = 100
	d.build_pools()
	for role in d.pools:
		print(role, " ", d.pools[role].size())
		check(d.pools[role].size() > 0, role + " assets")
	for i in [1, 2, 3, 4, 5, 0]:
		d.style = i
		d.begin(screen(-68, 5))
		d.update(screen(68, 7))
		var count: int = d.lots.size()
		var preview = d.pending.duplicate(true)
		d.update(screen(68, 7))
		check(preview == d.pending, "repeatable preview")
		check(
			(
				count >= 4
				and d.lots.any(func(a): return a.get_center().y < 0)
				and d.lots.any(func(a): return a.get_center().y > 12)
			),
			d.STYLES[i] + " both sides " + str(count)
		)
		if i == 2:
			check(count >= 20, "commercial frontage on consecutive tiles")
			check(preview.filter(func(r): return r.asset.id == "@site/Sidewalk").size() == count, "connected sidewalks")
		print(d.finish())
		await frames(3)
		d.plan(Rect2(-68, 4, 136, 4))
		check(d.lots.is_empty(), "occupied lots protected")
		ed.undo()
		check(w.objects.size() == n, "undo entire neighborhood")
		ed.redo()
		check(w.objects.size() == n + preview.size(), "redo")
		if i != 0:
			ed.undo()
	for i in 600:
		await process_frame
		if w.objects.values().all(func(o): return o.loaded or o.missing):
			break
	check(w.objects.values().all(func(o): return o.loaded and not o.missing), "all models loaded")
	w.set_grid(1, Vector2.ZERO, true, false)
	await frames(6)
	if DisplayServer.get_name() != "headless":
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png(out + "/district.png")
	var lot_house = w.objects.values().filter(func(o): return o.extra.has("parcel")).front()
	var members = ed.selection.pick_group(lot_house.uid)
	check(members.size() >= 5, "whole lot picked")
	ed.selection.set_selection(members)
	d.style = 2
	d.setback = 0
	print(d.rebuild_selected())
	check(ed.selection.selected.any(func(id):return w.get_object(id).extra.get("district") == "Commercial"), "restyle selected parcel")
	ed.undo()
	d.style = 0
	d.setback = 2
	ed.selection.set_selection(members)
	ed.duplicate_selected()
	check(ed.selection.pick_group(lot_house.uid) == members, "duplicate has independent lot")
	ed.undo()
	ed.selection.set_selection(members)
	ed.delete_selected()
	check(members.all(func(id): return not w.objects.has(id)), "clear lot")
	ed.undo()
	check(members.all(func(id): return w.objects.has(id)), "restore lot")
	m.inspector.current_tab = 1
	await frames(4)
	check(m.hierarchy.tree.get_root().get_child_count() > 0, "hierarchy groups")
	var first = w.objects.keys()[0]
	ed.selection.set_selection([first])
	ed.edit_records([first], {"locked": true}, "Lock")
	check(ed.selection.selected.is_empty(), "locked selection cleared")
	ed.undo()
	ed.edit_records([first], {"hidden": true}, "Hide")
	check(not w.get_object(first).visible, "hide")
	ed.undo()
	check(w.get_object(first).visible and ed.selection.editable(first), "visibility and lock undo")
	m.inspector.current_tab = 0
	check(m.viewport_panel.get_global_rect().encloses(m.map.get_global_rect()), "map inside viewport")
	check(m.map.texture != null, "minimap rendered")
	m.toggle_focus()
	check(not m.toolbar.visible and not m.inspector.visible, "focus mode")
	m.toggle_focus()
	check(m.toolbar.visible and m.inspector.visible, "focus restored")
	var buildings = w.objects.values().filter(func(o): return o.layer == "structure")
	var house = buildings.front()
	var prop_ids = (
		w
		. objects
		. values()
		. filter(func(o): return o.extra.get("lot", "") == house.extra.lot)
		. map(func(o): return o.uid)
	)
	ed.selection.set_selection(prop_ids)
	check(m.studio.save_prefab("Home"), "save prefab")
	check(m.studio.place_prefab("Home", Vector3(116, 0, 116)), "place prefab")
	check(ed.selection.selected.size() == prop_ids.size(), "prefab pieces editable")
	ed.undo()
	ed.selection.set_selection([house.uid])
	m.studio.colorize(false)
	check(house.extra.has("variant") and house._variant != null, "color variation")
	ed.undo()
	var source = house.asset_id
	var other = buildings.filter(func(o): return o.asset_id != source).front().asset_id
	m.studio.replace_all(other)
	check(not w.objects.values().any(func(o): return o.asset_id == source), "replace all")
	ed.undo()
	check(house.asset_id == source, "replace undo")
	m.studio.filters = {"like": source}
	var ids = buildings.map(func(o): return o.asset_id)
	m.studio.apply(ids)
	for frame in 500:
		await process_frame
		if not m.studio.searching:
			break
	check(not m.drawer.grid.ids.is_empty() and not m.drawer.grid.ids.has(source), "visual ranking")
	var tint = m.studio.signatures[source].color
	m.studio.filters = {"color": tint}
	m.studio.apply(ids)
	await frames(12)
	check(m.drawer.grid.ids.has(source), "color matches source thumbnail")
	m.studio.filters = {"Min floors": 1000}
	check(m.studio.apply(ids).is_empty(), "floor filter")
	m.studio.filters = {"style": m.studio.Traits.style(root.get_node("Catalog").get_asset(source))}
	check(m.studio.apply(ids).has(source), "architecture filter")
	m.studio.library["Test"] = [source]
	m.studio.filters = {"collection": "Test"}
	check(m.studio.apply([source, other]) == [source], "collection filter")
	m.studio.slots["7"] = source
	m.studio.save_slots()
	m.studio.activate("7")
	check(ed.placement.asset_id == source and ed.tool == "stamp", "hotbar placement")
	ed.set_tool("select")
	check(m.studio.Traits.normalized({"name": "Blue Sedan", "size": [1, 0.5, 0.7]}) > 4, "scale normalization")
	m.studio.filters = {"Max height": 0.01}
	check(m.studio.apply(ids).is_empty(), "height filter")
	m.studio.filters = {}
	m.studio.open()
	await frames(3)
	m.get_child(-1).hide()
	ed.selection.clear()
	m.shortcut_dialog()
	await frames(2)
	var key_dialog = m.get_child(-1)
	var key_option = key_dialog.find_children("*", "OptionButton", true, false)[0]
	var i_key = key_option.get_item_index(KEY_X)
	key_option.select(i_key)
	key_option.item_selected.emit(i_key)
	key_dialog.hide()
	var e := InputEventKey.new()
	e.pressed = true
	e.keycode = KEY_X
	ed.set_tool("district")
	m._unhandled_key_input(e)
	check(ed.tool == "select", "custom tool key")
	var cinema = m.cinema
	cinema.open_panel()
	await frames(3)
	m.get_child(-1).hide()
	cinema.cycle = true
	cinema.weather = true
	cinema._process(5.0)
	check(cinema.hour > 13 and w.water.settings.rain > 0, "changing weather and solar time")
	cinema.preset(3)
	check(cinema.night and ed.sun.light_energy < 0.4, "night preset")
	cinema.preset(1)
	cinema.season = 3
	cinema.lighting()
	check(w.grid_view._ground_mat.get_shader_parameter("snow_amount") > 0.7, "winter")
	cinema.season = 1
	cinema.lighting()
	cinema.bookmark()
	ed.rig.yaw = 120
	cinema.bookmark()
	cinema.tour()
	cinema._fly(2.5)
	check(ed.rig.yaw > 45 and ed.rig.yaw < 120, "tour interpolates")
	cinema.enter("Walk")
	await frames(4)
	check(ed.rig.camera.position.y > 1.5, "walk camera")
	var walk_start: Vector3 = cinema.current
	var forward := InputEventKey.new()
	forward.physical_keycode = KEY_W
	forward.keycode = KEY_W
	forward.pressed = true
	Input.parse_input_event(forward)
	await frames(15)
	check(walk_start.distance_to(cinema.current) > 0.1, "walk input moves camera")
	forward.pressed = false
	Input.parse_input_event(forward)
	cinema.leave()
	cinema.enter("Drive")
	await frames(3)
	check(cinema.vehicle != null, "drive model")
	var drive_start: Vector3 = cinema.current
	forward.pressed = true
	Input.parse_input_event(forward)
	await frames(20)
	check(drive_start.distance_to(cinema.current) > 0.1, "drive input moves vehicle")
	forward.pressed = false
	Input.parse_input_event(forward)
	cinema.leave()
	cinema.lens(true, true, true)
	await frames(16)
	if DisplayServer.get_name() != "headless":
		var result = await cinema.photo(out + "/photo.png")
		check(
			result == OK and Image.load_from_file(out + "/photo.png").get_size() == Vector2i(3840, 2160),
			"4K photo"
		)
	cinema.lens(false, false, false)
	var err = load("res://scripts/world/city_export.gd").write(ed, out + "/city.glb")
	var gltf := GLTFDocument.new()
	var data := GLTFState.new()
	check(
		(
			err == OK
			and gltf.append_from_file(out + "/city.glb", data) == OK
			and data.get_nodes().size() > w.objects.size()
		),
		"GLB readback"
	)
	var city = m.management
	m.inspector.current_tab = 2
	city.set_enabled(true)
	ed.edit_records([buildings[1].uid], {"use": "Business"}, "Employment")
	for i in 7:
		ed.edit_records([buildings[i + 2].uid], {"use": city.CAPACITY.keys()[i]}, "Service")
	city.month()
	city.month()
	check(city.state().people > 0 and city.stats.jobs > 0, "move-ins and jobs")
	check(city.stats.workers > 0 and city.state().income > 0, "commuting and taxes")
	check(
		city.stats.coverage.Power > 0 and city.stats.coverage.Water > 0 and city.stats.coverage.Waste > 0,
		"utilities"
	)
	check(
		city.stats.coverage.School > 0 and city.stats.coverage.Hospital > 0 and city.stats.coverage.Transit > 0,
		"services"
	)
	ed.selection.set_selection([house.uid])
	ed.duplicate_selected()
	city.month()
	check(city.state().construction > 0 and city.state().expenses >= 8000, "construction costs billed")
	ed.undo()
	ed.selection.clear()
	var cash = city.state().cash
	city.set_enabled(false)
	city.month()
	check(city.state().cash == cash, "creative budget frozen")
	m.inspector.current_tab = 0
	var total: int = w.objects.size()
	check(ed.save_world(out + "/test.world.json"), "save city")
	ed.new_world()
	ed.open_world(out + "/test.world.json")
	await frames(25)
	check(city.state().cash == cash, "economy persisted")
	check(w.objects.size() == total and w.missing_objects().is_empty(), "reopen city")
	ed.new_world()
	await frames(10)
	ed.set_tool("landscape")
	var land = ed.landscape
	land.generate(true, 165, 66)
	check(
		not w.terrain.flat and not w.water.empty and w.water.has_water_cell(Vector2(460, 460)), "island and ocean"
	)
	var heights = w.terrain.data.duplicate()
	ed.undo()
	check(w.terrain.flat and w.water.empty, "undo generation")
	ed.redo()
	check(heights == w.terrain.data, "redo generation")
	land.river(Vector2(25, 35))
	check(land.trace.size() > 2, "river tracing")
	var downhill := true
	for i in range(1, land.trace.size()):
		if w.terrain.height_at(land.trace[i]) >= w.terrain.height_at(land.trace[i - 1]):
			downhill = false
	check(downhill, "downhill flow")
	land.forest(Vector2(90, 80), 60, 154)
	check(w.objects.size() > 1, "forest")
	var lot = ed.district.pools.Suburban.front()
	var dim := WBUtil.arr_to_vec3(lot.size)
	var width := Vector2(dim.x, dim.z)
	var pos := Vector2(-30, 30)
	var y: float = w.support_y(Rect2(pos - width / 2, width), "structure")
	var uid = w.new_uid()
	w.apply_records([{"asset": {"id": lot.id}, "position": [pos.x, y, pos.y], "layer": "structure", "uid": uid}])
	check(w.get_object(uid).has_node("Foundation"), "foundation on slope")
	ed.rig.distance = 460
	ed.rig.snap_to_target()
	await frames(20)
	if DisplayServer.get_name() != "headless":
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png(out + "/island.png")
	ed.new_world()
	ed.set_tool("landscape")
	land.mode = 4
	land.begin(screen(0, 0), false)
	land.update(screen(30, 0))
	land.finish()
	var painted: String = w.cover_png
	check(painted != "" and land.canvas.get_pixel(256, 256).a > 0.9, "snow stroke")
	ed.undo()
	check(w.cover_png == "", "paint undo")
	ed.redo()
	ed.save_world(out + "/paint.world.json")
	ed.new_world()
	ed.open_world(out + "/paint.world.json")
	check(w.cover_png == painted, "paint reload")
	land.generate(false, 91, 42)
	check(w.terrain.data != heights and not w.water.empty, "continent")
	ed.new_world()
	ed.set_tool("avenue")
	var roads = ed.avenues
	ed.rig.distance = 220
	ed.rig.snap_to_target()
	roads.cycle_lane = true
	roads.parking = true
	roads.median = true
	roads.begin(screen(-105, -50), false, false)
	roads.update(screen(-30, 0), false)
	roads.update(screen(100, 65), false)
	roads.finish()
	check(roads.routes.size() == 1 and roads.surface.mesh != null, "spline geometry")
	d.style = 0
	d.plan(Rect2(-115, -90, 240, 190))
	check(d.lots.size() >= 4, "district conforms to diagonal avenue")
	d.cancel()
	var cfg = roads.routes[0].options
	check(cfg.parking and cfg.bike and cfg.walks and cfg.median, "street options")
	var max_slope := 0.0
	var route_line = roads.routes[0].line
	for i in range(1, route_line.size()):
		var diff: Vector3 = route_line[i] - route_line[i - 1]
		max_slope = maxf(max_slope, absf(diff.y) / maxf(0.001, Vector2(diff.x, diff.z).length()))
	check(max_slope <= roads.grade + 0.001, "grade limit")
	roads.cycle_lane = false
	roads.parking = false
	roads.median = false
	var original_width = roads.routes[0].width
	print(roads.upgrade(screen(-105, -50)))
	check(roads.routes[0].width < original_width, "upgrade in place")
	ed.undo()
	check(roads.routes[0].width == original_width, "undo upgrade")
	roads.begin(screen(-30, 80), false, true)
	roads.update(screen(34, -75), true)
	roads.finish()
	check(roads.junctions.size() > 0, "diagonal junction")
	roads.kind = 3
	roads.begin(screen(50, 30), false, false)
	roads.update(screen(72, 30), false)
	roads.finish()
	check(roads.routes.size() == 3, "roundabout")
	roads.begin(roads.controls()[0][0], false, false)
	roads.update(screen(-120, -30), false)
	roads.finish()
	check(roads.paths()[0].points[0][0] < -110, "reshape")
	ed.undo()
	check(roads.paths()[0].points[0][0] > -110, "undo reshape")
	w.water.paint(Vector2(-60, -20), 18, true, w.world_rect(), 0)
	w.water.rebuild()
	await frames(4)
	check(roads.bridge_count > 0, "bridge spans water")
	w.terrain.sculpt(Vector2(20, 0), 36, "raise", 22)
	w.terrain.rebuild()
	var tunnel = roads.options()
	tunnel.kind = 4
	tunnel.points = [[-50, 0], [90, 0]]
	roads.commit(roads.paths() + [tunnel])
	check(roads.tunnel_count > 0, "tunnel under hill")
	ed.save_world(out + "/routes.world.json")
	ed.new_world()
	ed.open_world(out + "/routes.world.json")
	await frames(15)
	check(roads.routes.size() == 4, "reopen roads")
	w.set_grid(1, Vector2.ZERO, true, false)
	if DisplayServer.get_name() != "headless":
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png(out + "/avenues.png")
	m.toggle_play()
	await frames(20)
	var life = m.life
	check(life.agents.is_empty(), "Empty roads generate no phantom commuters")
	# Populate both ends of a connected street for the signal and motion tests.
	var street:PackedVector3Array = roads.routes[0].line
	var fixture := []
	for index in [0,6,12,18,street.size()-1]:
		var home:bool=index!=street.size()-1
		fixture.append({"uid":w.new_uid(),"asset":{"id":m.management.Civic.MODELS.Homes if home else m.management.Civic.MODELS.Hospital},
			"layer":"structure","use":"Homes" if home else "Business","position":WBUtil.vec3_to_arr(street[index]+Vector3(0,0,2))})
	w.apply_records(fixture,[])
	m.cinema.hour=8
	await frames(6)
	life.rebuild()
	check(life.cars.size() >= 2 and life.agents.size() > life.cars.size(), "Residents drive and walk to jobs")
	check(life.lights.size() > 0, "traffic lights at crossings")
	check(life.vessels.size() > 0, "boat routes")
	var key = life.lights.keys()[0]
	var from = life.graph.get_point_connections(key)[0]
	var dir: Vector3 = life.graph.get_point_position(key) - life.graph.get_point_position(from)
	var axis := int(absf(dir.x) > absf(dir.z))
	var driver = life.cars.front()
	driver.a = from
	driver.b = key
	driver.speed = 0.0
	driver.progress = 0.75
	life.phase = 8.0 if axis == 0 else 0.0
	life._advance(driver, 0.05)
	check(driver.speed == 0 and life.light_state(axis) == 0, "red signal holds car")
	life.phase = 0.0 if axis == 0 else 8.0
	check(life.light_state(axis) == 2, "green phase")
	var car = life.cars[1].node
	var start: Vector3 = car.position
	await frames(80)
	check(car.position.distance_to(start) > 0.3, "traffic advances")
	m.toggle_play()
	start = car.position
	await frames(10)
	check(car.position == start, "pause")
	if DisplayServer.get_name() != "headless":
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png(out + "/traffic.png")
	ed.new_world()
	m.life.started = false
	m.life.rebuild()
	m.life.running = false
	ed.set_tool("road")
	ed.roads.set_kit("lpr_street12")
	ed.roads.begin(screen(-90, 6), false, false)
	ed.roads.update(screen(-30, 6), false)
	ed.roads.finish()
	check(ed.roads.set_kit("lpr_highway24"), "select highway kit")
	ed.roads.begin(screen(60, 12), false, false)
	ed.roads.update(screen(156, 12), false)
	ed.roads.finish()
	ed.set_tool("avenue")
	roads.kind = 2
	roads.begin(screen(-30, 6), false, false)
	roads.update(screen(60, 12), true)
	roads.finish()
	life.rebuild()
	var graph = life.graph
	var left = graph.get_closest_point(Vector3(-90, 0, 6))
	var right = graph.get_closest_point(Vector3(156, 0, 12))
	check(
		(
			graph.get_point_position(left).x < -70
			and graph.get_point_position(right).x > 140
			and graph.get_point_path(left, right).size() > 8
		),
		"ramp links street and highway kits"
	)
	var ramp: PackedVector3Array = roads.routes.front().line
	check(ramp[ramp.size() / 2].y > 1, "ramp elevated")
	var worst := 0.0
	for i in range(1, ramp.size()):
		var delta := ramp[i] - ramp[i - 1]
		worst = maxf(worst, absf(delta.y) / maxf(0.001, Vector2(delta.x, delta.z).length()))
	check(worst <= roads.grade + 0.001, "ramp grade within limit")
	ed.new_world()
	await frames(5)
	var tiles := []
	for i in 1024:
		tiles.append(
			{
				"uid": w.new_uid(),
				"asset": {"id": "@site/Driveway"},
				"position": [(i % 32 - 16) * 3, 0, (floori(i / 32.0) - 16) * 3],
				"scale": [2, 1, 2],
				"layer": "prop"
			}
		)
	m.batching.enabled = false
	w.apply_records(tiles)
	ed.rig.distance = 160
	ed.rig.snap_to_target()
	await frames(25)
	var baseline = Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)
	m.batching.enabled = true
	m.batching.rebuild()
	await frames(15)
	var batched = Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)
	print("BATCH ", m.batching.stats, " draws ", baseline, " -> ", batched)
	check(m.batching.stats.instances == 1024 and m.batching.stats.batches <= 8, "spatial batching")
	check(batched < baseline, "measured draw call reduction")
	ed.rig.distance = 800
	ed.rig.snap_to_target()
	m.batching.update_lods()
	check(m.batching.stats.coarse > 0, "distance LOD")
	ed.selection.set_selection([tiles[0].uid])
	check(w.objects[tiles[0].uid]._model.visible, "selected object unbatched")
	ed.new_world()
	await frames(10)
	root.mode = Window.MODE_WINDOWED
	root.size = Vector2i(1100, 680)
	ed.set_tool("district")
	await frames(18)
	check(m.toolbar.size.x <= 1100 and m.tool_options.size.x <= 1100, "compact toolbar and tool options")
	check(
		m.drawer.get_global_rect().end.y <= 680 and m.status.get_global_rect().end.x <= 1100,
		"compact drawer and status"
	)
	if DisplayServer.get_name() != "headless":
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png(out + "/compact.png")
	print("CITY FAILURES ", fails)
	quit(int(fails > 0))
