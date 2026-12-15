class_name ScatterTool
extends Node3D
## The scatter brush. Paints with the assets picked in the drawer: each dab drops
## copies at random spots inside the brush circle, at least `spacing` apart and
## apart from the nature and props already there, each a random one of the picked
## assets with a random turn and size. Roads, buildings, vehicles and other blocking
## objects are left clear. Ctrl+drag erases copies of the picked assets inside the
## circle. One stroke is one undo step; what a stroke paints shows up as you paint.

signal info_changed(text: String, ok: bool)

## Layers the brush keeps clear of.
const AVOID := ["road", "structure", "vehicle", "furniture", "prefab"]
## Layers whose objects count as neighbours for the spacing.
const NEIGHBOURS := ["nature", "prop"]
const MAX_PER_STROKE := 5000
## Assets the brush may paint into water (they sink to the bed).
static var WATER_OK := RegEx.create_from_string("(?i)rock|stone|pebble|boulder|reed|lily|lilies|cattail|kelp|coral")

var world: BuilderWorld
var rig: CameraRig
var history: History
var placement: PlacementTool       # for the ground / surface mode

var assets: Array = []             # asset ids the brush paints with
var radius := 6.0
var spacing := 2.5
var scale_min := 0.85
var scale_max := 1.15
var random_turn := true
var active := false
var stroking := false

var _erase := false
var _rng := RandomNumberGenerator.new()
var _added: Array = []             # records painted this stroke (already in the world)
var _removed: Array = []           # records erased this stroke
var _last_dab := Vector2.INF
var _ring: MeshInstance3D
var _ring_mat: ShaderMaterial
var _pinned: Array = []

## A brush ring lying on the ground (hills included: bind WaterView.bind_field()).
const RING_SHADER := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled, depth_test_disabled;
""" + WaterShaders.FIELD + """
uniform vec4 color : source_color = vec4(0.3, 0.9, 0.5, 0.9);
uniform float lift = 0.05;
void vertex() {
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	VERTEX.y = terrain_h(w.xz) + lift - MODEL_MATRIX[3].y;
}
void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	float r = length(p);
	float w = fwidth(r) * 2.0;
	float ring = 1.0 - smoothstep(0.0, w, abs(r - 1.0 + w));
	ALBEDO = color.rgb;
	ALPHA = max(ring * color.a, r < 1.0 ? 0.07 : 0.0);
}
"""


func _ready() -> void:
	_rng.randomize()
	_ring = MeshInstance3D.new()
	_ring.name = "BrushRing"
	var pm := PlaneMesh.new()
	_ring_mat = ShaderMaterial.new()
	var sh := Shader.new()
	sh.code = RING_SHADER
	_ring_mat.shader = sh
	pm.subdivide_width = 40
	pm.subdivide_depth = 40
	pm.material = _ring_mat
	_ring.mesh = pm
	_ring.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_ring.visible = false
	add_child(_ring)
	radius = float(Settings.get_value("scatter_radius", radius))
	spacing = float(Settings.get_value("scatter_spacing", spacing))
	scale_min = float(Settings.get_value("scatter_scale_min", scale_min))
	scale_max = float(Settings.get_value("scatter_scale_max", scale_max))
	random_turn = bool(Settings.get_value("scatter_turn", random_turn))


## Sets the brush's assets (the drawer selection). Returns false when none is usable.
func set_assets(ids: Array) -> bool:
	assets = ids.filter(func(id): return not Catalog.get_asset(id).is_empty())
	if active:
		_pin()
	return not assets.is_empty()


func set_options(p_radius: float, p_spacing: float, p_min: float, p_max: float, p_turn: bool) -> void:
	radius = clampf(p_radius, 0.5, 100.0)
	spacing = clampf(p_spacing, 0.1, 50.0)
	scale_min = clampf(minf(p_min, p_max), 0.05, 10.0)
	scale_max = clampf(maxf(p_min, p_max), 0.05, 10.0)
	random_turn = p_turn
	Settings.set_value("scatter_radius", radius)
	Settings.set_value("scatter_spacing", spacing)
	Settings.set_value("scatter_scale_min", scale_min)
	Settings.set_value("scatter_scale_max", scale_max)
	Settings.set_value("scatter_turn", random_turn)


## A spacing that suits the assets: a little more than the widest one's footprint.
func suggested_spacing() -> float:
	var w := 0.5
	for id in assets:
		var s := WBUtil.arr_to_vec3(Catalog.get_asset(id).get("size", [1, 1, 1]), Vector3.ONE)
		w = maxf(w, maxf(s.x, s.z))
	return snappedf(w * 0.9, 0.1)


func activate() -> bool:
	if assets.is_empty():
		return false
	active = true
	_pin()
	return true


func deactivate() -> void:
	if stroking:
		cancel()
	active = false
	_ring.visible = false
	for id in _pinned:
		AssetCache.unpin(id)
	_pinned.clear()
	info_changed.emit("", true)


func _pin() -> void:
	for id in _pinned:
		AssetCache.unpin(id)
	_pinned.clear()
	for id in assets:
		_pinned.append(id)
		AssetCache.pin(id)
		AssetCache.request(id)


func describe() -> String:
	if assets.is_empty():
		return "no assets"
	var first := String(Catalog.get_asset(assets[0]).get("name", "?"))
	return first if assets.size() == 1 else "%s + %d more" % [first, assets.size() - 1]


# --- input --------------------------------------------------------------------------

func _point(screen_pos: Vector2) -> Variant:
	var cp := PlacementTool.cursor_point(world, rig, screen_pos, "ground")
	return null if cp.is_empty() else cp["point"]


func hover(screen_pos: Vector2) -> void:
	if not active:
		return
	var p: Variant = _point(screen_pos)
	if p == null:
		_ring.visible = false
		return
	_show_ring(p, Input.is_key_pressed(KEY_CTRL))
	if not stroking:
		info_changed.emit("Scatter %s · %s brush, %s apart · drag to paint · Ctrl+drag erases · Ctrl+wheel brush size · right-click: done" % [
			describe(), WBUtil.fmt_m(radius * 2.0), WBUtil.fmt_m(spacing)], true)


func _show_ring(p: Vector3, erase: bool) -> void:
	(_ring.mesh as PlaneMesh).size = Vector2(radius, radius) * 2.0
	_ring.position = Vector3(p.x, 0.0, p.z)
	world.water_view.bind_field(_ring_mat)
	_ring_mat.set_shader_parameter("lift", world.place_height + 0.05)
	_ring_mat.set_shader_parameter("color", Color(1.0, 0.35, 0.25, 0.95) if erase else Color(0.3, 0.9, 0.5, 0.9))
	_ring.visible = true


func hide_hover() -> void:
	if not stroking:
		_ring.visible = false


func resize_by(factor: float) -> void:
	set_options(radius * factor, spacing, scale_min, scale_max, random_turn)


func begin(screen_pos: Vector2, erase: bool) -> bool:
	if not active:
		return false
	var p: Variant = _point(screen_pos)
	if p == null:
		return false
	stroking = true
	_erase = erase
	_added = []
	_removed = []
	_last_dab = Vector2.INF
	_dab(Vector2(p.x, p.z))
	_show_ring(p, erase)
	return true


func update(screen_pos: Vector2) -> void:
	if not stroking:
		return
	var p: Variant = _point(screen_pos)
	if p == null:
		return
	_show_ring(p, _erase)
	var c := Vector2(p.x, p.z)
	if c.distance_to(_last_dab) >= maxf(radius * 0.3, spacing * 0.5):
		_dab(c)


## Ends the stroke as one undo step. Returns a message for the status bar.
func finish() -> String:
	if not stroking:
		return ""
	stroking = false
	if _erase:
		if _removed.is_empty():
			return ""
		history.record("Erase %d scattered object(s)" % _removed.size(), _removed, [])
		return "Erased %d object(s)." % _removed.size()
	if _added.is_empty():
		return "Nothing painted: every spot is taken or blocked (try a smaller spacing)."
	history.record("Scatter %d object(s)" % _added.size(), [], _added)
	return "Scattered %d object(s)." % _added.size()


## Takes the stroke back out of the world.
func cancel() -> void:
	if not stroking:
		return
	stroking = false
	world.apply_records(_removed, _added.map(func(r): return r["uid"]))
	_added = []
	_removed = []


# --- painting -----------------------------------------------------------------------------

func _dab(c: Vector2) -> void:
	_last_dab = c
	var r := radius + spacing
	var box := AABB(Vector3(c.x - r, -100000.0, c.y - r), Vector3(r * 2.0, 200000.0, r * 2.0))
	var near := world.query_aabb(box)
	if _erase:
		_erase_dab(c, near)
		return
	if _added.size() >= MAX_PER_STROKE:
		info_changed.emit("Scatter: %d objects in one stroke is the limit; release and paint on." % MAX_PER_STROKE, false)
		return
	var existing := []
	var blocks := []
	var skip := {}
	for o in near:
		var fc: Vector3 = o.footprint_center()
		if NEIGHBOURS.has(o.layer):
			existing.append(Vector2(fc.x, fc.z))
			skip[o.uid] = true
		elif AVOID.has(o.layer):
			var a: AABB = o.world_aabb()
			blocks.append(Rect2(a.position.x, a.position.z, a.size.x, a.size.z).grow(spacing * 0.25))
	var pts := LayoutMath.scatter_points(c, radius, spacing, existing, blocks, _rng, MAX_PER_STROKE - _added.size())
	var wr := world.world_rect()
	var recs := []
	for p in pts:
		if not wr.has_point(p):
			continue
		var rec := _make(p, skip)
		if not rec.is_empty():
			recs.append(rec)
	if not recs.is_empty():
		world.apply_records(recs, [])
		_added.append_array(recs)
	info_changed.emit("Scatter %s · %d painted this stroke · release to finish, Esc cancels" % [describe(), _added.size()], true)


func _make(p: Vector2, skip: Dictionary) -> Dictionary:
	var id: String = assets[_rng.randi() % assets.size()]
	var e := Catalog.get_asset(id)
	if e.is_empty():
		return {}
	var s := _rng.randf_range(scale_min, scale_max)
	if Settings.get_value("normalize",false):s*=preload("res://scripts/catalog/asset_traits.gd").normalized(e)
	var rot := snappedf(_rng.randf() * 360.0, 0.1) if random_turn else 0.0
	var mode := placement.mode if placement else "ground"
	var y := _ground_y(p, mode, skip)
	var on_ground := mode != "surface"
	if mode != "surface":
		var lay := String(e.get("layer", "nature"))
		var ry: Variant = world.water_rest_y(p, e, lay, s)
		var wb := WaterMap.behaviour(e, lay)
		var water_life := wb == "swim" or WaterMap.is_sea_life(e)
		if ry == null and water_life:
			return {}          # fish, crabs and the like only go in the water
		if wb == "swim" and ry != null and world.water.swim_y(p, e, s) == null:
			return {}          # too shallow to swim in
		if ry != null:
			# Only rocks, water plants, boats and sea life go in the water; trees and the rest stay on land.
			if world.water.is_water(p, 0.1) and not (wb == "float" or water_life or String(e.get("water", "")) == "sink" or WATER_OK.search(String(e.get("name", ""))) != null):
				return {}
			y = float(ry)
			on_ground = false
	var size := WBUtil.arr_to_vec3(e.get("size", [1, 1, 1]), Vector3.ONE)
	var fo: Array = e.get("footprint_override", [])
	var fpo := Vector2(fo[0], fo[1]) if fo.size() == 2 else Vector2.ZERO
	var basis := Basis(Vector3.UP, deg_to_rad(rot)).scaled(Vector3.ONE * s)
	var g := GridMath.compute(Vector3(p.x, y, p.y), size, basis, world.spacing, world.grid_origin, false, y, fpo)
	if on_ground:
		# On a slope: stand where settling (BuilderWorld.object_rest_y) would put it.
		var lay2 := String(e.get("layer", "nature"))
		var rect := BuilderWorld.rest_rect(g["center"], Transform3D(basis, g["position"]), size)
		var sy := world.support_y(rect, lay2)
		g["position"].y += sy - y
	return {
		"uid": world.new_uid(),
		"asset": {"id": e["id"]},
		"position": WBUtil.vec3_to_arr(g["position"]),
		"rotation_deg": [0.0, rot, 0.0],
		"scale": [s, s, s],
		"layer": String(e.get("layer", "nature")),
		"placement": {"mode": mode},
	}


## Ground plane height, or in surface mode the top of what is under the point
## (a terrain tile, a lawn) ignoring the nature and props around it.
func _ground_y(p: Vector2, mode: String, skip: Dictionary) -> float:
	if mode != "surface":
		return world.ground_y(p)
	var hit := world.raycast(Vector3(p.x, 10000.0, p.y), Vector3(p.x, -10000.0, p.y), skip)
	if not hit.is_empty() and (hit["normal"] as Vector3).y > 0.5:
		return (hit["position"] as Vector3).y
	return world.ground_y(p)


func _erase_dab(c: Vector2, near: Array) -> void:
	var ids := {}
	for id in assets:
		ids[String(Catalog.get_asset(id).get("id", id))] = true
	var gone := []
	for o in near:
		var fc: Vector3 = o.footprint_center()
		if not o.extra.get("locked",false) and Vector2(fc.x, fc.z).distance_to(c) <= radius and ids.has(String(Catalog.get_asset(o.asset_id).get("id", o.asset_id))):
			_removed.append(o.to_record())
			gone.append(o.uid)
	if not gone.is_empty():
		world.apply_records([], gone)
	info_changed.emit("Scatter · %d erased this stroke · release to finish, Esc cancels" % _removed.size(), true)
