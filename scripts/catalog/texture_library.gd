class_name TextureLibrary
extends RefCounted
## Texture sets for the ground and for surface finishes on placed objects: PBR
## surfaces such as Fab / Megascans "Texture Set" downloads. A set is a colour
## map plus optional normal and roughness maps, read straight from the .zip Fab
## gives you (no need to unzip) or from a folder of images.
##
## A set is known by a key made from its file names without the map type and the
## resolution ("stucco_wall_tewhehno_2k.zip" and the same set unzipped, or
## downloaded at 4K, all give one key), so a world keeps finding its textures.
## Maps are loaded on a worker thread and scaled down to MAX_SIZE.

signal scanned
signal thumb_ready(key: String)

const MAX_SIZE := 1024
const THUMB_SIZE := 96
const IMAGE_EXTS := ["png", "jpg", "jpeg", "webp", "tga", "bmp"]
const SCAN_DEPTH := 4
# Files that make a folder part of a model or engine pack: lone pictures there are
# a model's own textures (a mannequin's skin), not surfaces to offer.
const MODEL_EXTS := ["fbx", "obj", "glb", "blend", "uasset", "umap", "unitypackage", "prefab", "max", "ma", "mb"]
const THUMB_DIR := "user://texture_thumbs"

const COLOR_WORDS := ["basecolor", "basecolour", "albedo", "diffuse", "diff", "color", "colour", "col", "alb", "bc"]
const NORMAL_WORDS := ["normal", "normalgl", "normaldx", "normalopengl", "normaldirectx", "nor", "norgl", "nordx",
	"nrm", "nml", "norm", "normals", "normalmap"]
const ROUGH_WORDS := ["roughness", "rough", "rgh"]
const GLOSS_WORDS := ["gloss", "glossiness"]
const PACKED_WORDS := ["orm", "arm", "ordp", "ord", "occlusionroughnessmetallic"]   # roughness in green
const AO_WORDS := ["ao", "occlusion", "ambientocclusion"]
const METAL_WORDS := ["metallic", "metalness", "metal"]
const PREVIEW_WORDS := ["preview", "thumb", "thumbnail", "icon"]
const OTHER_WORDS := ["displacement", "disp", "height", "bump", "cavity", "opacity", "alpha", "mask", "specular",
	"spec", "translucency", "transmission", "fuzz", "emissive", "emission", "sheen", "curvature", "thickness",
	"subsurface", "sss", "id", "edge", "dirt"]
const DXGL_WORDS := ["gl", "dx", "ogl", "opengl", "directx"]
const FORMAT_WORDS := ["png", "jpg", "jpeg", "exr", "tif", "tiff", "webp", "tga"]   # AmbientCG: "Bricks076C_1K-PNG_Color"

static var _shared: TextureLibrary

var sets := {}                 # key -> set (see build_sets)
var scanned_once := false
var _maps := {}                # key -> {albedo, normal, rough, rough_ch, rough_inv, normal_dx, mean, mean_lum} or {error}
var _tasks:Dictionary={}
var _thumb_tasks:Dictionary={}
var _pending := {}             # key -> [Callable]
var _thumbs := {}              # key -> Texture2D
var _thumb_pending := {}       # key -> true


static func shared() -> TextureLibrary:
	if _shared == null:
		_shared = TextureLibrary.new()
	return _shared


# --- folders -----------------------------------------------------------------------

## The folders searched for texture sets (Settings "texture_folders"). Until the
## user changes the list: the "Textures" folder in the asset folder, and the
## folder the Epic Games launcher downloads Fab content to.
static func folders() -> Array:
	var st := _settings()
	if st == null:
		return []
	var v: Variant = st.get_value("texture_folders", null)
	if v is Array:
		return (v as Array).map(func(p): return String(p))
	var out := []
	for d in [default_folder(), fab_library_folder()]:
		if d != "":
			out.append(d)
	return out


## Where the Epic Games launcher puts Fab downloads (…\AppData\Local\com.epicgames.eglv2\FabLibrary), if it exists.
static func fab_library_folder() -> String:
	var la := OS.get_environment("LOCALAPPDATA")
	if la == "":
		return ""
	var p := WBUtil.norm_path(la.path_join("com.epicgames.eglv2").path_join("FabLibrary"))
	return p if DirAccess.dir_exists_absolute(p) else ""


static func default_folder() -> String:
	var st := _settings()
	var root := String(st.asset_root()) if st else ""
	return WBUtil.norm_path(root.path_join("Textures")) if root != "" else ""


static func set_folders(list: Array) -> void:
	_settings().set_value("texture_folders", list)


## The Settings autoload, looked up at run time so the pure parts of this class
## also work in headless unit tests (where autoloads are not loaded).
static func _settings() -> Node:
	var tree := Engine.get_main_loop() as SceneTree
	return tree.root.get_node_or_null("Settings") if tree else null


# --- file names --------------------------------------------------------------------

static func _words(stem: String) -> Array:
	var out := []
	var cur := ""
	for ch in stem.to_lower():
		if (ch >= "a" and ch <= "z") or (ch >= "0" and ch <= "9"):
			cur += ch
		elif cur != "":
			out.append(cur)
			cur = ""
	if cur != "":
		out.append(cur)
	return out


## Pixel size a word names ("2k", "4K", "2048"), or 0.
static func _res_of(w: String) -> int:
	if w.ends_with("k") and w.length() >= 2 and w.left(-1).is_valid_int():
		return int(w.left(-1)) * 1024
	if w in ["256", "512", "1024", "2048", "4096", "8192", "16384"]:
		return int(w)
	return 0


static func _word_type(w: String, i: int, n: int) -> String:
	if w in COLOR_WORDS:
		return "color"
	if w in NORMAL_WORDS:
		return "normal"
	if w in ROUGH_WORDS:
		return "rough"
	if w in GLOSS_WORDS:
		return "gloss"
	if w in PACKED_WORDS:
		return "packed"
	if w in AO_WORDS:
		return "ao"
	if w in METAL_WORDS:
		return "metal"
	if w in PREVIEW_WORDS:
		return "preview"
	if w in OTHER_WORDS:
		return "other"
	# Short engine-style suffixes ("T_wall_2K_D", "_N", "_R") only as the last word.
	if i == n - 1 and n >= 2:
		match w:
			"d", "b", "c": return "color"
			"n": return "normal"
			"r": return "rough"
			"h", "e", "m": return "other"
	return ""


## What an image file is, from its name: {type, base, res, dx}. type is color,
## normal, rough, gloss, packed, ao, metal, preview, other (a map this app does
## not use) or image (no map word: a plain picture, usable as a colour map).
## base is the name without map type and resolution; dx marks a DirectX normal.
static func classify(file_name: String) -> Dictionary:
	var words := _words(file_name.get_basename())
	var res := 0
	var kept := []
	for w in words:
		var r := _res_of(w)
		if r > 0:
			res = maxi(res, r)
		elif not w in FORMAT_WORDS:
			kept.append(w)
	var n := kept.size()
	var i := n - 1
	while i >= maxi(0, n - 3):
		var t := _word_type(String(kept[i]), i, n)
		var tail := kept.slice(i + 1)
		if t != "" and tail.all(func(x): return x in DXGL_WORDS):
			var cut := i
			if i > 0 and ((t == "color" and kept[i - 1] == "base") or (t == "ao" and kept[i - 1] == "ambient")):
				cut = i - 1
			var dx := t == "normal" and (String(kept[i]).ends_with("dx") or String(kept[i]).ends_with("directx")
				or tail.has("dx") or tail.has("directx"))
			return {"type": t, "base": "_".join(kept.slice(0, cut)), "res": res, "dx": dx}
		i -= 1
	return {"type": "image", "base": "_".join(kept), "res": res, "dx": false}


## Name without resolution words, as lower-case words joined by "_".
static func strip_res(stem: String) -> String:
	return "_".join(_words(stem).filter(func(w): return _res_of(w) == 0 and not w in FORMAT_WORDS))


static func _res_in(stem: String) -> int:
	var r := 0
	for w in _words(stem):
		r = maxi(r, _res_of(w))
	return r


## Groups the image files of one container (a zip or a folder) into texture sets.
## names: paths inside the container ("/"-separated). gltf: {path: json text} of
## any .gltf files there; a glTF material names its maps exactly, so it wins
## over guessing from file names. Returns sets:
## {key, name, res, maps: {color, normal, rough, preview}, normal_dx, rough_ch, rough_inv}.
static func build_sets(names: Array, container_stem: String, gltf: Dictionary = {}) -> Array:
	var groups := {}
	var order := []
	for p in names:
		var path := String(p)
		if not path.get_extension().to_lower() in IMAGE_EXTS:
			continue
		var c := classify(path.get_file())
		var t := String(c["type"])
		if t == "other":
			continue
		var gk := path.get_base_dir() + "|" + String(c["base"])
		if not groups.has(gk):
			groups[gk] = {"base": c["base"], "res": 0, "maps": {}, "dx": false, "typed": false}
			order.append(gk)
		var g: Dictionary = groups[gk]
		g["res"] = maxi(int(g["res"]), int(c["res"]))
		var maps: Dictionary = g["maps"]
		if t == "normal":
			if not maps.has("normal") or (bool(g["dx"]) and not bool(c["dx"])):   # prefer the OpenGL one
				maps["normal"] = path
				g["dx"] = c["dx"]
		elif not maps.has(t):
			maps[t] = path
		if t != "image":
			g["typed"] = true
	var raw := []
	for gk in order:
		var g: Dictionary = groups[gk]
		var maps: Dictionary = g["maps"]
		if not maps.has("color"):
			if maps.has("image"):
				maps["color"] = maps["image"]
			elif maps.size() == 1 and maps.has("metal"):     # "rusted_metal.jpg" is a picture, not a metal map
				maps["color"] = maps["metal"]
				maps.erase("metal")
				g["base"] = strip_res(String(maps["color"]).get_file().get_basename())
		maps.erase("image")
		if maps.has("color"):
			raw.append(g)
	for gp in gltf:
		var s := sets_from_gltf(String(gltf[gp]), String(gp).get_base_dir())
		if s.is_empty():
			continue
		var used: Array = s["maps"].values()        # its maps are not sets of their own
		raw = raw.filter(func(g): return not used.has(g["maps"]["color"]))
		var c := classify(String(s["maps"]["color"]).get_file())
		s["base"] = c["base"]
		s["res"] = c["res"]
		s["typed"] = true
		raw.append(s)
	var cname := strip_res(container_stem)
	var out := []
	for g in raw:
		var maps: Dictionary = g["maps"]
		var base := String(g["base"]) if String(g["base"]) != "" else cname
		# A real set (maps named by type) alone in its zip or folder is named after
		# it ("stucco_wall_tewhehno_2k.zip"); a plain picture after its own file.
		var label := cname if raw.size() == 1 and cname != "" and bool(g["typed"]) else base
		var s := {"key": base, "name": label.capitalize(), "cname": cname,
			"res": maxi(int(g["res"]), _res_in(container_stem)), "maps": {"color": maps["color"]},
			"normal_dx": bool(g.get("dx", false)), "rough_ch": 0, "rough_inv": false}
		if maps.has("normal"):
			s["maps"]["normal"] = maps["normal"]
		if maps.has("rough"):
			s["maps"]["rough"] = maps["rough"]
		elif maps.has("packed"):
			s["maps"]["rough"] = maps["packed"]
			s["rough_ch"] = 1
		elif maps.has("gloss"):
			s["maps"]["rough"] = maps["gloss"]
			s["rough_inv"] = true
		if maps.has("preview"):
			s["maps"]["preview"] = maps["preview"]
		s["color_only"] = not s["maps"].has("normal") and not s["maps"].has("rough")
		out.append(s)
	return out


## The maps of a glTF file's first material: {maps: {color, normal, packed}, dx}.
## glTF normals are OpenGL style and roughness is the green channel.
static func sets_from_gltf(text: String, dir: String) -> Dictionary:
	var json := JSON.new()
	if json.parse(text) != OK:
		return {}
	var d: Variant = json.data
	if not (d is Dictionary):
		return {}
	var mats: Array = d.get("materials", [])
	var texs: Array = d.get("textures", [])
	var imgs: Array = d.get("images", [])
	if mats.is_empty():
		return {}
	var m: Dictionary = mats[0]
	var uri := func(info: Variant) -> String:
		if not (info is Dictionary):
			return ""
		var ti := int(info.get("index", -1))
		if ti < 0 or ti >= texs.size():
			return ""
		var si := int(texs[ti].get("source", -1))
		if si < 0 or si >= imgs.size():
			return ""
		var u := String(imgs[si].get("uri", "")).uri_decode()
		if u == "" or u.begins_with("data:"):
			return ""
		return dir.path_join(u) if dir != "" else u
	var pbr: Dictionary = m.get("pbrMetallicRoughness", {})
	var color: String = uri.call(pbr.get("baseColorTexture"))
	if color == "":
		return {}
	var maps := {"color": color}
	var n: String = uri.call(m.get("normalTexture"))
	if n != "":
		maps["normal"] = n
	var mr: String = uri.call(pbr.get("metallicRoughnessTexture"))
	if mr != "":
		maps["packed"] = mr
	return {"maps": maps, "dx": false}


## Megascans downloads carry a JSON file with the surface's real name, its
## colour words and the size of the scanned area ("2x2 m"). Puts them on the
## set they describe: name, tile (metres) and colors.
static func apply_meta(list: Array, metas: Array) -> void:
	for m in metas:
		if not (m is Dictionary) or not (m.has("name") or m.has("id")) or not (m.has("meta") or m.has("maps")):
			continue
		var id := String(m.get("id", "")).to_lower()
		var target: Dictionary = {}
		for st in list:
			if id != "" and String(st["key"]).contains(id):
				target = st
		if target.is_empty() and list.size() == 1 and metas.size() == 1:
			target = list[0]
		if target.is_empty():
			continue
		if m.has("name"):
			target["name"] = String(m["name"])
		elif id != "":
			# No name in the file: the folder's name without the id ("…_blue_04_xeuscei_2k").
			var words := _words(String(target.get("cname", ""))).filter(func(w): return w != id and _res_of(w) == 0)
			if not words.is_empty():
				target["name"] = "_".join(words).capitalize()
		for e in m.get("meta", []):
			if e is Dictionary and String(e.get("key", "")) == "scanArea":
				var t := scan_size(String(e.get("value", "")))
				if t > 0.0:
					target["tile"] = t
		var cols: Variant = m.get("semanticTags", {}).get("color", []) if m.get("semanticTags") is Dictionary else []
		target["colors"] = (cols as Array).map(func(c): return String(c).strip_edges()) if cols is Array else []


## Metres in a scan size such as "2x2 m" or "0.5 x 0.5 m" (the first number), or 0.
static func scan_size(v: String) -> float:
	var num := ""
	for ch in v.strip_edges():
		if (ch >= "0" and ch <= "9") or ch == ".":
			num += ch
		else:
			break
	return float(num) if num.is_valid_float() else 0.0


## Sets with the same name ("Wall Paint" five times) get their colours, or
## else their id, added so they can be told apart.
static func disambiguate(found: Dictionary) -> void:
	var by_name := {}
	for k in found:
		var n := String(found[k]["name"])
		if not by_name.has(n):
			by_name[n] = []
		by_name[n].append(k)
	for n in by_name:
		var keys: Array = by_name[n]
		if keys.size() < 2:
			continue
		var seen := {}
		for k in keys:
			var cols: Array = found[k].get("colors", [])
			var label: String = n + (" (%s)" % ", ".join(cols.slice(0, 2)) if not cols.is_empty() else "")
			if seen.has(label) or cols.is_empty():
				label = n + " (%s)" % String(k).get_slice("_", String(k).get_slice_count("_") - 1)
			seen[label] = true
			found[k]["name"] = label


## Which of two copies of one set to use: the smallest that is at least
## MAX_SIZE (it is scaled down to that anyway), else the largest.
static func _better(a: Dictionary, b: Dictionary) -> bool:
	var ra := int(a.get("res", 0))
	var rb := int(b.get("res", 0))
	if ra == rb:
		return false
	if (ra >= MAX_SIZE) != (rb >= MAX_SIZE):
		return ra >= MAX_SIZE
	return ra < rb if ra >= MAX_SIZE else ra > rb


# --- scanning ------------------------------------------------------------------------

func ensure_scanned() -> void:
	if not scanned_once:
		scan()


func scan() -> void:
	scan_folders(folders())


func scan_folders(list: Array) -> void:
	var found := {}
	for root in list:
		if String(root) != "" and DirAccess.dir_exists_absolute(String(root)):
			_scan_dir(String(root), 0, found, false)
	# Metadata files are read only for the copy of each set that is used.
	for st in found.values():
		if st.has("meta_paths"):
			var metas := []
			for mp in st["meta_paths"]:
				metas.append(_json(FileAccess.get_file_as_string(String(mp))))
			apply_meta([st], metas)
			st.erase("meta_paths")
	disambiguate(found)
	sets = found
	scanned_once = true
	# Forget loads of sets that changed or went away; keep the rest.
	for k in _maps.keys():
		if not sets.has(k):
			_maps.erase(k)
	scanned.emit()


func _scan_dir(dir: String, depth: int, found: Dictionary, in_pack: bool) -> void:
	var d := DirAccess.open(dir)
	if d == null:
		return
	var names := []
	var gltf := {}
	var meta_paths := []
	for f in d.get_files():
		var ext := f.get_extension().to_lower()
		if ext == "zip":
			_scan_zip(dir.path_join(f), found)
		elif ext in IMAGE_EXTS:
			names.append(f)
		elif ext == "gltf":
			gltf[f] = FileAccess.get_file_as_string(dir.path_join(f))
		elif ext == "json":
			meta_paths.append(dir.path_join(f))
		elif ext in MODEL_EXTS:
			in_pack = true
	if not names.is_empty():
		var list := build_sets(names, dir.get_file(), gltf)
		if in_pack:
			list = list.filter(func(st): return not bool(st["color_only"]))
		for st in list:
			st["meta_paths"] = meta_paths
		_add(list, dir, false, found)
	if depth < SCAN_DEPTH:
		for sub in d.get_directories():
			if sub.begins_with(".") or sub.begins_with("_WorldBuilder"):
				continue
			_scan_dir(dir.path_join(sub), depth + 1, found, in_pack)


func _scan_zip(path: String, found: Dictionary) -> void:
	var z := ZIPReader.new()
	if z.open(path) != OK:
		return
	var names := []
	var gltf := {}
	var metas := []
	for f in z.get_files():
		var ext := f.get_extension().to_lower()
		if ext in IMAGE_EXTS:
			names.append(f)
		elif ext == "gltf":
			gltf[f] = z.read_file(f).get_string_from_utf8()
		elif ext == "json":
			metas.append(_json(z.read_file(f).get_string_from_utf8()))
	z.close()
	if not names.is_empty():
		var list := build_sets(names, path.get_file().get_basename(), gltf)
		apply_meta(list, metas)
		_add(list, path, true, found)


static func _json(text: String) -> Variant:
	var j := JSON.new()
	return j.data if j.parse(text) == OK else null


func _add(list: Array, container: String, is_zip: bool, found: Dictionary) -> void:
	for s in list:
		s["container"] = container
		s["zip"] = is_zip
		var k := String(s["key"])
		if not found.has(k) or _better(s, found[k]):
			found[k] = s


## Sets sorted by name, for pickers.
func sorted_sets() -> Array:
	ensure_scanned()
	var out := sets.values()
	out.sort_custom(func(a, b): return String(a["name"]).naturalnocasecmp_to(String(b["name"])) < 0)
	return out


func has_set(key: String) -> bool:
	ensure_scanned()
	return sets.has(key)


func display_name(key: String) -> String:
	return String(sets[key]["name"]) if sets.has(key) else key.capitalize()


## The real-world size one copy of the texture covers, when its files say (Megascans), else `fallback`.
func suggested_tile(key: String, fallback: float) -> float:
	return float(sets[key].get("tile", fallback)) if sets.has(key) else fallback


# --- loading -------------------------------------------------------------------------

## Calls cb(key, maps) with the set's textures: {albedo, normal?, rough?, rough_ch,
## rough_inv, normal_dx, mean (linear Color), mean_lum}. maps is {} when the set
## is not found or cannot be read. May call back before returning.
func request(key: String, cb: Callable) -> void:
	ensure_scanned()
	if _maps.has(key):
		cb.call(key, _maps[key] if not _maps[key].has("error") else {})
		return
	if not sets.has(key):
		cb.call(key, {})
		return
	if _pending.has(key):
		_pending[key].append(cb)
		return
	_pending[key] = [cb]
	_tasks[key]=WorkerThreadPool.add_task(_load_task.bind(key, sets[key].duplicate(true)), false, "load texture set")


## Error text of a set that failed to load, or "".
func load_error(key: String) -> String:
	return String(_maps.get(key, {}).get("error", ""))


func _load_task(key: String, s: Dictionary) -> void:
	call_deferred("_on_loaded", key, load_images(s))


func _on_loaded(key: String, imgs: Dictionary) -> void:
	if _tasks.has(key):
		WorkerThreadPool.wait_for_task_completion(_tasks[key])
		_tasks.erase(key)
	var maps := {}
	if imgs.has("color"):
		maps["albedo"] = ImageTexture.create_from_image(imgs["color"])
		if imgs.has("normal"):
			maps["normal"] = ImageTexture.create_from_image(imgs["normal"])
		if imgs.has("rough"):
			maps["rough"] = ImageTexture.create_from_image(imgs["rough"])
		for k in ["rough_ch", "rough_inv", "normal_dx", "mean", "mean_lum"]:
			maps[k] = imgs[k]
	else:
		maps["error"] = String(imgs.get("error", "could not read the texture"))
		push_warning("[wb] texture set %s: %s" % [key, maps["error"]])
	_maps[key] = maps
	var cbs: Array = _pending.get(key, [])
	_pending.erase(key)
	for cb in cbs:
		if (cb as Callable).is_valid():
			(cb as Callable).call(key, maps if not maps.has("error") else {})


## Reads and prepares a set's images (any thread): {color, normal?, rough?, ...}
## or {error}.
static func load_images(s: Dictionary) -> Dictionary:
	var z: ZIPReader = null
	if bool(s.get("zip", false)):
		z = ZIPReader.new()
		if z.open(String(s["container"])) != OK:
			return {"error": "cannot open %s" % String(s["container"]).get_file()}
	var maps: Dictionary = s["maps"]
	var col := _read_image(s, z, String(maps["color"]))
	if col == null:
		if z:
			z.close()
		return {"error": "cannot read %s" % String(maps["color"]).get_file()}
	col.convert(Image.FORMAT_RGB8)
	_fit(col)
	var out := {"rough_ch": int(s.get("rough_ch", 0)), "rough_inv": bool(s.get("rough_inv", false)),
		"normal_dx": bool(s.get("normal_dx", false))}
	var mean := _mean_linear(col)
	out["mean"] = mean
	out["mean_lum"] = 0.2126 * mean.r + 0.7152 * mean.g + 0.0722 * mean.b
	col.generate_mipmaps()
	out["color"] = col
	if maps.has("normal"):
		var n := _read_image(s, z, String(maps["normal"]))
		if n:
			n.convert(Image.FORMAT_RGB8)
			_fit(n)
			n.generate_mipmaps(true)
			out["normal"] = n
	if maps.has("rough"):
		var r := _read_image(s, z, String(maps["rough"]))
		if r:
			r.convert(Image.FORMAT_RGB8)
			_fit(r)
			r.generate_mipmaps()
			out["rough"] = r
	if z:
		z.close()
	return out


static func _read_bytes(s: Dictionary, z: ZIPReader, path: String) -> PackedByteArray:
	if z:
		return z.read_file(path) if z.file_exists(path) else PackedByteArray()
	return FileAccess.get_file_as_bytes(String(s["container"]).path_join(path))


static func _read_image(s: Dictionary, z: ZIPReader, path: String) -> Image:
	var bytes := _read_bytes(s, z, path)
	if bytes.is_empty():
		return null
	var img := Image.new()
	var err := ERR_FILE_UNRECOGNIZED
	match path.get_extension().to_lower():
		"png": err = img.load_png_from_buffer(bytes)
		"jpg", "jpeg": err = img.load_jpg_from_buffer(bytes)
		"webp": err = img.load_webp_from_buffer(bytes)
		"tga": err = img.load_tga_from_buffer(bytes)
		"bmp": err = img.load_bmp_from_buffer(bytes)
	if err != OK or img.is_empty():
		return null
	if img.is_compressed():
		img.decompress()
	return img


## Scales down to MAX_SIZE: halving (a box filter) first, so large maps do not alias.
static func _fit(img: Image, limit: int = MAX_SIZE) -> void:
	while maxi(img.get_width(), img.get_height()) >= limit * 2:
		img.shrink_x2()
	var w := img.get_width()
	var h := img.get_height()
	if maxi(w, h) > limit:
		var k := float(limit) / maxi(w, h)
		img.resize(maxi(1, roundi(w * k)), maxi(1, roundi(h * k)), Image.INTERPOLATE_CUBIC)


static func _mean_linear(img: Image) -> Color:
	var m := img.duplicate() as Image
	while maxi(m.get_width(), m.get_height()) > 16:
		m.shrink_x2()
	var acc := Color(0, 0, 0, 0)
	var n := 0
	for y in m.get_height():
		for x in m.get_width():
			var c := m.get_pixel(x, y).srgb_to_linear()
			acc += Color(c.r, c.g, c.b, 0)
			n += 1
	return Color(acc.r / n, acc.g / n, acc.b / n) if n > 0 else Color(0.5, 0.5, 0.5)


# --- thumbnails -----------------------------------------------------------------------

## The set's thumbnail if ready; otherwise starts making it (thumb_ready follows).
func thumbnail(key: String) -> Texture2D:
	if _thumbs.has(key):
		return _thumbs[key]
	if sets.has(key) and not _thumb_pending.has(key):
		_thumb_pending[key] = true
		_thumb_tasks[key]=WorkerThreadPool.add_task(_thumb_task.bind(key, sets[key].duplicate(true)), false, "texture thumbnail")
	return null


func _thumb_task(key: String, s: Dictionary) -> void:
	var maps: Dictionary = s["maps"]
	var entry := String(maps.get("preview", maps["color"]))
	var stamp_src := String(s["container"]) if bool(s["zip"]) else String(s["container"]).path_join(entry)
	var cache := "%s/%s.png" % [THUMB_DIR, ("%s|%s|%d|%d" % [s["container"], entry, FileAccess.get_modified_time(stamp_src), THUMB_SIZE]).md5_text()]
	var img: Image = null
	if FileAccess.file_exists(cache):
		img = Image.load_from_file(cache)
	if img == null:
		var z: ZIPReader = null
		if bool(s["zip"]):
			z = ZIPReader.new()
			if z.open(String(s["container"])) != OK:
				z = null
		if z or not bool(s["zip"]):
			img = _read_image(s, z, entry)
			if z:
				z.close()
		if img:
			img.convert(Image.FORMAT_RGB8)
			var side := mini(img.get_width(), img.get_height())     # centre square
			img = img.get_region(Rect2i((img.get_width() - side) / 2, (img.get_height() - side) / 2, side, side))
			_fit(img, THUMB_SIZE)
			DirAccess.make_dir_recursive_absolute(THUMB_DIR)
			img.save_png(cache)
	call_deferred("_on_thumb", key, img)


func _on_thumb(key: String, img: Image) -> void:
	if _thumb_tasks.has(key):
		WorkerThreadPool.wait_for_task_completion(_thumb_tasks[key])
		_thumb_tasks.erase(key)
	_thumb_pending.erase(key)
	if img:
		_thumbs[key] = ImageTexture.create_from_image(img)
		thumb_ready.emit(key)
