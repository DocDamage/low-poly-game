extends RigidBody3D
## Rescue helicopter. Space climbs, C descends, WASD tilts, the mouse turns. Hover over a casualty to winch them in.

var world: Node3D
var parts := {}
var asset := ""
var spin := 0.0
var aboard := 0
var drive := {}                                             # scripted {to: Vector3}


func setup(w: Node3D, e: Dictionary) -> void:
	world = w
	asset = e.asset
	parts = e.rig.get_meta("parts")
	mass = 2400.0
	gravity_scale = 0.0
	linear_damp = .7
	angular_damp = 4.0
	var c := CollisionShape3D.new()
	var b := BoxShape3D.new()
	b.size = Vector3(2.4, 2.4, 7.0)
	c.shape = b
	c.position.y = 1.3
	add_child(c)
	collision_layer = 4
	collision_mask = 1
	freeze = true


func enter() -> void:
	freeze = false


func leave() -> void:
	gravity_scale = 1.0


func gauge() -> String:
	return "Height %.0f m    %.0f km/h    Aboard %d    Space up, C down, F gets out" % [global_position.y, linear_velocity.length() * 3.6, aboard]


func _physics_process(dt: float) -> void:
	var p: CharacterBody3D = world.player
	var me = p.ride == self
	spin = move_toward(spin, 1.0 if me or drive else 0.0, dt * .35)
	parts.spinz_rotor.rotation.y += spin * dt * 28.0
	parts.spinx_tail.rotation.x += spin * dt * 34.0
	if freeze or not (me or drive):
		if not freeze and linear_velocity.length() < .2:
			freeze = true
		return
	gravity_scale = 0.0
	var want := Vector3.ZERO
	var face: float = p.yaw
	if drive:
		var d: Vector3 = drive.to - global_position
		want = d.limit_length(26.0)
		face = atan2(-d.x, -d.z) if Vector2(d.x, d.z).length() > 4 else global_rotation.y
	else:
		var s = p.stick()
		want = Basis(Vector3.UP, p.yaw) * Vector3(s.x * 18.0, 0, -s.y * 34.0)
		want.y = 9.0 * (float(p.key(KEY_SPACE)) - float(p.key(KEY_C)))
	if spin > .85:
		linear_velocity = linear_velocity.lerp(want, dt * 1.1)
	var local := Basis(Vector3.UP, -global_rotation.y) * linear_velocity
	var tilt := Basis.from_euler(Vector3(clampf(local.z * .012, -.35, .35), lerp_angle(global_rotation.y, face, dt * 2.0), clampf(-local.x * .014, -.35, .35)))
	global_basis = global_basis.slerp(tilt, dt * 4.0).orthonormalized()
	angular_velocity = Vector3.ZERO
	if me and not world.photo:
		p.global_position = global_position + Vector3.UP
		var b := Basis.from_euler(Vector3(clampf(p.pitch - .2, -1.2, .4), p.yaw, 0))
		world.cam.global_position = global_position + Vector3.UP * 3.0 + b.z * 16.0
		world.cam.basis = b
