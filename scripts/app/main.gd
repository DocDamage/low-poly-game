extends Control
## Main window: builds the layout, wires panels to the editor, handles
## shortcuts, file dialogs, unsaved-change prompts and startup.

const LOCK := "user://session.lock"

var ops:=preload("res://scripts/world/operations/network.gd").new()
var soundscape:=preload("res://scripts/world/soundscape.gd").new()
var hud:=preload("res://scripts/ui/game_hud.gd").new()
var editor: WorldEditor
var management:=preload("res://scripts/ui/city_management.gd").new()
var batching:=preload("res://scripts/world/city_batches.gd").new()
var life := preload("res://scripts/world/traffic.gd").new()
var encounters := preload("res://scripts/world/street_encounters.gd").new()
var play_button:Button
var cinema := preload("res://scripts/world/cinema.gd").new()
var studio := preload("res://scripts/ui/asset_studio.gd").new()
var map := preload("res://scripts/ui/city_map.gd").new()
var hierarchy := preload("res://scripts/ui/hierarchy.gd").new()
var inspector := TabContainer.new()
var rail := VBoxContainer.new()
var focus_state := {}
var bindings := {}
const KEYS := {"select":KEY_V,"stamp":KEY_B,"road":KEY_N,"district":KEY_J,"scatter":KEY_P,"line":KEY_L,"water":KEY_K,"sculpt":KEY_U,"map":KEY_M,"landscape":KEY_I,"avenue":KEY_C}
var toolbar: Toolbar
var tool_options: ToolOptions
var viewport_panel: ViewportPanel
var props: PropertiesPanel
var drawer: AssetDrawer
var status: StatusBar
var help: HelpOverlay
var import_dialog: ImportDialog
var review_dialog: ReviewDialog
var vsplit: VSplitContainer
var _file_dialog: FileDialog
var _file_mode := ""
var _after_save: Callable = Callable()


var story_pad=preload("res://scripts/ui/story_controller.gd").new()

func _ready() -> void:
	theme = UITheme.build()
	set_anchors_preset(Control.PRESET_FULL_RECT)
	get_tree().set_auto_accept_quit(false)
	get_window().min_size = Vector2i(1100, 680)
	get_window().title = "Lowpoly World Builder"
	var bg := ColorRect.new()
	bg.color = UITheme.BG
	bg.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(bg)
	editor = WorldEditor.new()
	editor.name = "Editor"
	bindings = Settings.get_value("tool_keys",KEYS).duplicate()
	var root := VBoxContainer.new()
	root.set_anchors_preset(Control.PRESET_FULL_RECT)
	root.add_theme_constant_override("separation", 0)
	add_child(root)
	toolbar = Toolbar.new()
	root.add_child(toolbar)
	tool_options = ToolOptions.new()
	root.add_child(tool_options)
	vsplit = VSplitContainer.new()
	vsplit.size_flags_vertical = Control.SIZE_EXPAND_FILL
	root.add_child(vsplit)
	var top := HBoxContainer.new()
	top.size_flags_vertical = Control.SIZE_EXPAND_FILL
	top.add_theme_constant_override("separation", 0)
	vsplit.add_child(top)
	viewport_panel = ViewportPanel.new()
	viewport_panel.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	viewport_panel.size_flags_vertical = Control.SIZE_EXPAND_FILL
	var split := HSplitContainer.new()
	split.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	top.add_child(split)
	split.add_child(viewport_panel)
	split.split_offset=-int(Settings.get_value("inspector_extra",0))
	split.dragged.connect(func(off): Settings.set_value("inspector_extra",-off))
	viewport_panel.setup(editor)    # adds the editor (3D world) inside the SubViewport
	props = PropertiesPanel.new()
	split.add_child(inspector)
	inspector.custom_minimum_size.x=320
	props.name="Inspector"
	hierarchy.name="Hierarchy"
	inspector.add_child(props)
	inspector.add_child(hierarchy)
	hierarchy.setup(editor)
	viewport_panel.add_child(map)
	map.setup(editor)
	map.visible=Settings.get_value("map_visible",true)
	drawer = AssetDrawer.new()
	drawer.custom_minimum_size.y = 40
	vsplit.add_child(drawer)
	status = StatusBar.new()
	root.add_child(status)
	toolbar.setup(editor)
	var sidebar:=ScrollContainer.new()
	sidebar.horizontal_scroll_mode=ScrollContainer.SCROLL_MODE_DISABLED
	sidebar.custom_minimum_size.x=108
	top.add_child(sidebar)
	sidebar.add_child(rail)
	top.move_child(sidebar,0)
	toolbar.install_tools(rail)
	tool_options.setup(editor)
	props.setup(editor)
	status.setup(editor)
	add_child(studio)
	studio.setup(self)
	cinema.setup(self)
	life.setup(editor)
	batching.setup(editor)
	management.name="City"
	inspector.add_child(management)
	management.setup(self)
	inspector.tab_changed.connect(func(index): if index==2:management.refresh())
	play_button=toolbar._button(toolbar.get_child(0),"Play","Play or pause traffic, wildlife and city time",func():toggle_play())
	toolbar.get_child(0).move_child(play_button,4)
	help = HelpOverlay.new()
	help.position = Vector2(12, 12)
	help.visible = bool(Settings.get_value("show_help", true)) and not OS.get_cmdline_user_args().has("--hide-help")
	viewport_panel.add_child(help)
	import_dialog = ImportDialog.new()
	add_child(import_dialog)
	review_dialog = ReviewDialog.new()
	add_child(review_dialog)
	review_dialog.reindex_requested.connect(func(sid):
		if Indexer.start({"only": [sid], "force": true}):
			status.show_message("Re-indexing %s…" % sid, "info"))
	_file_dialog = FileDialog.new()
	_file_dialog.access = FileDialog.ACCESS_FILESYSTEM
	_file_dialog.use_native_dialog = true
	_file_dialog.filters = PackedStringArray(["*.world.json ; World Builder worlds", "*.json ; JSON"])
	_file_dialog.file_selected.connect(_on_file_chosen)
	add_child(_file_dialog)
	toolbar.command.connect(run_command)
	props.world_settings_requested.connect(func(): run_command("world_settings"))
	props.texture_folders_requested.connect(func(): run_command("texture_folders"))
	drawer.stamp_requested.connect(func(id): editor.arm_stamp(id); viewport_panel.grab_focus())
	drawer.grid.item_selected.connect(func(_id): editor.set_brush(drawer.grid.selected.keys()))
	drawer.review_requested.connect(func(sid): review_dialog.open_for(sid))
	drawer.import_requested.connect(func(): UITheme.popup_fit(import_dialog))
	drawer.collapse_toggled.connect(func(_c): _apply_drawer_height())
	vsplit.dragged.connect(func(_off):
		if not drawer.collapsed:
			(func(): Settings.set_value("drawer_height", int(drawer.size.y))).call_deferred())
	viewport_panel.cursor_info.connect(status.set_cursor)
	editor.state_changed.connect(_update_title)
	Indexer.source_done.connect(_on_source_done)
	Indexer.log_line.connect(func(t, l): if l != "info" or t.begins_with("Indexing"): status.show_message(t, l))
	resized.connect(_apply_drawer_height)
	get_window().size_changed.connect(_compact_layout)
	_compact_layout()
	drawer.minimum_size_changed.connect(_apply_drawer_height)
	drawer.set_collapsed(bool(Settings.get_value("drawer_collapsed", false)))
	_apply_drawer_height.call_deferred()
	_update_title()
	_startup.call_deferred()


# --- drawer sizing -----------------------------------------------------------

func _compact_layout() -> void:
	var compact:=get_window().size.y<800
	map.custom_minimum_size=Vector2(102,102) if compact else Vector2(164,164)
	map.offset_left=-map.custom_minimum_size.x-12
	map.offset_bottom=map.custom_minimum_size.y+12
	if not drawer.collapsed:
		_apply_drawer_height.call_deferred()


func _drawer_default_px() -> int:
	var px:=int(Settings.get_value("drawer_height",260))
	return 220 if get_window().size.y<800 and px in [260,300] else px


func _apply_drawer_height() -> void:
	if drawer.collapsed:
		vsplit.collapsed = true
		vsplit.split_offset = 0
		return
	vsplit.collapsed = false
	var want := clampi(_drawer_default_px(), 150, int(vsplit.size.y * 0.58))
	# Offset is measured from the position where the drawer has its minimum size.
	vsplit.split_offset = -maxi(0, want - int(drawer.get_combined_minimum_size().y))


# --- startup ---------------------------------------------------------------------

func _startup() -> void:
	var unclean := FileAccess.file_exists(LOCK)
	var f := FileAccess.open(LOCK, FileAccess.WRITE)
	if f:
		f.store_string(Time.get_datetime_string_from_system())
		f.close()
	var args := OS.get_cmdline_user_args()
	var open_idx := args.find("--open")
	if open_idx >= 0 and open_idx + 1 < args.size():
		_open_path(args[open_idx + 1])
	if Settings.asset_root() == "" or not DirAccess.dir_exists_absolute(Settings.asset_root()):
		_suggest_asset_root()
		if Catalog.assets.is_empty():
			UITheme.popup_fit(import_dialog)
			status.show_message("Choose your asset folder and click Index / Rescan to fill the asset drawer.", "warn")
		else:
			status.show_message("Using %s (%d assets)." % [Settings.asset_root(), Catalog.assets.size()], "info")
	elif Catalog.assets.is_empty():
		UITheme.popup_fit(import_dialog)
	hud.setup(self)
	encounters.setup(self)
	soundscape.setup(self)
	ops.setup(self)
	story_pad.setup(self)
	if args.has("--railway"):ops.open_railway.call_deferred()
	if args.has("--avalon"):
		if args.has("--story") and FileAccess.file_exists(hud.phone.tale.AUTO):
			hud.phone.tale.reload_slot.call_deferred(hud.phone.tale.AUTO)
		else:hud.start_role.call_deferred("Story" if args.has("--story") else "Citizen")
	elif open_idx<0 and not args.has("--railway") and not args.has("--out") and not args.has("--wb-selftest"):
		hud.welcome.call_deferred()
	if args.has("--out") or args.has("--wb-selftest"):
		hud.set_simple(false)
	toolbar._button(toolbar.get_child(0),"Game","Game view (F2)",hud.toggle_editor)
	var rec := WorldIO.latest_recovery()
	if unclean and rec != "":
		Dialogs.confirm(self, "Restore unsaved work?", "The app did not close normally last time.\nA recovery backup exists:\n%s" % rec.get_file(),
			[["Restore backup", "restore"], ["Ignore", "ignore"]], func(id):
				if id == "restore":
					_open_path(rec))
	if args.has("--wb-selftest"):
		var st: Node = load("res://tests/selftest.gd").new()
		st.set("main", self)
		add_child(st)


func _suggest_asset_root() -> void:
	# The project usually lives inside the folder with the downloaded packs.
	for base in [ProjectSettings.globalize_path("res://").get_base_dir().get_base_dir(), OS.get_executable_path().get_base_dir().get_base_dir()]:
		var d := DirAccess.open(base)
		if d == null:
			continue
		for fn in d.get_files():
			if fn.get_extension().to_lower() in ["blend", "glb", "gltf"]:
				import_dialog._set_root(base)      # also opens that folder's library
				if Catalog.assets.is_empty():
					import_dialog._on_log("Suggested asset folder (contains model files): %s — check it, then click Index / Rescan." % base, "warn")
				else:
					import_dialog._on_log("Found an existing library with %d assets for %s. Click Index / Rescan to pick up changes, or Close to start building." % [Catalog.assets.size(), base], "info")
				return


func _on_source_done(sid: String, _info: Dictionary) -> void:
	var ids := {}
	for id in Catalog.assets:
		if Catalog.assets[id].get("source_id", "") == sid:
			ids[id] = true
	AssetCache.forget(ids)
	Thumbnails.forget(ids)
	editor.world.refresh_assets(ids)


func _update_title() -> void:
	var name := editor.current_path.get_file() if editor.current_path != "" else "Untitled world"
	get_window().title = "%s%s — Lowpoly World Builder" % ["● " if editor.is_dirty() else "", name]


# --- commands ---------------------------------------------------------------------

func run_command(cmd: String) -> void:
	if cmd.begins_with("open_path:"):
		_guard_unsaved(func(): _open_path(cmd.substr(10)))
		return
	if cmd.begins_with("quality:"):
		editor.apply_quality(cmd.substr(8))
		status.show_message("Quality: %s" % cmd.substr(8), "info")
		return
	match cmd:
		"new": _guard_unsaved(func(): editor.new_world())
		"open": _guard_unsaved(func(): _show_file_dialog("open"))
		"save": save()
		"save_as": _show_file_dialog("save")
		"recovery":
			_guard_unsaved(func():
				_file_dialog.current_dir = ProjectSettings.globalize_path(WorldIO.RECOVERY_DIR)
				_show_file_dialog("open", false))
		"recovery_folder":
			WBUtil.ensure_dir(WorldIO.RECOVERY_DIR)
			OS.shell_open(ProjectSettings.globalize_path(WorldIO.RECOVERY_DIR))
		"quit": _request_quit()
		"undo": editor.undo()
		"redo": editor.redo()
		"duplicate": editor.duplicate_selected()
		"delete": editor.delete_selected()
		"select_all": editor.selection.select_all()
		"select_none": editor.selection.clear()
		"rot_left": _rotate(-1)
		"rot_right": _rotate(1)
		"raise": editor.raise_selected(editor.world.spacing)
		"lower": editor.raise_selected(-editor.world.spacing)
		"world_settings": Dialogs.world_settings(self, editor)
		"view_iso": editor.rig.view_iso()
		"view_top": editor.rig.view_top()
		"view_persp": editor.rig.set_perspective(editor.rig.ortho)
		"view_reset": editor.rig.reset_view(editor.world.world_size)
		"focus": editor.focus_selection()
		"toggle_drawer": drawer.set_collapsed(not drawer.collapsed)
		"toggle_props":
			inspector.visible = not inspector.visible
			if inspector.current_tab==0:props.visible=inspector.visible
		"map":
			map.visible = not map.visible
			Settings.set_value("map_visible",map.visible)
		"focus_mode": toggle_focus()
		"bindings": shortcut_dialog()
		"cinema": cinema.open_panel()
		"photo","glb": export_dialog(cmd)
		"help":
			help.visible = not help.visible
			Settings.set_value("show_help", help.visible)
		"renderer": Dialogs.renderer(self, editor)
		"import": UITheme.popup_fit(import_dialog)
		"rescan":
			if Indexer.start({}):
				status.show_message("Rescanning the asset folder…", "info")
		"rebuild":
			Dialogs.confirm(self, "Rebuild everything", "Re-extract every source file? Unchanged Blender conversions are reused. This can take a while.",
				[["Rebuild", "yes"]], func(id): if id == "yes": Indexer.start({"force": true}))
		"review": review_dialog.open_for("")
		"toggle_dups":
			Settings.set_value("show_duplicates", not bool(Settings.get_value("show_duplicates", false)))
			drawer.refresh()
			toolbar.sync()
		"missing": Dialogs.missing_assets(self, editor, func(): UITheme.popup_fit(import_dialog))
		"texture_folders": Dialogs.texture_folders(self, editor)
		"library_folder":
			WBUtil.ensure_dir(Settings.library_dir())
			OS.shell_open(Settings.library_dir())


func _rotate(dir: int) -> void:
	var step := editor.rotate_step() * dir
	if editor.tool == "line":
		editor.lines.turn_by(step)
	elif editor.placement.active:
		editor.placement.rotate_by(step)
		editor.placement.update_at(viewport_panel.vp_pos(viewport_panel.get_local_mouse_position()))
	else:
		editor.rotate_selected(step)


func save() -> void:
	if editor.current_path == "":
		_show_file_dialog("save")
	else:
		editor.save_world(editor.current_path)


func _worlds_dir() -> String:
	var d := OS.get_system_dir(OS.SYSTEM_DIR_DOCUMENTS).path_join("World Builder Worlds")
	WBUtil.ensure_dir(d)
	return d


func _show_file_dialog(mode: String, reset_dir: bool = true) -> void:
	_file_mode = mode
	_file_dialog.file_mode = FileDialog.FILE_MODE_SAVE_FILE if mode == "save" else FileDialog.FILE_MODE_OPEN_FILE
	_file_dialog.title = "Save world" if mode == "save" else "Open world"
	if reset_dir:
		_file_dialog.current_dir = editor.current_path.get_base_dir() if editor.current_path != "" else _worlds_dir()
	_file_dialog.current_file = (editor.current_path.get_file() if editor.current_path != "" else editor.world.world_name + ".world.json") if mode == "save" else ""
	_file_dialog.popup_centered_ratio(0.6)


func _on_file_chosen(path: String) -> void:
	if _file_mode == "save":
		if editor.save_world(path) and _after_save.is_valid():
			var cb := _after_save
			_after_save = Callable()
			cb.call()
	else:
		_open_path(path)


func _open_path(path: String) -> void:
	if cinema.mode!="":
		cinema.leave()
	var missing: Variant = editor.open_world(path)
	if missing is Array and not missing.is_empty():
		Dialogs.missing_assets(self, editor, func(): UITheme.popup_fit(import_dialog))


## Runs cb now, or after the user saves/discards unsaved changes.
func _guard_unsaved(cb: Callable) -> void:
	if not editor.is_dirty():
		cb.call()
		return
	Dialogs.confirm(self, "Unsaved changes", "Save changes to %s first?" % (editor.current_path.get_file() if editor.current_path != "" else "this world"),
		[["Save", "save"], ["Don't save", "discard"]], func(id):
			if id == "save":
				if editor.current_path != "":
					if editor.save_world(editor.current_path):
						cb.call()
				else:
					_after_save = cb
					_show_file_dialog("save")
			elif id == "discard":
				cb.call())


func _request_quit() -> void:
	if hud.phone.is_inside_tree() and hud.phone.tale.active() and hud.phone.tale.state().intro and not is_instance_valid(hud.start_screen):hud.phone.tale.save_slot()
	_guard_unsaved(func():
		if Indexer.running:
			Indexer.cancel()
		DirAccess.remove_absolute(LOCK)
		get_tree().quit())


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_CLOSE_REQUEST:
		_request_quit()


# --- keyboard ----------------------------------------------------------------------

func _typing() -> bool:
	var f := get_viewport().gui_get_focus_owner()
	return f is LineEdit or f is TextEdit or f is SpinBox


func _input(event: InputEvent) -> void:
	if hud and hud.phone.trip:return
	if cinema and cinema.wings and cinema.wings.game:return
	if story_pad.is_inside_tree() and story_pad.route(event):
		get_viewport().set_input_as_handled()
		return
	if hud.atlas.is_inside_tree() and hud.atlas.shortcut(event) and not _typing() and hud.atlas.available():
		hud.atlas.open(event is InputEventJoypadButton)
		get_viewport().set_input_as_handled()
		return
	if hud and hud.phone and hud.phone.is_inside_tree() and editor.world.city.get("citizen",false):
		if hud.phone.movie:
			if event.is_action_pressed("ui_cancel"):
				hud.phone.tale.ui.cancel()
				get_viewport().set_input_as_handled()
			return
		if cinema.expedition and cinema.expedition.cave_input(event):
			get_viewport().set_input_as_handled()
			return
		if hud.phone.tale.active() and not hud.phone.visible and not cinema.activity and event is InputEventKey and event.pressed and not event.echo and not _typing() and event.keycode in [KEY_Q,KEY_Y] and not event.ctrl_pressed:
			if event.keycode==KEY_Q:hud.phone.tale.interact()
			else:hud.phone.open("Journal")
			get_viewport().set_input_as_handled()
			return
		if (event is InputEventKey and event.pressed and not event.echo and event.keycode==KEY_P and not _typing()) or (event is InputEventJoypadButton and event.pressed and event.button_index==JOY_BUTTON_BACK):
			hud.phone.toggle()
			get_viewport().set_input_as_handled()
			return
		if hud.phone.visible:
			if event.is_action_pressed("ui_cancel"):
				hud.phone.close()
				get_viewport().set_input_as_handled()
			return
	if event is InputEventJoypadButton or event is InputEventJoypadMotion:
		if cinema.pad.receive(cinema,event):
			get_viewport().set_input_as_handled()
			return
	if cinema.activity:
		cinema.activity.handle(event)
		get_viewport().set_input_as_handled()
		return
	if event is InputEventKey and event.pressed and event.keycode==KEY_F2 and not event.echo:
		hud.toggle_editor()
		get_viewport().set_input_as_handled()
		return
	# Escape must work during a drag-and-drop, before anything else sees it.
	if event is InputEventKey and event.pressed and event.keycode == KEY_ESCAPE and not _typing():
		if cinema.mode!="" or cinema.touring:
			cinema.leave()
			get_viewport().set_input_as_handled()
		elif viewport_panel.cancel_drag():
			status.show_message("Placement cancelled.", "info")
			get_viewport().set_input_as_handled()
		elif viewport_panel.cancel_interaction():
			get_viewport().set_input_as_handled()
		elif editor.tool in ["stamp", "road", "scatter", "line", "water", "sculpt", "district", "landscape", "avenue"]:
			editor.set_tool("select")
			get_viewport().set_input_as_handled()
		elif not editor.selection.selected.is_empty():
			editor.selection.clear()
			get_viewport().set_input_as_handled()


func _process(_delta: float) -> void:
	var v := Vector2.ZERO
	if cinema.mode=="" and not _typing() and not Input.is_key_pressed(KEY_CTRL) and get_window().has_focus():
		if Input.is_physical_key_pressed(KEY_W): v.y += 1
		if Input.is_physical_key_pressed(KEY_S): v.y -= 1
		if Input.is_physical_key_pressed(KEY_A): v.x -= 1
		if Input.is_physical_key_pressed(KEY_D): v.x += 1
	editor.rig.set_pan_keys(v)


func _unhandled_key_input(event: InputEvent) -> void:
	var e := event as InputEventKey
	if e == null or not e.pressed or _typing():
		return
	if cinema.mode!="":return
	var ctrl := e.ctrl_pressed or e.meta_pressed
	var handled := true
	if e.alt_pressed and e.keycode>=KEY_1 and e.keycode<=KEY_9:
		studio.activate(str(e.keycode-KEY_0))
		get_viewport().set_input_as_handled()
		return
	if not ctrl and not e.alt_pressed:
		for key in KEYS:
			if int(bindings.get(key,KEYS[key]))==e.keycode:
				if key=="map":
					run_command(key)
				else:
					editor.set_tool(key)
				get_viewport().set_input_as_handled()
				return
	match e.keycode:
		KEY_F11: toggle_focus()
		KEY_Z when ctrl and e.shift_pressed: editor.redo()
		KEY_Z when ctrl: editor.undo()
		KEY_Y when ctrl: editor.redo()
		KEY_S when ctrl and e.shift_pressed: run_command("save_as")
		KEY_S when ctrl: save()
		KEY_O when ctrl: run_command("open")
		KEY_N when ctrl: run_command("new")
		KEY_D when ctrl: editor.duplicate_selected()
		KEY_A when ctrl: editor.selection.select_all()
		KEY_F when ctrl: drawer.focus_search()
		KEY_DELETE, KEY_BACKSPACE: editor.delete_selected()
		KEY_F: editor.focus_selection()
		KEY_R when not ctrl: _rotate(-1 if e.shift_pressed else 1)
		KEY_Q when not ctrl: editor.rig.rotate_step(-45)
		KEY_E when not ctrl: editor.rig.rotate_step(45)
		KEY_HOME: editor.rig.reset_view(editor.world.world_size)
		KEY_1: editor.rig.view_iso()
		KEY_2: editor.rig.view_top()
		KEY_3: editor.rig.set_perspective(editor.rig.ortho)
		KEY_G when not ctrl: toolbar._set_snap(not editor.world.snap)
		KEY_H when not ctrl: toolbar._set_grid_visible(not editor.world.grid_visible)
		KEY_BRACKETLEFT: toolbar.step_spacing(-1)
		KEY_BRACKETRIGHT: toolbar.step_spacing(1)
		KEY_T when not ctrl: toolbar.toggle_mode()
		KEY_TAB: drawer.set_collapsed(not drawer.collapsed)
		KEY_F1: run_command("help")
		KEY_PAGEUP when ctrl: editor.world.set_place_height(editor.world.place_height + editor.world.spacing)
		KEY_PAGEDOWN when ctrl: editor.world.set_place_height(editor.world.place_height - editor.world.spacing)
		KEY_PAGEUP: editor.raise_selected(0.05 if e.shift_pressed else editor.world.spacing)
		KEY_PAGEDOWN: editor.raise_selected(-0.05 if e.shift_pressed else -editor.world.spacing)
		KEY_LEFT, KEY_RIGHT, KEY_UP, KEY_DOWN:
			var d: Vector2 = {KEY_LEFT: Vector2(-1, 0), KEY_RIGHT: Vector2(1, 0), KEY_UP: Vector2(0, -1), KEY_DOWN: Vector2(0, 1)}[e.keycode]
			if editor.selection.selected.is_empty():
				editor.rig.pan_by(Vector2(d.x, -d.y) * 40.0)
			else:
				editor.nudge_selected(d.x, d.y)
		_: handled = false
	if handled:
		get_viewport().set_input_as_handled()

func toggle_focus() -> void:
	if focus_state.is_empty():
		focus_state.mode=get_window().mode
		for panel in [toolbar,tool_options,rail.get_parent(),inspector,drawer,status,help,map]:
			focus_state[panel]=panel.visible
			panel.hide()
		get_window().mode=Window.MODE_FULLSCREEN
		viewport_panel.grab_focus()
	else:
		get_window().mode=focus_state.mode
		for panel in focus_state:
			if panel is Control:
				panel.visible=focus_state[panel]
		focus_state.clear()
		_apply_drawer_height.call_deferred()


func shortcut_dialog() -> void:
	var dialog:=AcceptDialog.new()
	dialog.title="Tool shortcuts"
	var list:=VBoxContainer.new()
	dialog.add_child(list)
	var boxes: Dictionary={}
	var available: Array=KEYS.values()+[KEY_O,KEY_X,KEY_Y,KEY_Z,KEY_F2,KEY_F3,KEY_F4,KEY_F5,KEY_F6,KEY_F7,KEY_F8,KEY_F9,KEY_F10]
	for key in KEYS:
		var choice:=OptionButton.new()
		for code in available:
			choice.add_item(OS.get_keycode_string(code),code)
		choice.select(available.find(int(bindings.get(key,KEYS[key]))))
		choice.item_selected.connect(func(_idx):
			var code:=choice.get_selected_id()
			var old:=int(bindings.get(key,KEYS[key]))
			for other in KEYS:
				if other!=key and int(bindings.get(other,KEYS[other]))==code:
					bindings[other]=old
					boxes[other].select(available.find(old))
			bindings[key]=code
			Settings.set_value("tool_keys",bindings.duplicate()))
		boxes[key]=choice
		Dialogs._row(list,key.capitalize(),choice)
	var reset:=Button.new()
	reset.text="Restore defaults"
	reset.pressed.connect(func():
		bindings=KEYS.duplicate()
		for key in KEYS:
			boxes[key].select(available.find(KEYS[key]))
		Settings.set_value("tool_keys",bindings.duplicate()))
	list.add_child(reset)
	add_child(dialog)
	dialog.visibility_changed.connect(func(): if not dialog.visible: dialog.queue_free())
	dialog.popup_centered(Vector2i(340,430))

func export_dialog(kind: String) -> void:
	var picker:=FileDialog.new()
	picker.access=FileDialog.ACCESS_FILESYSTEM
	picker.use_native_dialog=true
	picker.file_mode=FileDialog.FILE_MODE_SAVE_FILE
	var suffix:=".png" if kind=="photo" else ".glb"
	picker.filters=PackedStringArray(["*"+suffix])
	picker.current_file=editor.world.world_name.validate_filename()+suffix
	add_child(picker)
	picker.canceled.connect(picker.queue_free)
	picker.file_selected.connect(func(path:String):
		picker.queue_free()
		if not path.to_lower().ends_with(suffix):path+=suffix
		var err:Error
		if kind=="photo":err=await cinema.photo(path)
		else:err=preload("res://scripts/world/city_export.gd").write(editor,path)
		if err==OK:editor.message.emit("Saved "+path,"info")
		elif err==ERR_UNAVAILABLE:editor.message.emit("Some visible models are missing or still loading.","error")
		else:editor.message.emit("Export failed. "+error_string(err),"error"))
	picker.popup_centered_ratio(0.75)

func toggle_play() -> void:
	if not hud.advanced and not life.started:
		cinema.cycle=true
	life.set_running(not life.running)
	play_button.text="Pause" if life.running else "Play"
	cinema.paused=not life.running
	editor.world.water_view.paused=not life.running
