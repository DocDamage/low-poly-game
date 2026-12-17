extends Node3D
## The inspection vehicle and the small submarine. WASD moves, Space rises, C sinks, the mouse steers.

const DEEP := 80.0
var world: Node3D
var asset := ""
var parts := {}
var rad := 1.5
var remote := false                                         # flown from a console on land
var stand := Vector3.ZERO
var vel := Vector3.ZERO
var body: CharacterBody3D
var lamp := SpotLight3D.new()


func setup(w: Node3D, e: Dictionary) -> void:
	world = w
	asset = e.asset
	parts = e.rig.get_meta("parts")
	rad = w.lib.info[asset].rad
	body = CharacterBody3D.new()
	var c := CollisionShape3D.new()
	var s := SphereShape3D.new()
	s.radius = rad * .6
	c.shape = s
	body.add_child(c)
	body.collision_layer = 0
	body.collision_mask = 1
	body.top_level = true
	add_child(body)
	lamp.spot_range = 45.0
	lamp.spot_angle = 38.0
	lamp.light_energy = 9.0
	lamp.position = Vector3(0, .3, -rad)
	lamp.visible = false
	add_child(lamp)


func enter() -> void:
	remote = asset == "rov"
	stand = world.player.global_position
	body.global_position = global_position
	lamp.visible = true


func leave() -> void:
	lamp.visible = false


func gauge() -> String:
	return "%s    depth %.0f m of %.0f    F %s" % ["ROV" if remote else "Submarine", depth(), DEEP, "puts the controls down" if remote else "gets out"]


func depth() -> float:
	return maxf(0.0, world.water.bodies[0].level - global_position.y)


func _physics_process(dt: float) -> void:
	var p: CharacterBody3D = world.player
	if p.ride != self:
		return
	var s = p.stick()
	var b := Basis.from_euler(Vector3(p.pitch, p.yaw, 0))
	var want = (b.x * s.x - b.z * s.y) * 5.0 + Vector3.UP * 2.5 * (float(p.key(KEY_SPACE)) - float(p.key(KEY_C)))
	var lid: float = world.water.bodies[0].level - .4
	if body.global_position.y > lid:
		want.y = minf(want.y, (lid - body.global_position.y) * 2.0)
	if depth() > DEEP:
		want.y = maxf(want.y, .6)
	vel = vel.lerp(want, dt * 1.6)
	body.velocity = vel
	body.move_and_slide()
	global_position = body.global_position
	rotation = Vector3(clampf(p.pitch * .5, -.4, .4), lerp_angle(rotation.y, p.yaw, dt * 3), 0)
	for k in parts:
		if k.begins_with("spiny"):
			parts[k].rotation.z += dt * vel.length() * 8.0
	p.global_position = global_position
	if not world.photo:
		world.cam.global_position = global_position + Vector3.UP * rad * .7 + b.z * rad * 2.6
		world.cam.basis = b
