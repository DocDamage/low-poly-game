class_name StatusBar
extends PanelContainer
## Bottom status line: tool, snapping, cursor cell, placement validity, counts,
## unsaved indicator and the latest message.

var editor: WorldEditor
var _tool: Label
var _snap: Label
var _cursor: Label
var _place: Label
var _msg: Label
var _count: Label
var _dirty: Label
var _msg_timer := 0.0


func setup(p_editor: WorldEditor) -> void:
	editor = p_editor
	add_theme_stylebox_override("panel", UITheme.box(Color("17191d"), Color.TRANSPARENT, 0, 4))
	var h := HBoxContainer.new()
	add_child(h)
	_tool = _label(h, 130)
	_snap = _label(h, 170)
	_cursor = _label(h, 210)
	_place = _label(h, 330)
	_msg = _label(h, 100)
	_msg.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_msg.clip_text = true
	_count = _label(h, 90)
	_dirty = _label(h, 110)
	editor.tool_changed.connect(func(_t): _sync())
	editor.world.settings_changed.connect(_sync)
	editor.world.objects_changed.connect(_sync)
	editor.state_changed.connect(_sync)
	editor.message.connect(show_message)
	editor.placement.info_changed.connect(_on_place_info)
	editor.selection.move_info.connect(_on_move_info)
	editor.roads.info_changed.connect(_on_road_info)
	editor.scatter.info_changed.connect(_on_road_info)
	editor.lines.info_changed.connect(_on_road_info)
	editor.water_tool.info_changed.connect(_on_road_info)
	editor.sculpt_tool.info_changed.connect(_on_road_info)
	_sync()


func _label(parent: Control, w: float) -> Label:
	var l := Label.new()
	l.custom_minimum_size.x = minf(w,205)
	l.clip_text = true
	if w>=170:l.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	l.add_theme_font_size_override("font_size", 13)
	parent.add_child(l)
	return l


func _sync() -> void:
	var w := editor.world
	_tool.text = "Tool: " + {"stamp": "Stamp", "road": "Road", "scatter": "Scatter", "line": "Line", "water": "Water", "sculpt": "Sculpt", "district": "District", "landscape":"Land","avenue":"Avenue"}.get(editor.tool, "Select")
	_snap.text = ("Snap %s" % WBUtil.fmt_m(w.spacing)) if w.snap else "Snap OFF"
	_snap.text += " · " + editor.placement.mode
	_snap.add_theme_color_override("font_color", UITheme.TEXT if w.snap else UITheme.ACCENT)
	_count.text = "%d objects" % w.objects.size()
	var dirty := editor.is_dirty()
	_dirty.text = "● Unsaved" if dirty else "Saved"
	_dirty.add_theme_color_override("font_color", UITheme.ACCENT if dirty else UITheme.TEXT_DIM)


func set_cursor(info: Dictionary) -> void:
	if info.has("text"):
		_place.text = info["text"]
		_place.add_theme_color_override("font_color", UITheme.TEXT_DIM)
		return
	if info.is_empty():
		_cursor.text = ""
		return
	var p: Vector3 = info["point"]
	var c: Vector2i = info["cell"]
	_cursor.text = "x %s  z %s  · cell %d, %d" % [WBUtil.fmt_m(p.x), WBUtil.fmt_m(p.z), c.x, c.y]


func _on_place_info(info: Dictionary) -> void:
	if info.is_empty() or not info.has("asset"):
		_place.text = ""
		return
	var name := String(info["asset"].get("name", ""))
	if not info.has("cells"):
		_place.text = "%s: %s" % [name, info.get("reason", "")]
		_place.add_theme_color_override("font_color", UITheme.TEXT_DIM)
		return
	var cells: Vector2i = info["cells"]
	if info["ok"]:
		_place.text = "%s · %d×%d cells · %d°%s · release/click to place" % [name, cells.x, cells.y, int(info["rot"]),
			" · faces the street" if info.get("street", false) else ""]
		_place.add_theme_color_override("font_color", UITheme.OK)
	else:
		_place.text = "%s · cannot place: %s" % [name, info["reason"]]
		_place.add_theme_color_override("font_color", UITheme.BAD)


func _on_road_info(text: String, ok: bool) -> void:
	_place.text = text
	_place.add_theme_color_override("font_color", UITheme.OK if ok else UITheme.BAD)


func _on_move_info(info: Dictionary) -> void:
	if info.is_empty():
		_place.text = ""
		return
	var p: Vector3 = info["position"]
	_place.text = ("Moving · x %s z %s" % [WBUtil.fmt_m(p.x), WBUtil.fmt_m(p.z)]) if info["ok"] else "Invalid position: %s" % info["reason"]
	_place.add_theme_color_override("font_color", UITheme.OK if info["ok"] else UITheme.BAD)


func show_message(text: String, level: String = "info") -> void:
	_msg.text = text
	_msg.tooltip_text = text
	_msg.add_theme_color_override("font_color", UITheme.BAD if level == "error" else (UITheme.ACCENT if level == "warn" else UITheme.TEXT))
	_msg_timer = 8.0


func _process(delta: float) -> void:
	if _msg_timer > 0:
		_msg_timer -= delta
		if _msg_timer <= 0:
			_msg.text = ""
