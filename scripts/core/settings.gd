extends Node
## Persistent application settings (user://settings.json). Autoload: Settings.

signal changed(key: String)

const DEFAULT_PATH := "user://settings.json"
var PATH := DEFAULT_PATH
const LIBRARY_DIRNAME := "_WorldBuilderLibrary"

var data := {
	"asset_root": "",
	"library_dir": "",          # "" = automatic: <asset_root>/_WorldBuilderLibrary
	"blender_path": "",
	"parallel_conversions": 3,
	"quality": "medium",        # low | medium | high
	"renderer": "",             # "" = project default; "gl_compatibility" for weak GPUs
	"favorites": [],
	"recents": [],
	"thumb_size": 96,
	"drawer_height": 260,
	"drawer_collapsed": false,
	"show_duplicates": false,
	"recent_worlds": [],
	"last_world": "",
	"autosave_minutes": 3.0,
	"show_help": true,
	"grid_spacing": 1.0,
	"rotation_step": 90.0,
	"overlap_mode": "same_layer",
}


func _ready() -> void:
	load_settings()


func load_settings() -> void:
	# Command-line overrides (after --): --settings <file> uses another settings
	# file (tests); --asset-root / --library / --blender override for this run.
	var args := OS.get_cmdline_user_args()
	var overrides := {}
	for i in args.size() - 1:
		match args[i]:
			"--settings": PATH = args[i + 1]
			"--asset-root": overrides["asset_root"] = args[i + 1]
			"--library": overrides["library_dir"] = args[i + 1]
			"--blender": overrides["blender_path"] = args[i + 1]
	var loaded: Variant = WBUtil.read_json(PATH, {})
	if loaded is Dictionary:
		for k in loaded:
			data[k] = loaded[k]
	for k in overrides:
		data[k] = overrides[k]


func save_settings() -> void:
	WBUtil.write_json(PATH, data)


func get_value(key: String, fallback: Variant = null) -> Variant:
	return data.get(key, fallback)


func set_value(key: String, value: Variant, persist: bool = true) -> void:
	data[key] = value
	if persist:
		save_settings()
	changed.emit(key)


func asset_root() -> String:
	return String(data.get("asset_root", ""))


func library_dir() -> String:
	var lib := String(data.get("library_dir", ""))
	if lib != "":
		return WBUtil.norm_path(lib)
	var root := asset_root()
	if root == "":
		return WBUtil.norm_path(ProjectSettings.globalize_path("user://library"))
	return WBUtil.norm_path(root.path_join(LIBRARY_DIRNAME))


# --- favorites / recents ---------------------------------------------------

func is_favorite(asset_id: String) -> bool:
	return (data["favorites"] as Array).has(asset_id)


func toggle_favorite(asset_id: String) -> void:
	var favs: Array = data["favorites"]
	if favs.has(asset_id):
		favs.erase(asset_id)
	else:
		favs.append(asset_id)
	set_value("favorites", favs)


func push_recent(asset_id: String) -> void:
	var rec: Array = data["recents"]
	rec.erase(asset_id)
	rec.push_front(asset_id)
	while rec.size() > 40:
		rec.pop_back()
	set_value("recents", rec)


func push_recent_world(path: String) -> void:
	var rec: Array = data["recent_worlds"]
	rec.erase(path)
	rec.push_front(path)
	while rec.size() > 10:
		rec.pop_back()
	data["last_world"] = path
	set_value("recent_worlds", rec)
