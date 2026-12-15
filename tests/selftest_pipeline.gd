extends Node
## Import-pipeline test, driven through the real Import dialog:
## choose folder -> index (.blend through Blender, .glb directly) -> drawer +
## thumbnails -> drag/place -> save -> rescan / rebuild keep every id ->
## move the asset folder and relink -> reload the world with nothing missing.
## Run:  Godot --path . -- --wb-selftest --wb-mode pipeline --wb-assets <folder> --library <empty dir> --settings <new file>

var t: Node
var main: Node
var ed: WorldEditor


func run(asset_dir: String) -> void:
	main = t.main
	ed = main.editor
	var dlg: ImportDialog = main.import_dialog
	t.check(Catalog.assets.is_empty(), "pipeline test starts from an empty library")
	main.run_command("import")
	await t.frames(5)
	t.check(dlg.visible, "Assets > Import opens the import dialog")
	t.check(String(Settings.get_value("blender_path", "")) != "", "Blender detected automatically (%s)" % Settings.get_value("blender_path", ""))
	dlg._root.text = asset_dir
	dlg._root.text_submitted.emit(asset_dir)
	t.check(Settings.asset_root() == WBUtil.norm_path(asset_dir), "asset folder chosen in the dialog (%s)" % Settings.asset_root())

	# 1. first index: Blender conversion + extraction
	var s1 := await _index(dlg._start)
	await t.shot("p01_indexed")
	t.check(not s1.is_empty(), "indexing finished (%s)" % _fmt(s1))
	if s1.is_empty():
		return
	t.check(int(s1["errors"]) == 0, "indexing reported no errors")
	t.check(int(s1["converted"]) >= 1, ".blend source converted by Blender (%d)" % int(s1["converted"]))
	var by_source := {}
	for id in Catalog.assets:
		var sid: String = Catalog.assets[id]["source_id"]
		by_source[sid] = int(by_source.get(sid, 0)) + 1
	t.log_line("assets per source: %s" % by_source)
	t.check(by_source.size() >= 2, "assets discovered from every source file (%d sources)" % by_source.size())
	var all_files := true
	for id in Catalog.assets:
		if not FileAccess.file_exists(Catalog.scene_path(Catalog.get_asset(id))):
			all_files = false
			t.log_line("  missing scene for %s" % id)
	t.check(all_files, "every asset has its converted scene in the library")
	var shown: Array = Catalog.query("", "", "", false)
	t.check(shown.size() > 0, "drawer lists the new assets (%d)" % shown.size())

	# 2. thumbnails rendered and cached on disk
	var picks: Array = []
	for sid in by_source:
		for id in Catalog.assets:
			if Catalog.assets[id]["source_id"] == sid and Catalog.assets[id].get("kind", "") != "prefab":
				picks.append(id)
				break
	# The drawer is virtualized: thumbnails render for the cells on screen.
	dlg.get_ok_button().pressed.emit()
	await t.frames(3)
	t.check(not dlg.visible, "Close button closes the import dialog")
	var thumbs_ok := true
	for id in picks:
		await t.show_asset_first(id)
		var p := Catalog.thumb_path(Catalog.get_asset(id))
		if not await t.wait_until(func(): return FileAccess.file_exists(p), 60.0):
			thumbs_ok = false
			t.log_line("  no thumbnail for %s at %s (failed=%s)" % [id, p, Thumbnails._failed.has(id)])
	t.check(thumbs_ok, "drawer thumbnails rendered and cached on disk for %s" % [picks])
	await t.frames(5)
	await t.shot("p01b_drawer_thumbnails")

	# 3. drag each into the world
	var n0 := ed.world.objects.size()
	var spots := [Vector3(-6, 0, -6), Vector3(6, 0, 6), Vector3(-6, 0, 6)]
	for i in picks.size():
		var from: Vector2 = await t.show_asset_first(picks[i])
		await t.drag(from, t.world_to_screen(spots[i % spots.size()]))
		await t.frames(5)
	t.check(ed.world.objects.size() == n0 + picks.size(), "each new asset dragged into the world (%d -> %d)" % [n0, ed.world.objects.size()])
	await t.wait_until(func():
		for o in ed.world.objects.values():
			if not o.loaded:
				return false
		return true, 60.0)
	await t.frames(10)
	await t.shot("p02_placed")
	var world_path: String = t.out_dir.path_join("pipeline_world.world.json")
	t.check(ed.save_world(world_path), "world saved")
	var saved_recs := ed.world.all_records()

	# 4. incremental rescan changes nothing
	var ids_before: Array = Catalog.assets.keys()
	ids_before.sort()
	var s2 := await _index(dlg._start)
	t.check(int(s2.get("extracted", -1)) == 0 and int(s2.get("converted", -1)) == 0, "rescan of unchanged files re-extracts nothing (%s)" % _fmt(s2))
	t.check(_ids() == ids_before, "rescan keeps every asset id (%d)" % ids_before.size())

	# 5. full rebuild re-extracts but keeps ids (Blender result reused)
	var s3 := await _index(dlg._rebuild)
	t.check(int(s3.get("extracted", 0)) == by_source.size() and int(s3.get("converted", -1)) == 0, "rebuild re-extracts every file, reuses Blender output (%s)" % _fmt(s3))
	t.check(_ids() == ids_before, "rebuild keeps every asset id")
	await t.wait_until(func():
		for o in ed.world.objects.values():
			if o.missing or not o.loaded:
				return false
		return true, 30.0)
	for o in ed.world.objects.values():
		var e := Catalog.get_asset(o.asset_id)
		t.log_line("  after rebuild: %s missing=%s loaded=%s has=%s unavailable=%s file=%s loading=%s cached=%s" % [o.asset_id, o.missing, o.loaded,
			Catalog.has_asset(o.asset_id), e.get("unavailable", false), FileAccess.file_exists(Catalog.scene_path(e)) if not e.is_empty() else "-",
			AssetCache.is_loading(o.asset_id), AssetCache.is_loaded(o.asset_id)])
	t.check(ed.world.missing_objects().is_empty(), "placed objects still resolve and show their models after the rebuild")

	# 5b. grouping corrections through the Review dialog, then reset
	await _review_tests(ids_before)

	# 6. move the asset folder, point the app at the new place, reload the world
	var moved := asset_dir.rstrip("/") + "_moved"
	if DirAccess.dir_exists_absolute(moved):
		OS.move_to_trash(moved)
	var mv := DirAccess.rename_absolute(asset_dir, moved)
	t.check(mv == OK, "asset folder moved to %s" % moved)
	if mv == OK:
		main.run_command("import")
		await t.frames(3)
		dlg._root.text = moved
		dlg._root.text_submitted.emit(moved)
		var s4 := await _index(dlg._start)
		t.check(int(s4.get("errors", 1)) == 0, "rescan from the moved folder (%s)" % _fmt(s4))
		t.check(_ids() == ids_before, "asset ids unchanged after relinking the moved folder")
		dlg.hide()
		ed.new_world()
		var miss: Variant = ed.open_world(world_path)
		t.check(miss is Array and (miss as Array).is_empty(), "saved world reloads with no missing assets (%s)" % [miss])
		var same := true
		var now := ed.world.all_records()
		for i in saved_recs.size():
			if i >= now.size() or saved_recs[i]["asset"]["id"] != now[i]["asset"]["id"] or saved_recs[i]["position"] != now[i]["position"]:
				same = false
		t.check(same and now.size() == saved_recs.size(), "reloaded objects match what was saved")
		await t.wait_until(func():
			for o in ed.world.objects.values():
				if not o.loaded:
					return false
			return true, 60.0)
		var all_loaded := true
		for o in ed.world.objects.values():
			if not o.loaded:
				all_loaded = false
		t.check(all_loaded, "reloaded objects show their real models (not placeholders)")
		await t.frames(10)
		await t.shot("p03_reloaded_after_move")
		DirAccess.rename_absolute(moved, asset_dir)


func _index(btn: Button) -> Dictionary:
	var res := {}
	var cb := func(s: Dictionary): res.merge(s)
	Indexer.finished.connect(cb, CONNECT_ONE_SHOT)
	if not main.import_dialog.visible:
		main.run_command("import")      # the user reopens Assets > Import
		await t.frames(3)
	var t0 := Time.get_ticks_msec()
	btn.pressed.emit()
	await t.wait_until(func(): return not res.is_empty(), 1500.0)
	if Indexer.finished.is_connected(cb):
		Indexer.finished.disconnect(cb)
	t.log_line("  index run took %.0f s" % ((Time.get_ticks_msec() - t0) / 1000.0))
	await t.frames(5)
	return res


func _ids() -> Array:
	var a: Array = Catalog.assets.keys()
	a.sort()
	return a


func _fmt(s: Dictionary) -> String:
	if s.is_empty():
		return "no result"
	return "%d sources, %d converted, %d extracted, %d up to date, %d errors" % [s["sources"], s["converted"], s["extracted"], s["skipped"], s["errors"]]


func _source_ids(sid: String) -> Array:
	var a := []
	for id in Catalog.assets:
		if Catalog.assets[id]["source_id"] == sid:
			a.append(id)
	a.sort()
	return a


func _rows(dlg: ReviewDialog) -> Array:
	var out := []
	var it := dlg._tree.get_root().get_first_child()
	while it:
		var md: Variant = it.get_metadata(0)
		if md is Dictionary and md.has("group"):
			out.append(it)
		it = it.get_next()
	return out


func _press(dlg: Window, text: String) -> void:
	for b in dlg.find_children("*", "Button", true, false):
		if (b as Button).text == text:
			(b as Button).pressed.emit()
			await t.frames(2)
			return
	t.check(false, "button '%s' exists" % text)


func _review_tests(ids_before: Array) -> void:
	var sid := "Zones/Zone_ (27)"
	var dlg: ReviewDialog = main.review_dialog
	var placed := {}
	for o in ed.world.objects.values():
		placed[String(Catalog.get_asset(o.asset_id).get("group_key", ""))] = true
	var before := _source_ids(sid)
	main.drawer.review_requested.emit(sid)
	await t.frames(5)
	t.check(dlg.visible and dlg._sid == sid, "Review dialog opens for %s (%d groups)" % [sid, _rows(dlg).size()])
	await t.shot("p04_review")
	# pick two groups that are not placed in the world
	var free := _rows(dlg).filter(func(it): return not placed.has(it.get_metadata(0)["group"]))
	free[0].select(0)
	free[1].select(0)
	await _press(dlg, "Merge selected assets")
	t.check((dlg._ov.get("merge", []) as Array).size() == 1, "Merge selected assets records the correction")
	# exclude one object of a third group
	dlg._tree.deselect_all()
	var third: TreeItem = free[2]
	third.get_first_child().select(0)
	await _press(dlg, "Exclude object")
	t.check((dlg._ov.get("exclude", []) as Array).size() == 1, "Exclude object records the correction")
	# mark a fourth group as prefab
	dlg._tree.deselect_all()
	var fourth: TreeItem = free[3]
	var prefab_key: String = fourth.get_metadata(0)["group"]
	fourth.select(0)
	await _press(dlg, "Mark prefab")
	dlg._tree.deselect_all()
	fourth.select(0)
	await _press(dlg, "Split selected asset")
	t.check((dlg._ov.get("prefab", []) as Array).has(prefab_key) and (dlg._ov.get("split", []) as Array).has(prefab_key), "Mark prefab / Split record their corrections")
	var s1 := await _reindex_from(dlg)
	var after := _source_ids(sid)
	t.check(int(s1.get("errors", 1)) == 0 and after.size() == before.size() - 2, "Apply and re-index: merge + exclude leave %d assets (was %d)" % [after.size(), before.size()])
	var pf := Catalog.get_asset(sid + "::" + prefab_key)
	t.check(pf.get("kind", "") == "prefab" and pf.get("category", "") == "Prefabs", "the marked group is now a prefab")
	t.check(ed.world.missing_objects().is_empty(), "placed objects unaffected by the corrections")
	# include the excluded object again (row under 'Excluded objects')
	dlg._load(sid)
	var ex_root: TreeItem = dlg._tree.get_root().get_child(dlg._tree.get_root().get_child_count() - 1)
	var ex_ok := false
	var it := ex_root.get_first_child()
	while it:
		if (dlg._ov.get("exclude", []) as Array).has(it.get_metadata(0)["object"]):
			it.select(0)
			ex_ok = true
		it = it.get_next()
	await _press(dlg, "Include object")
	t.check(ex_ok and (dlg._ov.get("exclude", []) as Array).is_empty(), "Include object brings the excluded object back")
	# reset everything and rebuild: identical ids again
	await _press(dlg, "Reset corrections for this file")
	t.check(Catalog.source_overrides(sid).is_empty(), "Reset corrections clears this file's corrections")
	var s2 := await _reindex_from(dlg)
	t.check(int(s2.get("errors", 1)) == 0 and _ids() == ids_before, "after reset and re-index every original id is back")
	dlg.hide()


func _reindex_from(dlg: ReviewDialog) -> Dictionary:
	var res := {}
	var cb := func(s: Dictionary): res.merge(s)
	Indexer.finished.connect(cb, CONNECT_ONE_SHOT)
	await _press(dlg, "Apply and re-index this file")
	await t.wait_until(func(): return not res.is_empty(), 600.0)
	await t.frames(5)
	return res
