class_name Dialogs
extends RefCounted
## Small dialogs: world settings, missing assets (relink), renderer settings,
## texture folders, confirm.


static func _row(v: Container, label: String, control: Control) -> void:
	var h := HBoxContainer.new()
	var l := Label.new()
	l.text = label
	l.custom_minimum_size.x = 170
	h.add_child(l)
	control.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	h.add_child(control)
	v.add_child(h)


static func _spin(minv: float, maxv: float, step: float, value: float, suffix: String = "") -> SpinBox:
	var s := SpinBox.new()
	s.min_value = minv
	s.max_value = maxv
	s.step = step
	s.value = value
	s.suffix = suffix
	return s


static func world_settings(parent: Node, editor: WorldEditor) -> void:
	var w := editor.world
	var dlg := ConfirmationDialog.new()
	dlg.title = "World settings"
	dlg.ok_button_text = "Apply"
	var v := VBoxContainer.new()
	dlg.add_child(v)
	var name := LineEdit.new()
	name.text = w.world_name
	_row(v, "World name", name)
	var sw := _spin(10, 20000, 10, w.world_size.x, " m")
	var sd := _spin(10, 20000, 10, w.world_size.y, " m")
	_row(v, "World width (X)", sw)
	_row(v, "World depth (Z)", sd)
	var fit := Button.new()
	fit.text = "Expand to fit all objects"
	fit.pressed.connect(func():
		var need := w.required_size()
		sw.value = maxf(sw.value, need.x + 20)
		sd.value = maxf(sd.value, need.y + 20))
	_row(v, "", fit)
	var ox := _spin(-1000, 1000, 0.05, w.grid_origin.x, " m")
	var oz := _spin(-1000, 1000, 0.05, w.grid_origin.y, " m")
	_row(v, "Grid origin X", ox)
	_row(v, "Grid origin Z", oz)
	var ov := OptionButton.new()
	var modes := ["off", "same_layer", "all"]
	ov.add_item("Allow all overlaps")
	ov.add_item("Block overlaps within the same layer (default)")
	ov.add_item("Block every overlap")
	ov.select(maxi(0, modes.find(w.overlap_mode)))
	_row(v, "Overlap rule", ov)
	var note := Label.new()
	note.text = "Layers that can block each other: terrain, road, structure, vehicle, furniture, prefab.\nProps and nature never block. Vehicles on roads and props on terrain are always allowed."
	note.add_theme_color_override("font_color", UITheme.TEXT_DIM)
	note.add_theme_font_size_override("font_size", 12)
	v.add_child(note)
	dlg.confirmed.connect(func():
		w.world_name = name.text.strip_edges() if name.text.strip_edges() != "" else w.world_name
		var need := w.required_size()
		var new_size := Vector2(sw.value, sd.value)
		if new_size.x < need.x or new_size.y < need.y:
			editor.message.emit("World size kept large enough for existing objects (%s × %s)." % [WBUtil.fmt_m(need.x), WBUtil.fmt_m(need.y)], "warn")
			new_size = new_size.max(need)
		w.set_world_size(new_size)
		w.overlap_mode = modes[ov.selected]
		Settings.set_value("overlap_mode", w.overlap_mode)
		w.set_grid(w.spacing, Vector2(ox.value, oz.value), w.snap, w.grid_visible)
		editor.history.mark_dirty()
		dlg.queue_free())
	dlg.canceled.connect(dlg.queue_free)
	parent.add_child(dlg)
	dlg.popup_centered(Vector2i(560, 0))


static func missing_assets(parent: Node, editor: WorldEditor, open_import: Callable) -> void:
	var miss := {}
	for o in editor.world.missing_objects():
		var ref: Dictionary = o.extra.get("asset_ref", {})
		var key: String = o.asset_id
		if not miss.has(key):
			miss[key] = {"count": 0, "name": ref.get("name", key.get_slice("::", 1)), "source": ref.get("source", key.get_slice("::", 0))}
		miss[key]["count"] += 1
	var dlg := AcceptDialog.new()
	dlg.title = "Missing assets"
	dlg.ok_button_text = "Keep placeholders"
	var v := VBoxContainer.new()
	dlg.add_child(v)
	var l := Label.new()
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.custom_minimum_size.x = 620
	if miss.is_empty():
		l.text = "Every object in this world has its asset. Nothing is missing."
	else:
		l.text = "%d asset(s) used by %d object(s) are not in the current catalog. Their objects are kept (shown as red boxes) and are saved unchanged.\n\nTo fix: if you moved or renamed the asset folder, choose it again (relink) and index it; if the source file was removed, restore it and rescan." % [miss.size(), editor.world.missing_objects().size()]
	v.add_child(l)
	if not miss.is_empty():
		var list := ItemList.new()
		list.custom_minimum_size = Vector2(620, 220)
		for k in miss:
			list.add_item("%s  ×%d   — %s  (%s)" % [miss[k]["name"], miss[k]["count"], miss[k]["source"], k])
		v.add_child(list)
		var h := HBoxContainer.new()
		v.add_child(h)
		var relink := Button.new()
		relink.text = "Relink asset folder…"
		relink.pressed.connect(func():
			dlg.queue_free()
			open_import.call())
		h.add_child(relink)
		var rescan := Button.new()
		rescan.text = "Rescan now"
		rescan.pressed.connect(func():
			Indexer.start({})
			dlg.queue_free())
		h.add_child(rescan)
		var sel := Button.new()
		sel.text = "Select these objects"
		sel.pressed.connect(func():
			editor.selection.set_selection(editor.world.missing_objects().map(func(o): return o.uid))
			dlg.queue_free())
		h.add_child(sel)
	dlg.confirmed.connect(dlg.queue_free)
	dlg.canceled.connect(dlg.queue_free)
	parent.add_child(dlg)
	dlg.popup_centered()


## Where texture sets (for the ground and surface textures) are looked for.
static func texture_folders(parent: Node, editor: WorldEditor) -> void:
	var dlg := AcceptDialog.new()
	dlg.title = "Texture folders"
	dlg.ok_button_text = "Close"
	var v := VBoxContainer.new()
	dlg.add_child(v)
	var info := Label.new()
	info.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	info.custom_minimum_size.x = 640
	info.text = ("Texture sets for the ground and for surface textures are looked for in these folders (and four levels of subfolders).\n\n"
		+ "Materials you add to a project from Fab in the Epic Games launcher land in its FabLibrary folder, which is in the list unless you remove it. "
		+ "From the Fab website: choose the Texture Set format at 1K or 2K and put the .zip here as it is; there is no need to unzip it. "
		+ "Folders of images work too: maps named BaseColor / Albedo / Diffuse, Normal and Roughness (or ORM), or plain pictures.")
	v.add_child(info)
	var list := ItemList.new()
	list.name = "Folders"
	list.custom_minimum_size = Vector2(640, 150)
	v.add_child(list)
	var count := Label.new()
	count.add_theme_color_override("font_color", UITheme.TEXT_DIM)
	v.add_child(count)
	var refill := func() -> void:
		list.clear()
		for f in TextureLibrary.folders():
			list.add_item(String(f) + ("" if DirAccess.dir_exists_absolute(String(f)) else "   (does not exist yet; Open creates it)"))
		TextureLibrary.shared().scan()
		var n := TextureLibrary.shared().sets.size()
		count.text = "%d texture set%s found." % [n, "" if n == 1 else "s"]
		for b in v.find_children("AddFab", "Button", true, false):
			b.disabled = TextureLibrary.folders().has(TextureLibrary.fab_library_folder())
		editor.message.emit(count.text, "info")
	var h := HBoxContainer.new()
	v.add_child(h)
	var picker := FileDialog.new()
	picker.access = FileDialog.ACCESS_FILESYSTEM
	picker.file_mode = FileDialog.FILE_MODE_OPEN_DIR
	picker.use_native_dialog = true
	picker.dir_selected.connect(func(d: String):
		var l := TextureLibrary.folders()
		var nd := WBUtil.norm_path(d)
		if not l.has(nd):
			l.append(nd)
			TextureLibrary.set_folders(l)
		refill.call())
	dlg.add_child(picker)
	var add := Button.new()
	add.text = "Add folder…"
	add.pressed.connect(func(): picker.popup_centered(Vector2i(800, 500)))
	h.add_child(add)
	var fab := TextureLibrary.fab_library_folder()
	if fab != "":
		var fb := Button.new()
		fb.name = "AddFab"
		fb.text = "Add Fab downloads"
		fb.tooltip_text = "The Epic Games launcher's Fab folder (%s)." % fab
		fb.pressed.connect(func(): picker.dir_selected.emit(fab))
		h.add_child(fb)
	var downloads := OS.get_system_dir(OS.SYSTEM_DIR_DOWNLOADS)
	if downloads != "":
		var dl := Button.new()
		dl.text = "Add Downloads"
		dl.tooltip_text = "Find Fab zips where your browser saves them (%s).\nAny picture in it also shows up as a texture." % downloads
		dl.pressed.connect(func(): picker.dir_selected.emit(downloads))
		h.add_child(dl)
	var remove := Button.new()
	remove.text = "Remove"
	remove.pressed.connect(func():
		var s := list.get_selected_items()
		if s.is_empty():
			return
		var l := TextureLibrary.folders()
		l.remove_at(s[0])
		TextureLibrary.set_folders(l)
		refill.call())
	h.add_child(remove)
	var open := Button.new()
	open.text = "Open"
	open.tooltip_text = "Open the selected folder (or the first one) in Explorer"
	open.pressed.connect(func():
		var l := TextureLibrary.folders()
		if l.is_empty():
			return
		var s := list.get_selected_items()
		var d := String(l[s[0]] if not s.is_empty() else l[0])
		DirAccess.make_dir_recursive_absolute(d)
		OS.shell_open(d)
		refill.call())
	h.add_child(open)
	var rescan := Button.new()
	rescan.text = "Rescan"
	rescan.pressed.connect(refill)
	h.add_child(rescan)
	refill.call()
	dlg.confirmed.connect(dlg.queue_free)
	dlg.canceled.connect(dlg.queue_free)
	parent.add_child(dlg)
	dlg.popup_centered(Vector2i(680, 0))


## Renderer is chosen at startup: written to override.cfg next to the program.
static func renderer(parent: Node, editor: WorldEditor) -> void:
	var dlg := ConfirmationDialog.new()
	dlg.title = "Renderer and quality"
	dlg.ok_button_text = "Apply"
	var v := VBoxContainer.new()
	dlg.add_child(v)
	var cur := String(ProjectSettings.get_setting("rendering/renderer/rendering_method", "mobile"))
	var info := Label.new()
	info.text = "Current renderer: %s · GPU: %s" % [cur, RenderingServer.get_video_adapter_name()]
	v.add_child(info)
	var rend := OptionButton.new()
	var methods := ["mobile", "forward_plus", "gl_compatibility"]
	rend.add_item("Mobile (Vulkan/D3D12) — recommended, fast on integrated GPUs")
	rend.add_item("Forward+ — highest quality, needs a stronger GPU")
	rend.add_item("Compatibility (OpenGL) — for old or problematic drivers")
	rend.select(maxi(0, methods.find(cur)))
	_row(v, "Renderer (restart)", rend)
	var q := OptionButton.new()
	var qs := ["low", "medium", "high"]
	q.add_item("Low — 75% resolution, no shadows (integrated graphics)")
	q.add_item("Medium — shadows, 2× MSAA")
	q.add_item("High — large shadows, 4× MSAA")
	q.select(maxi(0, qs.find(String(Settings.get_value("quality", "medium")))))
	_row(v, "Quality (immediate)", q)
	dlg.confirmed.connect(func():
		editor.apply_quality(qs[q.selected])
		if methods[rend.selected] != cur:
			var ok := write_renderer_override(methods[rend.selected])
			editor.message.emit("Renderer set to %s; it is used after you restart the app." % methods[rend.selected] if ok
				else "Could not write override.cfg next to the program.", "info" if ok else "error")
		dlg.queue_free())
	dlg.canceled.connect(dlg.queue_free)
	parent.add_child(dlg)
	dlg.popup_centered(Vector2i(640, 0))


static func write_renderer_override(method: String) -> bool:
	var dir := OS.get_executable_path().get_base_dir() if not OS.has_feature("editor") else ProjectSettings.globalize_path("res://")
	var path := dir.path_join("override.cfg")
	var cfg := ConfigFile.new()
	cfg.load(path)
	cfg.set_value("rendering", "renderer/rendering_method", method)
	return cfg.save(path) == OK


static func confirm(parent: Node, title: String, text: String, buttons: Array, cb: Callable) -> void:
	## buttons: [[label, id], ...]; cb(id) is called with the chosen id ("" on cancel).
	var dlg := ConfirmationDialog.new()
	dlg.title = title
	dlg.dialog_text = text
	dlg.get_ok_button().text = buttons[0][0]
	dlg.confirmed.connect(func(): cb.call(buttons[0][1]); dlg.queue_free())
	for i in range(1, buttons.size()):
		dlg.add_button(buttons[i][0], true, buttons[i][1])
	dlg.custom_action.connect(func(a): cb.call(String(a)); dlg.queue_free())
	dlg.canceled.connect(func(): cb.call(""); dlg.queue_free())
	parent.add_child(dlg)
	dlg.popup_centered(Vector2i(460, 0))
