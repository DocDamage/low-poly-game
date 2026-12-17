extends RigidBody3D
## Boats, jet skis and rafts. Float on four points; W and S drive, A and D turn, F gets out.

const TOP := {"boat_race_red": 26.0, "boat_race_teal": 26.0, "boat_race_gold": 26.0, "jetski_orange": 22.0, "jetski_blue": 22.0, "rowboat": 2.6, "kayak": 3.4, "tour_boat": 8.0, "work_barge": 4.0, "pontoon_raft": 3.0, "dinghy_sail": 7.0}
var world: Node3D
var asset := ""
var parts := {}
var rad := 3.0
var top := 13.0
var half := Vector3.ONE
var draft := .5
var drive := Vector2.INF
var load_t := 0.0


func setup(w: Node3D, e: Dictionary) -> void:
	world = w
	asset = e.asset
	parts = e.rig.get_meta("parts")
	var i: Dictionary = w.lib.info[asset]
	rad = i.rad
	top = TOP.get(asset, 13.0)
	half = Vector3((i.hi[0] - i.lo[0]) * .36, 0, (i.hi[1] - i.lo[1]) * .4)
	if asset == "rowboat":
		half.x = .7
	draft = .3
	mass = clampf(rad * rad * 60.0, 90.0, 9000.0)
	var c := CollisionShape3D.new()
	var b := BoxShape3D.new()
	b.size = Vector3(half.x * 2.4, maxf(.5, minf(1.6, i.hi[2] * .5)), half.z * 2.3)
	c.shape = b
	c.position.y = b.size.y / 2
	add_child(c)
	center_of_mass_mode = RigidBody3D.CENTER_OF_MASS_MODE_CUSTOM
	center_of_mass = Vector3(0, -.25, 0)
	angular_damp = 1.4
	linear_damp = .05
	collision_layer = 4
	collision_mask = 1 | 4


func enter() -> void:
	freeze = false


func leave() -> void:
	pass


func gauge() -> String:
	return "%.0f knots    F gets out" % (linear_velocity.length() * 1.94)


func _physics_process(dt: float) -> void:
	var far: bool = global_position.distance_squared_to(world.player.focus()) > 60000.0
	if freeze != (far and drive == Vector2.INF):
		freeze = far and drive == Vector2.INF
	if freeze:
		return
	var wet: int = world.water.buoy(self, half, draft)
	var me: bool = world.player.ride == self
	var s := Vector2.ZERO
	if drive != Vector2.INF:
		s = drive
	elif me:
		s = world.player.stick()
	if wet and s != Vector2.ZERO:
		var v := -linear_velocity.dot(global_basis.z)
		var pull := s.y * mass * (6.0 if top > 10 else 2.2) * clampf(1.0 - absf(v) / top if v * s.y > 0 else 1.0, 0, 1)
		var f := -global_basis.z
		f.y = 0
		apply_central_force(f.normalized() * pull)
		apply_torque(Vector3.UP * -s.x * mass * rad * rad * .42 * (.5 + minf(absf(v), 8.0) / 8.0))
	if wet:                                                 # a keel: sideways speed dies away
		var side := global_basis.x * linear_velocity.dot(global_basis.x)
		apply_central_force(-side * mass * 1.3)
		apply_torque(global_basis.y.cross(Vector3.UP) * mass * rad * 5.0)
	if parts.has("spiny_prop"):
		parts.spiny_prop.rotation.z += s.y * dt * 30.0
	if me and not world.photo:
		var p: CharacterBody3D = world.player
		p.global_position = global_position + Vector3.UP * .6
		var b := Basis.from_euler(Vector3(clampf(p.pitch - .15, -1.0, .35), p.yaw, 0))
		world.cam.global_position = global_position + Vector3.UP * (1.2 + rad * .4) + b.z * (rad * 1.5 + 3.0)
		world.cam.basis = b
		p.yaw = lerp_angle(p.yaw, global_rotation.y, dt * 1.2 * clampf(linear_velocity.length() / 6.0, 0, 1))
