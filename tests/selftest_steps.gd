extends Node
## The acceptance sequence, driven through the real UI. See selftest.gd.

var t: Node          # selftest.gd instance (helpers)
var ed: WorldEditor
var main: Node


func run() -> void:
	main = t.main
	ed = main.editor
	ed.rig.reset_view(ed.world.world_size)
	ed.rig.snap_to_target()
	await t.frames(5)
	# Warm-up: a plain click on empty ground (absorbs window-activation events).
	var warm: Vector2 = t.world_to_screen(Vector3(30, 0, 30))
	await t.mouse_move(warm)
	await t.mouse_button(warm, MOUSE_BUTTON_LEFT, true)
	await t.mouse_button(warm, MOUSE_BUTTON_LEFT, false)
	await t.frames(5)
	var picks := _pick_assets()
	for k in picks:
		t.log_line("test asset %-9s %s  (%s)" % [k, picks[k], Catalog.get_asset(picks[k]).get("name", "?") if picks[k] != "" else "NOT FOUND"])
		t.check(picks[k] != "", "found a %s asset in the catalog" % k)
	# 1. drag-and-drop with preview + rotation for each kind
	var targets := {"building": Vector3(-12.3, 0, -8.6), "vehicle": Vector3(6.2, 0, -14.7), "road": Vector3(14.4, 0, 10.2),
		"tree": Vector3(-3.4, 0, 9.6), "prop": Vector3(-17.7, 0, 12.2), "extracted": Vector3(2.6, 0, 3.3)}
	for k in ["building", "vehicle", "road", "tree", "prop", "extracted"]:
		if picks[k] == "":
			continue
		await _drag_place(picks[k], targets[k], k == "building" or k == "vehicle", k)
	await t.shot("02_placed_assets")
	# 2. drop over UI cancels, Escape cancels
	await _cancel_tests(picks["tree"])
	# 3. select, move, duplicate, delete, undo, redo
	await _edit_tests()
	# 4. stamp tool
	await _stamp_test(picks["tree"])
	# 5. surface placement on top of the building
	await _surface_test(picks["prop"])
	# 6. textures and assemblies
	_content_checks(picks)
	await t.shot("03_after_editing")
	# 7. save, reload, missing assets kept
	await _save_load_tests()
	# 8. camera, grid, materials, recovery, relink, toolbar wiring
	await _camera_tests()
	await _grid_spacing_test()
	await _material_isolation_test(picks["vehicle"])
	_recovery_and_relink_tests()
	await _toolbar_tests()
	await _drawer_tests(picks["vehicle"])


func _pick_assets() -> Dictionary:
	return {
		"building": t.find_asset(func(e): return e.get("category") == "Buildings" and String(e.get("source_id")) == "Casual Town Pack"),
		"vehicle": t.find_asset(func(e): return String(e.get("group_key")) == "Car_001"),
		"road": t.find_asset(func(e): return e.get("category") in ["Roads", "Terrain"] and float(e.get("size", [0, 0, 0])[0]) < 30.0 and e.get("kind") == "asset"),
		"tree": t.find_asset(func(e): return e.get("category") == "Nature" and String(e.get("source_id")) == "Casual Town Pack"),
		"prop": t.find_asset(func(e): return e.get("category") == "Weapons" and String(e.get("name")).begins_with("Axe")),
		"extracted": t.find_asset(func(e): return String(e.get("source_id")) == "Food pack 3" and float(e.get("size", [9, 9, 9]).max()) < 2.0),
	}


func _drag_place(asset_id: String, target: Vector3, rotate: bool, label: String) -> void:
	var before := ed.world.objects.size()
	var from: Vector2 = await t.show_asset_first(asset_id)
	var to: Vector2 = t.world_to_screen(target)
	var vpp: ViewportPanel = main.viewport_panel
	var back := PlacementTool.cursor_point(ed.world, ed.rig, vpp.vp_pos(to - vpp.get_global_rect().position), "ground")
	t.log_line("  target %s -> screen %s -> ground %s (panel %s, shrink %d, subvp %s, cam %s)" % [target, to, back.get("point"), vpp.get_global_rect(), vpp.container.stretch_shrink, vpp.subviewport.size, ed.rig.camera.global_position])
	var seen := {}
	await t.drag(from, to, func():
		t.log_line("  during drag: gui_is_dragging=%s placement.active=%s ghost=%s asset=%s" % [get_viewport().gui_is_dragging(), ed.placement.active, ed.placement._ghost.visible, ed.placement.asset_id])
		seen["active"] = ed.placement.active
		seen["ghost"] = ed.placement._ghost.visible
		seen["rot0"] = ed.placement.rot_y
		if rotate:
			await t.key(KEY_R)
			await t.mouse_move(to, MOUSE_BUTTON_MASK_LEFT)
			await t.frames(3)
		seen["rot1"] = ed.placement.rot_y
		seen["last"] = ed.placement.last.duplicate()
		if label == "building":
			await t.shot("02a_drag_preview_%s" % label))
	t.check(seen.get("active", false) and seen.get("ghost", false), "%s: preview ghost follows the cursor during the drag" % label)
	if rotate:
		t.check(not is_equal_approx(seen["rot0"], seen["rot1"]), "%s: R rotates the preview before placing (%d° -> %d°)" % [label, seen["rot0"], seen["rot1"]])
	t.check(ed.world.objects.size() == before + 1, "%s: release places exactly one instance (%d -> %d)" % [label, before, ed.world.objects.size()])
	var last: Dictionary = seen.get("last", {})
	if ed.world.objects.size() == before + 1 and not last.is_empty():
		var uid: String = ed.selection.selected[0] if not ed.selection.selected.is_empty() else ""
		var o := ed.world.get_object(uid)
		var exp_xf: Transform3D = last["transform"]
		t.check(o != null and o.transform.origin.is_equal_approx(exp_xf.origin) and o.transform.basis.is_equal_approx(exp_xf.basis),
			"%s: placed transform equals the previewed transform %s" % [label, exp_xf.origin])
		# The footprint centre must sit on a cell centre (odd) or grid line (even).
		var r: Dictionary = last
		var c: Vector2 = r["center"]
		var cells: Vector2i = r["cells"]
		var okx := is_equal_approx(fposmod(c.x, 1.0), 0.5) if cells.x % 2 == 1 else is_equal_approx(fposmod(c.x + 0.5, 1.0), 0.5)
		var okz := is_equal_approx(fposmod(c.y, 1.0), 0.5) if cells.y % 2 == 1 else is_equal_approx(fposmod(c.y + 0.5, 1.0), 0.5)
		t.check(okx and okz, "%s: footprint %dx%d cells snapped at (%.2f, %.2f)" % [label, cells.x, cells.y, c.x, c.y])
		if target.x < 0 or target.z < 0:
			t.check(c.x < 0 or c.y < 0, "%s: negative coordinates handled (%.2f, %.2f)" % [label, c.x, c.y])
		t.check(absf(o.world_aabb().position.y - ed.world.place_height) < 0.001, "%s: bottom sits on the placement height" % label)


func _cancel_tests(asset_id: String) -> void:
	var n := ed.world.objects.size()
	var from: Vector2 = await t.show_asset_first(asset_id)
	var props_rect: Rect2 = main.props.get_global_rect()
	await t.drag(from, props_rect.get_center())
	t.check(ed.world.objects.size() == n, "drop over the properties panel cancels (count stays %d)" % n)
	t.check(not ed.placement.active, "preview removed after a cancelled drop")
	var over_view: Vector2 = t.world_to_screen(Vector3(20, 0, -20))
	await t.drag(from, over_view, func():
		await t.key(KEY_ESCAPE)
		await t.frames(2))
	t.check(ed.world.objects.size() == n, "Escape during a drag cancels placement (count stays %d)" % n)
	# Invalid area: outside the world bounds.
	ed.world.set_world_size(Vector2(40, 40))
	await t.frames(2)
	await t.drag(from, t.world_to_screen(Vector3(28, 0, 28)))
	t.check(ed.world.objects.size() == n, "drop outside the world area is refused")
	ed.world.set_world_size(BuilderWorld.DEFAULT_SIZE)
	await t.frames(2)


func _edit_tests() -> void:
	var uids: Array = ed.world.objects.keys()
	var o: PlacedObject = null
	for u in uids:
		var cand := ed.world.get_object(u)
		if Catalog.get_asset(cand.asset_id).get("category") == "Buildings":
			o = cand
	if not t.check(o != null, "building present for editing tests"):
		return
	ed.selection.clear()
	await t.frames(2)
	await t.frames(3)  # physics sync for picking
	var click_at: Vector2 = t.world_to_screen(o.world_aabb().get_center())
	await t.mouse_move(click_at)
	await t.mouse_button(click_at, MOUSE_BUTTON_LEFT, true)
	await t.mouse_button(click_at, MOUSE_BUTTON_LEFT, false)
	t.check(ed.selection.selected == [o.uid], "clicking a placed building selects the whole object")
	await t.shot("04_selected")
	# Move by dragging: one undo step, snapped.
	var start := o.position
	var undo_before: int = ed.history.ur.get_history_count()
	var grab: Vector2 = t.world_to_screen(Vector3(o.footprint_center().x, 0, o.footprint_center().z))
	var drop: Vector2 = t.world_to_screen(Vector3(o.footprint_center().x - 7.3, 0, o.footprint_center().z - 4.2))
	await t.mouse_move(grab)
	await t.mouse_button(grab, MOUSE_BUTTON_LEFT, true)
	for i in range(1, 13):
		await t.mouse_move(grab.lerp(drop, i / 12.0), MOUSE_BUTTON_MASK_LEFT)
	await t.mouse_button(drop, MOUSE_BUTTON_LEFT, false)
	await t.frames(2)
	t.check(not o.position.is_equal_approx(start), "dragging the selection moves it (%s -> %s)" % [start, o.position])
	t.check(ed.history.ur.get_history_count() == undo_before + 1, "a whole move drag is exactly one undo step")
	var d := o.position - start
	t.check(is_equal_approx(d.x, roundf(d.x)) and is_equal_approx(d.z, roundf(d.z)) and is_zero_approx(d.y), "move stays on the 1 m grid and keeps height (delta %s)" % d)
	# Rotate selection
	var rot0 := o.rotation_degrees.y
	await t.key(KEY_R)
	t.check(not is_equal_approx(o.rotation_degrees.y, rot0), "R rotates the selected object (%.0f° -> %.0f°)" % [rot0, o.rotation_degrees.y])
	# Duplicate / delete / undo / redo
	var n := ed.world.objects.size()
	await t.key(KEY_D, false, true)
	t.check(ed.world.objects.size() == n + 1, "Ctrl+D duplicates (%d -> %d)" % [n, ed.world.objects.size()])
	await t.key(KEY_DELETE)
	t.check(ed.world.objects.size() == n, "Delete removes the selection (%d)" % ed.world.objects.size())
	await t.key(KEY_Z, false, true)
	t.check(ed.world.objects.size() == n + 1, "Ctrl+Z restores the deleted copy")
	await t.key(KEY_Y, false, true)
	t.check(ed.world.objects.size() == n, "Ctrl+Y redoes the delete")
	await t.key(KEY_Z, false, true)
	await t.key(KEY_Z, false, true)
	t.check(ed.world.objects.size() == n, "undo again removes the duplicate")
	await t.key(KEY_Z, true, true)
	t.check(ed.world.objects.size() == n + 1, "Ctrl+Shift+Z redoes")
	await t.key(KEY_Z, false, true)
	# Undo the rotation and the move: back to start
	await t.key(KEY_Z, false, true)
	await t.key(KEY_Z, false, true)
	t.check(o.position.is_equal_approx(start), "undoing the move returns the building to %s" % start)
	await t.key(KEY_Y, false, true)
	await t.key(KEY_Y, false, true)
	# Typing in a text field must not trigger world shortcuts.
	main.drawer._search.grab_focus()
	await t.frames(1)
	var n2 := ed.world.objects.size()
	ed.selection.set_selection([o.uid])
	await t.key(KEY_DELETE)
	t.check(ed.world.objects.size() == n2, "Delete while typing in the search box does not delete objects")
	main.viewport_panel.grab_focus()


func _stamp_test(asset_id: String) -> void:
	var n := ed.world.objects.size()
	ed.arm_stamp(asset_id)
	await t.frames(2)
	for i in 3:
		var p: Vector2 = t.world_to_screen(Vector3(-20 + i * 4.1, 0, -20.2))
		await t.mouse_move(p)
		await t.frames(2)
		await t.mouse_button(p, MOUSE_BUTTON_LEFT, true)
		await t.mouse_button(p, MOUSE_BUTTON_LEFT, false)
	t.check(ed.world.objects.size() == n + 3, "stamp tool places one copy per click (%d -> %d)" % [n, ed.world.objects.size()])
	await t.key(KEY_ESCAPE)
	t.check(ed.tool == "select", "Escape leaves the stamp tool")


func _surface_test(asset_id: String) -> void:
	var b: PlacedObject = null
	for o in ed.world.objects.values():
		if Catalog.get_asset(o.asset_id).get("category") == "Buildings":
			b = o
	if b == null or asset_id == "":
		return
	ed.placement.mode = "surface"
	var top := b.world_aabb()
	await t.frames(3)
	var n := ed.world.objects.size()
	var from: Vector2 = await t.show_asset_first(asset_id)
	var dest: Vector2 = t.world_to_screen(Vector3(top.get_center().x, top.end.y, top.get_center().z))
	var vpp: ViewportPanel = main.viewport_panel
	var rr := ed.rig.ray(vpp.vp_pos(dest - vpp.get_global_rect().position))
	var hit := ed.world.raycast(rr["from"], rr["from"] + rr["dir"] * 5000.0)
	t.log_line("  surface: building %s aabb %s; ray hit %s; cursor_point %s" % [b.uid, top, hit, PlacementTool.cursor_point(ed.world, ed.rig, vpp.vp_pos(dest - vpp.get_global_rect().position), "surface")])
	t.log_line("  pick body shapes: %d, loaded %s" % [b.find_children("*", "CollisionShape3D", true, false).size(), b.loaded])
	await t.drag(from, dest, func():
		t.log_line("  during: mode=%s last=%s" % [ed.placement.mode, ed.placement.last.get("target_y")]))
	ed.placement.mode = "ground"
	var placed := ed.world.objects.size() == n + 1
	t.check(placed, "surface mode: prop dropped onto the building")
	if placed:
		var o := ed.world.get_object(ed.selection.selected[0])
		t.check(o.world_aabb().position.y > 0.5, "surface mode: prop rests on the surface at y=%.2f (ground mode would be 0)" % o.world_aabb().position.y)


func _content_checks(picks: Dictionary) -> void:
	for k in ["vehicle", "building", "extracted"]:
		if picks[k] == "":
			continue
		AssetCache.load_now(picks[k])
		var inst := AssetCache.instantiate(picks[k])
		var tex := 0
		var mats := 0
		for mi in inst.find_children("*", "MeshInstance3D", true, false):
			for s in mi.mesh.get_surface_count():
				var m: Material = mi.mesh.surface_get_material(s)
				if m is BaseMaterial3D:
					mats += 1
					if m.albedo_texture != null:
						tex += 1
		var e := Catalog.get_asset(picks[k])
		t.log_line("%s: %d mesh parts, %d materials, %d with textures" % [k, MeshMerger.mesh_instance_count(inst), mats, tex])
		if k == "vehicle":
			t.check(MeshMerger.mesh_instance_count(inst) >= 5, "vehicle assembly kept together (body + wheels = %d parts)" % MeshMerger.mesh_instance_count(inst))
			t.check(tex > 0, "vehicle textures bound at runtime")
		var b := WBUtil.tree_aabb(inst, inst)
		t.check(absf(b.position.y) < 0.01 and absf(b.get_center().x) < 0.01 and absf(b.get_center().z) < 0.01,
			"%s: showcase offset removed (bounds bottom-centre at origin: %s)" % [k, b])
		inst.free()


func _save_load_tests() -> void:
	var path: String = t.out_dir.path_join("selftest_world.world.json")
	var recs_before: Array = ed.world.all_records()
	t.check(ed.save_world(path), "save world to %s" % path)
	t.check(not ed.is_dirty(), "saving clears the unsaved indicator")
	var cam_before: Dictionary = ed.rig.to_dict()
	ed.new_world()
	await t.frames(3)
	t.check(ed.world.objects.is_empty(), "New world is empty")
	var missing: Variant = ed.open_world(path)
	await t.wait_until(func():
		for o in ed.world.objects.values():
			if not o.loaded and not o.missing:
				return false
		return true, 20.0)
	var recs_after: Array = ed.world.all_records()
	t.check(recs_after.size() == recs_before.size(), "reload restores %d objects" % recs_after.size())
	await t.frames(2)
	var summary := ""
	for l in main.props.find_children("*", "Label", true, false):
		if (l as Label).text.begins_with("Objects:"):
			summary = (l as Label).text.get_slice("\n", 0)
	t.check(summary == "Objects: %d" % ed.world.objects.size(), "properties panel shows the loaded world's object count (%s)" % summary)
	var by_uid := {}
	for r in recs_after:
		by_uid[r["uid"]] = r
	var same := true
	for r in recs_before:
		var a: Dictionary = by_uid.get(r["uid"], {})
		if a.is_empty() or a["position"] != r["position"] or a["rotation_deg"] != r["rotation_deg"] or a["scale"] != r["scale"] or a["asset"]["id"] != r["asset"]["id"]:
			same = false
			t.log_line("  mismatch %s" % r["uid"])
	t.check(same, "every object has the same id, asset, position, rotation and scale after reload")
	t.check(ed.rig.to_dict()["yaw"] == cam_before["yaw"], "camera view restored")
	await t.shot("05_reloaded")
	# Missing asset: edit the file to reference an unknown asset.
	var d: Dictionary = WBUtil.read_json(path, {})
	d["objects"][0]["asset"]["id"] = "Removed pack/Some file::Gone_001"
	d["objects"][0]["asset"]["source"] = "Removed pack/Some file.blend"
	d["objects"][0]["asset"]["group"] = "Gone_001"
	var path2: String = t.out_dir.path_join("selftest_missing.world.json")
	WBUtil.write_json(path2, d)
	missing = ed.open_world(path2)
	t.check(missing is Array and missing.size() == 1, "missing asset reported (%s)" % str(missing))
	t.check(ed.world.objects.size() == d["objects"].size(), "object with a missing asset is kept as a placeholder")
	for w in get_tree().root.find_children("*", "AcceptDialog", true, false):
		if w.visible and w.title == "Missing assets":
			await t.shot("06_missing_dialog")
			w.hide()
	var path3: String = t.out_dir.path_join("selftest_missing_resaved.world.json")
	ed.save_world(path3)
	var d3: Dictionary = WBUtil.read_json(path3, {})
	var kept := false
	for r in d3["objects"]:
		if r["asset"]["id"] == "Removed pack/Some file::Gone_001":
			kept = true
	t.check(kept, "re-saving keeps the missing asset's record unchanged")


func _camera_tests() -> void:
	var rig := ed.rig
	rig.reset_view(ed.world.world_size)
	rig.snap_to_target()
	await t.frames(2)
	t.check(rig.ortho and is_equal_approx(rig.pitch, CameraRig.ISO_PITCH), "camera starts isometric (orthographic, %.1f°)" % rig.pitch)
	var vpr: Rect2 = main.viewport_panel.get_global_rect()
	var c := vpr.get_center()
	var yaw0 := rig.yaw
	await t.mouse_move(c)
	await t.mouse_button(c, MOUSE_BUTTON_RIGHT, true)
	for i in 10:
		await t.mouse_move(c + Vector2(8 * (i + 1), 0), MOUSE_BUTTON_MASK_RIGHT)
	await t.mouse_button(c + Vector2(80, 0), MOUSE_BUTTON_RIGHT, false)
	t.check(not is_equal_approx(rig.yaw, yaw0), "right-drag orbits the camera (yaw %.0f -> %.0f)" % [yaw0, rig.yaw])
	var tgt0 := rig.target
	await t.mouse_move(c)
	await t.mouse_button(c, MOUSE_BUTTON_MIDDLE, true)
	for i in 10:
		await t.mouse_move(c + Vector2(0, 8 * (i + 1)), MOUSE_BUTTON_MASK_MIDDLE)
	await t.mouse_button(c + Vector2(0, 80), MOUSE_BUTTON_MIDDLE, false)
	t.check(not rig.target.is_equal_approx(tgt0), "middle-drag pans the camera")
	var d0 := rig.distance
	await t.mouse_button(c, MOUSE_BUTTON_WHEEL_UP, true)
	await t.mouse_button(c, MOUSE_BUTTON_WHEEL_UP, false)
	t.check(rig.distance < d0, "mouse wheel zooms in (%.1f -> %.1f)" % [d0, rig.distance])
	await t.key(KEY_2)
	t.check(rig.pitch < -89.0, "2 = top-down view")
	await t.key(KEY_3)
	t.check(not rig.ortho, "3 = perspective camera")
	await t.frames(20)
	await t.shot("07_perspective")
	await t.key(KEY_1)
	t.check(rig.ortho, "1 = isometric again")
	var any_uid: String = ed.world.objects.keys()[0]
	ed.selection.set_selection([any_uid])
	await t.key(KEY_F)
	var fc: Vector3 = ed.world.get_object(any_uid).world_aabb().get_center()
	t.check(Vector2(rig.target.x, rig.target.z).distance_to(Vector2(fc.x, fc.z)) < 0.01, "F focuses the selection")
	await t.key(KEY_HOME)
	t.check(rig.target == Vector3.ZERO, "Home resets the camera")
	rig.snap_to_target()


func _grid_spacing_test() -> void:
	var before := ed.world.all_records()
	var tb: Toolbar = main.toolbar
	for s in [0.25, 5.0, 0.1, 1.0]:
		tb.set_spacing(s)
		await t.frames(1)
	await t.key(KEY_BRACKETLEFT)
	await t.key(KEY_BRACKETRIGHT)
	var after := ed.world.all_records()
	var same := true
	for i in before.size():
		if before[i]["position"] != after[i]["position"]:
			same = false
	t.check(same and is_equal_approx(ed.world.spacing, 1.0), "changing grid spacing never moves placed objects")
	tb.set_spacing(0.25)
	await t.frames(3)
	await t.shot("08_spacing_025")
	tb.set_spacing(1.0)


func _material_isolation_test(asset_id: String) -> void:
	if asset_id == "":
		return
	AssetCache.load_now(asset_id)
	var inst := AssetCache.instantiate(asset_id)
	var mats := []
	for mi in inst.find_children("*", "MeshInstance3D", true, false):
		for s in mi.mesh.get_surface_count():
			var m: Material = mi.get_active_material(s)
			if m is BaseMaterial3D:
				mats.append(m)
	inst.free()
	var snap := mats.map(func(m): return [m.transparency, m.albedo_color, m.shading_mode])
	ed.placement.begin(asset_id)
	ed.placement.update_at(main.viewport_panel.vp_pos(main.viewport_panel.size * 0.5))
	await t.frames(30)
	ed.placement.last["ok"] = false
	ed.placement._apply_validity()      # red "invalid" tint
	await t.frames(5)
	var same := true
	for i in mats.size():
		if [mats[i].transparency, mats[i].albedo_color, mats[i].shading_mode] != snap[i]:
			same = false
	ed.placement.end()
	t.check(same and mats.size() > 0, "placement preview (translucent + invalid tint) leaves the shared materials unchanged (%d checked)" % mats.size())


func _recovery_and_relink_tests() -> void:
	var before := WorldIO.list_recovery().size()
	ed.history.mark_dirty()
	ed._autosave()
	t.check(WorldIO.list_recovery().size() >= mini(before + 1, WorldIO.RECOVERY_KEEP), "periodic recovery backup written (%s)" % WorldIO.latest_recovery().get_file())
	var rec: Variant = WorldIO.read(ProjectSettings.globalize_path(WorldIO.latest_recovery()))
	t.check(rec["ok"] and (rec["data"]["objects"] as Array).size() == ed.world.objects.size(), "recovery backup is a loadable world")
	# A folder that moved inside the asset root: same file name + group key resolves.
	var moved := "Some Old Folder/Cars::Car_001"
	var resolved := Catalog.resolve_id(moved)
	t.check(resolved == "LowpolyVehicleMegaPack/Cars::Car_001", "reference from a moved folder resolves (%s -> %s)" % [moved, resolved])
	var dup := Catalog.resolve_id("LowpolyVehicleMegaPack/Cars(1)::Car_001")
	t.check(dup == "LowpolyVehicleMegaPack/Cars::Car_001", "reference into an identical duplicate file resolves to the kept copy")


func _toolbar_tests() -> void:
	var tb: Toolbar = main.toolbar
	var n := ed.world.objects.size()
	ed.selection.set_selection([ed.world.objects.keys()[0]])
	tb._snap.button_pressed = false
	tb._snap.pressed.emit()
	t.check(not ed.world.snap, "Snap button turns snapping off")
	tb._snap.button_pressed = true
	tb._snap.pressed.emit()
	t.check(ed.world.snap, "Snap button turns snapping on")
	tb._grid.button_pressed = false
	tb._grid.pressed.emit()
	t.check(not ed.world.grid_visible and not ed.world.grid_view._lines_on and ed.world.grid_view._flat.material_overlay==null, "Grid button hides grid lines")
	tb._grid.button_pressed = true
	tb._grid.pressed.emit()
	t.check(ed.world.grid_visible, "Grid button shows grid lines")
	tb._spacing.select(5)
	tb._spacing.item_selected.emit(5)
	t.check(is_equal_approx(ed.world.spacing, 5.0), "spacing dropdown sets 5 m")
	tb._spacing.item_selected.emit(3)
	tb._rot_step.item_selected.emit(1)
	t.check(is_equal_approx(ed.rotate_step(), 45.0), "rotation step dropdown sets 45°")
	tb._rot_step.item_selected.emit(0)
	tb._height.value = 2.0
	t.check(is_equal_approx(ed.world.place_height, 2.0), "height box sets the placement height")
	tb._height.value = 0.0
	tb._mode.item_selected.emit(1)
	t.check(ed.placement.mode == "surface", "mode dropdown selects surface placement")
	tb._mode.item_selected.emit(0)
	tb._tool_stamp.pressed.emit()
	t.check(ed.tool == "stamp", "Stamp button arms the stamp tool with the last asset")
	tb._tool_select.pressed.emit()
	t.check(ed.tool == "select", "Select button returns to selection")
	var dup_before := ed.world.objects.size()
	main.run_command("duplicate")
	t.check(ed.world.objects.size() == dup_before + 1, "Edit ▸ Duplicate works")
	main.run_command("delete")
	t.check(ed.world.objects.size() == dup_before, "Edit ▸ Delete works")
	main.run_command("undo")
	main.run_command("redo")
	t.check(ed.world.objects.size() == dup_before, "Edit ▸ Undo/Redo work")
	main.run_command("select_all")
	t.check(ed.selection.selected.size() == ed.world.objects.size(), "Edit ▸ Select all")
	main.run_command("select_none")
	t.check(ed.selection.selected.is_empty(), "Edit ▸ Select none")
	main.run_command("toggle_drawer")
	await t.frames(2)
	t.check(main.drawer.collapsed, "View ▸ Toggle drawer collapses it")
	await t.shot("09_drawer_collapsed")
	main.run_command("toggle_drawer")
	main.run_command("toggle_props")
	t.check(not main.props.visible, "View ▸ Toggle properties hides the panel")
	main.run_command("toggle_props")
	var hv: bool = main.help.visible
	main.run_command("help")
	t.check(main.help.visible != hv, "Help toggles the controls panel")
	main.run_command("help")
	main.run_command("quality:low")
	t.check(main.editor.get_viewport().scaling_3d_scale < 1.0 and not ed.sun.shadow_enabled, "Quality: Low lowers resolution and disables shadows")
	main.run_command("quality:medium")
	main.run_command("toggle_dups")
	var dups_on := bool(Settings.get_value("show_duplicates"))
	main.run_command("toggle_dups")
	t.check(dups_on != bool(Settings.get_value("show_duplicates")), "Assets ▸ Show duplicates toggles")
	for cmd in ["world_settings", "renderer", "import", "review", "missing"]:
		main.run_command(cmd)
		await t.frames(3)
		var shown := false
		for w in get_tree().root.find_children("*", "Window", true, false):
			if w is Window and w.visible and w != get_tree().root and not (w is PopupMenu):
				shown = true
				if cmd == "import":
					await t.shot("10_import_dialog")
				if cmd == "review":
					await t.shot("11_review_dialog")
				w.hide()
		t.check(shown, "menu command '%s' opens its dialog" % cmd)
	# Ctrl+S with a current path saves directly.
	ed.history.mark_dirty()
	await t.key(KEY_S, false, true)
	t.check(not ed.is_dirty(), "Ctrl+S saves to the current file")
	t.check(ed.world.objects.size() == n, "object count unchanged by toolbar tests")


func _click(c: Control, at: Vector2 = Vector2(-1, -1)) -> void:
	var r := c.get_global_rect()
	var p := r.get_center() if at.x < 0 else r.position + at
	await t.mouse_move(p)
	await t.mouse_button(p, MOUSE_BUTTON_LEFT, true)
	await t.mouse_button(p, MOUSE_BUTTON_LEFT, false)
	await t.frames(3)


func _drawer_tests(asset_id: String) -> void:
	var d: AssetDrawer = main.drawer
	if asset_id == "":
		return
	# click a thumbnail -> details
	var cell: Vector2 = await t.show_asset_first(asset_id)
	await t.mouse_move(cell)
	await t.mouse_button(cell, MOUSE_BUTTON_LEFT, true)
	await t.mouse_button(cell, MOUSE_BUTTON_LEFT, false)
	await t.frames(3)
	t.check(d._current == asset_id, "clicking a thumbnail shows its details")
	# Favorite button + Favorites category
	var was_fav := (Settings.get_value("favorites", []) as Array).has(asset_id)
	await _click(d._fav_btn)
	t.check((Settings.get_value("favorites", []) as Array).has(asset_id) != was_fav, "Favorite button toggles the favorite")
	if not was_fav:
		d._search.text = ""
		d._cats.select(1)
		d._cats.item_selected.emit(1)
		await t.frames(3)
		t.check(d.grid.ids.has(asset_id), "Favorites category lists it")
		await _click(d._fav_btn)
	# category filter
	var vi := d._cat_keys.find("Vehicles")
	d._cats.select(vi)
	d._cats.item_selected.emit(vi)
	await t.frames(3)
	var all_veh := not d.grid.ids.is_empty()
	for id in d.grid.ids:
		if Catalog.get_asset(id)["category"] != "Vehicles":
			all_veh = false
	t.check(all_veh, "category list filters the drawer (Vehicles: %d)" % d.grid.ids.size())
	var all_index:=d._cat_keys.find("")
	d._cats.select(all_index)
	d._cats.item_selected.emit(all_index)
	# pack filter
	var pack: String = Catalog.get_asset(asset_id)["pack"]
	for i in d._pack.item_count:
		if d._pack.get_item_text(i) == pack:
			d._pack.select(i)
			d._pack.item_selected.emit(i)
	await t.frames(3)
	d.refresh()
	var all_pack := not d.grid.ids.is_empty()
	for id in d.grid.ids:
		if Catalog.get_asset(id)["pack"] != pack:
			all_pack = false
	t.check(all_pack, "pack filter shows only %s (%d)" % [pack, d.grid.ids.size()])
	d._pack.select(0)
	d._pack.item_selected.emit(0)
	# search by tag (a tag that is not part of the name)
	var e := Catalog.get_asset(asset_id)
	var tag := ""
	for tg in e.get("tags", []):
		if String(tg).length() > 3 and not String(e["name"]).to_lower().contains(String(tg).to_lower()):
			tag = String(tg)
			break
	if tag != "":
		d._search.text = tag
		d.refresh()
		await t.frames(2)
		t.check(d.grid.ids.has(asset_id), "search finds assets by tag ('%s')" % tag)
	# clear button inside the search box
	d._search.text = "something"
	var sr := d._search.get_global_rect()
	await _click(d._search, Vector2(sr.size.x - 12, sr.size.y * 0.5))
	t.check(d._search.text == "", "search box clear button empties the search")
	# thumbnail size slider
	d._size.value = 160
	await t.frames(2)
	t.check(d.grid.thumb_size == 160, "Size slider changes the thumbnail size")
	d._size.value = 96
	# context menu: set category, then reset to automatic
	await t.show_asset_first(asset_id)
	d.grid.selected = {asset_id: true}
	var orig: String = Catalog.get_asset(asset_id)["category"]
	var cats := Catalog.categories()
	d._on_cat_menu(100 + cats.find("Props"))
	t.check(Catalog.get_asset(asset_id)["category"] == "Props", "context menu ▸ Set category changes it")
	d._on_cat_menu(99)
	t.check(Catalog.get_asset(asset_id)["category"] == orig, "Set category ▸ Automatic restores it")
	# details-panel buttons
	await t.show_asset_first(asset_id)
	d._show_details(asset_id)
	for b in d._details.find_children("*", "Button", true, false):
		if (b as Button).text == "Stamp":
			await _click(b)
	t.check(ed.tool == "stamp" and ed.placement.asset_id == asset_id, "details Stamp button arms the stamp tool")
	await t.key(KEY_ESCAPE)
	for b in d._details.find_children("*", "Button", true, false):
		if (b as Button).text == "Grouping…":
			await _click(b)
	t.check(main.review_dialog.visible, "details Grouping… button opens the review dialog")
	main.review_dialog.hide()
	for b in d.find_children("*", "Button", true, false):
		if (b as Button).text == "Import / Rescan…":
			await _click(b)
	t.check(main.import_dialog.visible, "Import / Rescan… button opens the import dialog")
	main.import_dialog.hide()
	await _click(d._collapse_btn)
	t.check(d.collapsed, "drawer ▾ button collapses the drawer")
	await _click(d._collapse_btn)
	t.check(not d.collapsed, "drawer button expands it again")
