extends VehicleBody3D
## Anything on wheels or tracks. WASD drives, Space brakes, R tips the bed, V changes view, F gets out.

const TOP := {"haul_truck_240t": 15.0, "articulated_dumper": 15.0, "bulldozer": 5.0, "motor_grader": 10.0, "wheel_loader": 10.0, "mountain_bike": 14.0, "quad_bike": 19.0, "offroad_buggy": 26.0, "forklift": 6.0, "telehandler": 9.0, "ambulance": 28.0, "fire_engine": 24.0}
const ROOM := {"haul_truck_240t": 220.0, "articulated_dumper": 40.0, "flatbed_truck": 14.0, "low_loader": 30.0}
var world: Node3D
var asset := ""
var parts := {}
var wheels := []
var cab := false
var load_t := 0.0                                           # tonnes aboard
var goods := ""
var tip := 0.0
var top := 20.0
var rad := 3.0
var drive := Vector2.INF                                    # scripted throttle and steering
var settle := 2.0
var lights := []


func setup(w: Node3D, e: Dictionary) -> void:
	world = w
	asset = e.asset
	parts = e.rig.get_meta("parts")
	var i: Dictionary = w.lib.info[asset]
	rad = i.rad
	top = TOP.get(asset, 22.0)
	var lo := Vector3(i.lo[0], i.lo[2], -i.hi[1])
	var hi := Vector3(i.hi[0], i.hi[2], -i.lo[1])
	mass = clampf(rad * rad * 90.0, 110.0, 9000.0)
	var r := .5
	var spots := []
	for p in parts:
		if p.length() == 3 and p[0] == "w":
			spots.append([parts[p].get_meta("pivot"), parts[p], p[1] == "0"])
	if spots.is_empty():
		r = .34 if parts.has("w0") else clampf(hi.y * .18, .3, .9)
		for k in 4:
			var z := lo.z * .62 if k < 2 else hi.z * .62
			if parts.has("w0"):
				z = parts["w%d" % (k / 2)].get_meta("pivot").z
			spots.append([Vector3((.34 if asset == "mountain_bike" else hi.x * .8) * (1 if k % 2 else -1), r, z), null, k < 2])
	else:
		r = spots[0][0].y
	var c := CollisionShape3D.new()
	var b := BoxShape3D.new()
	var floor_y := r * 1.05
	b.size = Vector3((hi.x - lo.x) * .94, maxf(.3, (hi.y - floor_y) * .8), (hi.z - lo.z) * .94)
	c.shape = b
	c.position = Vector3(0, floor_y + b.size.y / 2, (hi.z + lo.z) / 2)
	add_child(c)
	center_of_mass_mode = RigidBody3D.CENTER_OF_MASS_MODE_CUSTOM
	center_of_mass = Vector3(0, r * .55, (hi.z + lo.z) / 2 * .5)
	for s in spots:
		var v := VehicleWheel3D.new()
		v.wheel_radius = r
		v.wheel_rest_length = r * .35
		v.suspension_travel = r * .5
		v.suspension_stiffness = 42.0
		v.suspension_max_force = mass * 30.0
		v.damping_compression = 2.8
		v.damping_relaxation = 4.2
		v.wheel_friction_slip = 2.4
		v.wheel_roll_influence = .08
		v.use_as_steering = s[2]
		v.use_as_traction = true
		v.position = s[0] + Vector3.UP * r * .35
		add_child(v)
		if s[1]:
			s[1].get_parent().remove_child(s[1])
			s[1].position = Vector3.ZERO
			v.add_child(s[1])
		wheels.append(v)
	collision_layer = 4
	collision_mask = 1 | 4
	freeze_mode = RigidBody3D.FREEZE_MODE_STATIC
	freeze = true
	for p in ["load"]:
		if parts.has(p):
			parts[p].visible = false


func enter() -> void:
	freeze = false
	sleeping = false
	settle = 2.0
	if lights.is_empty():
		for s in [-1, 1]:
			var l := SpotLight3D.new()
			l.position = Vector3(s * rad * .25, wheels[0].wheel_radius * 1.9, -rad * .8)
			l.rotation.x = -.12
			l.spot_range = 60.0
			l.spot_angle = 32.0
			l.light_energy = 5.0
			add_child(l)
			lights.append(l)


func leave() -> void:
	engine_force = 0.0
	brake = mass * .05
	for l in lights:
		l.visible = false


func ridden() -> bool:
	return world.player.ride == self


func gauge() -> String:
	var t := "%.0f km/h" % (absf(linear_velocity.dot(global_basis.z)) * 3.6)
	if ROOM.has(asset):
		t += "    Load %.0f of %.0f t %s    R tips the bed" % [load_t, ROOM[asset], goods]
	return t + "    F gets out"


func fill(tonnes: float, what: String) -> float:
	var n := minf(tonnes, ROOM.get(asset, 0.0) - load_t)
	if n > 0:
		load_t += n
		goods = what
	if parts.has("load"):
		parts.load.visible = load_t > 1
		parts.load.scale = Vector3(1, clampf(load_t / ROOM[asset], .2, 1), 1)
	return maxf(n, 0)


func _physics_process(dt: float) -> void:
	if freeze:
		return
	var me := ridden()
	var v := -linear_velocity.dot(global_basis.z)
	if not me and drive == Vector2.INF:
		settle -= dt
		if settle < 0 and linear_velocity.length() < .3:
			freeze = true
		return
	var s: Vector2 = drive if drive != Vector2.INF else world.player.stick()
	var pull: float = s.y if absf(v) < top or signf(s.y) != signf(v) else 0.0
	engine_force = -pull * mass * (4.2 if absf(v) > 2 else 6.0) / wheels.size() * (1.0 if v > -.5 or s.y > 0 else .6)
	brake = mass * .035 if world.player.key(KEY_SPACE) and me or signf(s.y) != signf(v) and absf(s.y) > .1 and absf(v) > 1.5 else mass * .002 * float(s.y == 0)
	steering = move_toward(steering, -s.x * lerpf(.62, .12, clampf(absf(v) / 24.0, 0, 1)), dt * 1.8)
	if wheels[0].get_child_count() == 0 and not parts.has("w0"): # tracked machines turn on the spot
		angular_velocity.y = lerpf(angular_velocity.y, -s.x * .7, dt * 4)
	if asset in ["mountain_bike", "quad_bike"]:             # riders keep their balance
		var up := global_basis.y.cross(Vector3.UP)
		apply_torque(up * mass * 26.0 - Vector3(angular_velocity.x, 0, angular_velocity.z) * mass * 2.2)
	if parts.has("bed"):
		var lift: bool = world.player.key(KEY_R) and me
		tip = move_toward(tip, .95 if lift else 0.0, dt * .35)
		parts.bed.rotation.x = tip
		if tip > .6 and load_t > 0:
			var n := minf(load_t, dt * 70.0)
			load_t -= n
			world.sys.uses.event("tipped", {"tonnes": n, "goods": goods, "at": global_position, "empty": load_t <= 0})
			fill(0, goods)
	if global_basis.y.y < .15 and linear_velocity.length() < 1.0: # rolled over: set it back on its wheels
		global_transform = Transform3D(Basis(Vector3.UP, global_rotation.y), global_position + Vector3.UP * 1.5)
		angular_velocity = Vector3.ZERO
	if me:
		_camera(dt)
		for l in lights:
			l.visible = world.sky.day() < .4 or world.sky.dark > .4


func _camera(dt: float) -> void:
	if world.photo:
		return
	var p: CharacterBody3D = world.player
	p.global_position = global_position + global_basis.x * -(rad * .5 + 1.2)
	var eye := global_position + Vector3.UP * rad * .55
	var b := Basis.from_euler(Vector3(clampf(p.pitch - .12, -1.2, .5), p.yaw, 0))
	var back := minf(rad * 1.9 + 2.5, 22.0)
	var want := eye + b.z * back
	var q := PhysicsRayQueryParameters3D.create(eye, want, 1)
	var hit := get_world_3d().direct_space_state.intersect_ray(q)
	if hit:
		want = hit.position.lerp(eye, .08)
	world.cam.global_position = want
	world.cam.basis = b
	p.yaw = lerp_angle(p.yaw, global_rotation.y, dt * 1.1 * clampf(linear_velocity.length() / 6.0, 0, 1))
