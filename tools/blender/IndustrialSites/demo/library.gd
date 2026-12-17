extends RefCounted
## Loads the modular GLBs and hands out meshes, collision shapes and shared PBR materials by asset name.

const SWAY := {"leaf": .9}
static var root := ProjectSettings.globalize_path("res://").path_join("../out").simplify_path()
static var serial := DisplayServer.get_name() == "headless" # the dummy renderer cannot take meshes from threads
var info := {}                                              # asset -> json entry
var meshes := {}                                            # asset -> part -> [L0, L1, L2, L3]
var solid := {}                                             # asset -> part -> collision mesh
var shapes := {}                                            # asset -> ConcavePolygonShape3D
var mats := {}
var ready_in := 0.0


func _init() -> void:
	var t0 := Time.get_ticks_msec()
	for f in DirAccess.get_files_at(root.path_join("textures")):
		if f.ends_with("_albedo.jpg"):
			_material(f.trim_suffix("_albedo.jpg"))
	var files := []
	for f in DirAccess.get_files_at(root.path_join("assets")):
		if f.ends_with(".json"):
			files.append(f.trim_suffix(".json"))
			var part: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(root.path_join("assets/" + f)))
			info.merge(part)
	var scenes := []
	scenes.resize(files.size())
	if serial:
		for i in files.size():
			scenes[i] = scan(root.path_join("assets/%s.glb" % files[i]))
	else:
		var job := WorkerThreadPool.add_group_task(func(i): scenes[i] = scan(root.path_join("assets/%s.glb" % files[i])), files.size())
		WorkerThreadPool.wait_for_group_task_completion(job)
	for s in scenes:
		for key in s:
			var bits: PackedStringArray = key.split("__")
			var box := meshes if bits[2] != "C" else solid
			if not box.has(bits[0]):
				box[bits[0]] = {}
			if bits[2] == "C":
				box[bits[0]][bits[1]] = s[key]
			else:
				if not box[bits[0]].has(bits[1]):
					box[bits[0]][bits[1]] = [null, null, null, null]
				box[bits[0]][bits[1]][int(bits[2].substr(1))] = dress(s[key])
	ready_in = (Time.get_ticks_msec() - t0) / 1000.0


## Every mesh in a GLB, keyed by node name. Safe on a worker thread.
static func scan(path: String) -> Dictionary:
	var doc := GLTFDocument.new()
	var st := GLTFState.new()
	if doc.append_from_file(path, st) != OK:
		push_error("Missing %s: run build.py first" % path)
		return {}
	var out := {}
	for n in st.nodes:
		if n.mesh >= 0:
			var m: ImporterMesh = st.meshes[n.mesh].mesh
			out[n.original_name] = m.get_mesh()
	return out


func _image(name: String, kind: String) -> Texture2D:
	var p := root.path_join("textures/%s_%s.jpg" % [name, kind])
	if not FileAccess.file_exists(p):
		return null
	var img := Image.load_from_file(p)
	img.generate_mipmaps(kind == "normal")
	return ImageTexture.create_from_image(img)


func _material(name: String) -> void:
	if name == "water":
		var w := ShaderMaterial.new()
		w.shader = preload("res://falls.gdshader")
		mats[name] = w
		return
	if name == "glass":
		var g := StandardMaterial3D.new()
		g.vertex_color_use_as_albedo = true
		g.albedo_color = Color(1, 1, 1, .42)
		g.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		g.roughness = .08
		g.metallic_specular = .7
		mats[name] = g
		return
	var m := ShaderMaterial.new()
	m.shader = preload("res://surface.gdshader")
	for k in {"albedo_map": "albedo", "normal_map": "normal", "orm_map": "orm"}:
		m.set_shader_parameter(k, _image(name, {"albedo_map": "albedo", "normal_map": "normal", "orm_map": "orm"}[k]))
	if name == "glow" or name == "screen":
		m.set_shader_parameter("glow", 1.6 if name == "glow" else 1.1)
		m.set_shader_parameter("glow_map", _image(name, "emission" if name == "screen" else "albedo"))
	m.set_shader_parameter("sway", SWAY.get(name, 0.0))
	mats[name] = m


func dress(mesh: ArrayMesh) -> ArrayMesh:
	for i in mesh.get_surface_count():
		var old := mesh.surface_get_material(i)
		var n := old.resource_name.get_slice(".", 0) if old else "concrete"
		mesh.surface_set_material(i, mats.get(n, mats.concrete))
	return mesh


func shape(asset: String) -> ConcavePolygonShape3D:
	if not shapes.has(asset):
		var f := PackedVector3Array()
		for p in solid.get(asset, {}):
			if p.get_slice("_", 0) in ["leaf", "hinge"]:    # doors that open never block
				continue
			var off := v3(info[asset].parts[p].pivot)
			for v in solid[asset][p].get_faces():
				f.append(v + off)
		var s: ConcavePolygonShape3D = null
		if f.size():
			s = ConcavePolygonShape3D.new()
			s.backface_collision = true
			s.set_faces(f)
		shapes[asset] = s
	return shapes[asset]


static func v3(a: Array, dz := 0.0) -> Vector3:
	return Vector3(a[0], a[2] + dz, -a[1])


## Builds a moving object: one node per part, pivots and parents as authored. LODs switch by distance.
func rig(asset: String) -> Node3D:
	var root3 := Node3D.new()
	root3.name = asset
	var parts: Dictionary = info[asset].parts
	var made := {}
	for p in parts:
		var n := Node3D.new()
		n.name = p.validate_node_name()
		made[p] = n
		n.set_meta("pivot", v3(parts[p].pivot))
	for p in parts:
		var up = parts[p].parent
		(made[up] if up and made.has(up) else root3).add_child(made[p])
		made[p].position = made[p].get_meta("pivot") - (made[up].get_meta("pivot") if up and made.has(up) else Vector3.ZERO)
		var rad: float = info[asset].rad
		for k in 4:
			var mesh = meshes[asset].get(p, [null, null, null, null])[k]
			if mesh:
				var mi := MeshInstance3D.new()
				mi.mesh = mesh
				var d := lods(rad)
				mi.visibility_range_begin = 0.0 if k == 0 else d[k - 1]
				mi.visibility_range_end = d[k]
				made[p].add_child(mi)
	root3.set_meta("parts", made)
	return root3


static func lods(rad: float) -> Array:
	return [rad * 7 + 14, rad * 17 + 30, rad * 36 + 50, clampf(rad * 80 + 60, 80, 6000)]
