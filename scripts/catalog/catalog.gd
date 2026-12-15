extends Node
## The asset catalog (autoload: Catalog). Stores sources and logical assets in
## <library>/catalog.json and user corrections in <library>/overrides.json.
## <library>/labels.json holds automatic labels (names, categories and tags read
## from thumbnails). They sit between the two: they replace the importer's
## guesses, and any correction the user makes still wins over them.
##
## Asset ids: "<source path relative to the asset folder, no extension>::<group key>"
## e.g. "LowpolyVehicleMegaPack/Cars::Car_001". They never depend on drawer order.

signal catalog_changed
signal asset_changed(asset_id: String)

const FORMAT := 2
const CityParts = preload("res://scripts/world/city_parts.gd")

var building_names: Dictionary = WBUtil.read_json("res://data/building_names.json", {})
var library_dir := ""
var sources: Dictionary = {}     # source_id -> source info
var local_models:Dictionary={}
var assets: Dictionary = {}      # asset_id -> entry
var aliases: Dictionary = {}     # duplicate source id -> canonical source id
var labels: Dictionary = {}      # asset_id -> {name, category, tags, ...} (labels.json)
var rules: ImportRules

## Drawer list of a small hand-picked set (rules key "starter").
const STARTER := "Starter"
var overrides: Dictionary = {"sources": {}, "assets": {}}
var _sorted_ids: Array = []
var _dirty_sort := true


func _ready() -> void:
	open_library(Settings.library_dir())


func open_library(dir: String) -> void:
	library_dir = dir
	sources = {}
	assets = {}
	aliases = {}
	var d: Variant = WBUtil.read_json(dir.path_join("catalog.json"), {})
	if d is Dictionary and int(d.get("format", 0)) == FORMAT:
		sources = d.get("sources", {})
		assets = d.get("assets", {})
		aliases = d.get("aliases", {})
	local_models=WBUtil.read_json(dir.path_join("neighborhood/index.json"),{})
	assets.merge(local_models)
	var o: Variant = WBUtil.read_json(dir.path_join("overrides.json"), {})
	overrides = o if o is Dictionary else {}
	if not overrides.has("sources"):
		overrides["sources"] = {}
	if not overrides.has("assets"):
		overrides["assets"] = {}
	var lb: Variant = WBUtil.read_json(dir.path_join("labels.json"), {})
	labels = lb.get("assets", {}) if lb is Dictionary and lb.get("assets") is Dictionary else {}
	rules = ImportRules.load_rules(dir)
	_invalidate()
	catalog_changed.emit()


func save_catalog() -> void:
	var indexed:=assets.duplicate()
	for id in local_models:
		indexed.erase(id)
	WBUtil.write_json(library_dir.path_join("catalog.json"),
		{"format": FORMAT, "app_version": WBUtil.APP_VERSION, "saved": WBUtil.now_iso(),
		"sources": sources, "assets": indexed, "aliases": aliases}, false)


func save_overrides() -> void:
	WBUtil.write_json(library_dir.path_join("overrides.json"), overrides)


## Replace all assets of one source (called by the indexer, main thread).
func update_source(source_id: String, info: Dictionary, entries: Array) -> void:
	for id in assets.keys():
		if assets[id].get("source_id", "") == source_id:
			assets.erase(id)
	for e in entries:
		assets[e["id"]] = e
	sources[source_id] = info
	_invalidate()
	catalog_changed.emit()


func set_source_info(source_id: String, info: Dictionary) -> void:
	sources[source_id] = info
	catalog_changed.emit()


func remove_source(source_id: String) -> void:
	sources.erase(source_id)
	for id in assets.keys():
		if assets[id].get("source_id", "") == source_id:
			assets.erase(id)
	_invalidate()
	catalog_changed.emit()


# --- lookups ---------------------------------------------------------------

func has_asset(asset_id: String) -> bool:
	return resolve_id(asset_id) != ""


## Resolves an id, following duplicate-file aliases and moved files (same file
## name + group key elsewhere in the folder). Returns "" when unknown.
func resolve_id(asset_id: String) -> String:
	if assets.has(asset_id) or not CityParts.entry(asset_id).is_empty():
		return asset_id
	var parts := asset_id.split("::", true, 1)
	if parts.size() != 2:
		return ""
	var sid := parts[0]
	if aliases.has(sid):
		var alt: String = aliases[sid] + "::" + parts[1]
		if assets.has(alt):
			return alt
	# Moved within the asset folder: match by file stem + group key.
	var stem := sid.get_file()
	for s in sources:
		if String(s).get_file() == stem:
			var cand: String = s + "::" + parts[1]
			if assets.has(cand):
				return cand
	return ""


## Entry merged with user corrections (read-only; cached). Empty dictionary when unknown.
func get_asset(asset_id: String) -> Dictionary:
	if _merged.has(asset_id):
		return _merged[asset_id]
	var id := resolve_id(asset_id)
	if id == "":
		return {}
	if id.begins_with("@site/"):
		return CityParts.entry(id)
	var e: Dictionary = assets[id].duplicate()
	var lb: Dictionary = labels.get(id, {})
	if not lb.is_empty():
		e["source_name"] = e.get("name", "")
		for k in lb:
			if k == "tags":
				var tags: Array = (e.get("tags", []) as Array).duplicate()
				for t in lb["tags"]:
					if not tags.has(t):
						tags.append(t)
				e["tags"] = tags
			else:
				e[k] = lb[k]
	# Keep source IDs stable and give explicit user corrections precedence.
	if building_names.has(id) and not lb.has("name"):
		e.source_name = e.name
		e.merge(building_names[id], true)
	var ov: Dictionary = overrides["assets"].get(id, {})
	for k in ov:
		e[k] = ov[k]
	if not ov.has("layer"):
		e["layer"] = ImportRules.default_layer(e.get("category", ""))
	_merged[asset_id] = e
	return e


var _merged := {}


func _invalidate() -> void:
	_merged.clear()
	_dirty_sort = true


func set_asset_override(asset_id: String, key: String, value: Variant) -> void:
	var id := resolve_id(asset_id)
	if id == "":
		return
	if not overrides["assets"].has(id):
		overrides["assets"][id] = {}
	if value == null:
		overrides["assets"][id].erase(key)
	else:
		overrides["assets"][id][key] = value
	save_overrides()
	_invalidate()
	asset_changed.emit(id)


func source_overrides(source_id: String) -> Dictionary:
	return overrides["sources"].get(source_id, {})


func set_source_overrides(source_id: String, ov: Dictionary) -> void:
	overrides["sources"][source_id] = ov
	save_overrides()


func scene_path(entry: Dictionary) -> String:
	return library_dir.path_join(String(entry.get("scene", "")))


func thumb_path(entry: Dictionary) -> String:
	return library_dir.path_join(String(entry.get("thumb", "")))


func tex_dir(entry: Dictionary) -> String:
	return library_dir.path_join(String(entry.get("tex_dir", "")))


# --- browsing --------------------------------------------------------------

func categories() -> Array:
	# The rules' category_order (data/import_rules.json), else the built-in one.
	var order: Array = ["Buildings", "Roads", "Terrain", "Nature", "Vehicles", "Furniture", "Props",
		"Food", "Weapons", "Military", "Characters", "Prefabs", "Uncategorized"]
	if rules != null and not rules.category_order.is_empty():
		order = rules.category_order.duplicate()
		if not order.has("Uncategorized"):
			order.append("Uncategorized")
	for id in assets:
		var c: String = get_asset(id).get("category", "Uncategorized")
		if not order.has(c):
			order.insert(order.size() - 1, c)
	return order


func packs() -> Array:
	var out := {}
	for id in assets:
		out[assets[id].get("pack", "")] = true
	var arr: Array = out.keys()
	arr.sort_custom(func(a, b): return String(a).naturalnocasecmp_to(String(b)) < 0)
	return arr


func category_counts(show_duplicates: bool) -> Dictionary:
	var counts := {}
	for id in assets:
		var e: Dictionary = assets[id]
		if not show_duplicates and e.get("duplicate", false):
			continue
		if e.get("unavailable", false):
			continue
		var c: String = get_asset(id).get("category", "Uncategorized")
		counts[c] = counts.get(c, 0) + 1
	return counts


func _ensure_sorted() -> void:
	if not _dirty_sort:
		return
	_sorted_ids = assets.keys()
	_sorted_ids.sort_custom(func(a, b):
		var ea: Dictionary = assets[a]
		var eb: Dictionary = assets[b]
		var pa := String(ea.get("pack", ""))
		var pb := String(eb.get("pack", ""))
		if pa != pb:
			return pa.naturalnocasecmp_to(pb) < 0
		return String(ea.get("sort_key", a)).naturalnocasecmp_to(String(eb.get("sort_key", b))) < 0)
	_dirty_sort = false


## Filtered, ordered ids. category: "" = all, "Favorites", "Recent", or a category name.
func query(text: String, category: String, pack: String, show_duplicates: bool) -> Array:
	_ensure_sorted()
	var words := text.to_lower().split(" ", false)
	var base: Array
	if category == "Recent":
		base = (Settings.get_value("recents", []) as Array).filter(func(i): return has_asset(i))
	elif category == "Favorites":
		base = (Settings.get_value("favorites", []) as Array).filter(func(i): return has_asset(i))
	elif category == STARTER:
		base = starter_ids()
	else:
		base = _sorted_ids
	var virtual := category in ["Recent", "Favorites", STARTER]
	var out := []
	for id in base:
		var e := get_asset(id)
		if e.is_empty() or e.get("unavailable", false):
			continue
		if not show_duplicates and e.get("duplicate", false) and category != "Recent" and category != "Favorites":
			continue
		if category != "" and not virtual and e.get("category", "") != category:
			continue
		if pack != "" and e.get("pack", "") != pack:
			continue
		if not words.is_empty():
			var hay := (String(e.get("name", "")) + " " + " ".join(e.get("tags", [])) + " " + String(e.get("category", "")) + " " + String(e.get("pack", "")) + " " + String(e.get("source_name", ""))).to_lower()
			var ok := true
			for w in words:
				if not hay.contains(w):
					ok = false
					break
			if not ok:
				continue
		out.append(e["id"])
	return out


func asset_count() -> int:
	return assets.size()


## The rules' "starter" set: {label, packs (globs), categories, tags}.
func starter_rule() -> Dictionary:
	if rules == null:
		return {}
	var s: Variant = rules.data.get("starter", {})
	return s if s is Dictionary else {}


func starter_label() -> String:
	return String(starter_rule().get("label", "Starter set"))


## Assets of the starter set, grouped in the order of its categories (assets
## that are only in it through a tag come last), then in drawer order.
func starter_ids() -> Array:
	var rule := starter_rule()
	var pack_globs: Array = rule.get("packs", [])
	var cats: Array = rule.get("categories", [])
	var tags: Array = rule.get("tags", [])
	if pack_globs.is_empty() or (cats.is_empty() and tags.is_empty()):
		return []
	_ensure_sorted()
	var buckets := []
	for _i in cats.size() + 1:
		buckets.append([])
	for id in _sorted_ids:
		var e := get_asset(id)
		var p := String(e.get("pack", ""))
		if not pack_globs.any(func(g): return p.matchn(String(g))):
			continue
		var ci := cats.find(String(e.get("category", "")))
		if ci < 0:
			var et: Array = e.get("tags", [])
			if not tags.any(func(t): return et.has(t)):
				continue
			ci = cats.size()
		buckets[ci].append(id)
	var out := []
	for b in buckets:
		out.append_array(b)
	return out
