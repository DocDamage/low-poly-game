class_name ToolOptions
extends PanelContainer
## The row under the toolbar with the active tool's options: road kit, bends and
## street decoration; the scatter brush's size, spacing and variation; the line
## tool's spacing; and for placing, whether buildings turn to face the street.

var editor: WorldEditor
var _row: HFlowContainer
var _road_kit: OptionButton
var _bends: OptionButton
var _decor: CheckBox
var _brush_label: Label
var _radius: SpinBox
var _spacing: SpinBox
var _smin: SpinBox
var _smax: SpinBox
var _turn: CheckBox
var _line_spacing: SpinBox
var _line_fit: OptionButton
var _water_radius: SpinBox
var _water_kind: OptionButton
var _sculpt_mode: OptionButton
var _sculpt_radius: SpinBox
var _sculpt_strength: SpinBox
var _face: CheckBox
var _syncing := false
var _built_for := ""


func setup(p_editor: WorldEditor) -> void:
	editor = p_editor
	add_theme_stylebox_override("panel", UITheme.box(UITheme.PANEL.darkened(0.12), Color.TRANSPARENT, 0, 3))
	_row = HFlowContainer.new()
	_row.add_theme_constant_override("h_separation",6)
	add_child(_row)
	editor.tool_changed.connect(func(_t): _build())
	editor.brush_changed.connect(_sync)
	editor.roads.options_changed.connect(_sync)
	editor.lines.options_changed.connect(_sync)
	_build()


func _build() -> void:
	if _built_for == editor.tool:
		_sync()
		return
	_built_for = editor.tool
	for c in _row.get_children():
		_row.remove_child(c)
		c.queue_free()
	_road_kit = null
	_bends = null
	_decor = null
	_brush_label = null
	_line_spacing = null
	_line_fit = null
	_water_radius = null
	_water_kind = null
	_sculpt_mode = null
	_sculpt_radius = null
	_sculpt_strength = null
	_face = null
	match editor.tool:
		"avenue":
			var a:=editor.avenues
			var types:=OptionButton.new()
			for item in a.KINDS:types.add_item(item)
			types.select(a.kind)
			types.item_selected.connect(func(i):a.kind=i)
			_row.add_child(types)
			for key in ["walks","median","cycle_lane","parking"]:
				var option:=CheckBox.new()
				option.text={"walks":"Sidewalks","median":"Median","cycle_lane":"Bike lanes","parking":"Parking"}[key]
				option.button_pressed=a.get(key)
				option.toggled.connect(func(v):a.set(key,v))
				_row.add_child(option)
			var grade:=_spin("Max grade",3,25,1,"%","Automatic grading and bridge approaches")
			grade.value=a.grade*100
			grade.value_changed.connect(func(v):a.grade=v/100.0)
			_label("Double-click to upgrade • Shift branch • Ctrl remove point")
		"landscape":
			var land:=editor.landscape
			var brush:=OptionButton.new()
			for opt in land.MODES:
				brush.add_item(opt)
			brush.select(land.mode)
			brush.item_selected.connect(func(i): land.mode=i)
			_row.add_child(brush)
			var size_field:=_spin("Radius",1,200,1,"m","Drag to paint, Ctrl to erase. Click once for forest or river.")
			size_field.value=land.radius
			size_field.value_changed.connect(func(v):land.radius=v)
			_row.add_child(VSeparator.new())
			var kind:=OptionButton.new()
			kind.add_item("Island")
			kind.add_item("Continent")
			_row.add_child(kind)
			var seed_field:=_spin("Seed",0,999999,1,"","Landscape and forest seed")
			seed_field.value=land.forest_seed
			seed_field.value_changed.connect(func(v):land.forest_seed=int(v))
			var relief:=_spin("Relief",5,250,5,"m","Mountain height")
			relief.value=60
			var generate:=Button.new()
			generate.text="Generate terrain…"
			generate.pressed.connect(func():
				var island:=kind.selected==0
				var s:=int(seed_field.value)
				var height:=relief.value
				Dialogs.confirm(self,"Generate terrain","Replace the current hills, water and painted ground? Objects stay in the world. You can undo this.",[["Generate","yes"]],func(id):
					if id=="yes": land.generate(island,s,height)))
			_row.add_child(generate)
		"district":
			var city := Button.new()
			city.text = "Generate city…"
			city.pressed.connect(func(): preload("res://scripts/world/city_generator.gd").new().open(self, editor))
			_row.add_child(city)
			var d := editor.district
			var connected := CheckBox.new()
			connected.text = "Main Street"
			connected.tooltip_text = "Join shop and downtown sidewalks and use parallel parking on commercial streets"
			connected.button_pressed = d.main_street
			connected.toggled.connect(func(on): d.main_street = on)
			_row.add_child(connected)
			var rebuild := Button.new()
			rebuild.text = "Rebuild selection"
			rebuild.tooltip_text = "Replace selected lots with this style, seed and setback. Locked or blocked lots stay unchanged."
			rebuild.pressed.connect(func(): editor.message.emit(d.rebuild_selected(), "info"))
			_row.add_child(rebuild)
			var styles := OptionButton.new()
			for style in d.STYLES:
				styles.add_item(style)
			styles.select(d.style)
			styles.item_selected.connect(func(i): d.style=i)
			_row.add_child(styles)
			for spec in [["Density","density",100,"%"],["Variety","variety",100,"%"],["Setback","setback",20,"m"],["Greenery","greenery",100,"%"],["Seed","seed_value",99999,""]]:
				var field := _spin(spec[0],0,spec[2],1,spec[3],"Drag along a road or over the inside of a block")
				field.value = d.get(spec[1])
				field.value_changed.connect(func(v): d.set(spec[1],int(v)))
				if spec[1]=="seed_value":
					var roll := Button.new()
					roll.text = "Randomize"
					roll.pressed.connect(func(): field.value = randi_range(0,99999))
					_row.add_child(roll)
		"road":
			_label("Road kit")
			_road_kit = OptionButton.new()
			_road_kit.tooltip_text = "Road kit: whose tiles the Road tool lays (each pack has its own tile size)"
			_road_kit.focus_mode = Control.FOCUS_NONE
			_road_kit.clip_text = true
			_road_kit.custom_minimum_size.x = 170
			_road_kit.get_popup().about_to_popup.connect(_fill_road_kits)
			_road_kit.item_selected.connect(func(i):
				if not _syncing:
					editor.set_road_kit(String(_road_kit.get_item_metadata(i))))
			_row.add_child(_road_kit)
			_label("Bends")
			_bends = OptionButton.new()
			_bends.tooltip_text = "How a bend in a drag is built: a tight corner tile, or one of the kit's wide curves.\nA wide curve needs a straight run as long as the curve on both sides of the bend; shorter bends are left out of the drag."
			_bends.focus_mode = Control.FOCUS_NONE
			_bends.item_selected.connect(func(i):
				if not _syncing:
					editor.roads.set_bend(int(_bends.get_item_metadata(i))))
			_row.add_child(_bends)
			_decor = CheckBox.new()
			_decor.text = "Decorate street"
			_decor.focus_mode = Control.FOCUS_NONE
			_decor.toggled.connect(func(on):
				if not _syncing:
					editor.roads.set_decorate(on))
			_row.add_child(_decor)
			_fill_road_kits()
		"scatter":
			_brush_label = _label("")
			_row.add_child(VSeparator.new())
			_radius = _spin("Brush radius", 0.5, 100.0, 0.5, "m", "Brush radius (Ctrl+wheel in the view)")
			_spacing = _spin("Spacing", 0.1, 50.0, 0.1, "m", "Least distance between painted objects and the nature and props already there")
			var auto := Button.new()
			auto.text = "Fit"
			auto.tooltip_text = "Spacing to suit the picked assets' size"
			auto.focus_mode = Control.FOCUS_NONE
			auto.pressed.connect(func():
				_spacing.value = editor.scatter.suggested_spacing())
			_row.add_child(auto)
			_smin = _spin("Size", 0.1, 5.0, 0.05, "", "Smallest random size")
			_smax = _spin("to", 0.1, 5.0, 0.05, "", "Largest random size")
			_turn = CheckBox.new()
			_turn.text = "Random turn"
			_turn.focus_mode = Control.FOCUS_NONE
			_turn.toggled.connect(func(_on): _apply_scatter())
			_row.add_child(_turn)
			for s in [_radius, _spacing, _smin, _smax]:
				s.value_changed.connect(func(_v): _apply_scatter())
		"line":
			_brush_label = _label("")
			_row.add_child(VSeparator.new())
			_line_spacing = _spin("Spacing", 0.0, 100.0, 0.5, "m", "Metres between objects that are not laid end to end (0 = automatic)")
			_line_spacing.value_changed.connect(func(v):
				if not _syncing:
					editor.lines.set_spacing(v))
			_label("Fit")
			_line_fit = OptionButton.new()
			_line_fit.focus_mode = Control.FOCUS_NONE
			_line_fit.add_item("Stretch to fit")
			_line_fit.set_item_metadata(0, "stretch")
			_line_fit.add_item("Whole pieces")
			_line_fit.set_item_metadata(1, "whole")
			_line_fit.tooltip_text = "Stretch to fit: each straight leg gets the nearest whole number of pieces, stretched a little along their length to meet exactly.\nWhole pieces: the line snaps so every leg is a whole number of pieces at their true size (corners move up to half a piece)."
			_line_fit.item_selected.connect(func(i):
				if not _syncing:
					editor.lines.set_fit(String(_line_fit.get_item_metadata(i))))
			_row.add_child(_line_fit)
			_label("Shift: straight line · R / Ctrl+wheel: turn the pieces").add_theme_color_override("font_color", UITheme.TEXT_DIM)
		"water":
			_water_radius = _spin("Brush radius", 1.0, 150.0, 0.5, "m", "Brush radius (Ctrl+wheel in the view)")
			_water_radius.value_changed.connect(func(v):
				if not _syncing:
					editor.water_tool.set_radius(v))
			_label("Kind")
			_water_kind = OptionButton.new()
			_water_kind.focus_mode = Control.FOCUS_NONE
			_water_kind.add_item("Lake: flat")
			_water_kind.add_item("River: follows the ground")
			_water_kind.tooltip_text = "Lake: one flat surface at the height of the water (or the ground) where you start; on a slope the ground is dug out and banked up to hold it.\nRiver: the surface follows the ground under the brush, so it runs downhill, foams over rapids and falls over cliffs (sculpt the valley first)."
			_water_kind.item_selected.connect(func(i):
				if not _syncing:
					editor.water_tool.set_follows_ground(i == 1))
			_row.add_child(_water_kind)
			_label("Ctrl+drag: dry it up · depth, wind, colours and rain: Water in the panel (select nothing)").add_theme_color_override("font_color", UITheme.TEXT_DIM)
		"sculpt":
			_label("Mode")
			_sculpt_mode = OptionButton.new()
			_sculpt_mode.focus_mode = Control.FOCUS_NONE
			for m in SculptTool.MODES:
				_sculpt_mode.add_item(SculptTool.MODE_NAMES[m])
				_sculpt_mode.set_item_metadata(_sculpt_mode.item_count - 1, m)
			_sculpt_mode.tooltip_text = "Raise and Lower work while you hold the mouse button; Smooth evens out bumps; Flatten levels the ground to the height where the stroke began.\nCtrl swaps Raise and Lower, Shift smooths, whatever the mode."
			_sculpt_mode.item_selected.connect(func(i):
				if not _syncing:
					editor.sculpt_tool.set_mode(String(_sculpt_mode.get_item_metadata(i))))
			_row.add_child(_sculpt_mode)
			_sculpt_radius = _spin("Brush radius", 1.0, 200.0, 0.5, "m", "Brush radius (Ctrl+wheel in the view)")
			_sculpt_radius.value_changed.connect(func(v):
				if not _syncing:
					editor.sculpt_tool.set_radius(v))
			_sculpt_strength = _spin("Strength", 5.0, 100.0, 5.0, "%", "How fast the ground changes while you hold the button")
			_sculpt_strength.value_changed.connect(func(v):
				if not _syncing:
					editor.sculpt_tool.set_strength(v / 100.0))
			_label("Hold: shape · Ctrl: lower · Shift: smooth · what stands there moves with the ground").add_theme_color_override("font_color", UITheme.TEXT_DIM)
		_:
			if editor.tool == "select":
				var group := CheckBox.new()
				group.text = "Whole lots"
				group.tooltip_text = "Click any part to select its lot. Turn off to edit individual pieces."
				group.button_pressed = editor.selection.whole_lots
				group.toggled.connect(func(on): editor.selection.whole_lots = on)
				_row.add_child(group)
			_face = CheckBox.new()
			_face.text = "Buildings face the street"
			_face.tooltip_text = "A building placed next to a road turns its front to the road and lines up with its edge. R turns it from there."
			_face.focus_mode = Control.FOCUS_NONE
			_face.toggled.connect(func(on):
				if not _syncing:
					editor.set_face_street(on))
			_row.add_child(_face)
			_label("Pick several assets (Ctrl+click) then P paints them (Scatter) or L lays them along a line").add_theme_color_override("font_color", UITheme.TEXT_DIM)
	_sync()


func _label(text: String) -> Label:
	var l := Label.new()
	l.text = text
	_row.add_child(l)
	return l


func _spin(label: String, lo: float, hi: float, step: float, suffix: String, tip: String) -> SpinBox:
	_label(label)
	var s := SpinBox.new()
	s.min_value = lo
	s.max_value = hi
	s.step = step
	s.suffix = suffix
	s.tooltip_text = tip
	s.custom_minimum_size.x = 84
	s.get_line_edit().focus_mode = Control.FOCUS_CLICK
	_row.add_child(s)
	return s


func _apply_scatter() -> void:
	if _syncing:
		return
	editor.scatter.set_options(_radius.value, _spacing.value, _smin.value, _smax.value, _turn.button_pressed)


func _sync() -> void:
	_syncing = true
	match editor.tool:
		"road":
			var roads := editor.roads
			if _road_kit and (_road_kit.item_count == 0 or _road_kit.get_selected_metadata() != roads.kit.get("id", "")):
				_fill_road_kits()
			if _bends:
				_bends.clear()
				for b in roads.bend_choices():
					_bends.add_item(String(b["name"]))
					_bends.set_item_metadata(_bends.item_count - 1, int(b["size"]))
					if int(b["size"]) == roads.bend:
						_bends.select(_bends.item_count - 1)
				_bends.disabled = _bends.item_count < 2
			if _decor:
				_decor.disabled = not roads.can_decorate()
				_decor.button_pressed = roads.decorate
				var names: Array = roads.kit.get("decor", {}).get("items", []).map(func(it): return String(Catalog.get_asset(it["asset"]).get("name", "?")))
				_decor.tooltip_text = ("New straight tiles get: %s" % ", ".join(names)) if roads.can_decorate() else "This kit has no street decoration."
		"scatter":
			var sc := editor.scatter
			_brush_label.text = "Painting with %s" % sc.describe()
			_radius.value = sc.radius
			_spacing.value = sc.spacing
			_smin.value = sc.scale_min
			_smax.value = sc.scale_max
			_turn.button_pressed = sc.random_turn
		"line":
			var ln := editor.lines
			_brush_label.text = ("Laying %s end to end" if ln.is_run() else "Placing %s") % ln.describe()
			_line_spacing.value = ln.spacing
			_line_spacing.editable = not ln.is_run()
			_line_fit.select(1 if ln.fit == "whole" else 0)
			_line_fit.disabled = not ln.is_run()
			_line_spacing.tooltip_text = "Each piece is laid end to end, so spacing does not apply." if ln.is_run() else \
				"Metres between objects (0 = automatic: %s)" % WBUtil.fmt_m(ln.auto_spacing())
		"water":
			_water_radius.value = editor.water_tool.radius
			_water_kind.select(1 if editor.water_tool.follows_ground else 0)
		"sculpt":
			var st := editor.sculpt_tool
			_sculpt_radius.value = st.radius
			_sculpt_strength.value = roundf(st.strength * 100.0)
			_sculpt_mode.select(SculptTool.MODES.find(st.mode))
		_:
			if _face:
				_face.button_pressed = editor.placement.face_street
	_syncing = false


## Lists the road kits; one that cannot be used is shown disabled with the reason.
func _fill_road_kits() -> void:
	if _road_kit == null:
		return
	var roads := editor.roads
	if roads.kits.is_empty() or roads.kit.is_empty():
		roads.reload_kits()
	var popup := _road_kit.get_popup()
	var was := _syncing
	_syncing = true
	_road_kit.clear()
	for k in roads.kits:
		_road_kit.add_item(String(k["name"]))
		var i := _road_kit.item_count - 1
		_road_kit.set_item_metadata(i, String(k["id"]))
		var why := roads.problem(k)
		if why != "":
			_road_kit.set_item_disabled(i, true)
			popup.set_item_tooltip(i, why)
		else:
			popup.set_item_tooltip(i, "%s · %s m tiles" % [k.get("pack", "road kit"), str(k["tile"])])
		if k["id"] == roads.kit.get("id", ""):
			_road_kit.select(i)
	if _road_kit.item_count == 0:
		_road_kit.add_item("(no road kits)")
		_road_kit.set_item_disabled(0, true)
	_syncing = was
