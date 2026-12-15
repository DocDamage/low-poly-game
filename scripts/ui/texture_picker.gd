class_name TexturePicker
extends Button
## A button showing a texture set; clicking it opens a searchable grid of the
## sets found in the texture folders. Emits picked(key, name); key "" = none.

signal picked(key: String, name: String)
signal folders_requested

const POPUP_SIZE := Vector2i(540, 440)

var key := ""
var _popup: PopupPanel
var _list: ItemList
var _filter: LineEdit
var _empty: Label


func setup(p_key: String, p_name: String = "") -> void:
	key = p_key
	var lib := TextureLibrary.shared()
	if key == "":
		text = "None"
	else:
		text = p_name if p_name != "" else lib.display_name(key)
		if not lib.has_set(key):
			text += "  (not found)"
	tooltip_text = "Choose a texture set from your texture folders"
	alignment = HORIZONTAL_ALIGNMENT_LEFT
	clip_text = true
	text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	add_theme_constant_override("icon_max_width", 22)
	icon = lib.thumbnail(key) if key != "" else null
	if not lib.thumb_ready.is_connected(_on_thumb):
		lib.thumb_ready.connect(_on_thumb)


func _pressed() -> void:
	if _popup == null:
		_build()
	_fill()
	var r := get_global_rect()
	var vis := get_tree().root.get_visible_rect().size
	var pos := Vector2i(clampi(int(r.end.x) - POPUP_SIZE.x, 8, maxi(8, int(vis.x) - POPUP_SIZE.x - 8)),
		clampi(int(r.end.y) + 4, 8, maxi(8, int(vis.y) - POPUP_SIZE.y - 8)))
	_popup.popup(Rect2i(pos, POPUP_SIZE))
	_filter.grab_focus()


func _build() -> void:
	_popup = PopupPanel.new()
	add_child(_popup)
	var v := VBoxContainer.new()
	_popup.add_child(v)
	_filter = LineEdit.new()
	_filter.placeholder_text = "Filter textures…"
	_filter.clear_button_enabled = true
	_filter.text_changed.connect(func(_t): _fill())
	v.add_child(_filter)
	_list = ItemList.new()
	_list.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_list.icon_mode = ItemList.ICON_MODE_TOP
	_list.fixed_icon_size = Vector2i(72, 72)
	_list.max_columns = 0
	_list.same_column_width = true
	_list.fixed_column_width = 112
	_list.max_text_lines = 2
	_list.item_activated.connect(_choose)
	_list.item_clicked.connect(func(i, _p, b): if b == MOUSE_BUTTON_LEFT: _choose(i))
	v.add_child(_list)
	_empty = Label.new()
	_empty.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_empty.add_theme_color_override("font_color", UITheme.TEXT_DIM)
	_empty.add_theme_font_size_override("font_size", 12)
	v.add_child(_empty)
	var h := HBoxContainer.new()
	v.add_child(h)
	var folders := Button.new()
	folders.text = "Texture folders…"
	folders.tooltip_text = "Choose where texture sets are looked for"
	folders.pressed.connect(func():
		_popup.hide()
		folders_requested.emit())
	h.add_child(folders)
	var rescan := Button.new()
	rescan.text = "Rescan"
	rescan.tooltip_text = "Look for new or changed texture sets"
	rescan.pressed.connect(func():
		TextureLibrary.shared().scan()
		_fill())
	h.add_child(rescan)


## Breaks a name into lines between words, so the list never splits a word
## ("Construction Pl / aster"); a word too long for a line stays whole.
func _wrapped(label: String) -> String:
	var font := _list.get_theme_font("font")
	var fs := _list.get_theme_font_size("font_size")
	var width := float(_list.fixed_column_width) - 6.0
	var lines: Array[String] = []
	var cur := ""
	for w in label.split(" ", false):
		var t := w if cur == "" else cur + " " + w
		if cur != "" and font.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x > width:
			lines.append(cur)
			cur = w
		else:
			cur = t
	if cur != "":
		lines.append(cur)
	return "\n".join(lines)


func _fill() -> void:
	var lib := TextureLibrary.shared()
	_list.clear()
	_list.add_item("None")
	_list.set_item_metadata(0, "")
	var words := _filter.text.to_lower().split(" ", false)
	var sets := lib.sorted_sets()
	for s in sets:
		var label := String(s["name"])
		var hay := (label + " " + String(s["key"])).to_lower()
		if not Array(words).all(func(w): return hay.contains(w)):
			continue
		var i := _list.add_item(_wrapped(label), lib.thumbnail(String(s["key"])))
		_list.set_item_metadata(i, String(s["key"]))
		_list.set_item_tooltip(i, "%s\n%s%s" % [label, String(s["container"]),
			"\n%d px" % int(s["res"]) if int(s["res"]) > 0 else ""])
		if String(s["key"]) == key:
			_list.select(i)
	if key == "":
		_list.select(0)
	var dirs := TextureLibrary.folders()
	if sets.is_empty():
		_empty.text = ("No texture sets found yet. On Fab, download a material as a Texture Set (1K or 2K is plenty) "
			+ "and put the .zip in a texture folder; there is no need to unzip it. Folders searched:\n%s"
			% ("\n".join(dirs) if not dirs.is_empty() else "(none: click Texture folders…)"))
	else:
		_empty.text = "%d texture sets in %d folder%s." % [sets.size(), dirs.size(), "" if dirs.size() == 1 else "s"]


func _choose(i: int) -> void:
	var k := String(_list.get_item_metadata(i))
	_popup.hide()
	var label := TextureLibrary.shared().display_name(k) if k != "" else ""
	setup(k, label)
	picked.emit(k, label)


func _on_thumb(k: String) -> void:
	if k == key:
		icon = TextureLibrary.shared().thumbnail(k)
	if _popup and _popup.visible:
		for i in _list.item_count:
			if String(_list.get_item_metadata(i)) == k:
				_list.set_item_icon(i, TextureLibrary.shared().thumbnail(k))
