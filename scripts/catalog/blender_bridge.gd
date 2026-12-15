class_name BlenderBridge
extends RefCounted
## Finds Blender installs, checks .blend compatibility and runs the batch converter
## (tools/blender/wb_convert.py) as a separate process with progress polling.

const SCRIPT_RES := "res://tools/blender/wb_convert.py"
const CONVERTER_VERSION := 3


## All Blender executables we can find, newest first: [{path, version:[maj,min,patch]}].
static func detect_installs(extra_path: String = "") -> Array:
	var candidates := []
	if extra_path != "":
		candidates.append(extra_path)
	for base in ["C:/Program Files/Blender Foundation", "C:/Program Files (x86)/Blender Foundation"]:
		var d := DirAccess.open(base)
		if d:
			for sub in d.get_directories():
				candidates.append(base.path_join(sub).path_join("blender.exe"))
	for steam in ["C:/Program Files (x86)/Steam/steamapps/common/Blender/blender.exe",
			"C:/Program Files/Steam/steamapps/common/Blender/blender.exe"]:
		candidates.append(steam)
	var local := OS.get_environment("LOCALAPPDATA")
	if local != "":
		var d2 := DirAccess.open(local.path_join("Programs").path_join("Blender Foundation"))
		if d2:
			for sub in d2.get_directories():
				candidates.append(local.path_join("Programs/Blender Foundation").path_join(sub).path_join("blender.exe"))
	var out := []
	var seen := {}
	for c in candidates:
		var p := WBUtil.norm_path(c)
		if seen.has(p.to_lower()) or not FileAccess.file_exists(p):
			continue
		seen[p.to_lower()] = true
		var v := get_version(p)
		if not v.is_empty():
			out.append({"path": p, "version": v})
	out.sort_custom(func(a, b): return _vcmp(a["version"], b["version"]) > 0)
	return out


static func get_version(exe: String) -> Array:
	var output := []
	var code := OS.execute(exe, ["-b", "--factory-startup", "--version"], output, true)
	if code != 0 or output.is_empty():
		return []
	var re := RegEx.create_from_string("Blender (\\d+)\\.(\\d+)\\.?(\\d*)")
	var m := re.search(String(output[0]))
	if m == null:
		return []
	return [int(m.get_string(1)), int(m.get_string(2)), int(m.get_string(3)) if m.get_string(3) != "" else 0]


static func version_text(v: Array) -> String:
	if v.size() < 2:
		return "?"
	return "%d.%d" % [v[0], v[1]] + (".%d" % v[2] if v.size() > 2 else "")


static func _vcmp(a: Array, b: Array) -> int:
	for i in range(min(a.size(), b.size())):
		if a[i] != b[i]:
			return 1 if a[i] > b[i] else -1
	return 0


## Reads the .blend header. Returns {ok, compressed, version:[maj,min] or [], note}.
static func read_blend_header(path: String) -> Dictionary:
	var f := FileAccess.open(path, FileAccess.READ)
	if f == null:
		return {"ok": false, "note": "cannot open file"}
	var head := f.get_buffer(24)
	if head.size() < 12:
		return {"ok": false, "note": "file too small"}
	if head[0] == 0x28 and head[1] == 0xB5 and head[2] == 0x2F and head[3] == 0xFD:
		return {"ok": true, "compressed": true, "version": [], "note": "zstd-compressed (Blender 3.0+)"}
	if head[0] == 0x1F and head[1] == 0x8B:
		return {"ok": true, "compressed": true, "version": [], "note": "gzip-compressed (pre-3.0)"}
	var s := head.get_string_from_ascii()
	if s.begins_with("BLENDER-") or s.begins_with("BLENDER_"):
		# Legacy header: BLENDER-v405 -> 4.05
		var digits := s.substr(9, 3)
		return {"ok": true, "compressed": false, "version": [int(digits.substr(0, 1)), int(digits.substr(1, 2))], "note": "legacy header"}
	if s.begins_with("BLENDER17-01v") or s.begins_with("BLENDER"):
		var re := RegEx.create_from_string("v(\\d)(\\d\\d)")
		var m := re.search(s)
		if m:
			return {"ok": true, "compressed": false, "version": [int(m.get_string(1)), int(m.get_string(2))], "note": "5.x header"}
	return {"ok": false, "note": "not a .blend file"}


## Compatibility check between a .blend and a Blender version.
static func check_compat(blend_path: String, blender_version: Array) -> Dictionary:
	var h := read_blend_header(blend_path)
	if not h.get("ok", false):
		return {"ok": false, "message": "Not a readable .blend: %s" % h.get("note", "")}
	var fv: Array = h.get("version", [])
	if fv.is_empty():
		if blender_version.size() > 0 and blender_version[0] < 3 and h.get("note", "").begins_with("zstd"):
			return {"ok": false, "message": "zstd-compressed file needs Blender 3.0 or newer"}
		return {"ok": true, "message": "compressed file; version is checked during conversion"}
	if _vcmp(fv, blender_version.slice(0, 2)) > 0:
		if fv[0] > blender_version[0]:
			return {"ok": false, "message": "saved by Blender %d.%d; converter is %s (too old)" % [fv[0], fv[1], version_text(blender_version)]}
		return {"ok": true, "message": "saved by newer Blender %d.%d; minor data loss is possible" % [fv[0], fv[1]]}
	return {"ok": true, "message": "saved by Blender %d.%d" % [fv[0], fv[1]]}


## The converter script must be a real file for Blender; copy it out of the PCK.
static func script_path() -> String:
	var dst := ProjectSettings.globalize_path("user://tools/wb_convert.py")
	WBUtil.ensure_dir(dst.get_base_dir())
	var src_text := FileAccess.get_file_as_string(SCRIPT_RES)
	if src_text != "":
		var existing := FileAccess.get_file_as_string(dst) if FileAccess.file_exists(dst) else ""
		if existing != src_text:
			var f := FileAccess.open(dst, FileAccess.WRITE)
			if f:
				f.store_string(src_text)
				f.close()
	return dst


## Starts a conversion. Returns {pid, log, out, manifest} or {error}.
static func start_conversion(blender: String, src: String, out_glb: String, out_manifest: String) -> Dictionary:
	var script := script_path()
	var log_path := out_manifest.get_basename() + ".log"
	WBUtil.ensure_dir(out_glb.get_base_dir())
	if FileAccess.file_exists(log_path):
		DirAccess.remove_absolute(log_path)
	var args := PackedStringArray(["-b", "--factory-startup", src, "--python", script, "--",
		"--out", out_glb, "--manifest", out_manifest, "--log", log_path])
	var pid := OS.create_process(blender, args, false)
	if pid <= 0:
		return {"error": "could not start Blender (%s)" % blender}
	return {"pid": pid, "log": log_path, "out": out_glb, "manifest": out_manifest, "src": src,
		"blender": blender, "started": Time.get_ticks_msec()}


## Polls a running conversion. Returns {running, progress, message, done, error, warnings}.
static func poll_conversion(job: Dictionary) -> Dictionary:
	var running := OS.is_process_running(job["pid"])
	var res := {"running": running, "progress": 0.0, "message": "", "done": false, "error": "", "warnings": []}
	var txt := FileAccess.get_file_as_string(job["log"]) if FileAccess.file_exists(job["log"]) else ""
	for line in txt.split("\n"):
		if line.begins_with("WB_PROGRESS "):
			var parts := line.substr(12).split(" ", false, 1)
			res["progress"] = float(parts[0])
			res["message"] = parts[1] if parts.size() > 1 else ""
		elif line.begins_with("WB_WARN "):
			res["warnings"].append(line.substr(8))
		elif line.begins_with("WB_ERROR "):
			res["error"] = line.substr(9)
		elif line.begins_with("WB_DONE"):
			res["done"] = true
	if not running:
		var code := OS.get_process_exit_code(job["pid"])
		if not res["done"] and res["error"] == "":
			res["error"] = "Blender exited (code %d) without finishing. %s" % [code, _diagnose(job)]
		elif res["done"] and not FileAccess.file_exists(job["manifest"]):
			res["error"] = "conversion reported success but no manifest was written"
	return res


## Re-run Blender briefly to capture why it could not open the file.
static func _diagnose(job: Dictionary) -> String:
	var txt := FileAccess.get_file_as_string(job["log"]) if FileAccess.file_exists(job["log"]) else ""
	if txt.strip_edges() != "":
		var lines := txt.strip_edges().split("\n")
		return "Last output: " + "\n".join(lines.slice(max(0, lines.size() - 6)))
	# The script never ran: ask Blender itself what went wrong when opening the file.
	var output := []
	if job.get("blender", "") != "":
		OS.execute(job["blender"], ["-b", "--factory-startup", job["src"], "--python-expr", "pass"], output, true)
	var msg := ""
	for line in String(output[0] if output.size() > 0 else "").split("\n"):
		var l := line.strip_edges()
		if l.to_lower().contains("error") or l.to_lower().contains("newer") or l.to_lower().contains("cannot") or l.to_lower().contains("failed"):
			msg += l + " "
	if msg == "":
		msg = "Blender could not open the file (newer file format, or a damaged file)."
	return msg.strip_edges()


static func kill(job: Dictionary) -> void:
	if job.has("pid") and OS.is_process_running(job["pid"]):
		OS.kill(job["pid"])
