class_name AssetScanner
extends RefCounted
## Recursively discovers model files under the asset folder, hashes them (cached),
## detects byte-identical duplicates and pairs <name>.blend with <name>.glb.
##
## A "source" is one logical model file. Its id is the path relative to the asset
## folder without extension ("LowpolyVehicleMegaPack/Cars"), so asset ids stay the
## same whether the .blend or the .glb copy is used, and when the folder is moved.

const MODEL_EXTS := ["blend", "glb", "gltf"]
const SKIP_DIR_NAMES := [".godot", ".git", ".import", "__pycache__", "_WorldBuilderLibrary"]


static func scan(root: String, library_dir: String, hash_cache: Dictionary, log_cb: Callable = Callable()) -> Array:
	var files: Array = []
	_walk(WBUtil.norm_path(root), WBUtil.norm_path(root), WBUtil.norm_path(library_dir), files)
	files.sort_custom(func(a, b): return a["rel"].naturalnocasecmp_to(b["rel"]) < 0)
	# Hash (cached by rel path + size + mtime)
	for f in files:
		var key: String = f["rel"]
		var c: Dictionary = hash_cache.get(key, {})
		if c.get("size", -1) == f["size"] and c.get("mtime", -1) == f["mtime"] and c.has("md5"):
			f["md5"] = c["md5"]
		else:
			if log_cb.is_valid():
				log_cb.call("Hashing %s" % key)
			f["md5"] = WBUtil.file_md5(f["abs"])
			hash_cache[key] = {"size": f["size"], "mtime": f["mtime"], "md5": f["md5"]}
	return _build_sources(files)


static func _walk(dir: String, root: String, library_dir: String, out: Array) -> void:
	var d := DirAccess.open(dir)
	if d == null:
		return
	# Never index our own project, library, or folders marked with .wbignore
	if d.file_exists("project.godot") or d.file_exists(".wbignore"):
		return
	if library_dir != "" and dir.to_lower() == library_dir.to_lower():
		return
	d.include_hidden = false
	d.list_dir_begin()
	var name := d.get_next()
	while name != "":
		var full := dir.path_join(name)
		if d.current_is_dir():
			if not SKIP_DIR_NAMES.has(name):
				_walk(full, root, library_dir, out)
		else:
			var ext := name.get_extension().to_lower()
			if MODEL_EXTS.has(ext):
				out.append({
					"abs": full,
					"rel": WBUtil.rel_path(full, root),
					"ext": ext,
					"size": _size_of(full),
					"mtime": FileAccess.get_modified_time(full),
				})
		name = d.get_next()
	d.list_dir_end()


static func _size_of(path: String) -> int:
	var f := FileAccess.open(path, FileAccess.READ)
	return f.get_length() if f else 0


## Group files into sources: pair formats by stem, then mark duplicate content.
static func _build_sources(files: Array) -> Array:
	var by_id := {}
	for f in files:
		var sid: String = f["rel"].get_basename()
		if not by_id.has(sid):
			by_id[sid] = {"id": sid, "files": {}, "duplicate_of": ""}
		by_id[sid]["files"][f["ext"]] = f
	var sources: Array = by_id.values()
	sources.sort_custom(func(a, b): return _rank(a["id"]) < _rank(b["id"]) or (_rank(a["id"]) == _rank(b["id"]) and a["id"].naturalnocasecmp_to(b["id"]) < 0))
	# Duplicate detection: any file hash already owned by an earlier (canonical) source.
	var owner_by_hash := {}
	for s in sources:
		for ext in s["files"]:
			var h: String = s["files"][ext]["md5"]
			if h != "" and owner_by_hash.has(h) and owner_by_hash[h] != s["id"]:
				s["duplicate_of"] = owner_by_hash[h]
		if s["duplicate_of"] == "":
			for ext in s["files"]:
				var h2: String = s["files"][ext]["md5"]
				if h2 != "" and not owner_by_hash.has(h2):
					owner_by_hash[h2] = s["id"]
	sources.sort_custom(func(a, b): return a["id"].naturalnocasecmp_to(b["id"]) < 0)
	return sources


## Lower rank = preferred canonical copy: shallow paths without "(1)"-style copy markers.
static func _rank(sid: String) -> int:
	var r := sid.count("/") * 10
	if RegEx.create_from_string("\\(\\d+\\)").search(sid):
		r += 100
	return r


## Choose which file of a source to use. Prefer .blend when Blender is available
## (it carries collection data), otherwise the GLB/glTF.
static func choose_file(source: Dictionary, blender_available: bool) -> Dictionary:
	var files: Dictionary = source["files"]
	if blender_available and files.has("blend"):
		return files["blend"]
	if files.has("glb"):
		return files["glb"]
	if files.has("gltf"):
		return files["gltf"]
	if files.has("blend"):
		return files["blend"]
	return {}


## Combined fingerprint of all files of a source (changes when any copy changes).
static func fingerprint(source: Dictionary) -> String:
	var parts := []
	var exts: Array = source["files"].keys()
	exts.sort()
	for e in exts:
		parts.append("%s:%s" % [e, source["files"][e]["md5"]])
	return ",".join(parts)
