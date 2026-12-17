class_name WorldIO
extends RefCounted
## World files: readable, versioned JSON (*.world.json). They store references
## to assets (stable id + source file + group key + name), never asset data.
## Objects whose asset cannot be found are loaded as red placeholders and their
## records are written back unchanged on save, so nothing is lost silently.

const FORMAT := "lowpoly-world-builder/world"
const VERSION := 1
const EXT := "world.json"
const RECOVERY_DIR := "user://recovery"
const RECOVERY_KEEP := 6


static func serialize(world: BuilderWorld, camera: CameraRig) -> Dictionary:
	return {
		"format": FORMAT,
		"version": VERSION,
		"app_version": WBUtil.APP_VERSION,
		"name": world.world_name,
		"saved": WBUtil.now_iso(),
		"asset_root_hint": Settings.asset_root(),
		"grid": {
			"spacing": world.spacing,
			"origin": [world.grid_origin.x, world.grid_origin.y],
			"snap": world.snap,
			"visible": world.grid_visible,
			"placement_height": world.place_height,
			"rotation_step": float(Settings.get_value("rotation_step", 90.0)),
		},
		"world": {"size": [world.world_size.x, world.world_size.y], "overlap_mode": world.overlap_mode},
		"ground": world.ground,
		"cover": world.cover_png,
		"city": world.city,
		"water": world.water.to_dict(),
		"terrain": world.terrain.to_dict(),
		"camera": camera.to_dict() if camera else {},
		"objects": world.all_records(),
	}


static func save(path: String, world: BuilderWorld, camera: CameraRig) -> Error:
	var data := serialize(world, camera)
	var err := WBUtil.write_json(path, data)
	if err != OK:
		return err
	# Verify: read back and compare object count.
	var back: Variant = WBUtil.read_json(path, null)
	if not (back is Dictionary) or (back["objects"] as Array).size() != (data["objects"] as Array).size():
		return ERR_FILE_CORRUPT
	return OK


## Returns {ok, error, data}.
static func read(path: String) -> Dictionary:
	if not FileAccess.file_exists(path):
		return {"ok": false, "error": "File not found: %s" % path}
	var txt := FileAccess.get_file_as_string(path)
	var json := JSON.new()
	if json.parse(txt) != OK:
		return {"ok": false, "error": "Not valid JSON (line %d: %s)" % [json.get_error_line(), json.get_error_message()]}
	var d: Variant = json.data
	if not (d is Dictionary) or String(d.get("format", "")) != FORMAT:
		return {"ok": false, "error": "This is not a World Builder world file."}
	if int(d.get("version", 0)) > VERSION:
		return {"ok": false, "error": "This world was saved by a newer version (format %d)." % int(d["version"])}
	return {"ok": true, "data": _migrate(d)}


static func _migrate(d: Dictionary) -> Dictionary:
	# Version 1 is current; future migrations go here.
	if not d.has("objects"):
		d["objects"] = []
	preload("res://scripts/world/avalon_layout.gd").upgrade(d)
	preload("res://scripts/world/nightlife_layout.gd").place(d,ResourceLoader.exists("res://scenes/landmarks/Mile.res"))
	return d


## Applies loaded data to the world. Returns the list of missing asset ids.
static func apply(d: Dictionary, world: BuilderWorld, camera: CameraRig) -> Array:
	world.clear_world()
	world.world_name = String(d.get("name", "Untitled world"))
	var g: Dictionary = d.get("grid", {})
	var o: Array = g.get("origin", [0, 0])
	world.set_grid(float(g.get("spacing", 1.0)), Vector2(o[0], o[1]), bool(g.get("snap", true)), bool(g.get("visible", true)))
	world.place_height = float(g.get("placement_height", 0.0))
	var w: Dictionary = d.get("world", {})
	var s: Array = w.get("size", [200, 200])
	world.overlap_mode = String(w.get("overlap_mode", "same_layer"))
	world.set_world_size(Vector2(s[0], s[1]))
	world.set_place_height(world.place_height)
	var gr: Variant = d.get("ground", {})
	world.city=d.get("city",{}) if d.get("city") is Dictionary else {}
	world.cover_png=String(d.get("cover",""))
	world.set_ground(gr if gr is Dictionary else {})
	var te: Variant = d.get("terrain", {})
	world.terrain.from_dict(te if te is Dictionary else {}, maxf(world.world_size.x, world.world_size.y))
	var wa: Variant = d.get("water", {})
	world.water.from_dict(wa if wa is Dictionary else {}, maxf(world.world_size.x, world.world_size.y))
	world.set_water_settings(world.water.settings)
	if camera:
		camera.from_dict(d.get("camera", {}))
	var recs: Array = d.get("objects", [])
	# Resolve references: id first, then by source file + group key, then by name.
	# A uid that is missing or repeats in the file gets a new one, so a repeat
	# loads as its own object instead of overwriting the earlier one.
	var used := {}
	for r in recs:
		var a: Variant = r.get("asset", {})
		if a is String:
			r["asset"] = {"id": a}
			a = r["asset"]
		var id := String(a.get("id", ""))
		if Catalog.resolve_id(id) == "":
			var alt := _find_alternative(a)
			if alt != "":
				a["id"] = alt
		var uid := String(r.get("uid", ""))
		if uid == "" or used.has(uid):
			r["uid"] = world.new_uid()
		used[String(r["uid"])] = true
	world.apply_records(recs)
	var missing := {}
	for obj in world.missing_objects():
		missing[obj.asset_id] = true
	return missing.keys()


static func _find_alternative(a: Dictionary) -> String:
	var group := String(a.get("group", ""))
	var src := String(a.get("source", ""))
	if group != "" and src != "":
		var stem := src.get_file().get_basename()
		for id in Catalog.assets:
			var e: Dictionary = Catalog.assets[id]
			if String(e.get("group_key", "")) == group and String(e.get("source", "")).get_file().get_basename() == stem:
				return id
	return ""


# --- recovery --------------------------------------------------------------

static func write_recovery(world: BuilderWorld, camera: CameraRig, current_path: String) -> String:
	WBUtil.ensure_dir(RECOVERY_DIR)
	var d := serialize(world, camera)
	d["recovery_of"] = current_path
	var stamp := Time.get_datetime_string_from_system().replace(":", "-").replace("T", "_")
	var path := RECOVERY_DIR.path_join("recovery_%s.%s" % [stamp, EXT])
	WBUtil.write_json(path, d)
	_prune_recovery()
	return path


static func _prune_recovery() -> void:
	var files := list_recovery()
	while files.size() > RECOVERY_KEEP:
		DirAccess.remove_absolute(RECOVERY_DIR.path_join(files.pop_front()))


## Recovery file names, oldest first.
static func list_recovery() -> Array:
	var d := DirAccess.open(RECOVERY_DIR)
	if d == null:
		return []
	var out: Array = Array(d.get_files()).filter(func(f): return String(f).ends_with("." + EXT))
	out.sort()
	return out


static func latest_recovery() -> String:
	var files := list_recovery()
	return RECOVERY_DIR.path_join(files.back()) if not files.is_empty() else ""
