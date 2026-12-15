class_name Toolbar
extends PanelContainer
## Compact top toolbar. Every control calls a command on the editor or emits a
## request the main window handles (dialogs).

signal command(name: String)

const SPACINGS := [0.1, 0.25, 0.5, 1.0, 2.0, 5.0, 10.0]
const ROT_STEPS := [90.0, 45.0, 15.0, 5.0]

var editor: WorldEditor
var file_menu: MenuButton
var edit_menu: MenuButton
var view_menu: MenuButton
var assets_menu: MenuButton
var _avenue:Button
var _land: Button
var _district: Button
var _tool_select: Button
var _tool_stamp: Button
var _tool_road: Button
var _tool_scatter: Button
var _tool_water: Button
var _tool_sculpt: Button
var _tool_line: Button
var _snap: Button
var _grid: Button
var _spacing: OptionButton
var _rot_step: OptionButton
var _height: SpinBox
var _mode: OptionButton
var _persp: Button
var _undo: Button
var _redo: Button
var _title: Label
var _recent_menu: PopupMenu


func setup(p_editor: WorldEditor) -> void:
	editor = p_editor
	add_theme_stylebox_override("panel", UITheme.box(UITheme.PANEL, Color.TRANSPARENT, 0, 4))
	var h := HBoxContainer.new()
	add_child(h)
	_recent_menu = PopupMenu.new()
	_recent_menu.index_pressed.connect(func(i):
		var list: Array = Settings.get_value("recent_worlds", [])
		if i < list.size():
			command.emit("open_path:" + String(list[i])))
	file_menu = _menu(h, "File", [["New world", "new", KEY_N], ["Open…", "open", KEY_O], ["Open recent", "", 0, _recent_menu],
		["Save", "save", KEY_S], ["Save as…", "save_as", 0], [], ["Restore recovery backup…", "recovery", 0],
		["Open recovery folder", "recovery_folder", 0], [], ["Save 4K photo…","photo",0], ["Export city as GLB…","glb",0], [], ["Quit", "quit", KEY_Q]])
	var fp := file_menu.get_popup()
	fp.about_to_popup.connect(_fill_recent)
	edit_menu = _menu(h, "Edit", [["Undo", "undo", 0], ["Redo", "redo", 0], [], ["Duplicate  (Ctrl+D)", "duplicate", 0],
		["Delete  (Del)", "delete", 0], [], ["Select all  (Ctrl+A)", "select_all", 0], ["Select none", "select_none", 0], [],
		["Rotate selection left  (Shift+R)", "rot_left", 0], ["Rotate selection right  (R)", "rot_right", 0],
		["Raise selection  (PgUp)", "raise", 0], ["Lower selection  (PgDn)", "lower", 0], [],
		["World settings…", "world_settings", 0]])
	view_menu = _menu(h, "View", [["Isometric view  (1)", "view_iso", 0], ["Top-down view  (2)", "view_top", 0],
		["Toggle perspective  (3)", "view_persp", 0], ["Focus selection  (F)", "focus", 0], ["Reset camera  (Home)", "view_reset", 0], [],
		["Focus mode  (F11)", "focus_mode", 0], ["Minimap", "map", 0], ["Tool shortcuts…", "bindings", 0], [],
		["Toggle asset drawer  (Tab)", "toggle_drawer", 0], ["Toggle properties panel", "toggle_props", 0], ["Controls help  (F1)", "help", 0], [],
		["Quality: Low (integrated GPU)", "quality:low", 0], ["Quality: Medium", "quality:medium", 0], ["Quality: High", "quality:high", 0], [],
		["Renderer settings…", "renderer", 0]])
	assets_menu = _menu(h, "Assets", [["Import / asset folder / Blender…", "import", 0], ["Rescan (incremental)", "rescan", 0],
		["Rebuild everything", "rebuild", 0], [], ["Review file grouping…", "review", 0], ["Show identical duplicate files", "toggle_dups", 0], [],
		["Missing assets in this world…", "missing", 0], ["Open library folder", "library_folder", 0], [],
		["Texture folders…", "texture_folders", 0]])
	h.add_child(VSeparator.new())
	_button(h,"Camera","Light, seasons, effects, walk, drive and camera tours",func():command.emit("cinema"))
	_undo = _button(h, "↶", "Undo (Ctrl+Z)", func(): editor.undo())
	_redo = _button(h, "↷", "Redo (Ctrl+Y / Ctrl+Shift+Z)", func(): editor.redo())
	h.add_child(VSeparator.new())
	_avenue = _button(h,"Avenue","Draw a smooth road. Shift for a straight branch, Ctrl-click a control to delete.",func():editor.set_tool("avenue"),true)
	_land = _button(h,"Land","Paint ground, grow a forest, trace a river or generate a landscape",func(): editor.set_tool("landscape"),true)
	_district = _button(h,"District","Drag along streets for both sides, or inside a block for the facing lots",func(): editor.set_tool("district"),true)
	_tool_select = _button(h, "Select", "Select and move objects (V)", func(): editor.set_tool("select"), true)
	_tool_stamp = _button(h, "Stamp", "Place the chosen asset repeatedly with clicks (B)", func(): editor.set_tool("stamp"), true)
	_tool_road = _button(h, "Road", "Road tool (N): drag to draw a road along your path; straights, corners, T-junctions and crossings are picked by themselves. Drag back over it to shorten it.\nShift+drag fills an area, Ctrl+drag erases, right-click or Esc ends. Kit, bends and street decoration are in the row below.", func(): editor.set_tool("road"), true)
	_tool_scatter = _button(h, "Scatter", "Scatter brush (P): paints the assets picked in the drawer (Ctrl+click picks several) with random turn and size.\nCtrl+drag erases them, Ctrl+wheel sizes the brush, right-click or Esc ends.", func(): editor.set_tool("scatter"), true)
	_tool_line = _button(h, "Line", "Line tool (L): drag a path to lay the picked fence, wall or hedge end to end, or lamps and trees at a spacing.\nPick a small post with it for the ends and bends. Shift: straight line. Right-click or Esc ends.", func(): editor.set_tool("line"), true)
	_tool_sculpt = _button(h, "Sculpt", "Sculpt tool (U): hold the mouse down to raise the ground into hills; Ctrl lowers it, Shift smooths it, Flatten levels it.\nWhat stands there moves with the ground. Ctrl+wheel sizes the brush, right-click or Esc ends. Mode and strength are in the row below.", func(): editor.set_tool("sculpt"), true)
	_tool_water = _button(h, "Water", "Water tool (K): drag to paint lakes and rivers; the ground is dug out under them, deeper away from the shore.\nA lake is flat (on a slope the ground is banked up to hold it); a river follows the ground down hills, over rapids and falls.\nCtrl+drag dries water up, Ctrl+wheel sizes the brush, right-click or Esc ends. Depth, wind, colours and rain: select nothing and see Water in the panel.", func(): editor.set_tool("water"), true)
	_button(h, "⟲", "Rotate left (Shift+R) — preview while placing, selection otherwise", func(): command.emit("rot_left"))
	_button(h, "⟳", "Rotate right (R) — preview while placing, selection otherwise", func(): command.emit("rot_right"))
	_button(h, "Dup", "Duplicate selection (Ctrl+D)", func(): editor.duplicate_selected())
	_button(h, "Del", "Delete selection (Delete)", func(): editor.delete_selected())
	h.add_child(VSeparator.new())
	_snap = _button(h, "Snap", "Snap to grid on/off (G)", func(): _set_snap(_snap.button_pressed), true)
	_grid = _button(h, "Grid", "Show / hide grid lines (H)", func(): _set_grid_visible(_grid.button_pressed), true)
	_spacing = OptionButton.new()
	_spacing.tooltip_text = "Grid spacing ([ and ]) — changing it never moves placed objects"
	for s in SPACINGS:
		_spacing.add_item(WBUtil.fmt_m(s))
	_spacing.item_selected.connect(func(i): set_spacing(SPACINGS[i]))
	h.add_child(_spacing)
	_rot_step = OptionButton.new()
	_rot_step.tooltip_text = "Rotation step"
	for r in ROT_STEPS:
		_rot_step.add_item("%d°" % int(r))
	_rot_step.item_selected.connect(func(i): Settings.set_value("rotation_step", ROT_STEPS[i]))
	h.add_child(_rot_step)
	var hl := Label.new()
	hl.text = "Height"
	h.add_child(hl)
	_height = SpinBox.new()
	_height.min_value = -100
	_height.max_value = 500
	_height.step = 0.05
	_height.suffix = "m"
	_height.custom_minimum_size.x = 92
	_height.tooltip_text = "Placement height of the ground plane (Ctrl+PgUp / Ctrl+PgDn)"
	_height.value_changed.connect(func(v): editor.world.set_place_height(v))
	h.add_child(_height)
	_mode = OptionButton.new()
	_mode.add_item("Ground")
	_mode.add_item("Surface")
	_mode.tooltip_text = "Ground: place on the grid plane. Surface: place on top of objects (tables, shelves) (T)"
	_mode.item_selected.connect(func(i): editor.placement.mode = "surface" if i == 1 else "ground")
	h.add_child(_mode)
	h.add_child(VSeparator.new())
	_button(h, "Iso", "Isometric view (1)", func(): editor.rig.view_iso())
	_button(h, "Top", "Top-down view (2)", func(): editor.rig.view_top())
	_persp = _button(h, "Persp", "Perspective camera on/off (3)", func(): editor.rig.set_perspective(_persp.button_pressed), true)
	_button(h, "Focus", "Focus selection (F)", func(): editor.focus_selection())
	_button(h, "Reset", "Reset camera (Home)", func(): editor.rig.reset_view(editor.world.world_size))
	var sp := Control.new()
	sp.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	h.add_child(sp)
	_title = Label.new()
	_title.clip_text = true
	_title.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	_title.horizontal_alignment=HORIZONTAL_ALIGNMENT_RIGHT
	_title.add_theme_color_override("font_color", UITheme.TEXT_DIM)
	h.add_child(_title)
	_button(h, "?", "Controls help (F1)", func(): command.emit("help"))
	editor.tool_changed.connect(func(_t): sync())
	editor.state_changed.connect(sync)
	editor.world.settings_changed.connect(sync)
	editor.rig.view_changed.connect(func(): _persp.set_pressed_no_signal(not editor.rig.ortho))
	sync()


func _menu(parent: Control, label: String, items: Array) -> MenuButton:
	var mb := MenuButton.new()
	mb.text = label
	mb.flat = false
	mb.switch_on_hover = true
	var pm := mb.get_popup()
	var i := 0
	for it in items:
		if it.is_empty():
			pm.add_separator()
		elif it.size() > 3:
			pm.add_submenu_node_item(it[0], it[3], i)
		else:
			pm.add_item(it[0], i)
			pm.set_item_metadata(pm.item_count - 1, it[1])
		i += 1
	pm.index_pressed.connect(func(idx):
		var cmd: Variant = pm.get_item_metadata(idx)
		if cmd is String and cmd != "":
			command.emit(cmd))
	parent.add_child(mb)
	return mb


func _button(parent: Control, text: String, tip: String, cb: Callable, toggle: bool = false) -> Button:
	var b := Button.new()
	b.text = text
	b.tooltip_text = tip
	b.toggle_mode = toggle
	b.focus_mode = Control.FOCUS_NONE
	b.pressed.connect(cb)
	parent.add_child(b)
	return b


func _fill_recent() -> void:
	_recent_menu.clear()
	for p in Settings.get_value("recent_worlds", []):
		_recent_menu.add_item(String(p))
	if _recent_menu.item_count == 0:
		_recent_menu.add_item("(none yet)")
		_recent_menu.set_item_disabled(0, true)


func _set_snap(on: bool) -> void:
	var w := editor.world
	w.set_grid(w.spacing, w.grid_origin, on, w.grid_visible)


func _set_grid_visible(on: bool) -> void:
	var w := editor.world
	w.set_grid(w.spacing, w.grid_origin, w.snap, on)


func set_spacing(s: float) -> void:
	var w := editor.world
	w.set_grid(s, w.grid_origin, w.snap, w.grid_visible)
	Settings.set_value("grid_spacing", s)


func step_spacing(dir: int) -> void:
	var i := SPACINGS.find(editor.world.spacing)
	if i < 0:
		i = 3
	set_spacing(SPACINGS[clampi(i + dir, 0, SPACINGS.size() - 1)])


func toggle_mode() -> void:
	editor.placement.mode = "ground" if editor.placement.mode == "surface" else "surface"
	sync()


func install_tools(rail: VBoxContainer) -> void:
	rail.add_theme_constant_override("separation", 4)
	for b in [_tool_select,_tool_stamp,_tool_road,_avenue,_district,_tool_scatter,_tool_line,_tool_sculpt,_land,_tool_water]:
		if b in [_tool_select, _tool_road, _tool_scatter]:
			var caption := Label.new()
			caption.text = "EDIT" if b == _tool_select else ("CITY" if b == _tool_road else "SCENERY")
			caption.add_theme_font_size_override("font_size", 11)
			caption.add_theme_color_override("font_color", UITheme.TEXT_DIM)
			caption.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
			rail.add_child(caption)
		b.reparent(rail,false)
		b.icon = _icon(b.text)
		b.alignment = HORIZONTAL_ALIGNMENT_LEFT
		b.custom_minimum_size = Vector2(95,32)
	get_window().size_changed.connect(_compact)
	_compact()

func _compact() -> void:
	var space:=get_window().size.x
	_title.visible=space>=1460
	for child in get_child(0).get_children():
		if child is Button and child.text in ["Iso","Top","Persp","Reset","Focus","Dup","Del","⟲","⟳"]:
			child.visible=space>=1360 or (space>=1190 and child.text in ["Dup","Del","⟲","⟳"])

func sync() -> void:
	_avenue.set_pressed_no_signal(editor.tool=="avenue")
	_land.set_pressed_no_signal(editor.tool=="landscape")
	_district.set_pressed_no_signal(editor.tool=="district")
	var w := editor.world
	_tool_select.set_pressed_no_signal(editor.tool == "select")
	_tool_stamp.set_pressed_no_signal(editor.tool == "stamp")
	_tool_road.set_pressed_no_signal(editor.tool == "road")
	_tool_scatter.set_pressed_no_signal(editor.tool == "scatter")
	_tool_line.set_pressed_no_signal(editor.tool == "line")
	_tool_water.set_pressed_no_signal(editor.tool == "water")
	_tool_sculpt.set_pressed_no_signal(editor.tool == "sculpt")
	_snap.set_pressed_no_signal(w.snap)
	_grid.set_pressed_no_signal(w.grid_visible)
	var si := SPACINGS.find(w.spacing)
	if si >= 0:
		_spacing.select(si)
	var ri := ROT_STEPS.find(float(Settings.get_value("rotation_step", 90.0)))
	_rot_step.select(maxi(0, ri))
	_height.set_value_no_signal(w.place_height)
	_mode.select(1 if editor.placement.mode == "surface" else 0)
	_persp.set_pressed_no_signal(not editor.rig.ortho)
	_undo.disabled = not editor.history.can_undo()
	_redo.disabled = not editor.history.can_redo()
	_undo.tooltip_text = "Undo %s (Ctrl+Z)" % editor.history.undo_name()
	var dirty := editor.is_dirty()
	var name := editor.current_path.get_file() if editor.current_path != "" else "Untitled world"
	_title.text = ("● " if dirty else "") + name + ("  (unsaved changes)" if dirty else "")
	_title.add_theme_color_override("font_color", UITheme.ACCENT if dirty else UITheme.TEXT_DIM)
	var em := edit_menu.get_popup()
	em.set_item_disabled(em.get_item_index(0), not editor.history.can_undo())
	em.set_item_disabled(em.get_item_index(1), not editor.history.can_redo())
	em.set_item_text(em.get_item_index(0), "Undo %s  (Ctrl+Z)" % editor.history.undo_name())
	var am := assets_menu.get_popup()
	var di := am.get_item_index(5)
	am.set_item_as_checkable(di, true)
	am.set_item_checked(di, bool(Settings.get_value("show_duplicates", false)))

# Small vector glyphs use the theme button state for contrast.
func _icon(label: String) -> Texture2D:
	var paths := {
		"Select": "M3 2L16 10L10 11L7 17Z",
		"Stamp": "M3 16H17M4 13V10L8 9V4Q10 1 12 4V9L16 10V13Z",
		"Road": "M3 17L6 3M17 17L14 3M10 4V7M10 11V15",
		"Avenue": "M3 17C3 6 14 15 14 3M7 18C7 10 18 18 18 3",
		"District": "M2 16V7H8V16M8 16V3H14V16M14 10H18V16H2M11 6V7M11 10V11",
		"Scatter": "M3 17L7 11H4L8 4L12 11H9L13 17ZM14 3L18 10H15V16",
		"Line": "M2 14H6V18H2ZM14 2H18V6H14ZM6 14L14 6",
		"Sculpt": "M2 16L8 4L12 10L14 7L19 16ZM6 9L9 10L10 8",
		"Land": "M2 5L7 3L13 5L18 3V15L13 17L7 15L2 17ZM7 3V15M13 5V17",
		"Water": "M2 6Q6 3 10 6T18 6M2 11Q6 8 10 11T18 11M2 16Q6 13 10 16T18 16"
	}
	var img := Image.new()
	var svg := '<svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 20 20"><path fill="none" stroke="white" stroke-width="1.6" stroke-linejoin="round" stroke-linecap="round" d="%s"/></svg>'
	img.load_svg_from_string(svg % paths.get(label, "M3 10H17"))
	return ImageTexture.create_from_image(img)
