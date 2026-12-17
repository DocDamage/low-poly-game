class_name WaterView
extends Node3D
## Draws the water painted in a WaterMap and makes it move.
##
## - The bed and the surface are drawn in chunks (1/16 of the mask a side) where
##   there is water, each a grid whose density follows how big it is on screen.
## - Reflections: a second camera, mirrored under the water, renders the placed
##   objects and a sky into a texture the surface samples (Quality: Low turns it off).
## - Ripples: a small wave simulation that follows the camera takes splashes
##   (objects dropped in) and wakes (objects moved through the water).
## - Rain: falling streaks and a ring for every drop that lands (in the shader).
## - Boats float at the water line and ride the waves (only their model moves;
##   the saved position does not).

const CHUNKS := 16                 # per side of the mask
const SIM_RES := 512
const SIM_SIZE := 128.0            # metres the ripple simulation covers
const MAX_DROPS := 48
const REFLECT_LAYER := 1 << 1      # render layer 2: placed objects (see PlacedObject)

var map: WaterMap
var world: Node                    # BuilderWorld
var quality := "medium"

var _meshes: Array = []            # ArrayMesh per level of detail (64, 32, 16, 8, 4 quads a side)
var _bed_mat: ShaderMaterial
var _water_mat: ShaderMaterial
var _chunks := {}                  # Vector2i -> {bed, water, lod}
var _chunk_version := -1
var _mesh_span := 0.0
var _time := 0.0
var _waves_key := ""

var _refl_vp: SubViewport
var _refl_cam: Camera3D

var _sim: Array = []               # two SubViewports, run in turn
var _sim_mats: Array = []
var _sim_step := 0
var _sim_origin := Vector2.INF
var _sim_reset := 2
var _sim_idle := 999.0
var _drops: Array = []             # Vector4(world x, world z, radius m, height m)

var _rain: GPUParticles3D
var _splashes: Array = []
var _splash_next := 0

var _plane := -0.35                # height of the water the reflection mirrors (the one nearest the view)
var _floaters := {}                # uid -> true (boats)
var _last_pos := {}                # uid -> Vector3, for wakes
var _bobbing := {}                 # uid -> true while its model is moved
var _swimmers := {}                # uid -> swim path {key, r, a, w, ph, amp} (fish and sea animals)
var _swimming := {}                # uid -> true while its model is away from its saved place
var _held := {}                    # uid -> true: selected, so it stays where it is saved
var _unreflected := {}             # uid -> model id: wholly under the water, so left out of the reflection
var _refl_check := 0.0

## Swimming is animated within this distance of the middle of the view (or the
## view's width, if larger); farther fish hold still.
const SWIM_VIEW := 260.0


func setup(p_map: WaterMap, p_world: Node) -> void:
	map = p_map
	world = p_world
	map.changed.connect(_on_map_changed)


func _ready() -> void:
	process_priority = 10          # after the camera rig moved the camera
	_mesh_span = map.span
	for n in [64, 32, 16, 8, 4]:
		_meshes.append(grid_mesh(map.span / CHUNKS, n))
	_bed_mat = ShaderMaterial.new()
	_bed_mat.shader = _shader(WaterShaders.BED)
	_water_mat = ShaderMaterial.new()
	_water_mat.shader = _shader(WaterShaders.WATER)
	_water_mat.render_priority = 1
	_water_mat.set_shader_parameter("detail_tex", _noise_tex(512, 0.012, true, 4, FastNoiseLite.TYPE_SIMPLEX_SMOOTH, 11))
	_water_mat.set_shader_parameter("foam_tex", _noise_tex(256, 0.045, false, 3, FastNoiseLite.TYPE_CELLULAR, 5))
	_build_reflection()
	_build_sim()
	_build_rain()
	for i in 4:
		_splashes.append(_build_splash())
	world.objects_changed.connect(_scan_floaters)
	world.object_transformed.connect(_on_object_moved)
	apply_settings()
	_on_map_changed()


static var _shader_cache := {}


static func _shader(code: String) -> Shader:
	if not _shader_cache.has(code):
		var sh := Shader.new()
		sh.code = code
		_shader_cache[code] = sh
	return _shader_cache[code]


## The shared bits every water- and terrain-aware material needs (ground, bed,
## water, grid, brush rings): WaterShaders.FIELD's uniforms.
func bind_field(mat: ShaderMaterial) -> void:
	mat.set_shader_parameter("water_mask", map.texture)
	mat.set_shader_parameter("water_span", map.span)
	mat.set_shader_parameter("water_depth_max", float(map.setting("depth")))
	mat.set_shader_parameter("water_bathy", map.bathy_texture)
	mat.set_shader_parameter("has_bathy", map.has_bathy)
	mat.set_shader_parameter("bathy_max", map.bathy_max)
	mat.set_shader_parameter("water_level", map.level())
	mat.set_shader_parameter("has_water", not map.empty)
	mat.set_shader_parameter("water_base", map.base_texture)
	mat.set_shader_parameter("has_base", map.has_base and not map.empty)
	var t: TerrainMap = map.terrain
	if t:
		mat.set_shader_parameter("terrain_tex", t.texture)
		mat.set_shader_parameter("terrain_span", t.span)
		mat.set_shader_parameter("has_terrain", not t.flat)


static func _noise_tex(size: int, freq: float, normal: bool, octaves: int, kind: int, seed: int) -> NoiseTexture2D:
	var n := FastNoiseLite.new()
	n.noise_type = kind
	n.frequency = freq
	n.fractal_octaves = octaves
	n.seed = seed
	if kind == FastNoiseLite.TYPE_CELLULAR:
		n.cellular_return_type = FastNoiseLite.RETURN_DISTANCE2_SUB
	var t := NoiseTexture2D.new()
	t.width = size
	t.height = size
	t.seamless = true
	t.noise = n
	t.generate_mipmaps = true
	if normal:
		t.as_normal_map = true
		t.bump_strength = 6.0
	return t


## A flat n × n grid over a square chunk `c` metres a side (centred), with a skirt
## hanging from its edge (UV2.x = 1) that hides the cracks between chunks of
## different density. The ground (GridView) uses the same meshes.
static func grid_mesh(c: float, n: int) -> ArrayMesh:
	var verts := PackedVector3Array()
	var uv2 := PackedVector2Array()
	var idx := PackedInt32Array()
	var step := c / n
	for z in n + 1:
		for x in n + 1:
			verts.append(Vector3(-c * 0.5 + x * step, 0.0, -c * 0.5 + z * step))
			uv2.append(Vector2.ZERO)
	for z in n:
		for x in n:
			var a := z * (n + 1) + x
			idx.append_array([a, a + 1, a + n + 1, a + 1, a + n + 2, a + n + 1])
	# Skirt: the border loop, once at the top and once hanging down.
	var loop: Array = []
	for x in n + 1:
		loop.append(x)
	for z in range(1, n + 1):
		loop.append(z * (n + 1) + n)
	for x in range(n - 1, -1, -1):
		loop.append(n * (n + 1) + x)
	for z in range(n - 1, 0, -1):
		loop.append(z * (n + 1))
	var base := verts.size()
	for i in loop:
		verts.append(verts[i])
		uv2.append(Vector2(1, 0))
	for k in loop.size():
		var a: int = loop[k]
		var b: int = loop[(k + 1) % loop.size()]
		var a2 := base + k
		var b2 := base + (k + 1) % loop.size()
		idx.append_array([a, b, a2, b, b2, a2])
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = verts
	arrays[Mesh.ARRAY_TEX_UV2] = uv2
	var normals := PackedVector3Array()
	normals.resize(verts.size())
	normals.fill(Vector3.UP)
	arrays[Mesh.ARRAY_NORMAL] = normals
	arrays[Mesh.ARRAY_INDEX] = idx
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	return m


# --- settings -----------------------------------------------------------------------------

func _color(key: String) -> Color:
	var c: Array = map.setting(key)
	return Color(float(c[0]), float(c[1]), float(c[2]))


## Colours, wind, clarity, rain: from the map's settings.
func apply_settings() -> void:
	if _water_mat == null:
		return
	for m in [_bed_mat, _water_mat]:
		bind_field(m)
	var wind := float(map.setting("wind"))
	var rain := clampf(float(map.setting("rain")), 0.0, 1.0)
	var a := deg_to_rad(float(map.setting("wind_dir")))
	_water_mat.set_shader_parameter("shallow_color", _color("shallow"))
	_water_mat.set_shader_parameter("deep_color", _color("deep"))
	_water_mat.set_shader_parameter("clarity", float(map.setting("clarity")))
	_water_mat.set_shader_parameter("wind", wind)
	_water_mat.set_shader_parameter("wind_vec", Vector2(cos(a), sin(a)))
	_water_mat.set_shader_parameter("rain", rain)
	_water_mat.set_shader_parameter("body_light", lerpf(1.0, 0.6, rain))
	_water_mat.set_shader_parameter("glint", lerpf(1.0, 0.15, rain))
	_bed_mat.set_shader_parameter("caustic_light", lerpf(1.0, 0.25, rain))
	var wa := PackedVector4Array()
	var wb := PackedVector4Array()
	for w in map.waves():
		wa.append(w[0])
		wb.append(w[1])
	_water_mat.set_shader_parameter("wave_a", wa)
	_water_mat.set_shader_parameter("wave_b", wb)
	_water_mat.set_shader_parameter("sky_zenith", Color(0.22, 0.4, 0.7).lerp(Color(0.4, 0.42, 0.45), rain))
	_water_mat.set_shader_parameter("sky_horizon", Color(0.74, 0.82, 0.9).lerp(Color(0.6, 0.62, 0.64), rain))
	if _rain:
		_rain.emitting = rain > 0.0
		_rain.amount_ratio = maxf(rain, 0.01)
	for s in _sim_mats:
		(s as ShaderMaterial).set_shader_parameter("water_mask", map.texture)
		(s as ShaderMaterial).set_shader_parameter("water_span", map.span)


func set_ground_color(c: Color) -> void:
	if _bed_mat:
		_bed_mat.set_shader_parameter("ground_color", c)


## Depth, level, wind or colours changed (the mask did not).
func settings_changed() -> void:
	apply_settings()
	_chunk_version = -1


## The ground's heights changed: the bed follows them.
func terrain_changed() -> void:
	apply_settings()
	_chunk_version = -1


## View ▸ Quality: low has no reflections and a coarser surface.
func set_quality(q: String) -> void:
	quality = q
	_chunk_version = -1


func _on_map_changed() -> void:
	if _water_mat == null:
		return
	if not is_equal_approx(_mesh_span, map.span):
		_mesh_span = map.span
		_meshes.clear()
		for n in [64, 32, 16, 8, 4]:
			_meshes.append(grid_mesh(map.span / CHUNKS, n))
		for c in _chunks:
			_chunks[c]["lod"] = -1
			for n in ["bed", "water"]:
				_chunks[c][n].queue_free()
		_chunks.clear()
	apply_settings()
	_chunk_version = -1
	_scan_floaters()


# --- chunks -------------------------------------------------------------------------------

func _chunk_center(c: Vector2i) -> Vector2:
	var s := map.span / CHUNKS
	return Vector2(-map.span * 0.5 + (c.x + 0.5) * s, -map.span * 0.5 + (c.y + 0.5) * s)


## Chunks with water in or next to them.
func _wanted_chunks() -> Dictionary:
	var out := {}
	for o in map.occupied(CHUNKS):
		for dy in range(-1, 2):
			for dx in range(-1, 2):
				var c := Vector2i(o.x + dx, o.y + dy)
				if c.x >= 0 and c.y >= 0 and c.x < CHUNKS and c.y < CHUNKS:
					out[c] = true
	return out


func _sync_chunks() -> void:
	var want := _wanted_chunks()
	for c in _chunks.keys():
		if not want.has(c):
			for n in ["bed", "water"]:
				_chunks[c][n].queue_free()
			_chunks.erase(c)
	var s := map.span / CHUNKS
	var lo := map.terrain.lo if map.terrain and not map.terrain.flat else 0.0
	var hi := map.terrain.hi if map.terrain and not map.terrain.flat else 0.0
	var aabb := AABB(Vector3(-s * 0.5 - 2.0, lo - map.max_depth() - 4.0, -s * 0.5 - 2.0),
		Vector3(s + 4.0, hi - lo + map.max_depth() + 8.0, s + 4.0))
	for c in want:
		if _chunks.has(c):
			for n in ["bed", "water"]:
				(_chunks[c][n] as MeshInstance3D).custom_aabb = aabb
			continue
		var ctr := _chunk_center(c)
		var e := {"lod": -1}
		for n in ["bed", "water"]:
			var mi := MeshInstance3D.new()
			mi.name = "%s_%d_%d" % [n, c.x, c.y]
			mi.material_override = _bed_mat if n == "bed" else _water_mat
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			mi.position = Vector3(ctr.x, 0.0, ctr.y)
			mi.custom_aabb = aabb
			mi.layers = 1
			add_child(mi)
			e[n] = mi
		_chunks[c] = e
	_chunk_version = map.version


func _update_lods(cam: Camera3D) -> void:
	var vp_h := maxf(1.0, get_viewport().get_visible_rect().size.y)
	var s := map.span / CHUNKS
	var px := 9.0 if quality == "high" else (12.0 if quality == "medium" else 18.0)
	for c in _chunks:
		var ctr := _chunk_center(c)
		var ppm: float
		if cam.projection == Camera3D.PROJECTION_ORTHOGONAL:
			ppm = vp_h / maxf(cam.size, 0.01)
		else:
			var d := maxf(1.0, cam.global_position.distance_to(Vector3(ctr.x, _plane, ctr.y)) - s * 0.6)
			ppm = vp_h / (2.0 * d * tan(deg_to_rad(cam.fov) * 0.5))
		var want_m := px / ppm
		var lod := clampi(int(round(log(want_m / (s / 64.0)) / log(2.0))), 0, _meshes.size() - 1)
		var e: Dictionary = _chunks[c]
		if e["lod"] != lod:
			e["lod"] = lod
			for n in ["bed", "water"]:
				var mi: MeshInstance3D = e[n]
				mi.mesh = _meshes[lod]
				if n=="water":mi.set_instance_shader_parameter("grid_spacing", s / float(64 >> lod))


# --- reflection --------------------------------------------------------------------------

func _build_reflection() -> void:
	_refl_vp = SubViewport.new()
	_refl_vp.name = "Reflection"
	_refl_vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
	_refl_vp.msaa_3d = Viewport.MSAA_DISABLED
	_refl_vp.positional_shadow_atlas_size = 0
	_refl_vp.audio_listener_enable_3d = false
	_refl_vp.transparent_bg = true      # alpha: where an object is; the water draws the sky itself
	add_child(_refl_vp)
	_refl_cam = Camera3D.new()
	_refl_cam.cull_mask = REFLECT_LAYER
	var e := Environment.new()
	e.background_mode = Environment.BG_CLEAR_COLOR
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	e.ambient_light_color = Color(0.78, 0.82, 0.9)
	e.ambient_light_energy = 0.6
	e.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	_refl_cam.environment = e
	_refl_vp.add_child(_refl_cam)
	_refl_cam.current = true


func _update_reflection(cam: Camera3D, visible_water: bool) -> void:
	var on := visible_water and quality != "low"
	_refl_vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS if on else SubViewport.UPDATE_DISABLED
	_water_mat.set_shader_parameter("has_refl", on)
	if not on:
		return
	var vs := get_viewport().get_visible_rect().size
	var k := 0.75 if quality == "high" else 0.5
	var want := Vector2i(maxi(16, int(vs.x * k)), maxi(16, int(vs.y * k)))
	if _refl_vp.size != want:
		_refl_vp.size = want
	# Mirror the camera in the water plane (its picture is upside down; the shader flips it).
	# Lakes can lie at different heights: the mirror is the one nearest the view's centre.
	var L := _plane
	var xf := cam.global_transform
	var o := xf.origin
	var b := xf.basis
	var m := func(v: Vector3) -> Vector3: return Vector3(v.x, -v.y, v.z)
	_refl_cam.global_transform = Transform3D(Basis(m.call(b.x), -m.call(b.y), m.call(b.z)), Vector3(o.x, 2.0 * L - o.y, o.z))
	_refl_cam.projection = cam.projection
	_refl_cam.fov = cam.fov
	_refl_cam.size = cam.size
	_refl_cam.near = cam.near
	_refl_cam.far = cam.far
	_refl_cam.keep_aspect = cam.keep_aspect
	_water_mat.set_shader_parameter("refl_tex", _refl_vp.get_texture())


# --- ripple simulation ----------------------------------------------------------------------

func _build_sim() -> void:
	for i in 2:
		var vp := SubViewport.new()
		vp.name = "Ripples%d" % i
		vp.size = Vector2i(SIM_RES, SIM_RES)
		vp.transparent_bg = true
		vp.disable_3d = true
		vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
		var rect := ColorRect.new()
		rect.size = Vector2(SIM_RES, SIM_RES)
		var mat := ShaderMaterial.new()
		mat.shader = _shader(WaterShaders.SIM)
		mat.set_shader_parameter("dom_size", SIM_SIZE)
		rect.material = mat
		vp.add_child(rect)
		add_child(vp)
		_sim.append(vp)
		_sim_mats.append(mat)
	(_sim_mats[0] as ShaderMaterial).set_shader_parameter("prev", (_sim[1] as SubViewport).get_texture())
	(_sim_mats[1] as ShaderMaterial).set_shader_parameter("prev", (_sim[0] as SubViewport).get_texture())


## Disturbs the water at p: a bump (height > 0) or a dip, `radius` metres wide.
func add_drop(p: Vector2, radius: float, height: float) -> void:
	if map.empty or not map.is_water(p, 0.02):
		return
	if _drops.size() < MAX_DROPS:
		_drops.append(Vector4(p.x, p.y, maxf(radius, 0.15), height))
	_sim_idle = 0.0


func _step_sim(target: Vector3, delta: float) -> void:
	_sim_idle += delta
	var active := _sim_idle < 14.0
	_water_mat.set_shader_parameter("has_sim", active)
	if not active:
		_sim_reset = 2
		return
	var cell := SIM_SIZE / SIM_RES
	var origin := Vector2(snappedf(target.x, cell), snappedf(target.z, cell)) - Vector2.ONE * SIM_SIZE * 0.5
	var shift := Vector2.ZERO if _sim_origin == Vector2.INF else (origin - _sim_origin) / cell
	_sim_origin = origin
	var i := _sim_step % 2
	var mat: ShaderMaterial = _sim_mats[i]
	mat.set_shader_parameter("shift", Vector2(round(shift.x), round(shift.y)))
	mat.set_shader_parameter("dom_origin", origin)
	mat.set_shader_parameter("reset", _sim_reset > 0)
	var packed := PackedVector4Array()
	for d in _drops:
		var v: Vector4 = d
		packed.append(Vector4((v.x - origin.x) / SIM_SIZE, (v.y - origin.y) / SIM_SIZE, v.z / SIM_SIZE, v.w * 2.0))
	_drops.clear()
	while packed.size() < MAX_DROPS:
		packed.append(Vector4.ZERO)
	mat.set_shader_parameter("drops", packed)
	mat.set_shader_parameter("drop_count", 0 if _sim_reset > 0 else MAX_DROPS)
	_sim_reset = maxi(0, _sim_reset - 1)
	(_sim[i] as SubViewport).render_target_update_mode = SubViewport.UPDATE_ONCE
	_water_mat.set_shader_parameter("sim_tex", (_sim[i] as SubViewport).get_texture())
	_water_mat.set_shader_parameter("sim_origin", origin)
	_water_mat.set_shader_parameter("sim_size", SIM_SIZE)
	_sim_step += 1


# --- rain and splashes ---------------------------------------------------------------------

func _build_rain() -> void:
	_rain = GPUParticles3D.new()
	_rain.name = "Rain"
	_rain.amount = 9000
	_rain.lifetime = 1.0
	_rain.preprocess = 1.0
	_rain.emitting = false
	_rain.local_coords = false
	_rain.visibility_aabb = AABB(Vector3(-90, -40, -90), Vector3(180, 80, 180))
	_rain.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var pm := ParticleProcessMaterial.new()
	pm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	pm.emission_box_extents = Vector3(45, 1, 45)
	pm.direction = Vector3(0.12, -1, 0.05)
	pm.spread = 2.0
	pm.initial_velocity_min = 24.0
	pm.initial_velocity_max = 30.0
	pm.gravity = Vector3(0, -9.8, 0)
	pm.particle_flag_align_y = true
	_rain.process_material = pm
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for a in [0.0, PI * 0.5]:
		var d := Vector3(cos(a), 0, sin(a)) * 0.012
		var top := Vector3(0, 0.45, 0)
		var bot := Vector3(0, -0.45, 0)
		for v in [bot - d, top - d, top + d, bot - d, top + d, bot + d]:
			st.add_vertex(v)
	var mesh := st.commit()
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mat.albedo_color = Color(0.82, 0.86, 0.92, 0.32)
	mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	mesh.surface_set_material(0, mat)
	_rain.draw_pass_1 = mesh
	add_child(_rain)


func _build_splash() -> GPUParticles3D:
	var p := GPUParticles3D.new()
	p.amount = 90
	p.lifetime = 1.3
	p.one_shot = true
	p.explosiveness = 0.92
	p.emitting = false
	p.local_coords = false
	p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	p.visibility_aabb = AABB(Vector3(-20, -2, -20), Vector3(40, 30, 40))
	var pm := ParticleProcessMaterial.new()
	pm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_RING
	pm.emission_ring_axis = Vector3.UP
	pm.emission_ring_height = 0.1
	pm.emission_ring_radius = 1.0
	pm.emission_ring_inner_radius = 0.6
	pm.direction = Vector3(0, 1, 0)
	pm.spread = 28.0
	pm.initial_velocity_min = 3.0
	pm.initial_velocity_max = 7.0
	pm.gravity = Vector3(0, -9.8, 0)
	pm.scale_min = 0.6
	pm.scale_max = 1.4
	var fade := Gradient.new()
	fade.set_color(0, Color(1, 1, 1, 0.95))
	fade.set_color(1, Color(1, 1, 1, 0.0))
	var gt := GradientTexture1D.new()
	gt.gradient = fade
	pm.color_ramp = gt
	p.process_material = pm
	var q := QuadMesh.new()
	q.size = Vector2(0.16, 0.16)
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mat.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	mat.vertex_color_use_as_albedo = true
	mat.albedo_color = Color(0.92, 0.96, 1.0)
	q.material = mat
	p.draw_pass_1 = q
	add_child(p)
	return p


## Something `size` metres across fell into the water at p: spray and rings.
func splash(p: Vector3, size: float) -> void:
	var xz := Vector2(p.x, p.z)
	if not map.is_water(xz, 0.05):
		return
	var r := clampf(size * 0.32, 0.4, 5.0)
	add_drop(xz, r, -clampf(size * 0.05, 0.04, 0.35))
	var sp: GPUParticles3D = _splashes[_splash_next]
	_splash_next = (_splash_next + 1) % _splashes.size()
	var pm: ParticleProcessMaterial = sp.process_material
	pm.emission_ring_radius = r
	pm.emission_ring_inner_radius = r * 0.55
	var v := clampf(2.5 + size * 0.6, 3.0, 11.0)
	pm.initial_velocity_min = v * 0.5
	pm.initial_velocity_max = v
	sp.amount_ratio = clampf(0.3 + size * 0.1, 0.3, 1.0)
	sp.global_position = Vector3(p.x, map.level_at(xz), p.z)
	sp.restart()
	sp.emitting = true


# --- boats and wakes -------------------------------------------------------------------------

func _scan_floaters() -> void:
	var keep := {}
	var fish := {}
	for o in world.objects.values():
		var e := Catalog.get_asset(o.asset_id)
		match WaterMap.behaviour(e, String(e.get("layer", o.layer))):
			"float": keep[o.uid] = true
			"swim": fish[o.uid] = _swimmers.get(o.uid, {})
	for uid in _bobbing.keys():
		if not keep.has(uid):
			_reset_bob(uid)
	for uid in _swimming.keys():
		if not fish.has(uid):
			_rest_swimmer(uid)
	_floaters = keep
	_swimmers = fish
	_update_reflected()


## The reflection camera mirrors everything on the reflection layer, so a fish or a
## rock under the water would show on the surface as if it stood above it: objects
## wholly under the water are left out of the reflection (and put back when they are not).
func _update_reflected() -> void:
	var under := {}
	if not map.empty:
		for o in world.objects.values():
			if o._model == null:
				continue
			var fc: Vector3 = o.footprint_center()
			var xz := Vector2(fc.x, fc.z)
			if not map.is_water(xz, 0.05):
				continue
			var e := Catalog.get_asset(o.asset_id)
			var top: float = o.position.y + WBUtil.arr_to_vec3(e.get("size", [1, 1, 1]), Vector3.ONE).y * float(o.scale.y)
			if top < map.level_at(xz) - 0.05:
				under[o.uid] = o._model.get_instance_id()
	for uid in _unreflected:
		if under.get(uid) != _unreflected[uid]:
			_set_reflected(uid, true)
	for uid in under:
		if _unreflected.get(uid) != under[uid]:
			_set_reflected(uid, false)
	_unreflected = under


func _set_reflected(uid: String, on: bool) -> void:
	var o = world.get_object(uid)
	if o == null or o._model == null:
		return
	for gi in o._model.find_children("*", "GeometryInstance3D", true, false):
		(gi as GeometryInstance3D).set_layer_mask_value(2, on)


# --- fish -------------------------------------------------------------------------------------
# A fish swims an oval around the place it is saved at, under the surface and clear of
# the bed, head first, its body swaying. Only the picture moves (and the shape you click
# on), so the saved place, undo and the selection box are not touched. Fish of one kind
# close together share their oval's turn and timing, so they move as a school.

## Selected objects hold still at their saved place (the selection calls this).
func hold(uids: Array) -> void:
	_held.clear()
	for uid in uids:
		_held[uid] = true
		if _swimming.has(uid):
			_rest_swimmer(uid)


func _rest_swimmer(uid: String) -> void:
	_swimming.erase(uid)
	var o = world.get_object(uid)
	if o and o._model:
		o._model.position = o.anchor_offset
		o._model.basis = Basis()
	if o and o._body:
		o._body.transform = Transform3D()


## The oval this fish swims: as big as fits in the water around it (all of it deep
## enough for the fish at its height), or none in a small pond (it then turns on the spot).
func _swim_path(o, e: Dictionary, home: Vector3) -> Dictionary:
	var size: Vector3 = WBUtil.arr_to_vec3(e.get("size", [1, 1, 1]), Vector3.ONE) * float(o.scale.x)
	var length := maxf(size.x, size.z)
	var h: float = size.y
	var cell := Vector2i(floori(home.x / 12.0), floori(home.z / 12.0))
	var school := hash("%s|%d|%d" % [o.asset_id, cell.x, cell.y])
	var rng := RandomNumberGenerator.new()
	rng.seed = school
	var path := {
		"a": rng.randf() * TAU,                                  # the oval's turn
		"dir": 1.0 if rng.randf() < 0.5 else -1.0,               # clockwise or not
		"ph": rng.randf() * TAU + float(hash(o.uid) % 1000) / 1000.0 * 0.3,
		"speed": clampf(0.35 * length + 0.3, 0.3, 2.2),         # metres a second
		"sway": rng.randf() * TAU,
		"r": 0.0, "amp": 0.0, "len": length, "h": h,
	}
	var hxz := Vector2(home.x, home.z)
	var lv := map.level_at(hxz)
	var room := minf(home.y - map.bed_y(hxz), lv - (home.y + h))     # water above and below it
	path["amp"] = clampf(room * 0.4, 0.0, h * 0.3)
	var r := clampf(length * 2.5, 1.5, 14.0)
	while r >= maxf(length * 0.6, 0.8):
		var fits := true
		for i in 12:
			var q := hxz + _oval(r, path["a"], TAU * i / 12.0)
			if not map.is_water(q, 0.2) or absf(map.level_at(q) - lv) > 0.3 \
					or map.bed_y(q) > home.y - path["amp"] - 0.05 or map.level_at(q) < home.y + h + path["amp"] + 0.03:
				fits = false
				break
		if fits:
			path["r"] = r
			break
		r *= 0.7
	return path


static func _oval(r: float, turn: float, t: float) -> Vector2:
	return Vector2(r * cos(t), r * 0.6 * sin(t)).rotated(turn)


func _swim(focus: Vector3, reach: float) -> void:
	for uid in _swimmers:
		if _held.has(uid):
			continue
		var o = world.get_object(uid)
		if o == null or o._model == null:
			continue
		var fc: Vector3 = o.footprint_center()
		if Vector2(fc.x - focus.x, fc.z - focus.z).length() > reach:
			continue
		var e := Catalog.get_asset(o.asset_id)
		var home := Vector3(fc.x, o.position.y, fc.z)
		var path: Dictionary = _swimmers[uid]
		var key := "%s|%d|%d|%d" % [str(home.snapped(Vector3.ONE * 0.01)), map.version,
			map.terrain.version if map.terrain else 0, int(o.scale.x * 1000.0)]
		if path.get("key", "") != key:
			# Swims only where it rests at its swim depth: not on land, not lifted out by hand.
			var xz := Vector2(fc.x, fc.z)
			var rest: Variant = map.swim_y(xz, e, o.scale.x) if not map.empty and map.is_water(xz, 0.2) else null
			path = _swim_path(o, e, home) if rest != null and absf(o.position.y - float(rest)) < 0.05 else {"off": true}
			path["key"] = key
			_swimmers[uid] = path
		if path.has("off"):
			if _swimming.has(uid):
				_rest_swimmer(uid)
			continue
		_swimming[uid] = true
		var r: float = path["r"]
		var t: float = path["ph"]
		var offset := Vector2.ZERO
		var heading: Vector2
		if r > 0.0:
			t += path["dir"] * _time * path["speed"] / r
			offset = _oval(r, path["a"], t)
			heading = (_oval(r, path["a"], t + 0.01 * path["dir"]) - offset).normalized()
		else:                              # no room: turn slowly about the way it was placed
			var fw: Vector3 = o.basis.orthonormalized() * WaterMap.forward_of(e)
			heading = Vector2(fw.x, fw.z).normalized().rotated(sin(_time * 0.2 + t) * 0.8)
		var rise: float = path["amp"] * sin(_time * 0.37 + t * 1.7)
		# Head first along the path, swaying side to side as it swims.
		var sway := sin(_time * clampf(5.0 / maxf(path["len"], 0.3), 1.5, 8.0) + path["sway"]) * 0.12
		var d3 := Vector3(heading.x, 0.0, heading.y)
		var look := Basis.looking_at(d3, Vector3.UP) * Basis.looking_at(WaterMap.forward_of(e), Vector3.UP).inverse()
		var world_rot := Basis(Vector3.UP, sway) * look
		var ob: Basis = o.basis.orthonormalized()
		var m := ob.inverse() * world_rot
		var size := WBUtil.arr_to_vec3(e.get("size", [1, 1, 1]), Vector3.ONE)
		var c := Vector3(0.0, size.y * 0.5, 0.0)          # turn about the body's middle
		var move: Vector3 = o.basis.inverse() * Vector3(offset.x, rise, offset.y)
		o._model.basis = m
		o._model.position = o.anchor_offset + c - m * c + move
		if o._body:
			o._body.transform = o._model.transform * Transform3D(Basis(), o.anchor_offset).inverse()


func _reset_bob(uid: String) -> void:
	_bobbing.erase(uid)
	var o = world.get_object(uid)
	if o and o._model:
		o._model.position = o.anchor_offset
		o._model.basis = Basis()


func _bob(delta: float) -> void:
	for uid in _floaters:
		var o = world.get_object(uid)
		if o == null or o._model == null:
			continue
		var fc: Vector3 = o.footprint_center()
		var xz := Vector2(fc.x, fc.z)
		var e := Catalog.get_asset(o.asset_id)
		var afloat := not map.empty and absf(o.position.y - (map.level_at(xz) - WaterMap.draft_of(e, o.scale.x))) < 0.05 and map.is_water(xz, 0.2)
		if not afloat:
			if _bobbing.has(uid):
				_reset_bob(uid)
			continue
		_bobbing[uid] = true
		var w := map.wave_at(xz, _time)
		var len := maxf(1.0, maxf(o.size.x, o.size.z) * o.scale.x)
		var calm := clampf(4.0 / len, 0.1, 1.0)            # big ships hardly roll
		var tilt := Basis.from_euler(Vector3(w.z * calm, 0.0, -w.y * calm))
		var ob: Basis = o.basis.orthonormalized()
		o._model.position = o.anchor_offset + ob.inverse() * Vector3(0, w.x * lerpf(0.6, 1.0, calm), 0)
		o._model.basis = (ob.inverse() * tilt * ob).scaled_local(o._model.scale)
		# A boat at rest still nudges the water now and then.
		if randf() < delta * 0.8:
			add_drop(xz, len * 0.25, 0.004 * calm)


## An object moved: if it moves through water it leaves a wake.
func _on_object_moved(uid: String) -> void:
	var o = world.get_object(uid)
	if o == null:
		return
	var fc: Vector3 = o.footprint_center()
	var prev: Variant = _last_pos.get(uid)
	_last_pos[uid] = fc
	if prev == null or map.empty:
		return
	var a := Vector2(prev.x, prev.z)
	var b := Vector2(fc.x, fc.z)
	var dist := a.distance_to(b)
	if dist < 0.01 or dist > 12.0:
		return
	var width := clampf(minf(o.size.x, o.size.z) * o.scale.x * 0.35, 0.4, 3.0)
	var n := clampi(int(ceil(dist / (width * 0.5))), 1, 8)
	for i in n:
		var p := a.lerp(b, float(i + 1) / n)
		if map.is_water(p, 0.05):
			add_drop(p, width, -clampf(dist * 0.03, 0.01, 0.12) / n)


# --- every frame -----------------------------------------------------------------------------

var paused:=false

func _process(delta: float) -> void:
	if paused:delta=0.0
	if map == null or _water_mat == null:
		return
	if _chunk_version != map.version:
		_sync_chunks()
	_time = fmod(_time + delta, 3600.0)
	_water_mat.set_shader_parameter("wtime", _time)
	_bed_mat.set_shader_parameter("wtime", _time)
	var cam := get_viewport().get_camera_3d()
	var has := not _chunks.is_empty() and cam != null
	_rain.visible = cam != null
	if cam and _rain.emitting and not has:
		var aim:Vector3=cam.get_parent().get("_cur_target") if cam.get_parent() is CameraRig else cam.global_position
		_rain.global_position=aim+Vector3.UP*26
	if not has:
		_refl_vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
		for uid in _swimming.keys():
			_rest_swimmer(uid)
		return
	var rig := cam.get_parent()
	var target: Vector3 = rig.get("_cur_target") if rig and rig.get("_cur_target") != null else cam.global_position
	var txz := Vector2(target.x, target.z)
	if map.bed_depth(txz) > 0.0 or map.base_at(txz) != 0.0 or not map.has_base:
		_plane = map.level_at(txz)
	_update_lods(cam)
	_update_reflection(cam, true)
	_step_sim(target, delta)
	_bob(delta)
	_refl_check -= delta
	if _refl_check <= 0.0:
		_refl_check = 0.5
		_update_reflected()
	_swim(target, maxf(SWIM_VIEW, cam.size if cam.projection == Camera3D.PROJECTION_ORTHOGONAL else 0.0))
	if _rain.emitting:
		var view := clampf((cam.size if cam.projection == Camera3D.PROJECTION_ORTHOGONAL else 60.0) * 0.6, 20.0, 70.0)
		var pm: ParticleProcessMaterial = _rain.process_material
		pm.emission_box_extents = Vector3(view, 1.0, view)
		_rain.global_position = Vector3(target.x, _plane + 26.0, target.z)
