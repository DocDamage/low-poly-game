class_name GridView
extends Node3D
## The ground and the grid lines (shader-drawn, so any spacing costs the same;
## major lines every 10 cells, the world's edge highlighted).
##
## Flat ground is one big quad. Once the terrain has hills, the ground is drawn in
## chunks (16 a side), each a grid whose density follows how big it is on screen
## (flat chunks stay a single quad), lifted to the terrain's heights in the vertex
## shader. The lines are drawn on the same meshes (material_overlay), so they lie
## on the hills, at the placement height above the ground.

const GRID_SHADER := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
""" + WaterShaders.FIELD + """
uniform float spacing = 1.0;
uniform vec2 origin = vec2(0.0);
uniform vec2 half_size = vec2(100.0);
uniform float major_every = 10.0;
uniform vec4 minor_color : source_color = vec4(1.0, 1.0, 1.0, 0.10);
uniform vec4 major_color : source_color = vec4(1.0, 1.0, 1.0, 0.26);
uniform vec4 axis_x_color : source_color = vec4(0.95, 0.35, 0.35, 0.65);
uniform vec4 axis_z_color : source_color = vec4(0.35, 0.55, 0.98, 0.65);
uniform vec4 edge_color : source_color = vec4(1.0, 0.78, 0.3, 0.8);
uniform float lift = 0.003;
varying vec3 wpos;
void vertex() {
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	float h = terrain_h(w.xz) + lift;
	VERTEX.y = h - MODEL_MATRIX[3].y - UV2.x * 3.0;
	wpos = vec3(w.x, h, w.z);
}
float line(vec2 p, float s) {
	vec2 g = abs(fract(p / s - 0.5) - 0.5) * s;
	vec2 w = fwidth(p) * 1.0;
	vec2 l = 1.0 - smoothstep(vec2(0.0), w, g);
	return max(l.x, l.y);
}
void fragment() {
	if (any(greaterThan(abs(wpos.xz), half_size + fwidth(wpos.xz) * 3.0))) {
		discard;
	}
	vec2 p = wpos.xz - origin;
	float minor = line(p, spacing);
	float major = line(p, spacing * major_every);
	// fade minor lines when they get denser than ~4 px
	float density = max(fwidth(p.x), fwidth(p.y)) / spacing;
	minor *= 1.0 - smoothstep(0.15, 0.4, density);
	vec4 c = vec4(0.0);
	c = mix(c, minor_color, minor * minor_color.a / max(minor_color.a, 0.001));
	c.a = max(c.a, minor * minor_color.a);
	c.rgb = mix(c.rgb, major_color.rgb, major);
	c.a = max(c.a, major * major_color.a * (1.0 - smoothstep(0.5, 2.0, density / major_every)));
	vec2 aw = fwidth(wpos.xz) * 1.5;
	float ax = 1.0 - smoothstep(0.0, aw.y, abs(wpos.z));
	float az = 1.0 - smoothstep(0.0, aw.x, abs(wpos.x));
	c = mix(c, axis_x_color, ax * axis_x_color.a);
	c = mix(c, axis_z_color, az * axis_z_color.a);
	c.a *= 1.0 - smoothstep(0.20, 1.25, max(fwidth(p.x), fwidth(p.y)));
	vec2 e = half_size - abs(wpos.xz);
	float edge = 1.0 - smoothstep(0.0, max(aw.x, aw.y) * 2.0, min(e.x, e.y));
	c = mix(c, edge_color, edge * edge_color.a);
	if (has_water && mask_cubic(wpos.xz / water_span + 0.5, 1.0) > 0.5) {
		c.a *= 0.12;                     // the grid is at ground height, above the water
	}
	ALBEDO = c.rgb;
	ALPHA = c.a;
}
"""

const CHUNKS := 16
const LODS := [32, 16, 8, 4, 2]    # quads a side; flat chunks use one

var _mat: ShaderMaterial           # grid lines
var _ground_mat: ShaderMaterial
var _ground_conf := {}
var ground_missing := false     # the ground's texture set is not in the texture folders
var water_view: WaterView
var terrain: TerrainMap

var _flat: MeshInstance3D          # the whole ground while the terrain is flat
var _chunks := {}                  # Vector2i -> {mi, lod, flat}
var _meshes: Array = []            # per LOD, then the single quad last
var _mesh_span := 0.0
var _lines_on := true
var _size := Vector2(1000, 1000)
var _quality_px := 10.0
var coast:=preload("res://scripts/world/coast.gd").new()


func _init() -> void:
	_ground_mat = ShaderMaterial.new()
	_ground_mat.shader = SurfaceFinish.shader("ground")
	var sh := Shader.new()
	sh.code = GRID_SHADER
	_mat = ShaderMaterial.new()
	_mat.shader = sh
	_flat = MeshInstance3D.new()
	_flat.name = "Ground"
	_flat.material_override = _ground_mat
	_flat.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_flat)
	add_child(coast)


func _ready() -> void:
	process_priority = 10          # after the camera rig moved the camera


func configure(spacing: float, origin: Vector2, size: Vector2, height: float, show_lines: bool) -> void:
	_size = size
	_lines_on = show_lines
	_mat.set_shader_parameter("spacing", spacing)
	_mat.set_shader_parameter("origin", origin)
	_mat.set_shader_parameter("half_size", size * 0.5)
	_mat.set_shader_parameter("major_every", 10.0 if spacing < 5.0 else 5.0)
	_mat.set_shader_parameter("lift", height + 0.003)
	_ground_mat.set_shader_parameter("half_size", size * 0.5)
	coast.sync(size,_ground_mat,water_view)
	_update_flat()
	for c in _chunks:
		(_chunks[c]["mi"] as MeshInstance3D).material_overlay = _mat if _lines_on else null


## Ground colour and texture ({color: [r, g, b], tex, name, strength, tile}; {} = default).
func set_ground(g: Dictionary) -> void:
	_ground_conf = g
	var c: Array = g.get("color", [])
	_ground_mat.set_shader_parameter("base_color", Color(float(c[0]), float(c[1]), float(c[2])) if c.size() == 3 else SurfaceFinish.GROUND_COLOR)
	_ground_mat.set_shader_parameter("strength", clampf(float(g.get("strength", 1.0)), 0.0, 1.0))
	_ground_mat.set_shader_parameter("tile", maxf(0.05, float(g.get("tile", SurfaceFinish.GROUND_TILE))))
	refresh_water()
	var key := String(g.get("tex", ""))
	coast.sync(_size,_ground_mat,water_view)
	ground_missing = false
	if key == "":
		SurfaceFinish.apply_maps(_ground_mat, {})
		return
	TextureLibrary.shared().request(key, _on_ground_maps)


## The painted water or the terrain changed: the ground opens where the lake bed
## is, follows the hills, and the bed shades its banks in the ground's colour.
func refresh_water() -> void:
	if water_view == null:
		return
	water_view.bind_field(_ground_mat)
	coast.sync(_size,_ground_mat,water_view)
	water_view.bind_field(_mat)
	var c: Array = _ground_conf.get("color", [])
	water_view.set_ground_color(Color(float(c[0]), float(c[1]), float(c[2])) if c.size() == 3 else SurfaceFinish.GROUND_COLOR)


func _on_ground_maps(key: String, maps: Dictionary) -> void:
	if String(_ground_conf.get("tex", "")) != key:
		return
	ground_missing = maps.is_empty()
	SurfaceFinish.apply_maps(_ground_mat, maps)


## View ▸ Quality: how many pixels a ground quad may cover on screen.
func set_quality(q: String) -> void:
	_quality_px = 7.0 if q == "high" else (10.0 if q == "medium" else 16.0)


# --- terrain -------------------------------------------------------------------------------

func _span() -> float:
	return terrain.span if terrain else maxf(_size.x, _size.y)


## The whole ground in one quad (flat terrain), or the chunks (hills).
func _update_flat() -> void:
	var flat := terrain == null or terrain.flat
	_flat.visible = flat
	if flat:
		var pm := _flat.mesh as PlaneMesh
		if pm == null:
			pm = PlaneMesh.new()
			_flat.mesh = pm
		pm.size = _size
		_flat.position = Vector3.ZERO
		_flat.material_overlay = _mat if _lines_on else null
		_flat.custom_aabb = AABB()
		for c in _chunks:
			(_chunks[c]["mi"] as MeshInstance3D).queue_free()
		_chunks.clear()


## The terrain changed (all of it, or `terrain.changed_rect`).
func refresh_terrain() -> void:
	refresh_water()
	_update_flat()
	if terrain == null or terrain.flat:
		return
	var span := terrain.span
	if not is_equal_approx(_mesh_span, span) or _meshes.is_empty():
		_mesh_span = span
		_meshes.clear()
		for n in LODS:
			_meshes.append(WaterView.grid_mesh(span / CHUNKS, n))
		_meshes.append(WaterView.grid_mesh(span / CHUNKS, 1))
		for c in _chunks:
			(_chunks[c]["mi"] as MeshInstance3D).queue_free()
		_chunks.clear()
	var per := TerrainMap.N / CHUNKS
	var r := terrain.changed_rect.grow(2)
	for cy in CHUNKS:
		for cx in CHUNKS:
			var c := Vector2i(cx, cy)
			var cells := Rect2i(cx * per - 1, cy * per - 1, per + 2, per + 2)
			if _chunks.has(c) and not cells.intersects(r):
				continue
			var hr := terrain.range_in(cells)
			var e: Dictionary = _chunks.get(c, {})
			if e.is_empty():
				var mi := MeshInstance3D.new()
				mi.name = "Ground_%d_%d" % [cx, cy]
				mi.material_override = _ground_mat
				mi.material_overlay = _mat if _lines_on else null
				var s := span / CHUNKS
				mi.position = Vector3(-span * 0.5 + (cx + 0.5) * s, 0.0, -span * 0.5 + (cy + 0.5) * s)
				add_child(mi)
				e = {"mi": mi, "lod": -1}
				_chunks[c] = e
			var flat_chunk := hr.x == 0.0 and hr.y == 0.0
			e["flat"] = flat_chunk
			e["lod"] = -1
			var mi2: MeshInstance3D = e["mi"]
			var s2 := span / CHUNKS
			mi2.custom_aabb = AABB(Vector3(-s2 * 0.5, hr.x - 3.5, -s2 * 0.5), Vector3(s2, hr.y - hr.x + 4.0, s2))
			mi2.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF if flat_chunk else GeometryInstance3D.SHADOW_CASTING_SETTING_ON


func _process(_delta: float) -> void:
	if _chunks.is_empty():
		return
	var cam := get_viewport().get_camera_3d()
	if cam == null:
		return
	var vp_h := maxf(1.0, get_viewport().get_visible_rect().size.y)
	var s := _mesh_span / CHUNKS
	var ortho := cam.projection == Camera3D.PROJECTION_ORTHOGONAL
	for c in _chunks:
		var e: Dictionary = _chunks[c]
		var lod := _meshes.size() - 1
		if not e["flat"]:
			var mi: MeshInstance3D = e["mi"]
			var ppm: float
			if ortho:
				ppm = vp_h / maxf(cam.size, 0.01)
			else:
				var aabb := mi.custom_aabb
				var ctr := mi.position + aabb.get_center()
				var d := maxf(1.0, cam.global_position.distance_to(ctr) - s * 0.6 - aabb.size.y * 0.5)
				ppm = vp_h / (2.0 * d * tan(deg_to_rad(cam.fov) * 0.5))
			var want_m := _quality_px / ppm
			lod = clampi(int(round(log(want_m / (s / float(LODS[0]))) / log(2.0))), 0, LODS.size() - 1)
		if e["lod"] != lod:
			e["lod"] = lod
			(e["mi"] as MeshInstance3D).mesh = _meshes[lod]
