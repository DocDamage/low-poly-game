class_name PlacementTool
extends Node3D
## Placement preview ("ghost") for drag-and-drop and the stamp tool.
## solve() is THE placement function: the preview, the drop/stamp commit and the
## move tool all call it, so what you see is exactly what gets placed.
## The ghost is the real model drawn with per-instance transparency and an
## overlay tint; the shared asset materials are never modified.

signal info_changed(info: Dictionary)

var world: BuilderWorld
var rig: CameraRig

var asset_id := ""
var entry: Dictionary = {}
var rot_y := 0.0               # degrees, applied before placement
var user_scale := 1.0          # only changed deliberately by the user
var mode := "ground"           # ground | surface
var face_street := true        # buildings near a road turn their front to it
var active := false
var last: Dictionary = {}      # last solve() result

var _ghost: Node3D
var _ghost_model: Node3D
var _fp: MeshInstance3D
var _fp_mat: ShaderMaterial
var _ok_overlay: Material
var _bad_overlay: Material

const FOOTPRINT_SHADER := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled, depth_test_disabled;
uniform vec4 color : source_color = vec4(0.3, 0.9, 0.5, 0.25);
uniform vec2 cells = vec2(1.0);
uniform float show_cells = 1.0;
void fragment() {
	vec2 p = UV * cells;
	vec2 g = abs(fract(p - 0.5) - 0.5) / fwidth(p);
	float l = (1.0 - min(min(g.x, g.y), 1.0)) * show_cells;
	vec2 e = min(UV, 1.0 - UV) / fwidth(UV);
	float edge = 1.0 - min(min(e.x, e.y) / 2.0, 1.0);
	ALBEDO = color.rgb;
	ALPHA = clamp(color.a + l * 0.35 + edge * 0.6, 0.0, 1.0);
}
"""


func _ready() -> void:
	_ghost = Node3D.new()
	_ghost.name = "Ghost"
	add_child(_ghost)
	_fp = MeshInstance3D.new()
	_fp.name = "Footprint"
	var pm := PlaneMesh.new()
	_fp_mat = ShaderMaterial.new()
	var sh := Shader.new()
	sh.code = FOOTPRINT_SHADER
	_fp_mat.shader = sh
	pm.material = _fp_mat
	_fp.mesh = pm
	_fp.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_fp)
	_ok_overlay = _tint(Color(0.35, 0.85, 1.0, 0.12))
	_bad_overlay = _tint(Color(1.0, 0.15, 0.1, 0.55))
	_set_visible(false)


static func _tint(c: Color) -> Material:
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.albedo_color = c
	m.cull_mode = BaseMaterial3D.CULL_BACK
	m.render_priority = 1
	return m


# --- the shared placement function -----------------------------------------

## size/fp_override: asset bounds; basis: rotation*scale; cursor: desired
## footprint centre; target_y: bottom height. Returns GridMath result plus
## transform, aabb, ok, reason.
static func solve(p_world: BuilderWorld, size: Vector3, fp_override: Vector2, basis: Basis, cursor: Vector3,
		target_y: float, layer: String, exclude: Dictionary = {}) -> Dictionary:
	var r := GridMath.compute(cursor, size, basis, p_world.spacing, p_world.grid_origin, p_world.snap, target_y, fp_override)
	var xf := Transform3D(basis, r["position"])
	var aabb: AABB = xf * GridMath.natural_aabb(size)
	var v := p_world.validate(aabb, r["rect"], layer, exclude)
	r["transform"] = xf
	r["aabb"] = aabb
	r["ok"] = v["ok"]
	r["reason"] = v["reason"]
	r["target_y"] = target_y
	return r


## Where the cursor points: the ground (hills included) raised by the placement
## height, or the top of the surface under the cursor (surface mode). Returns {}
## when off the world.
static func cursor_point(p_world: BuilderWorld, p_rig: CameraRig, screen_pos: Vector2, p_mode: String,
		exclude: Dictionary = {}) -> Dictionary:
	var ray := p_rig.ray(screen_pos)
	if p_mode == "surface":
		var hit := p_world.raycast(ray["from"], ray["from"] + ray["dir"] * 5000.0, exclude)
		if not hit.is_empty() and (hit["normal"] as Vector3).y <= 0.5:
			# Hit a wall or a steep face: use the top surface straight below that point.
			var hp: Vector3 = hit["position"]
			var o := p_world.get_object(hit["uid"])
			var top := o.world_aabb().end.y + 0.5 if o else hp.y + 50.0
			var nudge := Vector3(ray["dir"].x, 0, ray["dir"].z).normalized() * 0.02
			hit = p_world.raycast(Vector3(hp.x, top, hp.z) + nudge, Vector3(hp.x, hp.y - 0.01, hp.z) + nudge, exclude)
		if not hit.is_empty() and (hit["normal"] as Vector3).y > 0.5:
			return {"point": hit["position"], "target_y": (hit["position"] as Vector3).y, "surface_uid": hit["uid"]}
	var p: Variant = p_world.ray_ground(ray["from"], ray["dir"])
	if p == null:
		return {}
	return {"point": p, "target_y": (p as Vector3).y, "surface_uid": "", "ground": true}


func basis(rot: float = rot_y) -> Basis:
	return Basis(Vector3.UP, deg_to_rad(rot)).scaled(Vector3.ONE * user_scale)


# --- buildings face the street ------------------------------------------------------

## How far (metres) a building's front edge may be from a road and still turn to it.
const STREET_REACH := 5.0
const FRONT_ROT := {"S": 0.0, "E": 90.0, "N": 180.0, "W": 270.0}

## For a building whose footprint centre would be at `p`: the road it should face,
## as {rot (degrees that turn its front, local +Z, toward the road), axis ("x"/"z"),
## edge (the road's edge coordinate on that axis), dir (+1/-1: the building lies on
## that side of the edge)}. {} when no road is near or the point is on a road.
static func street_fit(p_world: BuilderWorld, p: Vector2, depth: float) -> Dictionary:
	var reach := depth * 0.5 + STREET_REACH
	var box := AABB(Vector3(p.x - reach, -100000.0, p.y - reach), Vector3(reach * 2.0, 200000.0, reach * 2.0))
	var best := {}
	var best_d := INF
	for o in p_world.query_aabb(box):
		if o.layer != "road":
			continue
		var a: AABB = o.world_aabb()
		var r := Rect2(a.position.x, a.position.z, a.size.x, a.size.z)
		if r.grow(-0.01).has_point(p):
			return {}
		var q := Vector2(clampf(p.x, r.position.x, r.end.x), clampf(p.y, r.position.y, r.end.y))
		var d := p.distance_to(q)
		if d < best_d:
			best_d = d
			best = {"rect": r, "q": q}
	if best.is_empty() or best_d > reach:
		return {}
	var r: Rect2 = best["rect"]
	var delta: Vector2 = p - best["q"]
	if absf(delta.x) >= absf(delta.y):
		if delta.x >= 0.0:     # east of the road: front faces west
			return {"rot": FRONT_ROT["W"], "axis": "x", "edge": r.end.x, "dir": 1.0}
		return {"rot": FRONT_ROT["E"], "axis": "x", "edge": r.position.x, "dir": -1.0}
	if delta.y >= 0.0:         # south of the road: front faces north
		return {"rot": FRONT_ROT["N"], "axis": "z", "edge": r.end.y, "dir": 1.0}
	return {"rot": FRONT_ROT["S"], "axis": "z", "edge": r.position.y, "dir": -1.0}


func _is_building() -> bool:
	return String(entry.get("category", "")) == "Buildings"


## Moves a solve() result along one axis so the footprint's edge meets `edge`, and
## checks it again.
func _flush(r: Dictionary, fit: Dictionary, layer: String, excl: Dictionary) -> void:
	var c: Vector2 = r["center"]
	var fp: Vector2 = r["footprint"]
	var shift := Vector3.ZERO
	var setback:=0.0
	var main=get_tree().current_scene
	if main and "hud" in main and main.hud.visible and main.hud.stamp!="":
		setback=3.0 if main.hud.stamp=="Restaurant" else 1.2
	if fit["axis"] == "x":
		shift.x = float(fit["edge"]) + float(fit["dir"]) * (fp.x * 0.5 + setback) - c.x
	else:
		shift.z = float(fit["edge"]) + float(fit["dir"]) * (fp.y * 0.5 + setback) - c.y
	if shift == Vector3.ZERO:
		return
	var xf: Transform3D = r["transform"]
	xf.origin += shift
	r["transform"] = xf
	r["position"] = xf.origin
	r["center"] = c + Vector2(shift.x, shift.z)
	var rect: Rect2 = r["rect"]
	rect.position += Vector2(shift.x, shift.z)
	r["rect"] = rect
	r["aabb"] = xf * GridMath.natural_aabb(WBUtil.arr_to_vec3(entry.get("size", [1, 1, 1]), Vector3.ONE))
	var v := world.validate(r["aabb"], Rect2(r["center"] - fp * 0.5, fp), layer, excl)
	r["ok"] = v["ok"]
	r["reason"] = v["reason"]


# --- preview -----------------------------------------------------------------

func begin(id: String) -> bool:
	var e := Catalog.get_asset(id)
	if e.is_empty():
		return false
	if active and id == asset_id:
		return true
	end()
	asset_id = id
	entry = e
	active = true
	user_scale = preload("res://scripts/catalog/asset_traits.gd").normalized(e) if Settings.get_value("normalize",false) else 1.0
	last = {}
	_build_ghost()
	return true


func end() -> void:
	active = false
	asset_id = ""
	entry = {}
	last = {}
	for c in _ghost.get_children():
		c.queue_free()
	_ghost_model = null
	_set_visible(false)
	info_changed.emit({})


func hide_preview() -> void:
	_set_visible(false)
	last = {}


func _set_visible(v: bool) -> void:
	_ghost.visible = v
	_fp.visible = v


func _build_ghost() -> void:
	for c in _ghost.get_children():
		c.queue_free()
	_ghost_model = null
	var size := WBUtil.arr_to_vec3(entry.get("size", [1, 1, 1]), Vector3.ONE)
	# Placeholder box until the model is loaded.
	var box := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = size.max(Vector3(0.02, 0.02, 0.02))
	box.mesh = bm
	box.position = Vector3(0, size.y * 0.5, 0)
	box.transparency = 0.6
	box.name = "Box"
	_ghost.add_child(box)
	var id := asset_id
	AssetCache.request(id, func(aid: String, ok: bool):
		if not ok or aid != asset_id or not active:
			return
		var inst := AssetCache.instantiate(aid)
		if inst == null:
			return
		box.queue_free()
		_ghost_model = Node3D.new()
		_ghost_model.position = WBUtil.arr_to_vec3(entry.get("anchor_offset", [0, 0, 0]))
		_ghost_model.add_child(inst)
		_ghost.add_child(_ghost_model)
		for gi in inst.find_children("*", "GeometryInstance3D", true, false):
			(gi as GeometryInstance3D).transparency = 0.35
			(gi as GeometryInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		_apply_validity())


## Updates the preview for a screen position. Returns the solve result ({} when
## the cursor is not over the world).
func update_at(screen_pos: Vector2) -> Dictionary:
	if not active:
		return {}
	var cp := cursor_point(world, rig, screen_pos, mode)
	if cp.is_empty():
		hide_preview()
		info_changed.emit({"asset": entry, "ok": false, "reason": "point at the ground"})
		return {}
	var size := WBUtil.arr_to_vec3(entry.get("size", [1, 1, 1]), Vector3.ONE)
	var fo: Array = entry.get("footprint_override", [])
	var fpo := Vector2(fo[0], fo[1]) if fo.size() == 2 else Vector2.ZERO
	var excl := {}
	if cp["surface_uid"] != "":
		excl[cp["surface_uid"]] = true
	var rot := rot_y
	var fit := {}
	if face_street and _is_building():
		var local_fp := GridMath.footprint_aabb(size, fpo).size * user_scale
		var p: Vector3 = cp["point"]
		fit = street_fit(world, Vector2(p.x, p.z), local_fp.z)
		if not fit.is_empty():
			rot = fposmod(float(fit["rot"]) + rot_y, 360.0)
	var layer := String(entry.get("layer", "prop"))
	var on_ground := bool(cp.get("ground", false))
	if cp["surface_uid"] == "" and mode == "ground":
		# Over water: rocks and plants go down to the bed, boats float.
		var pt: Vector3 = cp["point"]
		var ry: Variant = world.water_rest_y(Vector2(pt.x, pt.z), entry, layer, user_scale)
		if ry != null:
			cp["target_y"] = float(ry)
			on_ground = false
	last = solve(world, size, fpo, basis(rot), cp["point"], cp["target_y"], layer, excl)
	if on_ground and not world.terrain.flat:
		# On a slope: where it settles (BuilderWorld.object_rest_y), so a building's
		# lowest corner touches the ground and a tree stands on its trunk.
		var rr := BuilderWorld.rest_rect((last["rect"] as Rect2).get_center(), last["transform"], size)
		var sy := world.support_y(rr, layer)
		if absf(sy - float(cp["target_y"])) > 0.0005:
			cp["target_y"] = sy
			last = solve(world, size, fpo, basis(rot), cp["point"], sy, layer, excl)
	if not fit.is_empty():
		_flush(last, fit, layer, excl)
	last["rot"] = rot
	last["street"] = not fit.is_empty()
	last["surface_uid"] = cp["surface_uid"]
	_ghost.transform = last["transform"]
	var rect: Rect2 = last["rect"]
	(_fp.mesh as PlaneMesh).size = rect.size
	_fp.position = Vector3(rect.get_center().x, float(cp["target_y"]) + 0.02, rect.get_center().y)
	_fp_mat.set_shader_parameter("cells", Vector2(last["cells"]) if world.snap else Vector2.ONE)
	_fp_mat.set_shader_parameter("show_cells", 1.0 if world.snap and last["cells"].x * last["cells"].y <= 400 else 0.0)
	_set_visible(true)
	_apply_validity()
	info_changed.emit({"asset": entry, "ok": last["ok"], "reason": last["reason"], "cells": last["cells"],
		"footprint": last["footprint"], "position": (last["transform"] as Transform3D).origin, "rot": rot,
		"street": not fit.is_empty()})
	return last


func _apply_validity() -> void:
	var ok := bool(last.get("ok", true))
	_fp_mat.set_shader_parameter("color", Color(0.3, 0.9, 0.5, 0.22) if ok else Color(1.0, 0.25, 0.2, 0.3))
	for gi in _ghost.find_children("*", "GeometryInstance3D", true, false):
		(gi as GeometryInstance3D).material_overlay = _ok_overlay if ok else _bad_overlay


func rotate_by(deg: float) -> void:
	rot_y = wrapf(rot_y + deg, 0.0, 360.0)
	if is_equal_approx(rot_y, 360.0):
		rot_y = 0.0


## Record for a new object at the last previewed transform ({} if invalid).
func make_record() -> Dictionary:
	if not active or last.is_empty() or not last["ok"]:
		return {}
	var xf: Transform3D = last["transform"]
	return {
		"uid": world.new_uid(),
		"asset": {"id": entry["id"]},
		"position": WBUtil.vec3_to_arr(xf.origin),
		"rotation_deg": [0.0, snappedf(float(last.get("rot", rot_y)), 0.001), 0.0],
		"scale": [user_scale, user_scale, user_scale],
		"layer": String(entry.get("layer", "prop")),
		"placement": {"mode": mode},
	}
