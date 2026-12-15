class_name AssetDrawer
extends PanelContainer
## Bottom asset drawer: categories, search, pack filter, favorites, recents,
## thumbnail size, details with a live 3D preview, and bulk re-categorizing.

signal stamp_requested(asset_id: String)
signal review_requested(source_id: String)
signal import_requested
signal collapse_toggled(collapsed: bool)

var studio
var grid: AssetGrid
var _cats: ItemList
var _search: LineEdit
var _pack: OptionButton
var _size: HSlider
var _count: Label
var _status: Label
var _progress: ProgressBar
var _details: VBoxContainer
var _preview: AssetPreview
var _info: RichTextLabel
var _fav_btn: Button
var _menu: PopupMenu
var _cat_menu: PopupMenu
var _body: HSplitContainer
var _collapse_btn: Button
var _cat_keys: Array = []
var _category := ""
var _current := ""
var _refresh_pending := false
var collapsed := false


func _ready() -> void:
	add_theme_stylebox_override("panel", UITheme.box(UITheme.PANEL, Color.TRANSPARENT, 0, 4))
	var root := VBoxContainer.new()
	add_child(root)
	# --- header bar ---
	var bar := HBoxContainer.new()
	root.add_child(bar)
	_collapse_btn = Button.new()
	_collapse_btn.text = "▾ Assets"
	_collapse_btn.tooltip_text = "Collapse / expand the asset drawer (Tab)"
	_collapse_btn.pressed.connect(func(): set_collapsed(not collapsed))
	bar.add_child(_collapse_btn)
	_search = LineEdit.new()
	_search.placeholder_text = "Search names and tags…"
	_search.clear_button_enabled = true
	_search.custom_minimum_size.x = 240
	_search.text_changed.connect(func(_t): _schedule_refresh())
	bar.add_child(_search)
	_pack = OptionButton.new()
	_pack.tooltip_text = "Filter by asset pack"
	_pack.custom_minimum_size.x = 220
	_pack.item_selected.connect(func(_i): _schedule_refresh())
	bar.add_child(_pack)
	var sl := Label.new()
	sl.text = "Size"
	bar.add_child(sl)
	_size = HSlider.new()
	_size.min_value = 56
	_size.max_value = 192
	_size.step = 8
	_size.value = int(Settings.get_value("thumb_size", 96))
	_size.custom_minimum_size.x = 110
	_size.tooltip_text = "Thumbnail size"
	_size.value_changed.connect(func(v): grid.set_thumb_size(int(v)); Settings.set_value("thumb_size", int(v)))
	bar.add_child(_size)
	_count = Label.new()
	_count.add_theme_color_override("font_color", UITheme.TEXT_DIM)
	bar.add_child(_count)
	var spacer := Control.new()
	spacer.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	bar.add_child(spacer)
	_status = Label.new()
	_status.add_theme_color_override("font_color", UITheme.TEXT_DIM)
	_status.clip_text = true
	_status.custom_minimum_size.x = 260
	_status.size_flags_horizontal = Control.SIZE_SHRINK_END
	bar.add_child(_status)
	_progress = ProgressBar.new()
	_progress.custom_minimum_size = Vector2(140, 16)
	_progress.visible = false
	_progress.max_value = 1.0
	bar.add_child(_progress)
	var imp := Button.new()
	imp.text = "Import / Rescan…"
	imp.tooltip_text = "Choose the asset folder, Blender, and index or rescan assets"
	imp.pressed.connect(func(): import_requested.emit())
	bar.add_child(imp)
	# --- body ---
	_body = HSplitContainer.new()
	_body.size_flags_vertical = Control.SIZE_EXPAND_FILL
	root.add_child(_body)
	_cats = ItemList.new()
	_cats.custom_minimum_size.x = 170
	_cats.item_selected.connect(_on_cat)
	_body.add_child(_cats)
	var mid := HSplitContainer.new()
	mid.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_body.add_child(mid)
	grid = AssetGrid.new()
	grid.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	grid.thumb_size = int(_size.value)
	grid.item_selected.connect(_show_details)
	grid.item_activated.connect(func(id): stamp_requested.emit(id))
	grid.context_requested.connect(_on_context)
	mid.add_child(grid)
	_details = VBoxContainer.new()
	_details.custom_minimum_size.x = 260
	mid.add_child(_details)
	_preview = AssetPreview.new()
	_preview.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_details.add_child(_preview)
	_info = RichTextLabel.new()
	_info.bbcode_enabled = true
	_info.fit_content = false      # fixed height: selecting assets never resizes the drawer
	_info.scroll_active = true
	_info.custom_minimum_size.y = 96
	_info.add_theme_font_size_override("normal_font_size", 12)
	_info.add_theme_font_size_override("bold_font_size", 13)
	_info.selection_enabled = true
	_details.add_child(_info)
	var btns := HBoxContainer.new()
	_details.add_child(btns)
	_fav_btn = Button.new()
	_fav_btn.text = "☆ Favorite"
	_fav_btn.tooltip_text = "Add to / remove from Favorites"
	_fav_btn.pressed.connect(func():
		if _current != "":
			Settings.toggle_favorite(_current)
			_show_details(_current)
			_refresh_categories()
			grid.queue_redraw())
	btns.add_child(_fav_btn)
	var stamp := Button.new()
	stamp.text = "Stamp"
	stamp.tooltip_text = "Place repeatedly with clicks (B)"
	stamp.pressed.connect(func(): if _current != "": stamp_requested.emit(_current))
	btns.add_child(stamp)
	var rev := Button.new()
	rev.text = "Grouping…"
	rev.tooltip_text = "Review how this file was split into assets"
	rev.pressed.connect(func():
		var e := Catalog.get_asset(_current)
		review_requested.emit(String(e.get("source_id", ""))))
	btns.add_child(rev)
	_menu = PopupMenu.new()
	_menu.id_pressed.connect(_on_menu)
	add_child(_menu)
	_cat_menu = PopupMenu.new()
	_cat_menu.id_pressed.connect(_on_cat_menu)
	_menu.add_child(_cat_menu)
	Catalog.catalog_changed.connect(_schedule_refresh)
	Catalog.asset_changed.connect(func(_id): _schedule_refresh())
	Indexer.progress.connect(_on_progress)
	Indexer.finished.connect(func(_s): _progress.visible = false)
	# Open on the list used last time; the first time, on the starter set.
	_category = String(Settings.get_value("drawer_category", Catalog.STARTER))
	_show_details("")
	refresh()


func set_collapsed(c: bool) -> void:
	collapsed = c
	_body.visible = not c
	_collapse_btn.text = ("▸ Assets" if c else "▾ Assets")
	Settings.set_value("drawer_collapsed", c)
	collapse_toggled.emit(c)


func focus_search() -> void:
	if collapsed:
		set_collapsed(false)
	_search.grab_focus()
	_search.select_all()


func _schedule_refresh() -> void:
	if _refresh_pending:
		return
	_refresh_pending = true
	(func():
		_refresh_pending = false
		refresh()).call_deferred()


func refresh() -> void:
	_refresh_packs()
	_refresh_categories()
	var pack := "" if _pack.selected <= 0 else _pack.get_item_text(_pack.selected)
	var show_dup := bool(Settings.get_value("show_duplicates", false))
	var ids := Catalog.query(_search.text, _category, pack, show_dup)
	if studio:
		ids=studio.apply(ids)
	grid.set_items(ids, true)
	_count.text = "%d shown" % ids.size()
	if Catalog.assets.is_empty() and not Indexer.running:
		_status.text = "No assets indexed yet — click Import / Rescan…"
	elif _status.text.begins_with("No assets indexed yet"):
		_status.text = ""


func _refresh_packs() -> void:
	var current := _pack.get_item_text(_pack.selected) if _pack.selected > 0 else ""
	var packs := Catalog.packs()
	_pack.clear()
	_pack.add_item("All packs")
	for p in packs:
		_pack.add_item(String(p))
		if p == current:
			_pack.select(_pack.item_count - 1)


func _refresh_categories() -> void:
	var counts := Catalog.category_counts(bool(Settings.get_value("show_duplicates", false)))
	var total := 0
	for k in counts:
		total += counts[k]
	_cats.clear()
	_cat_keys = []
	var starter := Catalog.starter_ids()
	if not starter.is_empty():
		_add_cat(Catalog.STARTER, "▣ " + Catalog.starter_label(), starter.size())
	_add_cat("", "All assets", total)
	_add_cat("Favorites", "★ Favorites", (Settings.get_value("favorites", []) as Array).size())
	_add_cat("Recent", "◷ Recent", (Settings.get_value("recents", []) as Array).size())
	for c in Catalog.categories():
		_add_cat(c, c, counts.get(c, 0))
	var idx := _cat_keys.find(_category)
	if idx < 0:
		# The remembered list no longer exists (e.g. no starter set): show everything.
		_category = ""
		idx = _cat_keys.find("")
	_cats.select(idx)


func _add_cat(key: String, label: String, n: int) -> void:
	_cats.add_item("%s  (%d)" % [label, n])
	_cat_keys.append(key)
	if n == 0 and key != "" and key != _category:
		_cats.set_item_custom_fg_color(_cats.item_count - 1, UITheme.TEXT_DIM)


func _on_cat(i: int) -> void:
	_category = _cat_keys[i]
	Settings.set_value("drawer_category", _category)
	refresh()


func _on_progress(f: float, text: String) -> void:
	_progress.visible = f < 1.0
	_progress.value = f
	_status.text = text
	_status.tooltip_text = text


func _show_details(id: String) -> void:
	_current = id
	_preview.show_asset(id)
	if id == "":
		_info.text = "[color=#9aa3ad]Select an asset to see its details. Drag it into the world to place it.[/color]"
		return
	var e := Catalog.get_asset(id)
	var s := WBUtil.arr_to_vec3(e.get("size", [0, 0, 0]))
	_fav_btn.text = "★ Favorite" if Settings.is_favorite(id) else "☆ Favorite"
	_info.text = "[b]%s[/b]\n%s · %s%s\n[color=#9aa3ad]Size[/color] %s\n[color=#9aa3ad]Source[/color] %s\n[color=#9aa3ad]Parts[/color] %d · %s tris · layer %s\n[color=#9aa3ad]Why[/color] %s" % [
		e.get("name", ""), e.get("category", ""), e.get("pack", ""), "  [color=#4aa3ff](prefab)[/color]" if e.get("kind", "") == "prefab" else "",
		WBUtil.fmt_size(s), e.get("source", ""), int(e.get("parts", 1)), _k(int(e.get("tris", 0))), e.get("layer", ""), e.get("reason", "")]


static func _k(n: int) -> String:
	return "%.1fk" % (n / 1000.0) if n >= 1000 else str(n)


# --- context menu ---------------------------------------------------------------

func _on_context(asset_ids: Array, at: Vector2) -> void:
	_menu.clear()
	var n := asset_ids.size()
	_menu.add_item("Stamp (repeat placement)", 1)
	_menu.set_item_disabled(_menu.item_count - 1, n != 1)
	_menu.add_item("Toggle favorite", 2)
	_menu.add_separator()
	_cat_menu.clear()
	var i := 0
	for c in Catalog.categories():
		_cat_menu.add_item(c, 100 + i)
		i += 1
	_cat_menu.add_separator()
	_cat_menu.add_item("Reset to automatic", 99)
	_menu.add_submenu_node_item("Set category for %d asset(s)" % n, _cat_menu, 3)
	_menu.add_item("Rename…", 4)
	_menu.set_item_disabled(_menu.item_count - 1, n != 1)
	_menu.add_item("Review file grouping…", 5)
	_menu.add_item("Re-render thumbnail", 6)
	_menu.position = Vector2i(at)
	_menu.reset_size()
	_menu.popup()


func _on_menu(id: int) -> void:
	var sel: Array = grid.selected.keys()
	match id:
		1:
			if sel.size() == 1:
				stamp_requested.emit(sel[0])
		2:
			for a in sel:
				Settings.toggle_favorite(a)
			_refresh_categories()
			grid.queue_redraw()
		4:
			if sel.size() == 1:
				_rename(sel[0])
		5:
			if not sel.is_empty():
				review_requested.emit(String(Catalog.get_asset(sel[0]).get("source_id", "")))
		6:
			for a in sel:
				Thumbnails.invalidate(a)
			grid.queue_redraw()


func _on_cat_menu(id: int) -> void:
	var cats := Catalog.categories()
	for a in grid.selected.keys():
		if id == 99:
			Catalog.set_asset_override(a, "category", null)
			Catalog.set_asset_override(a, "layer", null)
		else:
			Catalog.set_asset_override(a, "category", cats[id - 100])
	refresh()


func _rename(asset_id: String) -> void:
	var dlg := AcceptDialog.new()
	dlg.title = "Rename asset"
	var le := LineEdit.new()
	le.text = String(Catalog.get_asset(asset_id).get("name", ""))
	le.custom_minimum_size.x = 320
	dlg.add_child(le)
	dlg.confirmed.connect(func():
		Catalog.set_asset_override(asset_id, "name", le.text.strip_edges() if le.text.strip_edges() != "" else null)
		_show_details(asset_id)
		dlg.queue_free())
	dlg.canceled.connect(dlg.queue_free)
	add_child(dlg)
	dlg.popup_centered()
	le.grab_focus()
