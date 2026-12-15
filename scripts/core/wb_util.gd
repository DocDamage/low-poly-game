class_name WBUtil
extends RefCounted
## Small shared helpers: names, slugs, hashing, JSON files, paths.

const APP_VERSION := "1.0.0"


static func slugify(s: String, max_len: int = 48) -> String:
	var out := ""
	for ch in s:
		var c := ch.unicode_at(0)
		var ok := (c >= 48 and c <= 57) or (c >= 65 and c <= 90) or (c >= 97 and c <= 122) or ch == "-" or ch == "_"
		out += ch if ok else "_"
	while out.contains("__"):
		out = out.replace("__", "_")
	out = out.strip_edges().trim_prefix("_").trim_suffix("_")
	if out.length() > max_len:
		out = out.substr(0, max_len)
	return out if out != "" else "x"


static func short_hash(s: String, n: int = 8) -> String:
	return s.md5_text().substr(0, n)


## Stable, filesystem-safe key: readable slug plus a hash of the exact text.
static func safe_key(s: String, max_len: int = 40) -> String:
	return "%s_%s" % [slugify(s, max_len), short_hash(s, 6)]


## "Building_001" -> "Building 001", "Vung10_Item_001" -> "Zone 10 Item 001".
static func humanize(raw: String) -> String:
	var s := raw
	for suffix in ["-colonly", "-convcolonly", "-convcol", "-col", "-noimp", "-rigid", "-navmesh", "-occonly", "-occ"]:
		if s.to_lower().ends_with(suffix):
			s = s.substr(0, s.length() - suffix.length())
	s = RegEx.create_from_string("#\\d+$").sub(s, "")
	var re := RegEx.create_from_string("^Vung0*(\\d+)")
	s = re.sub(s, "Zone $1", false)
	s = s.replace("_", " ").replace(".", " ").strip_edges()
	while s.contains("  "):
		s = s.replace("  ", " ")
	# Split CamelCase: "StadiumSeatsA" -> "Stadium Seats A"
	var out := ""
	for i in s.length():
		var ch := s[i]
		if i > 0 and ch == ch.to_upper() and ch != ch.to_lower():
			var prev := s[i - 1]
			if prev == prev.to_lower() and prev != prev.to_upper():
				out += " "
		out += ch
	return out.strip_edges()


static func read_json(path: String, fallback: Variant = null) -> Variant:
	if not FileAccess.file_exists(path):
		return fallback
	var txt := FileAccess.get_file_as_string(path)
	if txt == "":
		return fallback
	var parsed: Variant = JSON.parse_string(txt)
	return parsed if parsed != null else fallback


static func write_json(path: String, data: Variant, pretty: bool = true) -> Error:
	DirAccess.make_dir_recursive_absolute(path.get_base_dir())
	var tmp := path + ".tmp"
	var f := FileAccess.open(tmp, FileAccess.WRITE)
	if f == null:
		return FileAccess.get_open_error()
	f.store_string(JSON.stringify(data, "\t" if pretty else "", false))
	f.close()
	if FileAccess.file_exists(path):
		DirAccess.remove_absolute(path)
	return DirAccess.rename_absolute(tmp, path)


static func norm_path(p: String) -> String:
	return p.replace("\\", "/").simplify_path()


static func rel_path(full: String, root: String) -> String:
	var f := norm_path(full)
	var r := norm_path(root)
	if not r.ends_with("/"):
		r += "/"
	if f.to_lower().begins_with(r.to_lower()):
		return f.substr(r.length())
	return f


## MD5 of a whole file, streamed in 4 MB chunks.
static func file_md5(path: String) -> String:
	var f := FileAccess.open(path, FileAccess.READ)
	if f == null:
		return ""
	var ctx := HashingContext.new()
	ctx.start(HashingContext.HASH_MD5)
	while not f.eof_reached():
		var chunk := f.get_buffer(4 * 1024 * 1024)
		if chunk.is_empty():
			break
		ctx.update(chunk)
	return ctx.finish().hex_encode()


static func vec3_to_arr(v: Vector3, digits: int = 4) -> Array:
	var m := pow(10.0, digits)
	return [roundf(v.x * m) / m, roundf(v.y * m) / m, roundf(v.z * m) / m]


static func arr_to_vec3(a: Variant, fallback: Vector3 = Vector3.ZERO) -> Vector3:
	if a is Array and a.size() >= 3:
		return Vector3(float(a[0]), float(a[1]), float(a[2]))
	return fallback


static func fmt_m(v: float) -> String:
	if absf(v) >= 10.0:
		return "%.1f m" % v
	return "%.2f m" % v


static func fmt_size(v: Vector3) -> String:
	return "%s × %s × %s" % [_num(v.x), _num(v.z), _num(v.y)]


static func _num(v: float) -> String:
	return ("%.1f" % v) if absf(v) >= 10.0 else ("%.2f" % v)


static func ensure_dir(path: String) -> void:
	if not DirAccess.dir_exists_absolute(path):
		DirAccess.make_dir_recursive_absolute(path)


static func now_iso() -> String:
	return Time.get_datetime_string_from_system(false, true)


## AABB of a node tree in the coordinate space of `space_root` (null = node's own parent space).
static func tree_aabb(node: Node, space_root: Node = null) -> AABB:
	var result := AABB()
	var first := true
	for mi in _mesh_instances(node):
		var xf := xform_to(mi, space_root if space_root else node.get_parent())
		var a: AABB = xf * mi.mesh.get_aabb()
		if first:
			result = a
			first = false
		else:
			result = result.merge(a)
	return result


static func _mesh_instances(node: Node) -> Array:
	var out := []
	if node is MeshInstance3D and node.mesh != null:
		out.append(node)
	for c in node.find_children("*", "MeshInstance3D", true, false):
		if c.mesh != null:
			out.append(c)
	return out


## Transform of `n` expressed in the space of `ancestor` (works outside the scene tree).
static func xform_to(n: Node, ancestor: Node) -> Transform3D:
	var xf := Transform3D.IDENTITY
	var cur := n
	while cur != null and cur != ancestor:
		if cur is Node3D:
			xf = (cur as Node3D).transform * xf
		cur = cur.get_parent()
	return xf
