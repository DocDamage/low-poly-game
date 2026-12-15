class_name SelectionTool
extends Node3D
## Selection (whole placed objects), highlight, and snapped drag-moving.
## A drag is one undo step; an invalid drop snaps back to where it started.

signal selection_changed(uids: Array)
signal move_info(info: Dictionary)

var world: BuilderWorld
var rig: CameraRig
var history: History
var selected: Array = []

var _hl_mat: ShaderMaterial
var _bad_mat: Material
var _boxes: MeshInstance3D
var _moving := false
var _start_wet := false            # the moved object stood on a lake bed or floated
var _resting := {}                 # uid -> true: stood on the ground or in water when the move began
var _move_primary := ""
var _move_start := {}          # uid -> Transform3D
var _move_before: Array = []
var _grab_offset := Vector3.ZERO
var _move_ok := true
var move_mode := "ground"

const HL_SHADER := """
shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_back, shadows_disabled;
uniform vec4 color : source_color = vec4(1.0, 0.72, 0.2, 1.0);
void fragment() {
	float rim = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 2.0);
	ALBEDO = color.rgb * (0.12 + rim * 0.9);
}
"""


func _ready() -> void:
	_hl_mat = ShaderMaterial.new()
	var sh := Shader.new()
	sh.code = HL_SHADER
	_hl_mat.shader = sh
	_bad_mat = PlacementTool._tint(Color(1.0, 0.15, 0.1, 0.55))
	_boxes = MeshInstance3D.new()
	_boxes.name = "SelectionBoxes"
	_boxes.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.albedo_color = Color(1.0, 0.75, 0.25)
	m.no_depth_test = true
	m.render_priority = 2
	_boxes.material_override = m
	add_child(_boxes)
	world.object_transformed.connect(func(_u): _update_boxes())
	world.objects_changed.connect(_on_objects_changed)


func editable(uid: String) -> bool:
	var o := world.get_object(uid)
	return o != null and o.visible and not o.extra.get("locked",false)


func _on_objects_changed() -> void:
	for id in selected:
		if world.objects.has(id) and not editable(id):
			world.get_object(id).set_overlay(null)
	var before := selected.size()
	selected = selected.filter(editable)
	_apply_highlight()
	if selected.size() != before:
		selection_changed.emit(selected)


func set_selection(uids: Array) -> void:
	for uid in selected:
		var o := world.get_object(uid)
		if o:
			o.set_overlay(null)
	selected = uids.filter(editable)
	_apply_highlight()
	selection_changed.emit(selected)


var whole_lots := true


func pick_group(uid: String) -> Array:
	var o := world.get_object(uid)
	if not whole_lots or not o or not o.extra.has("lot"):
		return [uid]
	var ids := []
	for item in world.objects.values():
		if item.extra.get("lot") == o.extra.lot and editable(item.uid):
			ids.append(item.uid)
	return ids


func toggle_group(uid: String) -> void:
	var ids := selected.duplicate()
	var remove := ids.has(uid)
	for member in pick_group(uid):
		if remove:
			ids.erase(member)
		elif not ids.has(member):
			ids.append(member)
	set_selection(ids)


func toggle(uid: String) -> void:
	var s := selected.duplicate()
	if s.has(uid):
		s.erase(uid)
	else:
		s.append(uid)
	set_selection(s)


func clear() -> void:
	set_selection([])


func select_all() -> void:
	set_selection(world.objects.keys())


func _apply_highlight() -> void:
	for uid in selected:
		var o := world.get_object(uid)
		if o:
			o.set_overlay(_hl_mat)
	_update_boxes()


func _update_boxes() -> void:
	if selected.is_empty():
		_boxes.mesh = null
		return
	var im := ImmediateMesh.new()
	im.surface_begin(Mesh.PRIMITIVE_LINES)
	for uid in selected:
		var o := world.get_object(uid)
		if o == null:
			continue
		var b := o.world_aabb()
		for e in [[0, 1], [1, 3], [3, 2], [2, 0], [4, 5], [5, 7], [7, 6], [6, 4], [0, 4], [1, 5], [2, 6], [3, 7]]:
			im.surface_add_vertex(b.get_endpoint(e[0]))
			im.surface_add_vertex(b.get_endpoint(e[1]))
	im.surface_end()
	_boxes.mesh = im


func selection_aabb() -> AABB:
	var b := AABB()
	var first := true
	for uid in selected:
		var o := world.get_object(uid)
		if o:
			b = o.world_aabb() if first else b.merge(o.world_aabb())
			first = false
	return b


func pick(screen_pos: Vector2) -> String:
	var r := rig.ray(screen_pos)
	var hit := world.raycast(r["from"], r["from"] + r["dir"] * 5000.0)
	var id := String(hit.get("uid", ""))
	return id if editable(id) else ""


## Objects whose footprint centre projects inside the screen rectangle.
func pick_rect(rect: Rect2) -> Array:
	var out := []
	var groups := {}
	for o in world.objects.values():
		var c: Vector3 = o.world_aabb().get_center()
		if not editable(o.uid) or rig.camera.is_position_behind(c):
			continue
		if rect.has_point(rig.camera.unproject_position(c)):
			out.append(o.uid)
			if whole_lots and o.extra.has("lot"):
				groups[o.extra.lot] = true
	if not groups.is_empty():
		var seen := {}
		for id in out:
			seen[id] = true
		for member in world.objects.values():
			if groups.has(member.extra.get("lot")) and not seen.has(member.uid) and editable(member.uid):
				out.append(member.uid)
	return out


# --- moving ------------------------------------------------------------------

func is_moving() -> bool:
	return _moving


func begin_move(screen_pos: Vector2, primary: String) -> bool:
	if not selected.has(primary):
		return false
	var excl := {}
	for u in selected:
		excl[u] = true
	var cp := PlacementTool.cursor_point(world, rig, screen_pos, "ground")
	if cp.is_empty():
		return false
	var p := world.get_object(primary)
	_move_primary = primary
	_move_start = {}
	for uid in selected:
		_move_start[uid] = world.get_object(uid).transform
	_move_before = world.get_records(selected)
	var fc := p.footprint_center()
	_grab_offset = Vector3(fc.x, 0, fc.z) - Vector3(cp["point"].x, 0, cp["point"].z)
	var r0: Variant = world.water_rest_y(Vector2(fc.x, fc.z), Catalog.get_asset(p.asset_id), p.layer, p.scale.x)
	_start_wet = r0 != null and absf(p.position.y - float(r0)) < 0.03
	# What stands on the ground (or in water) keeps to it while it moves over hills.
	_resting = {}
	if selected.size() <= 200:
		for uid in selected:
			var o := world.get_object(uid)
			if absf(o.position.y - world.object_rest_y(o)) < 0.03:
				_resting[uid] = true
	_moving = true
	_move_ok = true
	return true


func update_move(screen_pos: Vector2) -> void:
	if not _moving:
		return
	var excl := {}
	for u in selected:
		excl[u] = true
	var cp := PlacementTool.cursor_point(world, rig, screen_pos, move_mode, excl)
	if cp.is_empty():
		return
	var p := world.get_object(_move_primary)
	var start: Transform3D = _move_start[_move_primary]
	var desired: Vector3 = cp["point"] + _grab_offset
	var bottom := (start * p.local_aabb()).position.y
	var target_y: float = cp["target_y"] if move_mode == "surface" else bottom
	if move_mode != "surface":
		# Into water: down to the bed or afloat; out of it: back on the ground.
		var ry: Variant = world.water_rest_y(Vector2(desired.x, desired.z), Catalog.get_asset(p.asset_id), p.layer, p.scale.x)
		if ry != null:
			target_y = float(ry)
		elif _start_wet or _resting.has(_move_primary):
			target_y = world.ground_y(Vector2(desired.x, desired.z))
	var r := PlacementTool.solve(world, p.size, p.footprint_override, start.basis, desired, target_y, p.layer, excl)
	if move_mode != "surface" and _resting.has(_move_primary):
		var sy := world.rest_y_at(BuilderWorld.rest_rect((r["rect"] as Rect2).get_center(), r["transform"], p.size),
			Catalog.get_asset(p.asset_id), p.layer, p.scale.x)
		if absf(sy - target_y) > 0.0005:
			r = PlacementTool.solve(world, p.size, p.footprint_override, start.basis, desired, sy, p.layer, excl)
	var delta: Vector3 = (r["transform"] as Transform3D).origin - start.origin
	_move_ok = true
	var reason := ""
	for uid in selected:
		var xf: Transform3D = _move_start[uid]
		xf.origin += delta
		world.set_object_transform(uid, xf)
		if uid != _move_primary and _resting.has(uid) and move_mode != "surface":
			var o0 := world.get_object(uid)
			xf.origin.y = world.object_rest_y(o0)
			world.set_object_transform(uid, xf)
		var o := world.get_object(uid)
		var v := world.validate(o.world_aabb(), Rect2(Vector2(o.world_aabb().position.x, o.world_aabb().position.z),
			Vector2(o.world_aabb().size.x, o.world_aabb().size.z)), o.layer, excl)
		if not v["ok"]:
			_move_ok = false
			reason = v["reason"]
	for uid in selected:
		world.get_object(uid).set_overlay(_hl_mat if _move_ok else _bad_mat)
	move_info.emit({"ok": _move_ok, "reason": reason, "delta": delta, "position": p.position})


## Finishes the drag. Returns "" or a message when the move was refused.
func end_move() -> String:
	if not _moving:
		return ""
	_moving = false
	var msg := ""
	if not _move_ok:
		for uid in _move_start:
			world.set_object_transform(uid, _move_start[uid])
		msg = "Move cancelled: the new position is not valid."
	else:
		var after := world.get_records(selected)
		var changed := false
		for i in after.size():
			if after[i]["position"] != _move_before[i]["position"]:
				changed = true
		if changed:
			history.record("Move %d object(s)" % selected.size(), _move_before, after)
			for uid in selected:
				var o := world.get_object(uid)
				var was: Vector3 = (_move_start[uid] as Transform3D).origin
				var fc := o.footprint_center()
				if world.water.is_water(Vector2(fc.x, fc.z)) and not world.water.is_water(Vector2(was.x, was.z)):
					world.water_view.splash(fc, maxf(o.size.x, o.size.z) * o.scale.x)
	_apply_highlight()
	move_info.emit({})
	return msg


func cancel_move() -> void:
	if not _moving:
		return
	_moving = false
	for uid in _move_start:
		world.set_object_transform(uid, _move_start[uid])
	_apply_highlight()
	move_info.emit({})
