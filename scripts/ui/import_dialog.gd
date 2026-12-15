class_name ImportDialog
extends AcceptDialog
## Asset folder, library folder, Blender executable, and indexing with progress
## and a readable log. Indexing runs in the background; this window can be closed.

var _root: LineEdit
var _lib: LineEdit
var _lib_auto: CheckBox
var _blender: OptionButton
var _blender_path: LineEdit
var _blender_info: Label
var _parallel: SpinBox
var _progress: ProgressBar
var _progress_text: Label
var _log: RichTextLabel
var _start: Button
var _rebuild: Button
var _cancel: Button
var _installs: Array = []
var _fd: FileDialog
var _fd_target := ""


func _ready() -> void:
	title = "Assets: folder, Blender, indexing"
	ok_button_text = "Close"
	min_size = Vector2i(860, 620)
	var v := VBoxContainer.new()
	add_child(v)
	v.add_child(UITheme.header("Asset folder (your downloaded packs; never modified)"))
	var r1 := HBoxContainer.new()
	v.add_child(r1)
	_root = LineEdit.new()
	_root.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_root.text = Settings.asset_root()
	_root.text_submitted.connect(func(t): _set_root(t))
	_root.focus_exited.connect(func(): if _root.text != Settings.asset_root(): _set_root(_root.text))
	r1.add_child(_root)
	_btn(r1, "Browse…", func(): _browse("root", FileDialog.FILE_MODE_OPEN_DIR))
	v.add_child(UITheme.header("Library folder (converted models, thumbnails, metadata)"))
	var r2 := HBoxContainer.new()
	v.add_child(r2)
	_lib_auto = CheckBox.new()
	_lib_auto.text = "Automatic (<asset folder>/_WorldBuilderLibrary)"
	_lib_auto.button_pressed = String(Settings.get_value("library_dir", "")) == ""
	_lib_auto.toggled.connect(func(on):
		Settings.set_value("library_dir", "" if on else Settings.library_dir())
		_sync())
	r2.add_child(_lib_auto)
	_lib = LineEdit.new()
	_lib.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_lib.text_submitted.connect(func(t):
		Settings.set_value("library_dir", t.strip_edges())
		Catalog.open_library(Settings.library_dir())
		_sync())
	r2.add_child(_lib)
	_btn(r2, "Browse…", func(): _browse("lib", FileDialog.FILE_MODE_OPEN_DIR))
	v.add_child(UITheme.header("Blender (converts .blend files to glTF; required for .blend sources)"))
	var r3 := HBoxContainer.new()
	v.add_child(r3)
	_blender = OptionButton.new()
	_blender.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_blender.item_selected.connect(func(i):
		if i < _installs.size():
			Settings.set_value("blender_path", _installs[i]["path"])
			_sync())
	r3.add_child(_blender)
	_btn(r3, "Detect", func(): _detect())
	_btn(r3, "Browse…", func(): _browse("blender", FileDialog.FILE_MODE_OPEN_FILE))
	_blender_path = LineEdit.new()
	_blender_path.editable = false
	v.add_child(_blender_path)
	_blender_info = Label.new()
	_blender_info.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	v.add_child(_blender_info)
	var r4 := HBoxContainer.new()
	v.add_child(r4)
	var pl := Label.new()
	pl.text = "Parallel Blender conversions"
	r4.add_child(pl)
	_parallel = SpinBox.new()
	_parallel.min_value = 1
	_parallel.max_value = 8
	_parallel.value = int(Settings.get_value("parallel_conversions", 3))
	_parallel.value_changed.connect(func(x): Settings.set_value("parallel_conversions", int(x)))
	r4.add_child(_parallel)
	var sp := Control.new()
	sp.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	r4.add_child(sp)
	_start = _btn(r4, "Index / Rescan", func(): _run(false))
	_start.tooltip_text = "Find new and changed files; unchanged files are reused from the cache"
	_rebuild = _btn(r4, "Rebuild everything", func(): _run(true))
	_rebuild.tooltip_text = "Re-extract every source (keeps converted .glb files unless the source changed)"
	_cancel = _btn(r4, "Cancel", func(): Indexer.cancel())
	_progress = ProgressBar.new()
	_progress.max_value = 1.0
	_progress.custom_minimum_size.y = 18
	v.add_child(_progress)
	_progress_text = Label.new()
	_progress_text.clip_text = true
	v.add_child(_progress_text)
	_log = RichTextLabel.new()
	_log.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_log.custom_minimum_size.y = 220
	_log.scroll_following = true
	_log.selection_enabled = true
	_log.bbcode_enabled = true
	v.add_child(_log)
	_fd = FileDialog.new()
	_fd.access = FileDialog.ACCESS_FILESYSTEM
	_fd.use_native_dialog = true
	_fd.dir_selected.connect(_on_path)
	_fd.file_selected.connect(_on_path)
	add_child(_fd)
	Indexer.progress.connect(func(f, t):
		_progress.value = f
		_progress_text.text = t)
	Indexer.log_line.connect(_on_log)
	Indexer.finished.connect(func(_s): _sync())
	_detect()
	_sync()


func _btn(parent: Control, text: String, cb: Callable) -> Button:
	var b := Button.new()
	b.text = text
	b.pressed.connect(cb)
	parent.add_child(b)
	return b


func _on_log(text: String, level: String) -> void:
	var col := "#ff6a5a" if level == "error" else ("#f0a83a" if level == "warn" else "#e3e6ea")
	_log.append_text("[color=%s]%s[/color]\n" % [col, text.replace("[", "[lb]")])


func _detect() -> void:
	_installs = BlenderBridge.detect_installs(String(Settings.get_value("blender_path", "")))
	_blender.clear()
	var current := String(Settings.get_value("blender_path", ""))
	for i in _installs.size():
		var it: Dictionary = _installs[i]
		_blender.add_item("Blender %s  —  %s" % [BlenderBridge.version_text(it["version"]), it["path"]])
		if WBUtil.norm_path(it["path"]).to_lower() == WBUtil.norm_path(current).to_lower():
			_blender.select(i)
	if current == "" and not _installs.is_empty():
		Settings.set_value("blender_path", _installs[0]["path"])
		_blender.select(0)
	if _installs.is_empty():
		_blender.add_item("Blender not found — use Browse…")
	_sync()


func _sync() -> void:
	var bp := String(Settings.get_value("blender_path", ""))
	_blender_path.text = bp
	if bp == "":
		_blender_info.text = "No Blender selected. Only .glb/.gltf sources can be indexed; .blend files are listed as needing Blender."
		_blender_info.add_theme_color_override("font_color", UITheme.ACCENT)
	else:
		var v := BlenderBridge.get_version(bp)
		if v.is_empty():
			_blender_info.text = "This file did not respond like Blender (blender --version failed)."
			_blender_info.add_theme_color_override("font_color", UITheme.BAD)
		else:
			var ok := BlenderBridge._vcmp(v, [3, 6]) >= 0
			_blender_info.text = "Blender %s found. %s" % [BlenderBridge.version_text(v),
				"Compatible (3.6 or newer recommended; files saved by Blender 5.x need 5.x)." if ok else "Older than 3.6: files saved by newer Blender may not open."]
			_blender_info.add_theme_color_override("font_color", UITheme.OK if ok else UITheme.ACCENT)
	_lib.text = Settings.library_dir()
	_lib.editable = not _lib_auto.button_pressed
	_start.disabled = Indexer.running
	_rebuild.disabled = Indexer.running
	_cancel.disabled = not Indexer.running


func _set_root(path: String) -> void:
	path = WBUtil.norm_path(path.strip_edges())
	if path == "" or not DirAccess.dir_exists_absolute(path):
		_on_log("Folder not found: %s" % path, "error")
		return
	Settings.set_value("asset_root", path)
	_root.text = path
	Catalog.open_library(Settings.library_dir())
	_on_log("Asset folder set to %s" % path, "info")
	_sync()


func _browse(target: String, mode: int) -> void:
	_fd_target = target
	_fd.file_mode = mode
	_fd.filters = PackedStringArray(["blender.exe ; Blender", "*.exe ; Programs"]) if target == "blender" else PackedStringArray()
	_fd.title = {"root": "Choose the asset folder", "lib": "Choose the library folder", "blender": "Choose blender.exe"}[target]
	_fd.popup_centered_ratio(0.6)


func _on_path(p: String) -> void:
	match _fd_target:
		"root":
			_set_root(p)
		"lib":
			_lib_auto.set_pressed_no_signal(false)
			Settings.set_value("library_dir", WBUtil.norm_path(p))
			Catalog.open_library(Settings.library_dir())
			_sync()
		"blender":
			Settings.set_value("blender_path", WBUtil.norm_path(p))
			_detect()


func _run(force: bool) -> void:
	if Settings.asset_root() == "":
		_on_log("Choose the asset folder first.", "error")
		return
	if Indexer.start({"force": force}):
		_on_log("Indexing started%s…" % (" (rebuild)" if force else ""), "info")
	_sync()
