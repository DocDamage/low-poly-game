class_name WaterTool
extends Node3D
## The Water tool: a round brush that paints lakes, rivers and the sea onto the
## ground, and Ctrl+drag dries them up again. The bed is carved as you paint.
##
## Two kinds of water (the tool options row):
## - Lake: one flat surface. It takes its height from the water where the stroke
##   starts, else from the ground there; on a slope the ground is dug out on the
##   high side and banked up on the low side to hold it (TerrainMap.shape_lake).
## - River: the surface follows the ground under the brush, so it runs down hills,
##   turns to rapids on steep stretches and falls over cliffs.
##
## One stroke is one undo step; rocks, plants and boats standing where the water
## came or went settle onto the new bed or float (WorldEditor.rest_changes).

signal info_changed(text: String, ok: bool)

var world: BuilderWorld
var rig: CameraRig
var editor: Node                   # WorldEditor (to commit the stroke)

var radius := 8.0
var follows_ground := false        # river (true) or flat lake
var active := false
var stroking := false

var _erase := false
var _before: Image                 # the mask when the stroke began
var _base_before: PackedFloat32Array
var _terrain_before: PackedFloat32Array
var _box := Rect2i()               # cells the stroke changed
var _t_box := Rect2i()             # terrain cells the stroke changed
var _lake_base := 0.0              # the land height a lake stroke's water belongs to
var _last_dab := Vector2.INF
var _dirty := false
var _t_dirty := false
var _ring: MeshInstance3D
var _ring_mat: ShaderMaterial


func _ready() -> void:
	_ring = MeshInstance3D.new()
	_ring.name = "WaterBrush"
	var pm := PlaneMesh.new()
	_ring_mat = ShaderMaterial.new()
	var sh := Shader.new()
	sh.code = ScatterTool.RING_SHADER
	_ring_mat.shader = sh
	pm.subdivide_width = 40
	pm.subdivide_depth = 40
	pm.material = _ring_mat
	_ring.mesh = pm
	_ring.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_ring.visible = false
	add_child(_ring)
	radius = float(Settings.get_value("water_radius", radius))
	follows_ground = bool(Settings.get_value("water_follows_ground", false))


func set_radius(r: float) -> void:
	radius = clampf(r, 1.0, 150.0)
	Settings.set_value("water_radius", radius)


func set_follows_ground(on: bool) -> void:
	follows_ground = on
	Settings.set_value("water_follows_ground", on)


func resize_by(factor: float) -> void:
	set_radius(radius * factor)


func activate() -> bool:
	active = true
	return true


func deactivate() -> void:
	if stroking:
		cancel()
	active = false
	_ring.visible = false


func _point(screen_pos: Vector2) -> Variant:
	var cp := PlacementTool.cursor_point(world, rig, screen_pos, "ground")
	return null if cp.is_empty() else cp["point"]


func kind_name() -> String:
	return "river" if follows_ground else "lake"


func hover(screen_pos: Vector2) -> void:
	if not active:
		return
	var p: Variant = _point(screen_pos)
	if p == null:
		_ring.visible = false
		return
	_show_ring(p, Input.is_key_pressed(KEY_CTRL))
	if not stroking:
		var d := world.water.water_depth(Vector2(p.x, p.z))
		info_changed.emit("Water (%s) · %s brush · drag to paint water · Ctrl+drag dries it up · Ctrl+wheel: brush size · right-click: done%s" % [
			kind_name(), WBUtil.fmt_m(radius * 2.0), (" · %s deep here" % WBUtil.fmt_m(d)) if d > 0.01 else ""], true)


func _show_ring(p: Vector3, erase: bool) -> void:
	(_ring.mesh as PlaneMesh).size = Vector2(radius, radius) * 2.0
	_ring.position = Vector3(p.x, 0.0, p.z)
	world.water_view.bind_field(_ring_mat)
	_ring_mat.set_shader_parameter("lift", 0.06)
	_ring_mat.set_shader_parameter("color", Color(1.0, 0.55, 0.25, 0.95) if erase else Color(0.35, 0.75, 1.0, 0.95))
	_ring.visible = true


func hide_hover() -> void:
	if not stroking:
		_ring.visible = false


func begin(screen_pos: Vector2, erase: bool) -> bool:
	if not active:
		return false
	var p: Variant = _point(screen_pos)
	if p == null:
		return false
	stroking = true
	_erase = erase
	_before = world.water.mask.duplicate()
	_base_before = world.water.base.duplicate()
	_terrain_before = world.terrain.data.duplicate()
	_box = Rect2i()
	_t_box = Rect2i()
	_last_dab = Vector2.INF
	# A lake joins the water it starts in (at its height), else sits in the ground there.
	var p2 := Vector2(p.x, p.z)
	_lake_base = world.water.base_at(p2) if world.water.bed_depth(p2) > 0.0 else world.terrain.height_at(p2)
	_dab(p2)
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
	var step := maxf(radius * 0.25, world.water.cell_size())
	var n := clampi(int(_last_dab.distance_to(c) / step), 1, 64) if _last_dab != Vector2.INF else 1
	if _last_dab == Vector2.INF or c.distance_to(_last_dab) >= step:
		var from := _last_dab if _last_dab != Vector2.INF else c
		for i in n:
			_dab(from.lerp(c, float(i + 1) / n))


func _dab(c: Vector2) -> void:
	_last_dab = c
	var wm := world.water
	var base_of: Variant = _lake_base
	if follows_ground:
		base_of = world.terrain.height_at
	if not _erase and not follows_ground and not world.terrain.flat:
		# Hold the lake in: dig out what is higher than it, bank up what is lower.
		var tr := world.terrain.shape_lake(c, radius, _lake_base, wm.has_water_cell)
		if tr.size != Vector2i.ZERO:
			_t_box = tr if _t_box.size == Vector2i.ZERO else _t_box.merge(tr)
			_t_dirty = true
	var r := wm.paint(c, radius, not _erase, world.world_rect(), base_of)
	if r.size != Vector2i.ZERO:
		_box = r if _box.size == Vector2i.ZERO else _box.merge(r)
		_dirty = true


func _process(_delta: float) -> void:
	if _t_dirty:
		_t_dirty = false
		world.terrain.rebuild(false, _t_box)
	if _dirty:
		_dirty = false
		world.water.rebuild()


## Ends the stroke as one undo step. Returns a message for the status bar.
func finish() -> String:
	if not stroking:
		return ""
	stroking = false
	_process(0.0)
	if _box.size == Vector2i.ZERO and _t_box.size == Vector2i.ZERO:
		return ""
	var grown := _box.grow(64).intersection(Rect2i(0, 0, WaterMap.N, WaterMap.N))
	var after := world.water.region(grown)
	var before := WaterMap.region_of(_before, _base_before, grown)
	var cs := world.water.cell_size()
	var area := Rect2(Vector2(grown.position) * cs - Vector2.ONE * world.water.span * 0.5, Vector2(grown.size) * cs)
	var t_before := {}
	var t_after := {}
	if _t_box.size != Vector2i.ZERO:
		var tg := _t_box.grow(1).intersection(Rect2i(0, 0, TerrainMap.N, TerrainMap.N))
		t_before = TerrainMap.region_of(_terrain_before, tg)
		t_after = world.terrain.region(tg)
		var tcs := world.terrain.cell_size()
		area = area.merge(Rect2(Vector2(tg.position) * tcs - Vector2.ONE * world.terrain.span * 0.5, Vector2(tg.size) * tcs))
	editor.commit_water_region("Dry up water" if _erase else ("Paint %s" % kind_name()), before, after, area, t_before, t_after)
	_release()
	if _erase:
		return "Water dried up. Ctrl+Z to undo."
	var shaped := " The ground was dug out and banked up to hold it." if not t_after.is_empty() else ""
	return "%s painted (%s deep at most).%s Ctrl+Z to undo." % ["River" if follows_ground else "Lake",
		WBUtil.fmt_m(float(world.water.setting("depth")) + world.water.level()), shaped]


func cancel() -> void:
	if not stroking:
		return
	stroking = false
	_dirty = false
	_t_dirty = false
	if _before:
		world.water.restore(_before, _base_before)
	if _t_box.size != Vector2i.ZERO:
		world.terrain.data = _terrain_before
		world.terrain.rebuild()
	_release()


func _release() -> void:
	_before = null
	_base_before = PackedFloat32Array()
	_terrain_before = PackedFloat32Array()
