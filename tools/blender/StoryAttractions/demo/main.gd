extends Node
## Title card, site loading and the automated checks.
## Arguments after --:  site=LuxuryIsland | ScienceMuseum | InternationalExposition | MedievalKingdom | SnowMountain | TelevisionStudios | ImpossibleMuseum | OilPlatform | AircraftGraveyard,  test,  shots=<folder>

const SITES := [
	["LuxuryIsland", "HALCYON ISLAND", "Two mansions, a 36 metre yacht, a pool party and six celebrities.", "villa_front"],
	["ScienceMuseum", "MUSEUM OF SCIENCE", "Tesla coils, robots, physics you can push and kinetic giants.", "museum_front"],
	["InternationalExposition", "INTERNATIONAL EXPOSITION", "Eight nations to taste, hear and try, round a globe tower.", "expo_overview"],
	["MedievalKingdom", "THE KINGDOM OF OLDE AVALON", "Joust, shoot, duel, dress up and survive the royal ceremonies.", "castle"],
	["SnowMountain", "INDOOR SNOW MOUNTAIN", "Ski, board and race snowmobiles under one enormous roof.", "mountain"],
	["TelevisionStudios", "AVALON TELEVISION STUDIOS", "Game shows, sitcoms, talent, reality and the stunt street.", "studio_front"],
	["ImpossibleMuseum", "MUSEUM OF IMPOSSIBLE THINGS", "Rooms that turn, tilt, shrink you and never end.", "impossible_front"],
	["OilPlatform", "AVALON DEEP", "A giant offshore platform. Drill, fly rescues, fight fires and dive.", "platform"],
	["AircraftGraveyard", "THE LAST RUNWAY", "Hundreds of retired aircraft, salvage shops and one worth saving.", "graveyard"]]
const NAVY := Color("1a3958")
const AMBER := Color("daa445")
const CREAM := Color("f7f1dc")
var site: Node3D
var menu: Control


func _ready() -> void:
	var opt := {}
	for a in OS.get_cmdline_user_args():
		var kv := a.split("=")
		opt[kv[0]] = kv[1] if kv.size() > 1 else ""
	if opt.has("test"):
		await _test(opt.get("site", ""))
	elif opt.has("shots"):
		await _shots(opt.get("site", ""), opt.shots)
	elif opt.has("site"):
		await enter(opt.site)
	else:
		_menu()


static func box(fill: Color, edge := AMBER, w := 2, pad := 14) -> StyleBoxFlat:
	var s := StyleBoxFlat.new()
	s.bg_color = fill
	s.border_color = edge
	s.set_border_width_all(w)
	s.set_corner_radius_all(4)
	s.set_content_margin_all(pad)
	return s


static func words(text: String, size: int, colour := CREAM) -> Label:
	var l := Label.new()
	l.text = text
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", colour)
	return l


func _menu() -> void:
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	menu = ColorRect.new()
	menu.color = Color("141b24")
	menu.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(menu)
	var col := VBoxContainer.new()
	col.set_anchors_preset(Control.PRESET_FULL_RECT)
	col.alignment = BoxContainer.ALIGNMENT_CENTER
	col.add_theme_constant_override("separation", 16)
	menu.add_child(col)
	var head := words("Where to?", 40, AMBER)
	head.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	col.add_child(head)
	var row := HFlowContainer.new()
	row.alignment = FlowContainer.ALIGNMENT_CENTER
	row.add_theme_constant_override("h_separation", 18)
	row.add_theme_constant_override("v_separation", 18)
	col.add_child(row)
	for s in SITES:
		var b := Button.new()
		b.custom_minimum_size = Vector2(290, 262)
		b.add_theme_stylebox_override("normal", box(NAVY, AMBER, 2, 0))
		b.add_theme_stylebox_override("hover", box(Color("24507a"), CREAM, 3, 0))
		b.add_theme_stylebox_override("focus", box(Color(0, 0, 0, 0), CREAM, 3, 0))
		b.add_theme_stylebox_override("pressed", box(Color("24507a"), CREAM, 3, 0))
		b.pressed.connect(enter.bind(s[0]))
		row.add_child(b)
		var v := VBoxContainer.new()
		v.set_anchors_preset(Control.PRESET_FULL_RECT)
		v.offset_left = 10
		v.offset_right = -10
		v.offset_top = 10
		v.mouse_filter = Control.MOUSE_FILTER_IGNORE
		v.add_theme_constant_override("separation", 6)
		b.add_child(v)
		var pic := TextureRect.new()
		pic.custom_minimum_size = Vector2(270, 140)
		pic.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		pic.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
		pic.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var img := Image.load_from_file(folder(s[0]).path_join(s[3] + ".png")) if FileAccess.file_exists(folder(s[0]).path_join(s[3] + ".png")) else null
		if img:
			pic.texture = ImageTexture.create_from_image(img)
		v.add_child(pic)
		v.add_child(words(s[1], 16))
		var d := words(s[2], 14, Color("cfd8dc"))
		d.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		v.add_child(d)
		if row.get_child_count() == 1:
			b.grab_focus()
	var foot := words("WASD walk   Shift run   Space jump   E use   N day or night   R back to the start   M this menu   Esc free the mouse", 16, Color("9fb2bd"))
	foot.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	col.add_child(foot)


static func folder(id: String) -> String:
	return ProjectSettings.globalize_path("res://").path_join("../../" + id).simplify_path()


func enter(id: String) -> void:
	if menu:
		for c in menu.get_children():
			c.queue_free()
		var l := words("Opening the doors...", 28, AMBER)
		l.set_anchors_preset(Control.PRESET_CENTER)
		menu.add_child(l)
		await get_tree().process_frame
		await get_tree().process_frame
	site = preload("res://site.gd").new()
	site.id = id
	site.main = self
	add_child(site)
	if menu:
		menu.queue_free()
		menu = null


func leave() -> void:
	site.queue_free()
	site = null
	_menu()


func _frames(n: int) -> void:
	for i in n:
		await get_tree().physics_frame


func _test(only: String) -> void:
	var bad := 0
	for s in SITES:
		if only != "" and only != s[0]:
			continue
		await enter(s[0])
		bad += await preload("res://check.gd").new().run(self, site)
		site.queue_free()
		await _frames(3)
	print("ALL PASSED" if bad == 0 else "%d FAILED" % bad)
	get_tree().quit(0 if bad == 0 else 1)


func _shots(only: String, out: String) -> void:
	await enter(only)
	await preload("res://check.gd").new().shots(self, site, out)
	get_tree().quit()
