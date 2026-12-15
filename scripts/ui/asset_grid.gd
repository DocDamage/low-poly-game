class_name AssetGrid
extends Control
## Virtualized thumbnail grid: only visible cells are drawn and only visible
## thumbnails are requested, so thousands of assets stay smooth.
## Click: select (Ctrl/Shift: multi). Double-click: stamp tool. Drag: place.
## Right-click: context menu.

signal item_selected(asset_id: String)
signal item_activated(asset_id: String)
signal context_requested(asset_ids: Array, screen_pos: Vector2)

var ids: Array = []
var selected := {}
var focus_id := ""
var thumb_size := 96
var _scroll: VScrollBar
var _hover := -1
var _anchor := -1
var _font: Font
const PAD := 6
const LABEL_H := 30


func _ready() -> void:
	clip_contents = true
	focus_mode = Control.FOCUS_CLICK
	mouse_filter = Control.MOUSE_FILTER_STOP
	_scroll = VScrollBar.new()
	_scroll.set_anchors_preset(Control.PRESET_RIGHT_WIDE)
	_scroll.offset_left = -14
	_scroll.value_changed.connect(func(_v): queue_redraw())
	add_child(_scroll)
	_font = get_theme_default_font()
	Thumbnails.thumbnail_ready.connect(func(_id): queue_redraw())
	resized.connect(_layout)


func set_items(new_ids: Array, keep_scroll: bool = false) -> void:
	ids = new_ids
	var keep := {}
	for id in ids:
		if selected.has(id):
			keep[id] = true
	selected = keep
	if not keep_scroll:
		_scroll.value = 0
	_hover = -1
	_layout()


func set_thumb_size(s: int) -> void:
	thumb_size = s
	_layout()


func _cell() -> Vector2:
	return Vector2(thumb_size + PAD, thumb_size + LABEL_H + PAD)


func _cols() -> int:
	return maxi(1, int((size.x - 16 - PAD) / _cell().x))


func _layout() -> void:
	var rows := ceili(float(ids.size()) / _cols())
	_scroll.max_value = rows * _cell().y + PAD
	_scroll.page = size.y
	_scroll.visible = _scroll.max_value > size.y
	queue_redraw()


func index_at(p: Vector2) -> int:
	var c := _cell()
	var col := int((p.x - PAD) / c.x)
	var row := int((p.y + _scroll.value - PAD) / c.y)
	if col < 0 or col >= _cols() or p.x > PAD + _cols() * c.x:
		return -1
	var i := row * _cols() + col
	var local := Vector2(p.x - PAD - col * c.x, p.y + _scroll.value - PAD - row * c.y)
	if local.x > thumb_size or local.y > thumb_size + LABEL_H:
		return -1
	return i if i >= 0 and i < ids.size() else -1


func ensure_visible(i: int) -> void:
	var row := i / _cols()
	var y := row * _cell().y
	if y < _scroll.value:
		_scroll.value = y
	elif y + _cell().y > _scroll.value + size.y:
		_scroll.value = y + _cell().y - size.y


func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), Color("16191d"))
	if ids.is_empty():
		return
	var c := _cell()
	var cols := _cols()
	var first_row := int(_scroll.value / c.y)
	var last_row := int((_scroll.value + size.y) / c.y) + 1
	var visible_ids := {}
	var fs := 12 if thumb_size >= 80 else 11
	for row in range(first_row, last_row + 1):
		for col in cols:
			var i := row * cols + col
			if i >= ids.size():
				break
			var id: String = ids[i]
			visible_ids[id] = true
			var pos := Vector2(PAD + col * c.x, PAD + row * c.y - _scroll.value)
			var r := Rect2(pos, Vector2(thumb_size, thumb_size))
			var sel := selected.has(id)
			var bg := Color("2b3038") if not sel else Color("4a3a1c")
			if i == _hover and not sel:
				bg = Color("343a44")
			draw_rect(Rect2(pos - Vector2(2, 2), Vector2(thumb_size + 4, thumb_size + LABEL_H + 2)), bg)
			if sel:
				draw_rect(Rect2(pos - Vector2(2, 2), Vector2(thumb_size + 4, thumb_size + LABEL_H + 2)), UITheme.ACCENT, false, 2.0)
			var tex := Thumbnails.get_thumbnail(id, true)
			if tex:
				draw_texture_rect(tex, r, false)
			else:
				draw_rect(r.grow(-thumb_size * 0.3), Color(1, 1, 1, 0.05))
				draw_string(_font, pos + Vector2(4, thumb_size * 0.5), "loading…", HORIZONTAL_ALIGNMENT_CENTER, thumb_size - 8, 11, UITheme.TEXT_DIM)
			var e := Catalog.get_asset(id)
			if Settings.is_favorite(id):
				draw_string(_font, pos + Vector2(thumb_size - 16, 15), "★", HORIZONTAL_ALIGNMENT_LEFT, -1, 14, UITheme.ACCENT)
			if e.get("kind", "") == "prefab":
				draw_rect(Rect2(pos + Vector2(3, 3), Vector2(44, 15)), Color(0.1, 0.35, 0.6, 0.85))
				draw_string(_font, pos + Vector2(6, 14), "PREFAB", HORIZONTAL_ALIGNMENT_LEFT, -1, 10, Color.WHITE)
			var name := String(e.get("name", id))
			draw_multiline_string(_font, pos + Vector2(2, thumb_size + fs + 2), name, HORIZONTAL_ALIGNMENT_CENTER,
				thumb_size - 4, fs, 2, UITheme.TEXT if not sel else Color.WHITE)
	Thumbnails.trim_queue(visible_ids)


func _get_tooltip(at: Vector2) -> String:
	var i := index_at(at)
	if i < 0:
		return ""
	var e := Catalog.get_asset(ids[i])
	var size := WBUtil.arr_to_vec3(e.get("size", [0, 0, 0]))
	return "%s\n%s · %s\n%s\nSize %s\n%s" % [e.get("name", ""), e.get("category", ""), e.get("pack", ""),
		e.get("source", ""), WBUtil.fmt_size(size), "Drag into the world · double-click to stamp"]


func _gui_input(event: InputEvent) -> void:
	if event is InputEventMouseMotion:
		var h := index_at(event.position)
		if h != _hover:
			_hover = h
			queue_redraw()
	elif event is InputEventMouseButton and event.pressed:
		match event.button_index:
			MOUSE_BUTTON_WHEEL_UP:
				_scroll.value -= _cell().y * 0.6
				accept_event()
			MOUSE_BUTTON_WHEEL_DOWN:
				_scroll.value += _cell().y * 0.6
				accept_event()
			MOUSE_BUTTON_LEFT:
				var i := index_at(event.position)
				if i < 0:
					return
				_click(i, event.ctrl_pressed, event.shift_pressed)
				if event.double_click:
					item_activated.emit(ids[i])
			MOUSE_BUTTON_RIGHT:
				var i2 := index_at(event.position)
				if i2 < 0:
					return
				if not selected.has(ids[i2]):
					_click(i2, false, false)
				context_requested.emit(selected.keys(), get_screen_position() + event.position)
	elif event is InputEventKey and event.pressed and not ids.is_empty():
		var cur := maxi(0, ids.find(focus_id))
		var nxt := cur
		match event.keycode:
			KEY_RIGHT: nxt = cur + 1
			KEY_LEFT: nxt = cur - 1
			KEY_DOWN: nxt = cur + _cols()
			KEY_UP: nxt = cur - _cols()
			KEY_ENTER, KEY_KP_ENTER:
				item_activated.emit(ids[cur])
				accept_event()
				return
			_: return
		nxt = clampi(nxt, 0, ids.size() - 1)
		_click(nxt, false, event.shift_pressed)
		ensure_visible(nxt)
		accept_event()


func _click(i: int, ctrl: bool, shift: bool) -> void:
	var id: String = ids[i]
	if shift and _anchor >= 0:
		if not ctrl:
			selected = {}
		for k in range(mini(_anchor, i), maxi(_anchor, i) + 1):
			selected[ids[k]] = true
	elif ctrl:
		if selected.has(id):
			selected.erase(id)
		else:
			selected[id] = true
		_anchor = i
	else:
		selected = {id: true}
		_anchor = i
	focus_id = id
	queue_redraw()
	item_selected.emit(id)


func _get_drag_data(at: Vector2) -> Variant:
	var i := index_at(at)
	if i < 0:
		return null
	var id: String = ids[i]
	var e := Catalog.get_asset(id)
	var preview := VBoxContainer.new()
	var tr := TextureRect.new()
	tr.texture = Thumbnails.get_thumbnail(id, true)
	tr.custom_minimum_size = Vector2(64, 64)
	tr.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	tr.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	preview.add_child(tr)
	var l := Label.new()
	l.text = String(e.get("name", ""))
	preview.add_child(l)
	preview.modulate.a = 0.85
	set_drag_preview(preview)
	return {"type": "wb_asset", "id": id, "preview": preview}
