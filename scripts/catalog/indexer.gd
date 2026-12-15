extends Node
## Background indexing (autoload: Indexer).
## scan -> (Blender conversion, parallel) -> load GLB -> group -> extract assets.
## Runs in a worker thread; results are applied to the Catalog on the main thread
## one source at a time, so the drawer fills while indexing continues.

signal progress(fraction: float, text: String)
signal log_line(text: String, level: String)
signal source_done(source_id: String, info: Dictionary)
signal finished(summary: Dictionary)

const EXTRACTOR_VERSION := 8

var running := false
var _thread: Thread
var _cancel := false
var _jobs_lock := Mutex.new()
var _active_jobs: Array = []
var _opts := {}


func start(opts: Dictionary = {}) -> bool:
	if running:
		return false
	var root := Settings.asset_root()
	if root == "" or not DirAccess.dir_exists_absolute(root):
		log_line.emit("Choose an asset folder first.", "error")
		return false
	running = true
	_cancel = false
	_opts = opts.duplicate(true)
	_opts["root"] = root
	_opts["library"] = Settings.library_dir()
	_opts["blender"] = String(opts.get("blender", Settings.get_value("blender_path", "")))
	_opts["parallel"] = int(Settings.get_value("parallel_conversions", 3))
	_opts["existing"] = Catalog.sources.duplicate(true)
	_opts["overrides"] = Catalog.overrides["sources"].duplicate(true)
	_thread = Thread.new()
	_thread.start(_run)
	return true


func cancel() -> void:
	_cancel = true
	_jobs_lock.lock()
	for j in _active_jobs:
		BlenderBridge.kill(j)
	_jobs_lock.unlock()


func _exit_tree() -> void:
	if running:
		cancel()
	if _thread and _thread.is_started():
		_thread.wait_to_finish()


# --- worker thread ---------------------------------------------------------

func _log(text: String, level: String = "info") -> void:
	call_deferred("emit_signal", "log_line", text, level)


func _progress(f: float, text: String) -> void:
	call_deferred("emit_signal", "progress", f, text)


func _run() -> void:
	var t0 := Time.get_ticks_msec()
	var lib: String = _opts["library"]
	var root: String = _opts["root"]
	WBUtil.ensure_dir(lib)
	var summary := {"sources": 0, "converted": 0, "extracted": 0, "skipped": 0, "errors": 0, "assets": 0, "duplicates": 0}
	var rules := ImportRules.load_rules(lib)
	_progress(0.0, "Scanning %s" % root)
	_log("Scanning %s" % root)
	var hash_cache: Dictionary = WBUtil.read_json(lib.path_join("hashes.json"), {})
	var sources := AssetScanner.scan(root, lib, hash_cache, func(t): _progress(0.01, t))
	WBUtil.write_json(lib.path_join("hashes.json"), hash_cache, false)
	summary["sources"] = sources.size()
	_log("Found %d model source(s)." % sources.size())
	var blender: String = _opts["blender"]
	var blender_version := []
	if blender != "" and FileAccess.file_exists(blender):
		blender_version = BlenderBridge.get_version(blender)
		_log("Using Blender %s (%s)" % [BlenderBridge.version_text(blender_version), blender])
	else:
		blender = ""
		_log("No Blender executable set: .blend files without a .glb copy will be skipped.", "warn")
	var only: Array = _opts.get("only", [])
	var force: bool = _opts.get("force", false)
	var existing: Dictionary = _opts["existing"]
	var work := []
	var seen := {}
	var ignored := 0
	for s in sources:
		# mode "ignore" (import rules): leave the source out, as if it were not there;
		# one indexed before is removed below.
		var any_file: Dictionary = s["files"].values()[0]
		if rules.source_rule(String(any_file["rel"])).get("mode", "") == "ignore":
			ignored += 1
			continue
		seen[s["id"]] = true
		if s["duplicate_of"] != "":
			summary["duplicates"] += 1
			var dinfo := {"id": s["id"], "status": "duplicate", "duplicate_of": s["duplicate_of"],
				"files": _file_list(s), "message": "identical to %s" % s["duplicate_of"]}
			call_deferred("_apply_alias", s["id"], s["duplicate_of"], dinfo)
			continue
		if not only.is_empty() and not only.has(s["id"]):
			continue
		var chosen := AssetScanner.choose_file(s, blender != "")
		if chosen.is_empty() or (chosen["ext"] == "blend" and blender == ""):
			summary["skipped"] += 1
			call_deferred("_apply_info", s["id"], {"id": s["id"], "status": "needs_blender", "files": _file_list(s),
				"message": "Set the Blender executable to convert this .blend"})
			continue
		var sig := ("%s|%s|%s|%d|%s" % [AssetScanner.fingerprint(s), rules.extraction_md5(String(chosen["rel"])),
			JSON.stringify(_opts["overrides"].get(s["id"], {})), EXTRACTOR_VERSION, chosen["ext"]]).md5_text()
		var prev: Dictionary = existing.get(s["id"], {})
		if not force and prev.get("signature", "") == sig and prev.get("status", "") == "ok" \
				and FileAccess.file_exists(lib.path_join(String(prev.get("review", "")))):
			summary["skipped"] += 1
			continue
		work.append({"source": s, "file": chosen, "signature": sig})
	if ignored > 0:
		_log("Left out %d source(s) that the import rules mark \"ignore\"." % ignored)
	for sid in existing:
		if not seen.has(sid) and only.is_empty():
			_log("Source removed from the asset folder: %s" % sid, "warn")
			call_deferred("_apply_removed", sid)
	# --- Phase 2: Blender conversions ---
	var conv := []
	for w in work:
		if w["file"]["ext"] == "blend":
			var skey := WBUtil.safe_key(w["source"]["id"])
			w["glb"] = lib.path_join("converted").path_join(skey + ".glb")
			w["manifest"] = lib.path_join("converted").path_join(skey + ".manifest.json")
			var stamp: Dictionary = WBUtil.read_json(w["manifest"].get_basename() + ".stamp", {})
			if force and _opts.get("reconvert", false) or stamp.get("md5", "") != w["file"]["md5"] \
					or int(stamp.get("converter", 0)) != BlenderBridge.CONVERTER_VERSION or not FileAccess.file_exists(w["glb"]):
				var compat := BlenderBridge.check_compat(w["file"]["abs"], blender_version)
				if not compat["ok"]:
					w["error"] = compat["message"]
					_log("%s: %s" % [w["file"]["rel"], compat["message"]], "error")
					continue
				conv.append(w)
		else:
			w["glb"] = w["file"]["abs"]
			w["manifest"] = ""
	var total_units := conv.size() + work.size()
	var done_units := 0
	if not conv.is_empty():
		_log("Converting %d .blend file(s) with Blender (%d at a time)..." % [conv.size(), _opts["parallel"]])
	var queue := conv.duplicate()
	var active := []
	while (not queue.is_empty() or not active.is_empty()) and not _cancel:
		while active.size() < max(1, _opts["parallel"]) and not queue.is_empty():
			var w: Dictionary = queue.pop_front()
			var job := BlenderBridge.start_conversion(blender, w["file"]["abs"], w["glb"], w["manifest"])
			if job.has("error"):
				w["error"] = job["error"]
				_log("%s: %s" % [w["file"]["rel"], job["error"]], "error")
				done_units += 1
				continue
			job["work"] = w
			active.append(job)
			_jobs_lock.lock()
			_active_jobs.append(job)
			_jobs_lock.unlock()
			_log("Converting %s" % w["file"]["rel"])
		OS.delay_msec(250)
		var still := []
		var partial := 0.0
		var names := []
		for job in active:
			var st := BlenderBridge.poll_conversion(job)
			if st["running"]:
				still.append(job)
				partial += st["progress"]
				names.append(job["work"]["file"]["rel"].get_file())
				continue
			var w: Dictionary = job["work"]
			done_units += 1
			if st["error"] != "":
				w["error"] = "Blender conversion failed: " + st["error"]
				_log("%s: %s" % [w["file"]["rel"], w["error"]], "error")
			else:
				summary["converted"] += 1
				WBUtil.write_json(w["manifest"].get_basename() + ".stamp", {"md5": w["file"]["md5"], "converter": BlenderBridge.CONVERTER_VERSION, "when": WBUtil.now_iso()})
				var secs: float = (Time.get_ticks_msec() - int(job["started"])) / 1000.0
				_log("Converted %s in %.1fs" % [w["file"]["rel"], secs])
				for warn in st["warnings"]:
					_log("%s: %s" % [w["file"]["rel"], warn], "warn")
					w["warnings"] = w.get("warnings", []) + [warn]
		active = still
		_jobs_lock.lock()
		_active_jobs = active.duplicate()
		_jobs_lock.unlock()
		_progress((done_units + partial) / max(1, total_units), "Converting: " + ", ".join(names))
	# --- Phase 3: extraction ---
	for w in work:
		if _cancel:
			break
		var s: Dictionary = w["source"]
		_progress(float(done_units) / max(1, total_units), "Extracting assets from %s" % w["file"]["rel"])
		done_units += 1
		if w.has("error"):
			summary["errors"] += 1
			call_deferred("_apply_info", s["id"], {"id": s["id"], "status": "error", "message": w["error"],
				"files": _file_list(s), "file": w["file"]["rel"]})
			continue
		var result := _extract_source(w, rules, lib)
		if result.has("error"):
			summary["errors"] += 1
			_log("%s: %s" % [w["file"]["rel"], result["error"]], "error")
			call_deferred("_apply_info", s["id"], {"id": s["id"], "status": "error", "message": result["error"],
				"files": _file_list(s), "file": w["file"]["rel"]})
			continue
		summary["extracted"] += 1
		summary["assets"] += result["entries"].size()
		_log("%s: %d asset(s), %d prefab(s), %d excluded object(s) in %.1fs" % [w["file"]["rel"],
			result["info"]["assets"], result["info"]["prefabs"], result["info"]["excluded"], result["info"]["seconds"]])
		call_deferred("_apply_source", s["id"], result["info"], result["entries"], result.get("stale", []))
	summary["seconds"] = (Time.get_ticks_msec() - t0) / 1000.0
	summary["cancelled"] = _cancel
	_progress(1.0, "Cancelled" if _cancel else "Done")
	call_deferred("_on_finished", summary)


func _file_list(s: Dictionary) -> Array:
	var out := []
	for e in s["files"]:
		out.append(s["files"][e]["rel"])
	return out


func _extract_source(w: Dictionary, rules: ImportRules, lib: String) -> Dictionary:
	var t0 := Time.get_ticks_msec()
	var s: Dictionary = w["source"]
	var manifest: Dictionary = {}
	if w["manifest"] != "":
		manifest = WBUtil.read_json(w["manifest"], {})
	var doc := GLTFDocument.new()
	var state := GLTFState.new()
	state.handle_binary_image = GLTFState.HANDLE_BINARY_EMBED_AS_UNCOMPRESSED
	var err := doc.append_from_file(w["glb"], state)
	if err != OK:
		return {"error": "could not read %s (error %d)" % [w["glb"].get_file(), err]}
	var scene_root := doc.generate_scene(state)
	if scene_root == null:
		return {"error": "glTF produced no scene"}
	var rule := rules.source_rule(w["file"]["rel"])
	var src_ov: Dictionary = _opts["overrides"].get(s["id"], {})
	if bool(src_ov.get("split_islands", rule.get("split_islands", false))):
		var n_split := IslandSplitter.split_scene(scene_root)
		_log("%s: split %d merged mesh(es) into separate pieces" % [w["file"]["rel"], n_split])
	var model := SceneModel.build(scene_root, manifest, rules)
	rule["source_stem"] = s["id"].get_file()
	var groups := Grouper.run(model, rules, rule, _opts["overrides"].get(s["id"], {}))
	groups.sort_custom(func(a, b): return String(a["key"]).naturalnocasecmp_to(String(b["key"])) < 0)
	var skey := WBUtil.safe_key(s["id"])
	var asset_dir := lib.path_join("assets").path_join(skey)
	# Scenes go to a fresh generation folder: a rebuilt scene is never written to a
	# path this process may have loaded before (Godot can keep failing to load a
	# path that was rewritten while it was being read). The previous generation is
	# deleted on the main thread once the catalog points at the new one.
	var stale := _scene_generations(asset_dir)
	var gen := "g%x%03x" % [int(Time.get_unix_time_from_system()), randi() % 4096]
	_clear_dir(lib.path_join("thumbs").path_join(skey), "png")
	AssetExtractor.prepare_textures(scene_root, asset_dir.path_join("tex"))
	var entries := []
	var unnamed := 0
	var prefabs := 0
	var review_groups := []
	var item_label := String(rule.get("item_name", WBUtil.humanize(rule["source_stem"]) + " item"))
	for g in groups:
		if _cancel:
			break
		var res := AssetExtractor.build(g, model, float(rule.get("scale", 1.0)))
		if res.is_empty():
			continue
		var gsize: Vector3 = res["size"]
		if maxf(gsize.x, maxf(gsize.y, gsize.z)) < 0.002:   # degenerate sliver
			res["node"].free()
			continue
		var akey := WBUtil.safe_key(String(g["key"]))
		var scn_rel := "assets/%s/%s/%s.scn" % [skey, gen, akey]
		var serr := AssetExtractor.save(res["node"], lib.path_join(scn_rel))
		res["node"].free()
		if serr != OK:
			_log("Could not save %s (error %d)" % [scn_rel, serr], "error")
			continue
		var name: String = g["name"]
		var mat_hint := AssetExtractor.material_name_hint(res["materials"])
		if name == "":
			unnamed += 1
			name = mat_hint if mat_hint != "" else "%s %03d" % [item_label, unnamed]
		name = ImportRules.rename(name, rule)
		var member_names := []
		for o in g["members"]:
			member_names.append(o.name)
		var evidence: Array = [name] + member_names.slice(0, 3) + g["hints"] + [mat_hint]
		var cat := rules.categorize(evidence, rule, res["size"], g["kind"])
		if g["kind"] == "prefab":
			prefabs += 1
		var tags := PackedStringArray(cat["tags"])
		for t in ImportRules.tokens(" ".join(member_names.slice(0, 4) + g["hints"] + res["materials"].slice(0, 4))):
			if t.length() > 2 and not tags.has(t):
				tags.append(t)
		for t in rule.get("tags", []):        # the pack's own tags (rule "tags")
			if not tags.has(String(t)):
				tags.append(String(t))
		var size: Vector3 = res["size"]
		var id: String = s["id"] + "::" + String(g["key"])
		entries.append({
			"id": id, "source_id": s["id"], "source": w["file"]["rel"], "files": _file_list(s),
			"pack": rule["pack"], "group_key": g["key"], "name": name,
			"category": cat["category"], "confidence": cat["confidence"], "tags": tags,
			"kind": g["kind"], "size": WBUtil.vec3_to_arr(size), "anchor": "bottom-center",
			"footprint": [snappedf(size.x, 0.001), snappedf(size.z, 0.001)],
			"scene": scn_rel, "thumb": "thumbs/%s/%s.png" % [skey, akey], "tex_dir": "assets/%s/tex" % skey,
			"tris": res["tris"], "meshes": res["meshes"], "parts": res["parts"], "merged": res["merged"],
			"member_count": g["members"].size(), "members": member_names.slice(0, 40),
			"reason": g["reason"], "materials": res["materials"].slice(0, 8),
			"sort_key": "%s|%s" % [s["id"], String(g["key"])],
		})
		if rule.has("forward"):                # which way the model faces (rule "forward": "+x", "-z"...)
			entries[-1]["forward"] = String(rule["forward"])
		review_groups.append({"key": g["key"], "name": name, "kind": g["kind"], "reason": g["reason"],
			"members": g["members"].map(func(o): return o.key), "category": cat["category"], "asset_id": id})
	# Review data: the full object tree with assignments and exclusion reasons.
	var review_objs := []
	for o in model.objs:
		review_objs.append({"key": o.key, "name": o.name, "type": o.type,
			"parent": o.parent.key if o.parent else "", "excluded": o.excluded, "reason": o.reason,
			"collections": Array(o.collections)})
	var review_rel := "assets/%s/review.json" % skey
	WBUtil.write_json(lib.path_join(review_rel), {"source_id": s["id"], "file": w["file"]["rel"],
		"mode": _effective_mode(s["id"], rule),
		"groups": review_groups, "objects": review_objs}, false)
	var excluded := 0
	for o in model.objs:
		if o.excluded and o.reason != "" and not o.reason.begins_with("child of"):
			excluded += 1
	scene_root.free()
	var info := {
		"id": s["id"], "status": "ok", "file": w["file"]["rel"], "files": _file_list(s), "format": w["file"]["ext"],
		"pack": rule["pack"], "mode": _effective_mode(s["id"], rule), "signature": w["signature"],
		"assets": entries.size() - prefabs, "prefabs": prefabs, "excluded": excluded,
		"objects": model.objs.size(), "review": review_rel, "skey": skey,
		"warnings": w.get("warnings", []) + manifest.get("warnings", []),
		"seconds": (Time.get_ticks_msec() - t0) / 1000.0, "indexed": WBUtil.now_iso(),
	}
	return {"info": info, "entries": entries, "stale": stale}


func _effective_mode(sid: String, rule: Dictionary) -> String:
	var m := String(_opts["overrides"].get(sid, {}).get("mode", ""))
	return m if m != "" and m != "auto" else String(rule.get("mode", "auto"))


## Scene files of earlier extractions: flat *.scn (old layout) and g* folders.
static func _scene_generations(asset_dir: String) -> Array:
	var out := []
	if not DirAccess.dir_exists_absolute(asset_dir):
		return out
	for f in DirAccess.get_files_at(asset_dir):
		if f.get_extension() == "scn":
			out.append(asset_dir.path_join(f))
	for d in DirAccess.get_directories_at(asset_dir):
		if d.begins_with("g"):
			out.append(asset_dir.path_join(d))
	return out


static func _remove_path(p: String) -> void:
	if DirAccess.dir_exists_absolute(p):
		for f in DirAccess.get_files_at(p):
			DirAccess.remove_absolute(p.path_join(f))
		DirAccess.remove_absolute(p)
	elif FileAccess.file_exists(p):
		DirAccess.remove_absolute(p)


static func _clear_dir(dir: String, ext: String) -> void:
	var d := DirAccess.open(dir)
	if d == null:
		return
	for f in d.get_files():
		if f.get_extension() == ext:
			d.remove(f)


# --- main thread -----------------------------------------------------------

func _apply_source(sid: String, info: Dictionary, entries: Array, stale: Array = []) -> void:
	Catalog.update_source(sid, info, entries)
	source_done.emit(sid, info)
	for p in stale:          # previous scene generation, no longer referenced
		_remove_path(p)


func _apply_info(sid: String, info: Dictionary) -> void:
	var prev: Dictionary = Catalog.sources.get(sid, {})
	if info.get("status", "") != "ok" and prev.get("status", "") == "ok":
		info["previous_assets"] = true   # keep the old extracted assets usable
		for k in ["review", "skey", "pack", "assets", "prefabs"]:
			if prev.has(k):
				info[k] = prev[k]
	Catalog.set_source_info(sid, info)
	source_done.emit(sid, info)


func _apply_alias(sid: String, canonical: String, info: Dictionary) -> void:
	Catalog.aliases[sid] = canonical
	Catalog.remove_source(sid)
	Catalog.sources[sid] = info


func _apply_removed(sid: String) -> void:
	var info: Dictionary = Catalog.sources.get(sid, {}).duplicate()
	info["status"] = "missing"
	info["message"] = "source file no longer in the asset folder"
	for id in Catalog.assets:
		if Catalog.assets[id].get("source_id", "") == sid:
			Catalog.assets[id]["unavailable"] = true
	Catalog._invalidate()
	Catalog.set_source_info(sid, info)


func _on_finished(summary: Dictionary) -> void:
	if _thread:
		_thread.wait_to_finish()
	running = false
	Catalog.save_catalog()
	var msg := "Indexing %s: %d sources, %d converted, %d extracted, %d up to date, %d duplicates, %d errors (%.0fs)" % [
		"cancelled" if summary.get("cancelled", false) else "finished", summary["sources"], summary["converted"],
		summary["extracted"], summary["skipped"], summary["duplicates"], summary["errors"], summary["seconds"]]
	log_line.emit(msg, "error" if summary["errors"] > 0 else "info")
	finished.emit(summary)
