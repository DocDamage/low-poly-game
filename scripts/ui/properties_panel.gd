class_name PropertiesPanel
extends PanelContainer
## Properties of the selection (or of the world when nothing is selected).
## Every edit is undoable; per-asset corrections are saved in the library.

signal world_settings_requested
signal texture_folders_requested

var editor: WorldEditor
var _box: VBoxContainer
var _updating := false
var _fields := {}
var _dragging := false            # a strength slider is being dragged (preview only)


func setup(p_editor: WorldEditor) -> void:
	editor = p_editor
	custom_minimum_size.x = 320
	add_theme_stylebox_override("panel", UITheme.box(UITheme.PANEL, Color.TRANSPARENT, 0, 8))
	var scroll := ScrollContainer.new()
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_SHOW_NEVER   # content never widens the panel
	scroll.clip_contents = true
	add_child(scroll)
	_box = VBoxContainer.new()
	_box.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scroll.add_child(_box)
	editor.tool_changed.connect(func(_t): if editor.selection.selected.is_empty(): rebuild())
	editor.selection.selection_changed.connect(func(_s): rebuild())
	editor.world.object_transformed.connect(func(uid): if editor.selection.selected.has(uid): _refresh_values())
	editor.world.settings_changed.connect(func(): if editor.selection.selected.is_empty(): rebuild())
	editor.world.ground_changed.connect(func(): if editor.selection.selected.is_empty(): _sync_ground())
	editor.world.water_changed.connect(func(): if editor.selection.selected.is_empty(): _sync_water())
	# The world summary (object count, missing assets) follows adds, deletes and loads.
	editor.world.objects_changed.connect(func(): if editor.selection.selected.is_empty(): _schedule_rebuild())
	rebuild()


func _clear() -> void:
	for c in _box.get_children():
		c.queue_free()
	_fields = {}


func rebuild() -> void:
	_clear()
	var sel := editor.selection.selected
	if sel.is_empty():
		_world_props()
	elif sel.size() == 1:
		_object_props(editor.world.get_object(sel[0]))
	else:
		_multi_props(sel)


func _title(text: String) -> void:
	var l := Label.new()
	l.text = text
	l.add_theme_font_size_override("font_size", 16)
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_box.add_child(l)


func _note(text: String, color: Color = UITheme.TEXT_DIM) -> Label:
	var l := Label.new()
	l.text = text
	l.add_theme_color_override("font_color", color)
	l.add_theme_font_size_override("font_size", 12)
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_box.add_child(l)
	return l


func _vec_row(label: String, key: String, step: float, cb: Callable) -> void:
	_box.add_child(UITheme.header(label))
	var row := HBoxContainer.new()
	_box.add_child(row)
	var spins := []
	for axis in ["X", "Y", "Z"]:
		var sb := SpinBox.new()
		sb.step = step
		sb.min_value = -100000
		sb.max_value = 100000
		sb.allow_greater = true
		sb.allow_lesser = true
		sb.prefix = axis
		sb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		sb.custom_minimum_size.x = 40
		sb.value_changed.connect(func(_v): if not _updating: cb.call(Vector3(spins[0].value, spins[1].value, spins[2].value)))
		row.add_child(sb)
		spins.append(sb)
	_fields[key] = spins


func _set_vec(key: String, v: Vector3) -> void:
	var spins: Array = _fields.get(key, [])
	for i in spins.size():
		spins[i].set_value_no_signal(snappedf(v[i], 0.0001))


func _button(row: Control, text: String, tip: String, cb: Callable) -> Button:
	var b := Button.new()
	b.text = text
	b.tooltip_text = tip
	b.pressed.connect(cb)
	row.add_child(b)
	return b


# --- single object ---------------------------------------------------------------

func _object_props(o: PlacedObject) -> void:
	if o == null:
		return
	var e := Catalog.get_asset(o.asset_id)
	_title(o.display_name if o.display_name != "" else o.asset_id)
	if o.missing:
		_note("Asset not found in the current catalog: %s\nIts record is kept. Use Assets ▸ Missing assets… to relink the asset folder or re-index." % o.asset_id, UITheme.BAD)
	else:
		_note("%s · %s\n%s" % [e.get("category", ""), e.get("pack", ""), e.get("source", "")])
	_note("Asset id: %s\nObject id: %s" % [o.asset_id, o.uid])
	_vec_row("Position (m)", "pos", 0.01, func(v: Vector3): editor.edit_records([o.uid], {"position": WBUtil.vec3_to_arr(v)}, "Set position"))
	_vec_row("Rotation (degrees)", "rot", 1.0, func(v: Vector3): editor.edit_records([o.uid], {"rotation_deg": WBUtil.vec3_to_arr(v)}, "Set rotation"))
	_box.add_child(UITheme.header("Scale (only changes when you set it)"))
	var srow := HBoxContainer.new()
	_box.add_child(srow)
	var us := SpinBox.new()
	us.min_value = 0.01
	us.max_value = 100
	us.step = 0.01
	us.prefix = "Uniform"
	us.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	us.value_changed.connect(func(v): if not _updating: editor.edit_records([o.uid], {"scale": [v, v, v]}, "Scale"))
	srow.add_child(us)
	_fields["uscale"] = us
	_button(srow, "1:1", "Reset to the asset's real size", func(): editor.edit_records([o.uid], {"scale": [1, 1, 1]}, "Reset scale"))
	_vec_row("Scale per axis", "scale", 0.01, func(v: Vector3): editor.edit_records([o.uid], {"scale": WBUtil.vec3_to_arr(v.max(Vector3(0.01, 0.01, 0.01)))}, "Scale"))
	_box.add_child(UITheme.header("Placement layer (overlap rules)"))
	var lay := OptionButton.new()
	for l in ImportRules.LAYERS:
		lay.add_item(l)
	lay.select(maxi(0, ImportRules.LAYERS.find(o.layer)))
	lay.item_selected.connect(func(i): editor.edit_records([o.uid], {"layer": ImportRules.LAYERS[i]}, "Set layer"))
	_box.add_child(lay)
	var mrow := HBoxContainer.new()
	_box.add_child(mrow)
	_button(mrow, "Snap to grid", "Re-snap this object's footprint to the current grid", func(): _resnap([o.uid]))
	_button(mrow, "Drop to ground", "Put the bottom on the placement height", func(): _drop([o.uid]))
	var arow := HBoxContainer.new()
	_box.add_child(arow)
	_button(arow, "Focus", "Focus camera (F)", func(): editor.focus_selection())
	_button(arow, "Duplicate", "Ctrl+D", func(): editor.duplicate_selected())
	_button(arow, "Delete", "Delete", func(): editor.delete_selected())
	_finish_section([o.uid], o)
	if not o.missing:
		_asset_corrections(o, e)
	var dims := _note("")
	_fields["dims"] = dims
	_refresh_values()


func _asset_corrections(o: PlacedObject, e: Dictionary) -> void:
	_box.add_child(HSeparator.new())
	_box.add_child(UITheme.header("Asset corrections (apply to every copy of this asset)"))
	_vec_row("Anchor / height offset (m)", "anchor", 0.01, func(v: Vector3):
		Catalog.set_asset_override(o.asset_id, "anchor_offset", WBUtil.vec3_to_arr(v) if v != Vector3.ZERO else null)
		editor.world.refresh_assets({o.asset_id: true}))
	_set_vec("anchor", WBUtil.arr_to_vec3(e.get("anchor_offset", [0, 0, 0])))
	_box.add_child(UITheme.header("Footprint override W × D (m, 0 = automatic)"))
	var frow := HBoxContainer.new()
	_box.add_child(frow)
	var fo: Array = e.get("footprint_override", [0, 0])
	var fw := SpinBox.new()
	var fd := SpinBox.new()
	for sb in [fw, fd]:
		sb.min_value = 0
		sb.max_value = 10000
		sb.step = 0.05
		sb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		frow.add_child(sb)
	fw.value = float(fo[0]) if fo.size() == 2 else 0.0
	fd.value = float(fo[1]) if fo.size() == 2 else 0.0
	var apply_fp := func(_v):
		var v := [fw.value, fd.value]
		Catalog.set_asset_override(o.asset_id, "footprint_override", v if fw.value > 0 or fd.value > 0 else null)
		editor.world.refresh_assets({o.asset_id: true})
	fw.value_changed.connect(apply_fp)
	fd.value_changed.connect(apply_fp)
	_box.add_child(UITheme.header("Category"))
	var cat := OptionButton.new()
	var cats := Catalog.categories()
	for c in cats:
		cat.add_item(c)
	cat.select(maxi(0, cats.find(e.get("category", "Uncategorized"))))
	cat.item_selected.connect(func(i): Catalog.set_asset_override(o.asset_id, "category", cats[i]))
	_box.add_child(cat)
	_box.add_child(UITheme.header("On water"))
	var wb := OptionButton.new()
	wb.focus_mode = Control.FOCUS_NONE
	var auto_does := WaterMap.behaviour(e.duplicate().merged({"water": ""}, true), o.layer)
	var words := {"float": "floats", "swim": "swims", "sink": "sinks to the bed", "none": "stays at ground height"}
	var choices := [["", "Automatic (%s)" % words[auto_does]], ["float", "Floats (boats)"], ["swim", "Swims (fish)"], ["sink", "Sinks to the bed"], ["none", "Stays at ground height"]]
	for c in choices:
		wb.add_item(c[1])
		wb.set_item_metadata(wb.item_count - 1, c[0])
	var cur := String(e.get("water", ""))
	for i in wb.item_count:
		if String(wb.get_item_metadata(i)) == cur:
			wb.select(i)
	wb.tooltip_text = "What water does to every copy of this asset placed in it. Automatic: boats and ships (found by name) float, fish and other sea animals swim under the surface (crabs, lobsters and urchins stay on the bed), nature and props sink to the bed, the rest stay where they are."
	wb.item_selected.connect(func(i): editor.set_asset_water(o.asset_id, String(wb.get_item_metadata(i))))
	_box.add_child(wb)


func _refresh_values() -> void:
	_sync_finish()
	if editor.selection.selected.size() != 1:
		return
	var o := editor.world.get_object(editor.selection.selected[0])
	if o == null:
		return
	_updating = true
	_set_vec("pos", o.position)
	_set_vec("rot", o.rotation_degrees)
	_set_vec("scale", o.scale)
	if _fields.has("uscale"):
		_fields["uscale"].set_value_no_signal(o.scale.x)
	if _fields.has("dims"):
		var b := o.world_aabb()
		var r := GridMath.compute(o.footprint_center(), o.size, o.transform.basis, editor.world.spacing, editor.world.grid_origin, true, 0.0, o.footprint_override)
		_fields["dims"].text = "Size in world: %s\nFootprint: %s × %s = %d × %d cells at %s" % [WBUtil.fmt_size(b.size),
			WBUtil.fmt_m(r["footprint"].x), WBUtil.fmt_m(r["footprint"].y), r["cells"].x, r["cells"].y, WBUtil.fmt_m(editor.world.spacing)]
	_updating = false


func _resnap(uids: Array) -> void:
	var before := editor.world.get_records(uids)
	var after := []
	for uid in uids:
		var o := editor.world.get_object(uid)
		var r := PlacementTool.solve(editor.world, o.size, o.footprint_override, o.transform.basis, o.footprint_center(), o.world_aabb().position.y, o.layer, {uid: true})
		var rec := o.to_record()
		rec["position"] = WBUtil.vec3_to_arr((r["transform"] as Transform3D).origin)
		after.append(rec)
	editor.history.commit("Snap to grid", before, after)


func _drop(uids: Array) -> void:
	var before := editor.world.get_records(uids)
	var after := []
	for uid in uids:
		var o := editor.world.get_object(uid)
		var rec := o.to_record()
		var p := o.position
		p.y += editor.world.object_rest_y(o) - o.world_aabb().position.y
		rec["position"] = WBUtil.vec3_to_arr(p)
		after.append(rec)
	editor.history.commit("Drop to ground", before, after)


# --- multi / world ------------------------------------------------------------------

func _multi_props(sel: Array) -> void:
	_title("%d objects selected" % sel.size())
	_note("Drag any of them to move all together. R / Shift+R rotates each in place.")
	var lay := OptionButton.new()
	lay.add_item("Set layer for all…")
	for l in ImportRules.LAYERS:
		lay.add_item(l)
	lay.item_selected.connect(func(i): if i > 0: editor.edit_records(sel, {"layer": ImportRules.LAYERS[i - 1]}, "Set layer"))
	_box.add_child(lay)
	var row := HBoxContainer.new()
	_box.add_child(row)
	_button(row, "Snap all", "Re-snap each footprint to the grid", func(): _resnap(sel))
	_button(row, "Drop all", "Bottoms to the placement height", func(): _drop(sel))
	var row2 := HBoxContainer.new()
	_box.add_child(row2)
	_button(row2, "Focus", "F", func(): editor.focus_selection())
	_button(row2, "Duplicate", "Ctrl+D", func(): editor.duplicate_selected())
	_button(row2, "Delete", "Delete", func(): editor.delete_selected())
	_finish_section(sel, editor.world.get_object(sel[0]))


func _world_props() -> void:
	var w := editor.world
	_title(w.world_name)
	_note("Nothing selected. Click an object to select it; drag on empty ground for a box selection.")
	_note("Objects: %d\nWorld size: %s × %s\nGrid: %s%s, origin (%s, %s)\nOverlap rule: %s" % [w.objects.size(),
		WBUtil.fmt_m(w.world_size.x), WBUtil.fmt_m(w.world_size.y), WBUtil.fmt_m(w.spacing), "" if w.snap else " (snap off)",
		WBUtil.fmt_m(w.grid_origin.x), WBUtil.fmt_m(w.grid_origin.y), w.overlap_mode], UITheme.TEXT)
	var b := Button.new()
	b.text = "World settings…"
	b.tooltip_text = "World size, grid origin, overlap rules"
	b.pressed.connect(func(): world_settings_requested.emit())
	_box.add_child(b)
	var miss := w.missing_objects()
	if not miss.is_empty():
		_note("%d object(s) reference assets that are not in the catalog (shown red)." % miss.size(), UITheme.BAD)
	if editor.tool != "water":
		_ground_section()
	if editor.tool=="water" or not w.water.empty:
		_water_section()
	else:
		_button(_box,"Paint water","Water settings appear with the Water tool",func(): editor.set_tool("water"))


# --- surface texture (objects) and ground ---------------------------------------------

func _slider_row(label: String, value: float, on_preview: Callable, on_commit: Callable) -> HSlider:
	var row := HBoxContainer.new()
	_box.add_child(row)
	var l := Label.new()
	l.text = label
	l.custom_minimum_size.x = 70
	row.add_child(l)
	var s := HSlider.new()
	s.min_value = 0
	s.max_value = 100
	s.step = 5
	s.value = value
	s.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	s.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	row.add_child(s)
	var pct := Label.new()
	pct.text = "%d%%" % roundi(value)
	pct.custom_minimum_size.x = 44
	pct.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	row.add_child(pct)
	s.set_meta("pct", pct)
	s.drag_started.connect(func(): _dragging = true)
	s.drag_ended.connect(func(changed: bool):
		_dragging = false
		if changed:
			on_commit.call(s.value / 100.0))
	s.value_changed.connect(func(v: float):
		pct.text = "%d%%" % roundi(v)
		if _updating:
			return
		if _dragging:
			on_preview.call(v / 100.0)
		else:
			on_commit.call(v / 100.0))
	return s


func _tile_spin(value: float, on_commit: Callable) -> SpinBox:
	var t := SpinBox.new()
	t.min_value = 0.1
	t.max_value = 500
	t.step = 0.1
	t.allow_greater = true
	t.value = value
	t.prefix = "Tile size"
	t.suffix = "m"
	t.tooltip_text = "How many metres one copy of the texture covers"
	t.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	t.value_changed.connect(func(v: float): if not _updating: on_commit.call(v))
	_box.add_child(t)
	return t


## Surface texture for one or more selected objects (the first one's values are shown).
func _finish_section(uids: Array, o: PlacedObject) -> void:
	if o == null:
		return
	_box.add_child(HSeparator.new())
	_box.add_child(UITheme.header("Surface texture" + (" (sets all %d)" % uids.size() if uids.size() > 1 else "")))
	var f := SurfaceFinish.normalized(o.finish())
	var has := String(f["tex"]) != ""
	_fields["finish_uids"] = uids
	_fields["finish_has"] = has
	_fields["finish_missing"] = has and not TextureLibrary.shared().has_set(String(f["tex"]))
	var pick := TexturePicker.new()
	pick.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	pick.setup(String(f["tex"]), String(f["name"]))
	pick.folders_requested.connect(func(): texture_folders_requested.emit())
	pick.picked.connect(func(k: String, nm: String):
		if k == "":
			editor.edit_records(uids, {"finish": null}, "Remove surface texture")
		else:
			var nf := _cur_finish(uids)
			nf["tex"] = k
			nf["name"] = nm
			nf["tile"] = TextureLibrary.shared().suggested_tile(k, float(nf["tile"]))
			editor.edit_records(uids, {"finish": nf}, "Surface texture"))
	_box.add_child(pick)
	_fields["fpick"] = pick
	if not has:
		_note("Lay a texture from your texture folders (such as a Fab texture set) over this object. Grain keeps the model's colours and adds the texture's detail; Paint shows the texture's own colours.")
		return
	if _fields["finish_missing"]:
		_note("“%s” is not in your texture folders. The setting is kept and shows again once the set is found." % f["name"], UITheme.BAD)
	var mode := OptionButton.new()
	for l in SurfaceFinish.MODE_LABELS:
		mode.add_item(l)
	mode.select(maxi(0, SurfaceFinish.MODES.find(f["mode"])))
	mode.item_selected.connect(func(i: int): _set_finish(uids, "mode", SurfaceFinish.MODES[i]))
	_box.add_child(mode)
	_fields["fmode"] = mode
	var preview := func(v: float) -> void:
		for uid in uids:
			var ob := editor.world.get_object(uid)
			if ob:
				ob.preview_finish_strength(v)
	_fields["fstrength"] = _slider_row("Strength", float(f["strength"]) * 100.0, preview,
		func(v: float): _set_finish(uids, "strength", v))
	_fields["ftile"] = _tile_spin(float(f["tile"]), func(v: float): _set_finish(uids, "tile", v))


func _cur_finish(uids: Array) -> Dictionary:
	var o := editor.world.get_object(uids[0])
	return SurfaceFinish.normalized(o.finish() if o else {})


func _set_finish(uids: Array, key: String, value: Variant) -> void:
	var nf := _cur_finish(uids)
	if String(nf["tex"]) == "":
		return
	nf[key] = value
	editor.edit_records(uids, {"finish": nf}, "Surface texture")


## Keeps the surface texture controls in step with the record (after undo, redo,
## or an edit of several objects); rebuilds when a texture was added or removed.
func _sync_finish() -> void:
	if not _fields.has("finish_uids"):
		return
	var o := editor.world.get_object(_fields["finish_uids"][0])
	if o == null:
		return
	var f := SurfaceFinish.normalized(o.finish())
	var has := String(f["tex"]) != ""
	if has != bool(_fields["finish_has"]) or (has and not TextureLibrary.shared().has_set(String(f["tex"]))) != bool(_fields["finish_missing"]):
		_schedule_full_rebuild()
		return
	_updating = true
	(_fields["fpick"] as TexturePicker).setup(String(f["tex"]), String(f["name"]))
	if _fields.has("fmode"):
		(_fields["fmode"] as OptionButton).select(maxi(0, SurfaceFinish.MODES.find(f["mode"])))
		if not _dragging:
			(_fields["fstrength"] as HSlider).value = float(f["strength"]) * 100.0
		(_fields["ftile"] as SpinBox).set_value_no_signal(float(f["tile"]))
	_updating = false


## Ground colour and texture, shown when nothing is selected.
func _ground_section() -> void:
	var w := editor.world
	_box.add_child(HSeparator.new())
	_box.add_child(UITheme.header("Ground"))
	var g := w.ground
	var row := HBoxContainer.new()
	_box.add_child(row)
	var col := ColorPickerButton.new()
	var c: Array = g.get("color", [])
	col.color = Color(float(c[0]), float(c[1]), float(c[2])) if c.size() == 3 else SurfaceFinish.GROUND_COLOR
	col.edit_alpha = false
	col.custom_minimum_size = Vector2(48, 0)
	col.tooltip_text = "Ground colour (with a texture: the colour it fades to as Strength goes down)"
	col.color_changed.connect(func(v: Color): _set_ground("color", [snappedf(v.r, 0.001), snappedf(v.g, 0.001), snappedf(v.b, 0.001)]))
	_fields["gcolor"] = col
	row.add_child(col)
	var pick := TexturePicker.new()
	pick.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	pick.setup(String(g.get("tex", "")), String(g.get("name", "")))
	pick.folders_requested.connect(func(): texture_folders_requested.emit())
	pick.picked.connect(func(k: String, nm: String):
		var ng := editor.world.ground.duplicate(true)
		if k == "":
			ng.erase("tex")
			ng.erase("name")
		else:
			ng["tex"] = k
			ng["name"] = nm
			ng["tile"] = TextureLibrary.shared().suggested_tile(k, float(ng.get("tile", SurfaceFinish.GROUND_TILE)))
		editor.set_ground(ng, "Ground texture"))
	_fields["gpick"] = pick
	row.add_child(pick)
	var gtex := String(g.get("tex", ""))
	_fields["ground_has"] = gtex != ""
	_fields["ground_missing"] = gtex != "" and not TextureLibrary.shared().has_set(gtex)
	if gtex == "":
		return
	if _fields["ground_missing"]:
		_note("“%s” is not in your texture folders. The setting is kept and shows again once the set is found." % g.get("name", g["tex"]), UITheme.BAD)
	_fields["gstrength"] = _slider_row("Strength", clampf(float(g.get("strength", 1.0)), 0.0, 1.0) * 100.0,
		func(v: float): _set_ground("strength", v, true),
		func(v: float): _set_ground("strength", v))
	_fields["gtile"] = _tile_spin(float(g.get("tile", SurfaceFinish.GROUND_TILE)), func(v: float): _set_ground("tile", v))


var _ground_before: Variant = null     # the ground when a slider drag began


## With `preview` (a slider being dragged) the ground only shows the value; the
## release makes one undo step from where the drag began.
func _set_ground(key: String, value: Variant, preview := false) -> void:
	var ng := editor.world.ground.duplicate(true)
	ng[key] = value
	if preview:
		if _ground_before == null:
			_ground_before = editor.world.ground.duplicate(true)
		editor.preview_ground(ng)
		return
	var before: Variant = _ground_before
	_ground_before = null
	editor.set_ground(ng, {"color": "Ground colour", "strength": "Ground strength", "tile": "Ground tile size"}.get(key, "Ground"),
		before, key == "color")


## The ground changed (an edit here, an undo, a file opened): show its values,
## or rebuild when the texture appeared, went away or went missing.
func _sync_ground() -> void:
	if not _fields.has("gpick"):
		_schedule_full_rebuild()
		return
	var g := editor.world.ground
	var tex := String(g.get("tex", ""))
	if (tex != "") != bool(_fields.get("ground_has", false)) or (tex != "" and not TextureLibrary.shared().has_set(tex)) != bool(_fields.get("ground_missing", false)):
		_schedule_full_rebuild()
		return
	_updating = true
	(_fields["gpick"] as TexturePicker).setup(tex, String(g.get("name", "")))
	var c: Array = g.get("color", [])
	(_fields["gcolor"] as ColorPickerButton).color = Color(float(c[0]), float(c[1]), float(c[2])) if c.size() == 3 else SurfaceFinish.GROUND_COLOR
	if _fields.has("gstrength") and not _dragging:
		(_fields["gstrength"] as HSlider).value = clampf(float(g.get("strength", 1.0)), 0.0, 1.0) * 100.0
	if _fields.has("gtile"):
		(_fields["gtile"] as SpinBox).set_value_no_signal(float(g.get("tile", SurfaceFinish.GROUND_TILE)))
	_updating = false


# --- water ----------------------------------------------------------------------------------

## Looks for the Water panel's Style list: [name, settings].
const WATER_STYLES := [
	["Clear lake", {"shallow": [0.12, 0.62, 0.56], "deep": [0.015, 0.10, 0.17], "clarity": 0.55}],
	["Tropical sea", {"shallow": [0.2, 0.85, 0.78], "deep": [0.0, 0.22, 0.42], "clarity": 0.9}],
	["Deep ocean", {"shallow": [0.1, 0.42, 0.55], "deep": [0.0, 0.05, 0.14], "clarity": 0.45}],
	["Mountain lake", {"shallow": [0.3, 0.7, 0.68], "deep": [0.02, 0.18, 0.24], "clarity": 0.8}],
	["Muddy river", {"shallow": [0.45, 0.42, 0.25], "deep": [0.18, 0.15, 0.08], "clarity": 0.12}],
	["Pond", {"shallow": [0.25, 0.4, 0.18], "deep": [0.05, 0.1, 0.05], "clarity": 0.2}],
]


## Water look and weather, shown when nothing is selected.
func _water_section() -> void:
	var m := editor.world.water
	_box.add_child(HSeparator.new())
	_box.add_child(UITheme.header("Water"))
	var trow := HBoxContainer.new()
	_box.add_child(trow)
	var tb := Button.new()
	tb.text = "Paint water (K)"
	tb.tooltip_text = "The Water tool: drag to paint lakes, rivers and the sea, Ctrl+drag to dry them up"
	tb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	tb.pressed.connect(func(): editor.set_tool("water"))
	trow.add_child(tb)
	if m.empty:
		_note("No water yet. Paint some with the Water tool; these settings apply to all of it.")
	var srow := HBoxContainer.new()
	_box.add_child(srow)
	var sl := Label.new()
	sl.text = "Style"
	sl.custom_minimum_size.x = 70
	srow.add_child(sl)
	var style := OptionButton.new()
	style.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	style.focus_mode = Control.FOCUS_NONE
	style.tooltip_text = "Colours and clarity to start from"
	style.add_item("Choose a look…")
	for st in WATER_STYLES:
		style.add_item(String(st[0]))
	style.item_selected.connect(func(i: int):
		if i <= 0:
			return
		var ns := editor.world.water.settings.duplicate(true)
		ns.merge(WATER_STYLES[i - 1][1].duplicate(true), true)
		editor.set_water_settings(ns, "Water style")
		style.select(0))
	srow.add_child(style)
	var crow := HBoxContainer.new()
	_box.add_child(crow)
	for key in ["shallow", "deep"]:
		var l := Label.new()
		l.text = "Shallow" if key == "shallow" else "Deep"
		crow.add_child(l)
		var cb := ColorPickerButton.new()
		cb.edit_alpha = false
		cb.custom_minimum_size = Vector2(44, 0)
		cb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		var c: Array = m.setting(key)
		cb.color = Color(float(c[0]), float(c[1]), float(c[2]))
		cb.tooltip_text = "Colour of shallow water (over sand near the shore)" if key == "shallow" else "Colour the water fades to where it is deep"
		cb.color_changed.connect(func(v: Color): _set_water(key, [snappedf(v.r, 0.001), snappedf(v.g, 0.001), snappedf(v.b, 0.001)]))
		_fields["w_" + key] = cb
		crow.add_child(cb)
	_fields["w_clarity"] = _slider_row("Clarity", float(m.setting("clarity")) * 100.0,
		func(v: float): _set_water("clarity", v, true), func(v: float): _set_water("clarity", v))
	_fields["w_wind"] = _slider_row("Wind", float(m.setting("wind")) * 100.0,
		func(v: float): _set_water("wind", v, true), func(v: float): _set_water("wind", v))
	(_fields["w_wind"] as HSlider).tooltip_text = "Calm water to rolling waves with whitecaps. Small ponds and the shallows stay calmer."
	_fields["w_rain"] = _slider_row("Rain", float(m.setting("rain")) * 100.0,
		func(v: float): _set_water("rain", v, true), func(v: float): _set_water("rain", v))
	(_fields["w_rain"] as HSlider).tooltip_text = "Rain falling on the world: every drop that hits the water leaves a ring. The sky darkens with it."
	var drow := HBoxContainer.new()
	_box.add_child(drow)
	var dir := SpinBox.new()
	dir.min_value = 0
	dir.max_value = 360
	dir.step = 5
	dir.prefix = "Wind from"
	dir.suffix = "°"
	dir.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	dir.value = fposmod(float(m.setting("wind_dir")), 360.0)
	dir.tooltip_text = "Which way the waves run (0° = along +X)"
	dir.get_line_edit().focus_mode = Control.FOCUS_CLICK
	dir.value_changed.connect(func(v: float): _set_water("wind_dir", fposmod(v, 360.0)))
	_fields["w_dir"] = dir
	drow.add_child(dir)
	var erow := HBoxContainer.new()
	_box.add_child(erow)
	var dep := SpinBox.new()
	dep.min_value = 0.5
	dep.max_value = 40
	dep.step = 0.5
	dep.prefix = "Depth"
	dep.suffix = "m"
	dep.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	dep.value = float(m.setting("depth"))
	dep.tooltip_text = "How deep the bed goes in the middle of a big lake. Ponds and narrow rivers are shallower; the shore slopes in."
	dep.get_line_edit().focus_mode = Control.FOCUS_CLICK
	dep.value_changed.connect(func(v: float): _set_water("depth", v))
	_fields["w_depth"] = dep
	erow.add_child(dep)
	var lev := SpinBox.new()
	lev.min_value = 0.0
	lev.max_value = 3.0
	lev.step = 0.05
	lev.prefix = "Bank"
	lev.suffix = "m"
	lev.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	lev.value = -m.level()
	lev.tooltip_text = "How far the water line sits below the ground: the height of the bank"
	lev.get_line_edit().focus_mode = Control.FOCUS_CLICK
	lev.value_changed.connect(func(v: float): _set_water("level", -v))
	_fields["w_level"] = lev
	erow.add_child(lev)


var _water_before: Variant = null      # the settings when a slider drag began


func _set_water(key: String, value: Variant, preview := false) -> void:
	if _updating:
		return
	var ns := editor.world.water.settings.duplicate(true)
	ns[key] = value
	if preview:
		if _water_before == null:
			_water_before = editor.world.water.settings.duplicate(true)
		editor.preview_water_settings(ns)
		return
	var before: Variant = _water_before
	_water_before = null
	var names := {"shallow": "Shallow water colour", "deep": "Deep water colour", "clarity": "Water clarity", "wind": "Wind",
		"rain": "Rain", "wind_dir": "Wind direction", "depth": "Water depth", "level": "Water line"}
	editor.set_water_settings(ns, names.get(key, "Water"), before, key in ["shallow", "deep", "wind_dir", "depth", "level"])


## Water settings changed (here, by undo, or a file opened): show them.
func _sync_water() -> void:
	if not _fields.has("w_depth"):
		return
	var m := editor.world.water
	_updating = true
	for key in ["shallow", "deep"]:
		var c: Array = m.setting(key)
		(_fields["w_" + key] as ColorPickerButton).color = Color(float(c[0]), float(c[1]), float(c[2]))
	if not _dragging:
		for key in ["clarity", "wind", "rain"]:
			(_fields["w_" + key] as HSlider).value = float(m.setting(key)) * 100.0
	(_fields["w_dir"] as SpinBox).set_value_no_signal(fposmod(float(m.setting("wind_dir")), 360.0))
	(_fields["w_depth"] as SpinBox).set_value_no_signal(float(m.setting("depth")))
	(_fields["w_level"] as SpinBox).set_value_no_signal(-m.level())
	_updating = false


var _full_rebuild_queued := false


func _schedule_full_rebuild() -> void:
	if _full_rebuild_queued:
		return
	_full_rebuild_queued = true
	(func():
		_full_rebuild_queued = false
		rebuild()).call_deferred()


var _rebuild_queued := false


func _schedule_rebuild() -> void:
	# Coalesce bursts (loading a world adds many objects) into one rebuild per frame.
	if _rebuild_queued:
		return
	_rebuild_queued = true
	(func():
		_rebuild_queued = false
		if editor.selection.selected.is_empty():
			rebuild()).call_deferred()
