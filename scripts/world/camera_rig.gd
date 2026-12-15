class_name CameraRig
extends Node3D
## Orbit camera with smooth pan / zoom / orbit. Starts in an isometric view.
## Input is fed by the viewport panel (camera controls never place or select).
##   Right drag: orbit     Middle drag / Shift+Right drag: pan     Wheel: zoom
##   W A S D: pan          Q / E: rotate 45 deg                  F: focus selection

signal view_changed

const ISO_PITCH := -35.264
const ISO_YAW := 45.0

var camera: Camera3D
var target := Vector3.ZERO
var yaw := ISO_YAW
var pitch := ISO_PITCH
var distance := 60.0
var ortho := true
var smoothing := 14.0

var _cur_target := Vector3.ZERO
var _cur_yaw := ISO_YAW
var _cur_pitch := ISO_PITCH
var _cur_distance := 60.0
var _pan_keys := Vector2.ZERO
var world_limit := 500.0


func _ready() -> void:
	camera = Camera3D.new()
	camera.name = "Camera"
	camera.current = true
	camera.near = 0.05
	camera.far = 4000.0
	add_child(camera)
	snap_to_target()


func snap_to_target() -> void:
	_cur_target = target
	_cur_yaw = yaw
	_cur_pitch = pitch
	_cur_distance = distance
	_apply()


func _process(delta: float) -> void:
	if _pan_keys != Vector2.ZERO:
		pan_by(_pan_keys * distance * 0.9 * delta, false)
	var k := 1.0 - exp(-smoothing * delta)
	var before := [_cur_target, _cur_yaw, _cur_pitch, _cur_distance]
	_cur_target = _cur_target.lerp(target, k)
	_cur_yaw = lerpf(_cur_yaw, yaw, k)
	_cur_pitch = lerpf(_cur_pitch, pitch, k)
	_cur_distance = lerpf(_cur_distance, distance, k)
	if before != [_cur_target, _cur_yaw, _cur_pitch, _cur_distance]:
		_apply()
		view_changed.emit()


func _apply() -> void:
	var basis := Basis.from_euler(Vector3(deg_to_rad(_cur_pitch), deg_to_rad(_cur_yaw), 0.0))
	var back := basis.z
	if ortho:
		camera.projection = Camera3D.PROJECTION_ORTHOGONAL
		camera.size = _cur_distance * 0.9
		# keep the camera far enough back so nothing is clipped
		camera.global_transform = Transform3D(basis, _cur_target + back * maxf(_cur_distance * 3.0, 400.0))
		camera.near = 0.5
		camera.far = maxf(_cur_distance * 3.0, 400.0) * 2.0 + 500.0
	else:
		camera.projection = Camera3D.PROJECTION_PERSPECTIVE
		camera.fov = 50.0
		camera.global_transform = Transform3D(basis, _cur_target + back * _cur_distance)
		camera.near = clampf(_cur_distance * 0.002, 0.02, 1.0)
		camera.far = maxf(_cur_distance * 20.0, 2000.0)


# --- controls --------------------------------------------------------------

func orbit_by(dx: float, dy: float) -> void:
	yaw -= dx * 0.3
	pitch = clampf(pitch - dy * 0.3, -89.5, -5.0)


func rotate_step(deg: float) -> void:
	yaw += deg


## Screen-space pan; amounts are in world units relative to the view.
func pan_by(v: Vector2, scale_by_distance: bool = true) -> void:
	var f := distance * 0.0016 if scale_by_distance else 1.0
	var yaw_b := Basis(Vector3.UP, deg_to_rad(yaw))
	var right := yaw_b.x
	var fwd := -yaw_b.z
	target += (right * v.x + fwd * v.y) * f
	target.x = clampf(target.x, -world_limit, world_limit)
	target.z = clampf(target.z, -world_limit, world_limit)


func set_pan_keys(v: Vector2) -> void:
	_pan_keys = v


## Zoom by factor; keeps the point under the cursor fixed when given.
func zoom_by(factor: float, anchor: Variant = null) -> void:
	var old := distance
	distance = clampf(distance * factor, 1.0, 2500.0)
	if anchor is Vector3:
		var k := 1.0 - distance / old
		var a: Vector3 = anchor
		target += (Vector3(a.x, target.y, a.z) - target) * k


func view_iso() -> void:
	yaw = ISO_YAW + roundf((yaw - ISO_YAW) / 90.0) * 90.0
	pitch = ISO_PITCH
	ortho = true
	_apply_projection_now()


func view_top() -> void:
	pitch = -89.5
	_apply_projection_now()


func set_perspective(on: bool) -> void:
	ortho = not on
	if on and pitch < -85.0:
		pitch = -55.0
	_apply_projection_now()


func _apply_projection_now() -> void:
	_apply()
	view_changed.emit()


func reset_view(world_size: Vector2) -> void:
	target = Vector3.ZERO
	yaw = ISO_YAW
	pitch = ISO_PITCH
	distance = clampf(maxf(world_size.x, world_size.y) * 0.35, 20.0, 400.0)
	ortho = true
	_apply_projection_now()


func focus_aabb(b: AABB) -> void:
	target = b.get_center()
	target.y = b.position.y + b.size.y * 0.3
	distance = clampf(b.size.length() * 1.6, 3.0, 2000.0)


# --- persistence -----------------------------------------------------------

func to_dict() -> Dictionary:
	return {"target": WBUtil.vec3_to_arr(target), "yaw": snappedf(yaw, 0.01), "pitch": snappedf(pitch, 0.01),
		"distance": snappedf(distance, 0.01), "ortho": ortho}


func from_dict(d: Dictionary) -> void:
	if d.is_empty():
		return
	target = WBUtil.arr_to_vec3(d.get("target", [0, 0, 0]))
	yaw = float(d.get("yaw", ISO_YAW))
	pitch = float(d.get("pitch", ISO_PITCH))
	distance = float(d.get("distance", 60.0))
	ortho = bool(d.get("ortho", true))
	snap_to_target()


# --- rays ------------------------------------------------------------------

func ray(screen_pos: Vector2) -> Dictionary:
	var from := camera.project_ray_origin(screen_pos)
	var dir := camera.project_ray_normal(screen_pos)
	return {"from": from, "dir": dir}
