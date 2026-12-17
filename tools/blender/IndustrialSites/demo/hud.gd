extends CanvasLayer
## On-screen text: place, task, prompt, gauges, speech, warnings and console panels.

var world: Node3D
var place := Label.new()
var task := Label.new()
var prompt := Label.new()
var speech := Label.new()
var gauge := Label.new()
var alarm := Label.new()
var cash := Label.new()
var box: PanelContainer
var rows := []                                              # [label, Callable] refreshed while a panel is open
var speech_left := 0.0
var alarm_left := 0.0
var toast_left := 0.0


func _ready() -> void:
	_put(place, Control.PRESET_TOP_LEFT, Vector2(26, 18), 25)
	_put(task, Control.PRESET_TOP_LEFT, Vector2(26, 56), 18)
	_put(cash, Control.PRESET_TOP_RIGHT, Vector2(-26, 18), 18, HORIZONTAL_ALIGNMENT_RIGHT)
	_put(prompt, Control.PRESET_CENTER_BOTTOM, Vector2(0, -54), 21, HORIZONTAL_ALIGNMENT_CENTER)
	_put(speech, Control.PRESET_CENTER_BOTTOM, Vector2(0, -100), 21, HORIZONTAL_ALIGNMENT_CENTER)
	_put(gauge, Control.PRESET_BOTTOM_LEFT, Vector2(26, -24), 18)
	_put(alarm, Control.PRESET_CENTER_TOP, Vector2(0, 92), 24, HORIZONTAL_ALIGNMENT_CENTER)
	alarm.add_theme_color_override("font_color", Color("ffcf5a"))
	place.text = {"quarry": "Ironridge Quarry", "dam": "Titan Dam"}[world.site]


func _put(l: Label, preset: int, at: Vector2, size: int, align := HORIZONTAL_ALIGNMENT_LEFT) -> void:
	l.set_anchors_and_offsets_preset(preset)
	l.grow_horizontal = Control.GROW_DIRECTION_BOTH if align == HORIZONTAL_ALIGNMENT_CENTER else Control.GROW_DIRECTION_BEGIN if align == HORIZONTAL_ALIGNMENT_RIGHT else Control.GROW_DIRECTION_END
	l.grow_vertical = Control.GROW_DIRECTION_BEGIN if at.y < 0 else Control.GROW_DIRECTION_END
	l.position += at
	l.horizontal_alignment = align
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_outline_color", Color(.05, .08, .12, .85))
	l.add_theme_constant_override("outline_size", 7)
	add_child(l)


func say(who: String, text: String, secs := 5.0) -> void:
	speech.text = (who + "\n" if who else "") + text
	speech_left = secs


func warn(text: String, secs := 2.0) -> void:
	alarm.text = text
	alarm_left = secs


func busy() -> bool:
	return box != null


## A console panel. Each row: [text or Callable, [[button text, Callable], ...]].
func panel(title: String, list: Array) -> void:
	close()
	box = PanelContainer.new()
	var skin := StyleBoxFlat.new()
	skin.bg_color = Color(.09, .15, .22, .95)
	skin.set_corner_radius_all(8)
	skin.set_content_margin_all(22)
	box.add_theme_stylebox_override("panel", skin)
	box.set_anchors_preset(Control.PRESET_CENTER)
	box.grow_horizontal = Control.GROW_DIRECTION_BOTH
	box.grow_vertical = Control.GROW_DIRECTION_BOTH
	add_child(box)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 9)
	box.add_child(v)
	var t := Label.new()
	t.text = title
	t.add_theme_font_size_override("font_size", 25)
	v.add_child(t)
	rows = []
	var first: Button = null
	for r in list + [["", [["Close (Esc)", close]]]]:
		var h := HBoxContainer.new()
		h.add_theme_constant_override("separation", 10)
		v.add_child(h)
		var l := Label.new()
		l.custom_minimum_size.x = 430
		l.add_theme_font_size_override("font_size", 17)
		if r[0] is Callable:
			rows.append([l, r[0]])
			l.text = r[0].call()
		else:
			l.text = r[0]
		h.add_child(l)
		for b in r[1] if r.size() > 1 else []:
			var btn := Button.new()
			btn.text = b[0]
			btn.add_theme_font_size_override("font_size", 16)
			btn.pressed.connect(b[1])
			h.add_child(btn)
			first = first if first else btn
	first.grab_focus()
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE


func close() -> void:
	if box:
		box.queue_free()
		box = null
		rows = []
		if DisplayServer.get_name() != "headless":
			Input.mouse_mode = Input.MOUSE_MODE_CAPTURED


func _unhandled_key_input(e: InputEvent) -> void:
	if not e.pressed or e.echo:
		return
	if e.physical_keycode == KEY_ESCAPE:
		if box:
			close()
		else:
			panel("Paused", [["Leave this site", [["Main menu", func(): get_tree().reload_current_scene()]]], ["Quit the try-out", [["Quit", world.main.quit]]]])
	elif e.physical_keycode == KEY_M and world.sys.has("manager"):
		world.sys.manager.open()


func _process(dt: float) -> void:
	for r in rows:
		r[0].text = r[1].call()
	speech_left -= dt
	alarm_left -= dt
	speech.visible = speech_left > 0
	alarm.visible = alarm_left > 0
	var p: CharacterBody3D = world.player
	if p == null:
		return
	var d: Dictionary = world.ledger.d
	cash.text = "$%d\nM  manage" % roundi(d.money)
	var bits := []
	if p.sunk > 0 or p.mode == "swim":
		bits.append("Depth %.0f m of %.0f    Air %d%%%s" % [p.sunk, p.crush, p.air, "" if p.tank else "    No tank"])
	if p.ride and p.ride.has_method("gauge"):
		bits.append(p.ride.gauge())
	gauge.text = "\n".join(bits)
	prompt.visible = not busy()
