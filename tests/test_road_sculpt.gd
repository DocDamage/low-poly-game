extends SceneTree
## End-to-end check in the real app window: road tiles bend with the ground when
## it is sculpted under them (live while the button is held, and as one undo step),
## with no gaps at the joints; lamps and benches ride along; a tile raised with
## PgUp stays rigid; extending a bent road; saving and reopening. Saves screenshots.
## Requires the indexed Street 12 m kit and isolated user data. See README.
var out := ""
var fails := 0
var checks := 0
var m
var ed
var w
var t: TerrainMap

func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	var index := args.find("--out")
	if index < 0 or index + 1 >= args.size():
		push_error("Supply --out with a fresh test directory.")
		quit(2)
		return
	out = args[index + 1].replace("\\", "/").simplify_path()
	var sandbox := out.path_join("user") + "/"
	if not OS.get_user_data_dir().replace("\\", "/").simplify_path().begins_with(sandbox) or FileAccess.file_exists("user://session.lock"):
		push_error("Run with APPDATA set to a fresh user folder inside --out. See README.")
		quit(2)
		return
	DirAccess.make_dir_recursive_absolute(out)
	change_scene_to_file("res://scenes/main.tscn")
	_run.call_deferred()
	create_timer(280.0).timeout.connect(func():
		print("[bend] FAIL stopped early (a script error?) after %d checks" % checks)
		_tidy()
		quit(2))


func expect(c: bool, msg: String) -> void:
	checks += 1
	if not c:
		fails += 1
	print("[bend] %s %s" % ["PASS" if c else "FAIL", msg])


func frames(n: int) -> void:
	for _i in n:
		await process_frame


func shot(name: String) -> void:
	await frames(30)
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(out.path_join(name))


func screen(p: Vector3) -> Vector2:
	return ed.rig.camera.unproject_position(p)


func on_ground(x: float, z: float) -> Vector3:
	return Vector3(x, t.height_at(Vector2(x, z)), z)


func look(target: Vector3, dist: float, yaw: float, pitch: float, persp: bool) -> void:
	var rig = ed.rig
	rig.target = target
	rig.distance = dist
	rig.yaw = yaw
	rig.pitch = pitch
	rig.set_perspective(persp)
	rig.snap_to_target()
	await frames(4)


func road(points: Array) -> String:
	ed.roads.begin(screen(on_ground(points[0].x, points[0].y)), false, false)
	for p in points.slice(1):
		ed.roads.update(screen(on_ground(p.x, p.y)), false)
		await frames(1)
	return ed.roads.finish()


func tiles() -> Array:
	return w.objects.values().filter(func(o): return o.layer == "road")


func decor() -> Array:
	return w.objects.values().filter(func(o): return o.extra.get("road_decor", null) != null)


func wait_models() -> void:
	for _i in 600:
		if w.objects.values().all(func(o): return o.loaded or o.missing):
			break
		await process_frame
	w.bends.flush()
	await physics_frame
	await physics_frame


func centre_h(o) -> float:
	return t.height_at(w.footprint_rect(o).get_center())


## Every vertex of a tile, in the world.
func verts(o) -> PackedVector3Array:
	var outp := PackedVector3Array()
	for mi in o.find_children("*", "MeshInstance3D", true, false):
		if mi.mesh == null or mi.name == "Placeholder":
			continue
		var xf: Transform3D = mi.global_transform
		for s in mi.mesh.get_surface_count():
			for p in (mi.mesh.surface_get_arrays(s)[Mesh.ARRAY_VERTEX] as PackedVector3Array):
				outp.append(xf * p)
	return outp


## How far any vertex of the tiles is from where it belongs: its own height in the
## model above the ground under it (the base MeshBender.SKIRT into the ground on a
## bent tile). The worst, in metres.
func worst_off(list: Array) -> float:
	var worst := 0.0
	for o in list:
		var fp: AABB = GridMath.footprint_aabb(o.size, o.footprint_override)
		var lat := MeshBender.lattice(o.global_transform, Rect2(fp.position.x, fp.position.z, fp.size.x, fp.size.z), t)
		for mi in o.find_children("*", "MeshInstance3D", true, false):
			if mi.mesh == null or mi.name == "Placeholder":
				continue
			var mesh_xf: Transform3D = WBUtil.xform_to(mi, o)
			var src: Mesh = MeshBender.fine(mi.get_meta("wb_mesh"), mesh_xf, lat) if o.bent else mi.mesh
			var xf: Transform3D = mi.global_transform
			for sf in mi.mesh.get_surface_count():
				var bv: PackedVector3Array = mi.mesh.surface_get_arrays(sf)[Mesh.ARRAY_VERTEX]
				var lv: PackedVector3Array = src.surface_get_arrays(sf)[Mesh.ARRAY_VERTEX]
				for k in bv.size():
					var wp: Vector3 = xf * bv[k]
					var want: float = (mesh_xf * lv[k]).y
					if o.bent and want < 0.01:
						want -= MeshBender.SKIRT
					worst = maxf(worst, absf(wp.y - t.height_at(Vector2(wp.x, wp.z)) - want))
	return worst


func fits(list: Array) -> bool:
	return worst_off(list) < 0.03


func fit_text(list: Array) -> String:
	return "every vertex within %.3f m of its own height above the ground" % worst_off(list)


## World-space triangle edges. A straight edge on a flat tile may meet many
## shorter edges on a bent tile, so vertex-to-vertex checks alone miss seams.
func mesh_edges(o) -> PackedVector3Array:
	var edges := PackedVector3Array()
	for mi in o.find_children("*", "MeshInstance3D", true, false):
		if mi.mesh == null or mi.name == "Placeholder":
			continue
		var xf: Transform3D = mi.global_transform
		var faces: PackedVector3Array = mi.mesh.get_faces()
		for i in range(0, faces.size(), 3):
			for k in 3:
				var a := xf * faces[i + k]
				var b := xf * faces[i + (k + 1) % 3]
				if not a.is_equal_approx(b):
					edges.append(a)
					edges.append(b)
	return edges


## Check asphalt seams in both directions. Return sample count, misses and max distance.
func joint_gaps(list: Array) -> Array:
	var looked := 0
	var missing := 0
	var worst_gap := 0.0
	var cells := {}
	var edges := {}
	for o in list:
		cells[o.uid] = verts(o)
		edges[o.uid] = mesh_edges(o)
	for o in list:
		var ro: Rect2 = w.footprint_rect(o)
		for q in list:
			if q == o:
				continue
			var rq: Rect2 = w.footprint_rect(q)
			var shared := ro.grow(0.05).intersection(rq.grow(0.05))
			if shared.size.x > 0.2 and shared.size.y > 0.2:
				continue                     # overlapping pieces, not neighbours
			if not (shared.size.x > 1.0 or shared.size.y > 1.0):
				continue
			var qv: PackedVector3Array = edges[q.uid]
			var into: Vector2 = (rq.get_center() - ro.get_center())
			into = Vector2(signf(into.x), 0.0) if absf(into.x) > absf(into.y) else Vector2(0.0, signf(into.y))
			# The line the two tiles meet on.
			var edge: float = (ro.end.x if into.x > 0 else ro.position.x) if into.x != 0.0 else (ro.end.y if into.y > 0 else ro.position.y)
			for p in cells[o.uid]:
				if not shared.has_point(Vector2(p.x, p.z)):
					continue
				if absf((p.x if into.x != 0.0 else p.z) - edge) > 0.005:
					continue                 # not on the joint itself
				var up: float = p.y - t.height_at(Vector2(p.x, p.z))
				if absf(up - 0.2) > 0.01:
					continue                 # the asphalt's edge is what shows
				looked += 1
				var gap := INF
				for i in range(0, qv.size(), 2):
					var nearest := Geometry3D.get_closest_point_to_segment(p, qv[i], qv[i + 1])
					gap = minf(gap, nearest.distance_to(p))
					if gap < 0.00001:
						break
				if gap >= 0.005:
					missing += 1
					if missing <= 5:
						print("[bend] gap ", gap, " at ", p, " on ", o.asset_id, " facing ", q.asset_id)
				worst_gap = maxf(worst_gap, gap)
	return [looked, missing, worst_gap]


func _run() -> void:
	await frames(10)
	m = current_scene
	ed = m.editor
	w = ed.world
	t = w.terrain
	root.gui_disable_input = true
	m.help.visible = false
	ed.new_world()

	# --- a road with a side street and lamps, on level ground ---
	ed.set_tool("road")
	expect(ed.roads.set_kit("lpr_street12"), "the street kit is there")
	ed.roads.set_decorate(true)
	await look(Vector3(0, 0, 10), 140.0, -45.0, -40.0, false)
	var msg := await road([Vector2(-42, 6), Vector2(-30, 6), Vector2(-18, 6), Vector2(-6, 6), Vector2(6, 6), Vector2(18, 6), Vector2(30, 6), Vector2(42, 6)])
	expect(msg.find("tiles laid") >= 0, "a road: %s" % msg)
	msg = await road([Vector2(6, 6), Vector2(6, 18), Vector2(6, 30), Vector2(6, 42)])
	expect(msg.find("tiles laid") >= 0, "a side street: %s" % msg)
	await wait_models()
	var all := tiles()
	var lamps := decor()
	expect(all.size() >= 10, "%d road tiles" % all.size())
	expect(lamps.size() >= 4, "%d lamps and benches" % lamps.size())
	expect(all.all(func(o): return not o.bent), "on level ground no tile is bent")
	ed.set_tool("select")

	# --- a hill sculpted under the road: the tiles follow while the button is held ---
	ed.set_tool("sculpt")
	var st = ed.sculpt_tool
	st.set_mode("raise")
	st.set_radius(30.0)
	st.set_strength(0.7)
	await look(Vector3(6, 0, 6), 140.0, -45.0, -40.0, false)
	expect(st.begin(screen(Vector3(6, 0, 10)), false, false), "sculpt stroke begins under the road")
	var live_up := 0.0
	var live_bent := 0
	var t0 := Time.get_ticks_msec()
	var slowest := 0
	for i in 80:
		var f0 := Time.get_ticks_msec()
		await process_frame
		slowest = maxi(slowest, Time.get_ticks_msec() - f0)
		if i == 60:
			for o in all:
				live_up = maxf(live_up, o.position.y)
			live_bent = all.filter(func(o): return o.bent).size()
	expect(live_up > 2.0, "while the button is held the tiles rise with the ground: %.2f m" % live_up)
	expect(live_bent > 0, "and bend over it: %d bent" % live_bent)
	print("[bend] stroke: %d frames in %d ms, slowest frame %d ms" % [80, Time.get_ticks_msec() - t0, slowest])
	msg = st.finish()
	expect(msg.begins_with("Ground raised"), "status: %s" % msg)
	expect(ed.history.ur.get_current_action_name() == "Sculpt: raise", "one undo step: %s" % ed.history.ur.get_current_action_name())
	var t1 := Time.get_ticks_usec()
	w.bends.flush()
	print("[bend] flush after the stroke: %.1f ms" % ((Time.get_ticks_usec() - t1) / 1000.0))
	await physics_frame
	await physics_frame
	var top := t.height_at(Vector2(6, 10))
	expect(top > 4.0, "a hill under the road: %.2f m" % top)
	var resting := all.filter(func(o): return absf(o.position.y - centre_h(o)) < 0.03)
	expect(resting.size() == all.size(), "every tile stands on the ground under its middle (%d of %d)" % [resting.size(), all.size()])
	var bent := all.filter(func(o): return o.bent)
	expect(bent.size() >= 6, "the tiles on the slope are bent: %d" % bent.size())
	expect(fits(all), "the tiles sit on the ground: %s" % fit_text(all))
	var jg := joint_gaps(all)
	expect(jg[0] > 50 and jg[1] == 0 and jg[2] < 0.005, "the joints meet with no gaps or steps (%d points, %d missing, worst separation %.4f m)" % jg)
	var ride_bad := 0
	for o in lamps:
		var fc: Vector3 = o.footprint_center()
		if absf(o.position.y - (t.height_at(Vector2(fc.x, fc.z)) + 0.48)) > 0.04:
			ride_bad += 1
	expect(ride_bad == 0, "lamps and benches ride along on the pavement (%d off)" % ride_bad)
	var probe := Vector3(-6, 0, 6)
	var hit: Dictionary = w.raycast(Vector3(probe.x, 200, probe.z), Vector3(probe.x, -200, probe.z))
	var want := t.height_at(Vector2(probe.x, probe.z)) + 0.2
	expect(not hit.is_empty() and absf(hit["position"].y - want) < 0.06, "clicking a bent tile hits its asphalt: %.2f (ground + 0.2 = %.2f)" % [hit["position"].y if not hit.is_empty() else -1.0, want])
	ed.set_tool("select")
	await look(Vector3(6, 3, 6), 75.0, -30.0, -22.0, true)
	await shot("rb01_road_over_hill.png")
	await look(Vector3(-12, 4, 0), 26.0, -10.0, -14.0, true)
	await shot("rb02_joints_close.png")
	await look(Vector3(6, 3, 10), 120.0, -45.0, -35.0, false)
	await shot("rb03_iso.png")

	# --- undo and redo ---
	ed.undo()
	await frames(2)
	w.bends.flush()
	expect(t.flat or t.height_at(Vector2(6, 10)) < 0.01, "undo: the ground is level again")
	expect(all.all(func(o): return absf(o.position.y) < 0.001 and not o.bent), "and every tile is flat at 0 again")
	expect(lamps.all(func(o): return absf(o.position.y - 0.48) < 0.01), "and the lamps are back on the pavement")
	ed.redo()
	await frames(2)
	w.bends.flush()
	expect(all.filter(func(o): return o.bent).size() == bent.size() and fits(all), "redo: the road bends over the hill again (%s)" % fit_text(all))

	# --- a tile raised with PgUp stays rigid ---
	if bent.is_empty():
		_tidy()
		quit(1)
		return
	var pick = bent[0]
	ed.selection.set_selection([pick.uid])
	ed.raise_selected(1.0)
	await frames(2)
	w.bends.flush()
	expect(not pick.bent and absf(pick.position.y - centre_h(pick) - 1.0) < 0.01, "a tile raised 1 m with PgUp is rigid")
	ed.undo()
	await frames(2)
	w.bends.flush()
	expect(pick.bent, "lowered back (undo), it bends again")
	ed.selection.set_selection([])

	# --- smoothing the hill: the road follows again ---
	var before_y: float = pick.position.y
	ed.set_tool("sculpt")
	st.set_mode("raise")
	expect(st.begin(screen(pick.position), false, true), "shift: a smoothing stroke over the road")
	for i in 40:
		await process_frame
	msg = st.finish()
	w.bends.flush()
	expect(msg.begins_with("Ground smoothed"), "status: %s" % msg)
	expect(absf(pick.position.y - centre_h(pick)) < 0.03 and fits(all), "the road follows the smoothed ground (tile %.2f -> %.2f; %s)" % [before_y, pick.position.y, fit_text(all)])
	ed.set_tool("select")

	# --- extending the bent road ---
	ed.set_tool("road")
	await look(Vector3(42, 0, 0), 140.0, -45.0, -40.0, false)
	var n0 := tiles().size()
	msg = await road([Vector2(42, 6), Vector2(54, 6), Vector2(66, 6), Vector2(78, 6)])
	await wait_models()
	all = tiles()
	expect(msg.find("tiles laid") >= 0 and all.size() > n0, "the bent road extended: %s" % msg)
	var lying := all.filter(func(o): return absf(o.position.y - centre_h(o)) < 0.03)
	expect(lying.size() == all.size(), "every tile still stands on the ground (%d of %d)" % [lying.size(), all.size()])
	jg = joint_gaps(all)
	expect(fits(all) and jg[1] == 0 and jg[2] < 0.005, "and follows it with no gaps (%s; %d points, %d missing, worst separation %.4f m)" % [fit_text(all), jg[0], jg[1], jg[2]])
	ed.set_tool("select")

	# --- save and reopen ---
	var path := out.path_join("roadbend.world.json")
	var io = load("res://scripts/world/world_io.gd")
	expect(io.save(path, w, ed.rig) == OK, "saved")
	var data: Dictionary = io.read(path).get("data", {})
	var n_bent := all.filter(func(o): return o.bent).size()
	ed.new_world()
	await frames(3)
	io.apply(data, w, ed.rig)
	await frames(3)
	await wait_models()
	all = tiles()
	expect(all.filter(func(o): return o.bent).size() == n_bent and fits(all), "reopened: the same %d tiles bent over the hill (%s)" % [n_bent, fit_text(all)])
	await look(Vector3(30, 3, 4), 110.0, -60.0, -28.0, true)
	await shot("rb04_reopened.png")

	print("[bend] DONE %d checks, %d failures" % [checks, fails])
	ed.history.clear()
	ed.new_world()
	await frames(3)
	_tidy()
	quit(0 if fails == 0 else 1)


func _tidy() -> void:
	DirAccess.remove_absolute("user://session.lock")
