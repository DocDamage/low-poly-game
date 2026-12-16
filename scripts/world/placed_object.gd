class_name PlacedObject
extends Node3D
const Motor=preload("res://scripts/world/avalon_motor.gd")
## One placed asset instance. The transform of this node is the object's
## transform (origin = bottom-centre of the asset bounds). The model is a child
## so a per-asset anchor correction can shift it without changing placement.
## Pick geometry lives on physics layer 2 (shared trimesh shapes per mesh).

signal model_loaded                # the model is built (it can be bent now)

const PICK_LAYER := 2
const MAX_TRIMESH_TRIS := 150000

var uid := ""
var asset_id := ""
var layer := "prop"
var size := Vector3.ONE            # natural bounds size (from the catalog)
var anchor_offset := Vector3.ZERO  # per-asset correction (applied to the model)
var footprint_override := Vector2.ZERO
var placement_mode := "ground"
var display_name := ""
var missing := false
var loaded := false
var extra := {}                    # unknown record keys, kept for round-trips

var _model: Node3D
var _body: StaticBody3D
var _placeholder: MeshInstance3D
var city_glow:Material
var _variant: StandardMaterial3D
var _overlay: Material
var _finish_mat: ShaderMaterial    # surface finish overlay (per object), or null
var finish_missing := false        # the finish's texture set is not in the texture folders
var bent := false                  # the model is bent over the ground (see bend_over)


static func create(record: Dictionary) -> PlacedObject:
	var p := PlacedObject.new()
	p.apply_record(record)
	return p


func _ready() -> void:
	set_notify_transform(true)
	_rebuild()
	_update_frame()


func _notification(what: int) -> void:
	if what == NOTIFICATION_TRANSFORM_CHANGED:
		_update_frame()


func apply_record(r: Dictionary) -> void:
	var old_asset := asset_id
	uid = String(r.get("uid", uid))
	var a: Variant = r.get("asset", {})
	asset_id = String(a.get("id", "")) if a is Dictionary else String(a)
	name = "Obj_" + uid
	position = WBUtil.arr_to_vec3(r.get("position", [0, 0, 0]))
	rotation_degrees = WBUtil.arr_to_vec3(r.get("rotation_deg", [0, 0, 0]))
	scale = WBUtil.arr_to_vec3(r.get("scale", [1, 1, 1]), Vector3.ONE)
	layer = String(r.get("layer", layer))
	placement_mode = String(r.get("placement", {}).get("mode", "ground"))
	extra = {}
	for k in r:
		if not ["uid", "asset", "position", "rotation_deg", "scale", "layer", "placement"].has(k):
			extra[k] = r[k]
	visible = not extra.get("hidden",false)
	if _body:
		_body.collision_layer = 1 << (PICK_LAYER - 1) if visible else 0
	if a is Dictionary:
		extra["asset_ref"] = a
	if is_inside_tree() and old_asset != asset_id:
		_rebuild()
	else:
		_refresh_entry()
	_apply_finish()
	_variant=null
	if extra.has("variant"):
		_variant=PlacementTool._tint(Color(String(extra.variant),0.27))
	_update_overlays()


func to_record() -> Dictionary:
	var ref: Dictionary = extra.get("asset_ref", {}).duplicate()
	ref["id"] = asset_id
	var e := Catalog.get_asset(asset_id)
	if not e.is_empty():
		ref["id"] = e["id"]          # resolved (moved/duplicate) id
		ref["source"] = e.get("source", "")
		ref["group"] = e.get("group_key", "")
		ref["name"] = e.get("name", "")
		ref["pack"] = e.get("pack", "")
		ref["size"] = e.get("size", [])
	var r := {
		"uid": uid, "asset": ref,
		"position": WBUtil.vec3_to_arr(position),
		"rotation_deg": WBUtil.vec3_to_arr(rotation_degrees),
		"scale": WBUtil.vec3_to_arr(scale),
		"layer": layer,
		"placement": {"mode": placement_mode},
	}
	for k in extra:
		if k != "asset_ref":
			r[k] = extra[k]
	return r


func _refresh_entry() -> void:
	var e := Catalog.get_asset(asset_id)
	missing = e.is_empty() or e.get("unavailable", false)
	if missing:
		var ref: Dictionary = extra.get("asset_ref", {})
		size = WBUtil.arr_to_vec3(ref.get("size", [1, 1, 1]), Vector3.ONE)
		display_name = String(ref.get("name", asset_id.get_slice("::", 1)))
		anchor_offset = Vector3.ZERO
		footprint_override = Vector2.ZERO
		return
	size = WBUtil.arr_to_vec3(e.get("size", [1, 1, 1]), Vector3.ONE)
	display_name = String(e.get("name", ""))
	anchor_offset = WBUtil.arr_to_vec3(e.get("anchor_offset", [0, 0, 0]))
	var fo: Array = e.get("footprint_override", [])
	footprint_override = Vector2(fo[0], fo[1]) if fo.size() == 2 else Vector2.ZERO
	if _model:
		_model.position = anchor_offset


## Rebuild the visual from the catalog (after asset changes or relinking).
func _rebuild() -> void:
	if _model:
		if _model.has_meta("asset_id"):AssetCache.unpin(_model.get_meta("asset_id", ""))
		_model.queue_free()
		_model = null
	if _body:
		_body.queue_free()
		_body = null
	loaded = false
	bent = false
	_refresh_entry()
	if Motor.matches(self) and get_parent().get_parent() is BuilderWorld:
		missing=false
		_on_asset_ready(asset_id,true)
		return
	_show_placeholder(true)
	if missing:
		return
	AssetCache.request(asset_id, _on_asset_ready)


func reload_asset() -> void:
	_rebuild()


func _on_asset_ready(id: String, ok: bool) -> void:
	if not is_inside_tree() or id != asset_id or loaded:
		return
	if not ok:
		print_verbose("[wb] asset %s failed to load (entry %s, file %s)" % [asset_id, Catalog.has_asset(asset_id), FileAccess.file_exists(Catalog.scene_path(Catalog.get_asset(asset_id)))])
		missing = true
		_show_placeholder(true)
		return
	var inst:Node3D
	var world=get_parent().get_parent()
	if Motor.matches(self) and world is BuilderWorld:
		var motor=Motor.new().for_lot(self,world.city.get("player",{}))
		var correction=PI if size.z>size.x else PI*.5
		motor.transform=Transform3D(Basis.from_scale(Vector3.ONE/scale)*Basis(Vector3.UP,-correction)*motor.basis,-anchor_offset)
		inst=motor
	else:inst=AssetCache.instantiate(asset_id)
	if inst == null:
		return
	_model = Node3D.new()
	_model.name = "Model"
	if inst is not Motor:
		_model.set_meta("asset_id", asset_id)
		AssetCache.pin(asset_id)
	_model.position = anchor_offset
	if asset_id=="@site/Fence" and scale.z>scale.x:inst.get_child(0).mesh=preload("res://scenes/street/LotFence1.res")
	_model.add_child(inst)
	add_child(_model)
	for gi in _model.find_children("*", "GeometryInstance3D", true, false):
		(gi as GeometryInstance3D).layers |= 1 << 1     # layer 2: seen by the water's reflection (WaterView.REFLECT_LAYER)
	loaded = true
	_show_placeholder(false)
	_build_pick_body()
	_update_overlays()
	model_loaded.emit()


func _exit_tree() -> void:
	if _model and loaded:
		if _model.has_meta("asset_id"):AssetCache.unpin(_model.get_meta("asset_id"))
		loaded = false
		bent = false
		_model.queue_free()
		_model = null


func _build_pick_body() -> void:
	_body = StaticBody3D.new()
	_body.name = "Pick"
	_body.collision_layer = 1 << (PICK_LAYER - 1) if visible else 0
	_body.collision_mask = 0
	_body.set_meta("placed_uid", uid)
	add_child(_body)
	var tris := int(Catalog.get_asset(asset_id).get("tris", 0))
	if tris > MAX_TRIMESH_TRIS:
		_add_box_shape()
		return
	_add_mesh_shapes()


## Pick shapes from the meshes as they are drawn (a bent mesh gets its own shape).
func _add_mesh_shapes() -> void:
	for mi in _model.find_children("*", "MeshInstance3D", true, false):
		if mi.mesh == null:
			continue
		var cs := CollisionShape3D.new()
		cs.shape = mi.mesh.create_trimesh_shape() if mi.has_meta("wb_mesh") else AssetCache.shape_for(mi.mesh)
		cs.transform = WBUtil.xform_to(mi, self)
		_body.add_child(cs)


func _refresh_pick() -> void:
	if _body == null or _model == null or int(Catalog.get_asset(asset_id).get("tris", 0)) > MAX_TRIMESH_TRIS:
		return
	for c in _body.get_children():
		_body.remove_child(c)
		c.queue_free()
	_add_mesh_shapes()


# --- following the ground -------------------------------------------------------------

## Bends the model over the ground (MeshBender): every vertex moves up by the height
## of the ground under it (sampled on a lattice over the footprint) minus `base`, so
## a road tile follows the hills. Returns false (and leaves the model rigid) if a
## mesh cannot be bent.
func bend_over(terrain: TerrainMap, base: float) -> bool:
	if _model == null or not loaded:
		return false
	var fp := GridMath.footprint_aabb(size, footprint_override)
	var obj_xf := global_transform if is_inside_tree() else transform
	var lat := MeshBender.lattice(obj_xf, Rect2(fp.position.x, fp.position.z, fp.size.x, fp.size.z), terrain)
	var parts := []
	for mi in _model.find_children("*", "MeshInstance3D", true, false):
		var orig: Mesh = mi.get_meta("wb_mesh", mi.mesh)
		if orig == null:
			continue
		var mesh_xf := WBUtil.xform_to(mi, self)
		var fine := MeshBender.fine(orig, mesh_xf, lat)
		if fine == null:
			unbend()
			return false
		parts.append([mi, orig, fine, mesh_xf])
	if parts.is_empty():
		return false
	for p in parts:
		var mi: MeshInstance3D = p[0]
		mi.set_meta("wb_mesh", p[1])
		mi.mesh = MeshBender.bend(p[2], p[3], obj_xf, lat, base)
	bent = true
	_refresh_pick()
	return true


## Puts the model's own meshes back (rigid again).
func unbend() -> void:
	if not bent:
		return
	bent = false
	if _model == null:
		return
	for mi in _model.find_children("*", "MeshInstance3D", true, false):
		if mi.has_meta("wb_mesh"):
			mi.mesh = mi.get_meta("wb_mesh")
			mi.remove_meta("wb_mesh")
	_refresh_pick()


func _add_box_shape() -> void:
	var cs := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = size.max(Vector3(0.01, 0.01, 0.01))
	cs.shape = box
	cs.position = Vector3(0, size.y * 0.5, 0) + anchor_offset
	_body.add_child(cs)


func _show_placeholder(on: bool) -> void:
	if on:
		if _placeholder == null:
			_placeholder = MeshInstance3D.new()
			_placeholder.name = "Placeholder"
			add_child(_placeholder)
		_placeholder.scale = size.max(Vector3(0.05, 0.05, 0.05))
		var mat := StandardMaterial3D.new()
		mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		mat.albedo_color = Color(0.95, 0.25, 0.2, 0.45) if missing else Color(0.6, 0.7, 0.85, 0.25)
		_placeholder.material_override=mat
		_placeholder.mesh=preload("res://scenes/street/Panel.res")
		_placeholder.position = Vector3(0, size.y * 0.5, 0)
		if missing and _body == null:
			_body = StaticBody3D.new()
			_body.collision_layer = 1 << (PICK_LAYER - 1) if visible else 0
			_body.collision_mask = 0
			_body.set_meta("placed_uid", uid)
			add_child(_body)
			_add_box_shape()
	elif _placeholder:
		_placeholder.queue_free()
		_placeholder = null


## Highlight overlay (selection). Never touches the shared asset materials.
func set_overlay(mat: Material) -> void:
	_overlay = mat
	_update_overlays()


## The surface finish overlay comes first; the highlight is drawn after it.
func _update_overlays() -> void:
	var top: Material = _overlay if _overlay else city_glow
	if _finish_mat:
		_finish_mat.next_pass = _overlay
		top = _finish_mat
	if _variant:
		_variant.next_pass=top
		top=_variant
	if _model:
		for gi in _model.find_children("*", "GeometryInstance3D", true, false):
			(gi as GeometryInstance3D).material_overlay = top


# --- surface finish ----------------------------------------------------------------

## The record's surface finish ({tex, name, mode, strength, tile}), or {} for none.
func finish() -> Dictionary:
	var f: Variant = extra.get("finish")
	return f if f is Dictionary and String(f.get("tex", "")) != "" else {}


func _apply_finish() -> void:
	var f := finish()
	if f.is_empty():
		finish_missing = false
		if _finish_mat:
			_finish_mat = null
			_update_overlays()
		return
	TextureLibrary.shared().request(String(f["tex"]), _on_finish_maps)


## Loads the finish again (after the texture folders were rescanned).
func refresh_finish() -> void:
	_apply_finish()


func _on_finish_maps(key: String, maps: Dictionary) -> void:
	var f := finish()
	if f.is_empty() or String(f["tex"]) != key:
		return
	finish_missing = maps.is_empty()
	_finish_mat = null if maps.is_empty() else SurfaceFinish.object_material(f, maps, _finish_mat)
	_update_frame()
	_update_overlays()


## Live preview of a strength while a slider is dragged (no record change).
func preview_finish_strength(v: float) -> void:
	if _finish_mat:
		_finish_mat.set_shader_parameter("strength", clampf(v, 0.0, 1.0))


## The finish is projected in the object's frame: rotation and position, in metres.
func _update_frame() -> void:
	if _finish_mat == null:
		return
	var xf := global_transform if is_inside_tree() else transform
	_finish_mat.set_shader_parameter("to_obj", Projection(Transform3D(xf.basis.orthonormalized(), xf.origin).affine_inverse()))


## Local bounds: bottom-centre at origin (model shifted by the anchor correction).
func local_aabb() -> AABB:
	return GridMath.natural_aabb(size)


func world_aabb() -> AABB:
	return transform * local_aabb()


## Footprint centre in world XZ (the point snapping is defined on).
func footprint_center() -> Vector3:
	var b := Transform3D(transform.basis, Vector3.ZERO) * GridMath.footprint_aabb(size, footprint_override)
	var c := b.get_center()
	return Vector3(position.x + c.x, position.y, position.z + c.z)
